"""StockViz's published stock strategies on our prices (S341). Plan: docs/archive/S341_STOCKVIZ_PLAN_2026-12-27.md. Read-only research.

    python scripts/research/stockviz_books.py DIR counts             HTP's cut-off, from the number of holdings in its published chart
    python scripts/research/stockviz_books.py DIR run LIST OUT       every book, after costs and tax, saved to OUT
    python scripts/research/stockviz_books.py DIR read OUT           the tables
    python scripts/research/stockviz_books.py DIR hindsight          HTP on each month's list, and on the list of its last month

DIR holds nse_long_close.parquet and nse_long_value.parquet. Rules come from the posts; StockViz's code was not read.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2])]
import full_test as ft  # noqa: E402
import strategy_lab as sl  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)
YEAR, MONTH, HALF, TOP = 252, 21, 126, 300
CUT = 0.80                      # HTP's minimum score, ln(2.23): chosen by `counts` (nearest to the chart), not by return
# Holdings read off the chart in StockViz's post of 27 Sep 2021 ("HTP Portfolio, Constituents"), to about one stock.
CHART = {"2010-03": 25, "2010-08": 25, "2010-12": 25, "2011-03": 21, "2011-05": 17, "2011-07": 11, "2011-10": 5, "2012-01": 2, "2012-05": 1, "2012-10": 2, "2013-01": 22, "2013-02": 25,
         "2013-05": 18, "2013-08": 12, "2013-11": 5, "2014-03": 7, "2014-05": 20, "2014-08": 25, "2015-02": 25, "2015-08": 25, "2015-12": 15, "2016-03": 10, "2016-07": 7, "2016-10": 5, "2017-01": 6,
         "2017-05": 25, "2017-08": 24, "2018-02": 25, "2018-06": 16, "2018-08": 13, "2018-12": 4, "2019-04": 2, "2019-08": 3, "2019-10": 0, "2020-01": 2, "2020-04": 7, "2020-08": 5, "2020-11": 19,
         "2021-02": 22, "2021-06": 25}


def total(x: np.ndarray, n: int) -> np.ndarray:
    """Sum of the last n rows, blanks as nothing."""
    c = np.r_[np.zeros((1, x.shape[1])), np.nan_to_num(x).cumsum(0)]
    out = np.full(x.shape, np.nan)
    out[n - 1:] = c[n:] - c[:-n]
    return out


def rows_ago(x: np.ndarray, n: int) -> np.ndarray:
    out = np.full(x.shape, np.nan)
    out[n:] = x[:-n]
    return out


def whole_year(lab: sl.Lab) -> np.ndarray:
    return total(np.isfinite(lab.logret).astype(float), YEAR) >= 0.95 * YEAR


def standard(x: np.ndarray, who: np.ndarray) -> np.ndarray:
    v = np.where(who & np.isfinite(x), x, np.nan)
    return np.clip((v - np.nanmean(v, 1, keepdims=True)) / np.nanstd(v, 1, keepdims=True, ddof=0), -3, 3)


def largest(lab: sl.Lab) -> np.ndarray:
    """The 300 most traded members of the day; every member where the list is shorter."""
    v = np.where(lab.member, np.nan_to_num(lab.med_value(60)), -1)
    return lab.member & (pd.DataFrame(-v).rank(axis=1, method="first").to_numpy() <= TOP)


def htp(lab: sl.Lab) -> np.ndarray:
    return np.where(whole_year(lab), np.log(pd.DataFrame(lab.px).rolling(YEAR, min_periods=200).max().to_numpy() / lab.ago(YEAR)), np.nan)


def omega(lab: sl.Lab) -> np.ndarray:
    """Gains above the Nifty 50's day over losses below it, 12 months less the last."""
    n = pd.read_csv(Path(__file__).resolve().parents[2] / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty50"]
    m = n.reindex(lab.dates).ffill().pct_change(fill_method=None).fillna(0).to_numpy()[:, None]
    d = np.expm1(lab.logret) - m
    up, down = total(np.maximum(d, 0), YEAR - MONTH), total(np.maximum(-d, 0), YEAR - MONTH)
    return np.where(whole_year(lab), rows_ago(up / np.maximum(down, 1e-9), MONTH), np.nan)


def skewness(lab: sl.Lab) -> np.ndarray:
    """The next 126 days' skewness as a regression expects it: fitted on the latest finished window, among the day's members."""
    now = pd.DataFrame(lab.logret).rolling(HALF, min_periods=100).skew().to_numpy()
    vol, ret = lab.vol(HALF), np.log(lab.px / lab.ago(HALF))
    out = np.full(now.shape, np.nan)
    for i in range(max(lab.start - 25, 2 * HALF), len(now)):
        def facts(t, who):
            return np.c_[np.ones(who.sum()), now[t, who], vol[t, who], ret[t, who]]
        old, a = lab.member[i] & np.isfinite(now[i] + now[i - HALF] + vol[i - HALF] + ret[i - HALF]), lab.member[i] & np.isfinite(now[i] + vol[i] + ret[i])
        if old.sum() > 30:
            y = np.clip(now[i, old], *np.nanquantile(now[i, old], [.01, .99]))
            out[i, a] = facts(i, a) @ np.linalg.lstsq(facts(i - HALF, old), y, rcond=None)[0]
    return out


def dearer(lab: sl.Lab) -> np.ndarray:
    """True for the fifth of members whose Amihud cost rose most: the last 126 days against the 126 before."""
    v = lab.value.to_numpy()
    a = pd.DataFrame(np.where(v > 0, np.abs(lab.logret) / np.where(v > 0, v, 1), np.nan)).rolling(HALF, min_periods=100).mean().to_numpy()
    change = np.where(lab.member, np.log(a / rows_ago(a, HALF)), np.nan)
    return pd.DataFrame(change).rank(axis=1, pct=True).to_numpy() > 0.8


BARE = {**ft.LIVE, "buy within": 1.0, "buy above": 0, "sector cap": 1.0, "sell below high": 1.0, "sell below average": 0, "keep": 1.0, "reset": False}
STAR = {**BARE, "stocks": 25}


def books(field: ft.Field, cut: float = CUT) -> dict:
    lab = field.lab
    field.over[0] = np.ones(lab.px.shape, bool)
    big, h = largest(lab), htp(lab)
    high_lately = pd.DataFrame((drawdown(pd.DataFrame(lab.px)).to_numpy() >= 0) & lab.fresh).rolling(MONTH, min_periods=1).max().to_numpy() > 0
    o = omega(lab)
    mixed = standard(o, lab.member) + 0.5 * np.nan_to_num(standard(skewness(lab), lab.member))
    own = {"HTP": np.where(big & (h >= cut), h, np.nan), "HTP, no cut-off": np.where(big, h, np.nan), "star": np.where(big & high_lately, ft.score_of(ft.LIVE), np.nan),
           "Omega": o, "Omega + skew": mixed, "MAD": np.where(whole_year(lab), lab.sma(MONTH) / lab.sma(200), np.nan)}
    for k, v in own.items():
        field.relative[(k, 1.0, 0), 0.0] = v
    any_day = {"when": "monthly + any day, wait"}
    out = {"today": (ft.LIVE, None), "sell later": (ft.LATER, None), "HTP": ({**STAR, "windows": "HTP"}, None),
           "HTP, 10% stop": ({**STAR, "windows": "HTP", "buy within": .10, "sell below high": .10, **any_day}, None), "HTP, no cut-off": ({**STAR, "windows": "HTP, no cut-off"}, None),
           "All Star": ({**STAR, "windows": "star", "buy within": .15, "sell below high": .15, **any_day}, None), "liquidity filter": (ft.LATER, ~dearer(lab))}
    for k in ("Omega", "Omega + skew", "MAD"):
        out[k] = ({**BARE, "windows": k}, None)
        out[f"{k}, our rules"] = ({**ft.LATER, "windows": k}, None)
    return out


def held_counts(log: list, end: int) -> np.ndarray:
    c = np.zeros(end + 1)
    for _, a, b, _ in log:
        c[a] += 1
        c[b] -= 1
    return c.cumsum()


def counts(folder: str) -> None:
    ft.F = ft.Field(folder, "nifty_500")
    lab = ft.F.lab
    h, big = htp(lab), largest(lab)
    rows = {str(lab.dates[i])[:7]: i for i in lab.month_last}
    chart = pd.Series(CHART)
    near = lab.px / lab.high(YEAR)
    alls = lab.px > lab.sma(200)
    print("mean miss in stocks, correlation with the chart")
    for nm, ok in {**{f"score at least {c:.2f}": h >= c for c in np.arange(.3, 1.21, .1)}, **{f"within {x:.0%} of the high": near >= 1 - x for x in (.01, .02, .05, .1)},
                   **{f"score at least {c:.2f}, within 10%": (h >= c) & (near >= .9) for c in (.4, .5, .6, .7, .8)}, "above the 200-day average": alls}.items():
        mine = pd.Series({m: min((ok & big & np.isfinite(h))[rows[m]].sum(), 25) for m in CHART})
        print(f"{nm:38} {(mine - chart).abs().mean():5.1f} {mine.corr(chart):6.2f}   {mine.tolist()}")
    print("chart".ljust(52), chart.tolist())


def hindsight(folder: str) -> None:
    """HTP on StockViz's dates, worked out apart from the account: month end to month end, 4% each, no cost, tax or interest."""
    lab = sl.Lab(f"{folder}/nse_long_close.parquet", f"{folder}/nse_long_value.parquet")
    rows = [i for i in lab.month_last if "2010-02-01" <= str(lab.dates[i])[:10] <= "2021-08-31"]
    h, big = htp(lab)[rows], largest(lab)[rows]
    ahead = np.nan_to_num(lab.px[rows[1:]] / lab.px[rows[:-1]] - 1)
    for nm, who in {"each month's 300 most traded": big, "the 300 of Aug 2021 all along": np.broadcast_to(big[-1], big.shape)}.items():
        for cut in (.7, CUT, .9, -np.inf):
            pick = pd.DataFrame(np.where(who & (h >= cut), h, np.nan)).rank(axis=1, ascending=False, method="first").to_numpy() <= 25
            e = pd.Series(np.r_[1, (1 + (ahead * pick[:-1]).sum(1) / 25).cumprod()])
            print(f"{nm:32} minimum score {cut:5.2f}: {100 * (e.iloc[-1] ** (12 / len(ahead)) - 1):5.1f}% a year, deepest fall {100 * drawdown(e).min():5.1f}%")


def with_cash(e: pd.Series, fall: float) -> float:
    """What a book makes when just enough of it is kept in cash (4% after tax), reset daily, for the deepest fall to be `fall`."""
    r, best = e.pct_change().dropna(), 1.0
    for share in np.arange(1, 0, -.01):
        x = (1 + share * r + (1 - share) * .04 / 252).cumprod()
        best = x
        if drawdown(x).min() >= fall:
            break
    return sl.cagr(best)


def run(folder: str, key: str, out: Path) -> None:
    ft.F = ft.Field(folder, key)
    got, more = {}, {}
    for nm, (s, gate) in books(ft.F).items():
        for k in range(5):
            log: list = []
            got[nm, k] = ft.simulate(s, k, gate=gate, log=log)
            e = ft.simulate(s, k, gate=gate, tax=False)
            years = (e.index[-1] - e.index[0]).days / 365.25
            more[nm, k] = {"before tax": sl.cagr(e), "at 1%": sl.cagr(ft.simulate(s, k, gate=gate, cost=.005)), "trades": len(log) / years,
                           "dead at full price": sl.cagr(ft.simulate(s, k, gate=gate, gone=0.0))}
            if nm.startswith("HTP") and key == "nifty_500":
                raw = sl.cut(ft.simulate(s, k, gate=gate, tax=False, cost=0, idle=0, gone=0, delay=0), "2010-03-01", "2021-08-31")
                more[nm, k] |= {"as StockViz": sl.cagr(raw), "its fall, month ends": float(drawdown(raw.resample("ME").last()).min())}
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(got).to_pickle(out / f"{key}.pkl")
    pd.DataFrame(more).T.to_pickle(out / f"{key}_more.pkl")


def resampled(a: pd.DataFrame, b: pd.DataFrame, draws: int = 4000, block: int = 6) -> float:
    """Share of histories, made of blocks of six months, in which a's mean month beats b's."""
    d = np.mean([np.log(a[k]).resample("ME").last().diff().dropna() - np.log(b[k]).resample("ME").last().diff().dropna() for k in range(5)], axis=0)
    rng = np.random.default_rng(341)
    start = rng.integers(len(d), size=(draws, len(d) // block + 1))
    return float((d[(start[..., None] + np.arange(block)) % len(d)].reshape(draws, -1)[:, :len(d)].mean(1) > 0).mean())


def read(out: Path) -> None:
    for key in ft.LISTS:
        if not (out / f"{key}.pkl").exists():
            continue
        c, more = pd.read_pickle(out / f"{key}.pkl"), pd.read_pickle(out / f"{key}_more.pkl").astype(float)
        rows = {}
        for nm in dict.fromkeys(c.columns.get_level_values(0)):
            es = [c[nm][k].dropna() for k in range(5)]
            r = {"after tax": np.mean([sl.cagr(e) for e in es]), "low": min(map(sl.cagr, es)), "high": max(map(sl.cagr, es)), "fall": np.mean([drawdown(e).min() for e in es])}
            for a, b in (("2010-01-01", "2017-12-31"), ("2018-01-01", "2026-12-31")):
                r[a[2:4] + "-" + b[2:4]] = np.mean([sl.cagr(sl.cut(e, a, b)) for e in es]) if es[0].index[0] < pd.Timestamp("2010-06-01") else np.nan
            r["later, same fall"] = np.mean([with_cash(c["sell later"][k].dropna(), drawdown(e).min()) for k, e in enumerate(es)])
            r |= {"ahead of later": resampled(c[nm], c["sell later"]), **more.loc[nm].mean().to_dict()}
            rows[nm] = {k: v * (1 if k == "trades" else 100) for k, v in r.items()}
        print(f"\n{key}\n" + pd.DataFrame(rows).T.round(1).to_string())


if __name__ == "__main__":
    folder, what, *rest = sys.argv[1:]
    {"counts": lambda: counts(folder), "hindsight": lambda: hindsight(folder), "run": lambda: run(folder, rest[0], Path(rest[1])), "read": lambda: read(Path(rest[0]))}[what]()
