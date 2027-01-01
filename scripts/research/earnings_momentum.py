"""S360, the test of earnings momentum: the live rule with the half of the list dropped whose move around its latest result was the weaker.
Plan: docs/archive/S360_EARNINGS_MOMENTUM_PLAN_2026-12-29.md, section C. Definitions, fixed before any return was read, and the result:
docs/archive/S360_EARNINGS_MOMENTUM_RESULT_2027-01-01.md. Read-only research: nothing on the site imports it.

    python scripts/research/earnings_momentum.py ANN PRICES OUT coverage      for how many member-months a result day is known (no return is read)
    python scripts/research/earnings_momentum.py ANN PRICES OUT hand          20 result days drawn at random, with the exchange's own words
    python scripts/research/earnings_momentum.py ANN PRICES OUT engine        the live rule and the main test in the site's own engine
    python scripts/research/earnings_momentum.py ANN PRICES OUT random        1,000 random halves of the same size
    python scripts/research/earnings_momentum.py ANN PRICES OUT beside        what is only looked at

ANN: nse_announcements.parquet (artifact `nse-announcements`, R2 events/nse_announcements). PRICES: a folder with nse_long_close.parquet.
OUT: a scratch folder for what the steps hand to each other.
"""
from __future__ import annotations

import logging
import pickle
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
logging.disable(logging.ERROR)
warnings.filterwarnings("ignore")

from src.engine import index_universe as iu  # noqa: E402
from src.engine import rebalance_calendar as rc  # noqa: E402
from src.engine.membership import members_on  # noqa: E402
from src.loaders import results_told  # noqa: E402

SPLIT, FIRST, LAST = pd.Timestamp("2018-12-31"), pd.Timestamp("2009-12-31"), pd.Timestamp("2026-11-30")
TOLD_FROM = pd.Timestamp("2018-12-31")      # quarters from this one on: data/results_told.csv; before: read here from the announcements
BEFORE, AFTER = 2, 1                        # from the close two sessions before the result's session to the close of the session after it
STALE_BASE = 5                              # sessions a missing close before the result may be old
GROWS_OLD = 6                               # months after its quarter's end a result still counts
# words of a company that says when or how it WILL publish (type "Publish Audited Results" to 2012): not a result
WILL = (r"(?:will|shall|would|propos\w+ to|intend\w* to|opt(?:ed|s)? to|decided to|expected to)\s+(?:be\s+|additionally\s+)?"
        r"(?:publish|submit|declar|announc|furnish|file|approv)")


def companies(ann: pd.DataFrame):
    """ticker -> company: tickers joined by NSE's renames and by the issuer's part of the ISIN, so a share is found under every ticker it had."""
    from src.loaders.nse_identity import auto_renames, current_isins, isin_history
    up: dict[str, str] = {}

    def find(x: str) -> str:
        up.setdefault(x, x)
        while up[x] != x:
            up[x] = up[up[x]]
            x = up[x]
        return x
    for old, v in auto_renames().items():
        up[find("S:" + old)] = find("S:" + v["new_symbol"])
    pairs = [*isin_history()[["symbol", "isin"]].itertuples(index=False), *current_isins().items(), *ann[["symbol", "isin"]].drop_duplicates().itertuples(index=False)]
    for s, i in pairs:
        if isinstance(i, str) and re.fullmatch(r"IN\w{10}", i):
            up[find("S:" + s)] = find("I:" + i[:7])
    return lambda s: find("S:" + s)


def result_days(ann: pd.DataFrame, co) -> pd.DataFrame:
    """co, quarter (its last day), at (the first hour it was told), type, text. One line a company and quarter."""
    a = ann[ann["at"] < TOLD_FROM + pd.Timedelta(days=200)].reset_index(drop=True)
    t = results_told.told(a).join(a[["type", "text"]])
    wait = t["type"].str.contains("publish", case=False) | t["text"].str.contains(WILL, case=False, regex=True)
    t = t[~wait & ~t["plain"]].copy()
    last = (t["at"] - pd.Timedelta(days=1)).dt.to_period("Q").dt.start_time - pd.Timedelta(days=1)
    t["quarter"] = t["of"].where(t["of"].notna() & t["of"].dt.is_quarter_end, last)
    t = t[(t["at"] > t["quarter"]) & (t["at"] - t["quarter"] < pd.Timedelta(days=365)) & (t["quarter"] < TOLD_FROM)]
    r = pd.read_csv(results_told.FILE, keep_default_na=False, dtype=str)
    r = pd.DataFrame({"symbol": r["symbol"], "quarter": pd.PeriodIndex(r["quarter"], freq="M").end_time.normalize(), "at": pd.to_datetime(r["told"]),
                      "type": "data/results_told.csv", "text": ""})
    r = r[r["quarter"] >= TOLD_FROM]
    e = pd.concat([t[["symbol", "quarter", "at", "type", "text"]], r], ignore_index=True)
    e["co"] = [co(s) for s in e["symbol"]]
    return e.sort_values("at", kind="stable").drop_duplicates(["co", "quarter"]).reset_index(drop=True)


class Ground:
    """Prices, lists, result days and the month's rank days, shared by every step."""

    def __init__(self, ann_file: str, prices: str, key: str = "nifty_500"):
        px = pd.read_parquet(Path(prices) / "nse_long_close.parquet")
        px.index = pd.DatetimeIndex(px.index)
        self.membership = iu.index_history(key)
        self.px = px[sorted(set(iu.ever_members(self.membership)) & set(px.columns))]
        self.days, self.cols = self.px.index, list(self.px.columns)
        ann = pd.read_parquet(ann_file, columns=["symbol", "isin", "at", "type", "text"])
        self.co = companies(ann)
        self.events = result_days(ann, self.co)
        on = results_told.answered(self.events["at"], self.days)
        self.events["r"] = self.days.get_indexer(on.fillna(pd.Timestamp("1900-01-01")))
        self.events = self.events[self.events["r"] >= 0].reset_index(drop=True)
        self.by = {c: g.sort_values("quarter") for c, g in self.events.groupby("co")}
        self.signals = [i for i in rc.signal_positions(self.days, 300, rc.THROUGHOUT)
                        if pd.Timestamp("2009-12-01") <= self.days[i] and rc.member_day(self.days[i], rc.THROUGHOUT) <= LAST]

    def members(self, i: int) -> list[str]:
        on = members_on(self.membership, rc.member_day(self.days[i], rc.THROUGHOUT).date(), canonical=True)
        return [c for c in self.cols if c in on]

    def latest(self, s: str, i: int):
        """The row of `events` with the newest quarter's result of share `s` whose move is complete at the close of row i; None when there is none
        or its quarter ended more than six months ago."""
        g = self.by.get(self.co(s))
        if g is None:
            return None
        g = g[g["r"] + AFTER <= i]
        if g.empty:
            return None
        e = g.iloc[-1]
        return e if self.days[i] <= e["quarter"] + pd.offsets.MonthEnd(GROWS_OLD) else None


def coverage(g: Ground) -> None:
    rows, none = [], {}
    for i in g.signals:
        m = g.members(i)
        known = [s for s in m if g.latest(s, i) is not None]
        for s in set(m) - set(known):
            none[s] = none.get(s, 0) + 1
        rows.append((rc.book_month(g.days[i]), len(m), len(known)))
    d = pd.DataFrame(rows, columns=["month", "members", "known"])
    y = d.groupby(d["month"].dt.year)[["members", "known"]].sum()
    y["of 100"] = (100 * y["known"] / y["members"]).round(1)
    print(y.to_string())
    for a, b, name in ((2010, 2018, "2010-18"), (2019, 2026, "2019-26")):
        k = y.loc[a:b]
        print(name, k["members"].sum(), k["known"].sum(), round(100 * k["known"].sum() / k["members"].sum(), 1))
    print("first months:", {str(r.month): round(100 * r.known / r.members) for r in d.head(13).itertuples()})
    print("most often without:", sorted(none.items(), key=lambda x: -x[1])[:25])
    e = g.events[(g.events["at"] >= FIRST - pd.Timedelta(days=200)) & (g.events["at"] <= LAST)]
    seen = {g.co(c) for c in g.cols}
    e = e[e["co"].isin(seen)]
    late = e["at"] - e["at"].dt.normalize() >= results_told.CLOSED
    print("results of shares ever on the list", len(e), "told at 15:30 or later, of 100:", (100 * late.groupby(e["at"].dt.year).mean()).round(0).astype(int).to_dict())
    lag = (e["at"].dt.normalize() - e["quarter"]).dt.days
    print("days from the quarter's end:", lag.describe(percentiles=[.01, .05, .5, .95, .99]).round(0).to_dict())


def hand(g: Ground, ann_file: str) -> None:
    """20 drawn from the results that stood behind a member at a rank day, ten of each stretch, with every announcement of that company around it."""
    used = {(e["co"], e["quarter"], s) for i in g.signals for s in g.members(i) if (e := g.latest(s, i)) is not None}
    u = pd.DataFrame(sorted(used), columns=["co", "quarter", "share"]).merge(g.events, on=["co", "quarter"])
    old = u["quarter"] < TOLD_FROM
    pick = pd.concat([u[old].sample(10, random_state=360), u[~old].sample(10, random_state=360)])
    ann = pd.read_parquet(ann_file, columns=["symbol", "at", "type", "text"])
    filed = pd.read_parquet(ROOT / "data/reference/nse/results_filed.parquet")
    for n, e in enumerate(pick.itertuples(), 1):
        print(f"\n{n}. {e.share}, quarter to {e.quarter:%d %b %Y}: told {e.at:%d %b %Y %H:%M}, counts on {g.days[e.r]:%d %b %Y} ({e.type})")
        near = ann[(ann["symbol"] == e.symbol) & (ann["at"] >= e.at - pd.Timedelta(days=12)) & (ann["at"] <= e.at + pd.Timedelta(days=2))].sort_values("at")
        for a in near.itertuples():
            print(f"   {a.at:%d %b %H:%M} | {a.type[:45]} | {' '.join(str(a.text).split())[:190]}")
        f = filed[(filed["symbol"] == e.symbol) & (filed["quarter"] == e.quarter)]
        print("   data file:", [f"{x:%d %b %Y %H:%M}" for x in f["filed"]])

# ── the move, the halves ─────────────────────────────────────────────────────────────────────────────────────────────
def index_closes(days: pd.DatetimeIndex) -> np.ndarray:
    d = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    return d.reindex(d.index.union(days)).ffill().reindex(days).to_numpy()


def moves(g: Ground, after: int = AFTER):
    """A function (share, row of the result's session) -> its move against the Nifty 500; None where a close is missing."""
    px, n5 = g.px.to_numpy(), index_closes(g.days)
    col = {c: j for j, c in enumerate(g.cols)}

    def move(s: str, r: int) -> float | None:
        a, b = r - BEFORE, r + after
        if a < STALE_BASE or b >= len(px):
            return None
        p = px[:, col[s]]
        first = [k for k in range(a, a - STALE_BASE - 1, -1) if np.isfinite(p[k])]
        second = [k for k in range(b, r - 1, -1) if np.isfinite(p[k])]
        if not first or not second:
            return None
        return float(p[second[0]] / p[first[0]] - n5[second[0]] / n5[first[0]])
    return move


class Months:
    """For each rank day: the members, the event behind each (its row in `events`, -1 for none) and its move."""

    def __init__(self, g: Ground, after: int = AFTER):
        move, known = moves(g, after), {}
        self.rows = []
        for i in g.signals:
            m = g.members(i)
            ev, mv = np.full(len(m), -1), np.full(len(m), np.nan)
            for k, s in enumerate(m):
                e = g.latest(s, i)
                if e is None:
                    continue
                key = (s, e.name)
                if key not in known:
                    known[key] = move(s, int(e["r"]))
                if known[key] is not None:
                    ev[k], mv[k] = e.name, known[key]
            self.rows.append((i, m, ev, mv))

    def dropped(self, value) -> list[set[str]]:
        """The lower half, rounded down, of each month's members with a counting move by `value(ev, mv, month number)`; ties by ticker (the
        members stand in that order and the sort is stable)."""
        out = []
        for n, (_i, m, ev, mv) in enumerate(self.rows):
            has = np.flatnonzero(ev >= 0)
            v = value(ev[has], mv[has], n)
            low = has[np.argsort(v, kind="stable")[: len(has) // 2]]
            out.append({m[k] for k in low})
        return out


# ── the site's own engine ────────────────────────────────────────────────────────────────────────────────────────────
def page_inputs(prices: str, key: str, start: str, end: str | None = None):
    """The Backtest page's own inputs for a list, read from the folder's price file."""
    from src.engine import backtest_page as bp
    from src.loaders import nse_long
    from src.ui.views import backtest_view as bv

    def fetch(name, *_a, **_k):
        p = Path(prices) / name
        return p if p.exists() else None
    nse_long._fetch = fetch
    nse_long._from_r2 = lambda name, *_a, **_k: (fetch(name), None)
    d = bp.DEFAULT_CONFIG
    s = {"top_n": d["top_n"], "rebal_freq": d["rebal_freq"], "weight_method": d["weight_method"], "buffer_n": d["buffer_n"], "cost_bps": d["cost_bps"],
         "ema_period": d["ema_period"], "high_pct": d["high_pct"], "ath_pct": None, "exit_ema_period": d.get("exit_ema_period"),
         "exit_high_pct": d.get("exit_high_pct"), "exit_ath_pct": None, "ath_min_years": 3.0, "score_method": "sharpe",
         "weights": tuple(d["config_weights"]), "rule": bp.DEFAULT_RULE, "score_skip": int(d.get("score_skip") or 0),
         "no_buy_index": d.get("no_buy_index"), "hold_cap": d["hold_cap"]}
    bounds = bv._history_bounds()
    choice = {"index": key, "start": pd.Period(start, "M"), "end": pd.Period(end, "M") if end else bounds["months"][-1], "floor": 0.0}
    return s, bv._history_inputs(pd.DataFrame(), choice, bounds)


def engine(s: dict, h: dict, tag: str = "", **extra) -> dict:
    """One run of `run_backtest` as the Backtest page calls it; `extra`: a gate."""
    from src.engine import backtest_page as bp
    from src.ui.views import backtest_view as bv
    n5 = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"].dropna()
    d = bp.DEFAULT_CONFIG
    return bv._run(s, {**h, "close_fingerprint": h["close_fingerprint"] + tag}, n5, d["stock_cap"], d["sector_cap"], extra=extra)


def gate(h: dict, rows, out: list[set[str]]) -> pd.DataFrame:
    """The shares that stay, as the engine's `extra_gate`: one True/False row a rank day. The ranks after the last month counted (the page's
    current book, in no figure here) pass everyone."""
    days = h["close"].index
    f = pd.DataFrame(True, index=days[[i for i in rc.signal_positions(days, 0, rc.THROUGHOUT) if i >= rows[0][0]]], columns=h["close"].columns)
    for (i, *_), drop in zip(rows, out, strict=True):
        f.loc[h["close"].index[i], sorted(drop & set(f.columns))] = False
    return f


def figures(curve: pd.Series) -> dict:
    """% a year in each stretch and over all years, each calendar year, the worst one and the deepest fall."""
    from src.engine import backtest_page as bp
    from src.engine.metrics import max_drawdown
    c = curve.dropna()
    c.index = pd.DatetimeIndex(c.index)
    ends = c.groupby(c.index.year).last()
    years = (ends / ends.shift(1) - 1).dropna()
    cut = c.index[c.index.searchsorted(SPLIT, side="right") - 1]
    return {"2010-18": 100 * bp.a_year(c.loc[:cut]), "2019-26": 100 * bp.a_year(c.loc[cut:]), "all": 100 * bp.a_year(c),
            "years": (100 * years).to_dict(), "worst": 100 * years.min(), "worst year": int(years.idxmin()), "fall": 100 * max_drawdown(c)}


def show(name: str, f: dict) -> None:
    print(f"{name:42s} 2010-18 {f['2010-18']:6.2f}  2019-26 {f['2019-26']:6.2f}  all {f['all']:6.2f}  worst year {f['worst']:6.2f} ({f['worst year']})"
          + (f"  deepest fall {f['fall']:6.2f}" if "fall" in f else ""), flush=True)


def step_engine(g: Ground, prices: str, out: Path) -> None:
    s, h = page_inputs(prices, "nifty_500", "2010-01")
    res = {"live": engine(s, h)}
    f = figures(pd.Series(res["live"]["equity_curve"]))
    show("live rule", f)
    if abs(f["all"] - 24.6) > 0.1 or abs(f["fall"] + 33.0) > 0.1:
        raise SystemExit("the live rule does not give its known 24.6% a year and a fall of 33.0%: stop")
    assert h["close"].index.equals(g.days), "the engine and the filter count sessions differently"
    m = Months(g)
    drop = m.dropped(lambda ev, mv, n: mv)
    (out / "months.pkl").write_bytes(pickle.dumps({"rows": m.rows, "drop": drop}))
    res["filter"] = engine(s, h, "|weaker half out", extra_gate=gate(h, m.rows, drop), extra_gate_mode="both")
    show("weaker half dropped", figures(pd.Series(res["filter"]["equity_curve"])))
    (out / "engine.pkl").write_bytes(pickle.dumps(res))



def main() -> None:
    ann, prices, out, step = sys.argv[1:5]
    Path(out).mkdir(parents=True, exist_ok=True)
    g = Ground(ann, prices)
    if step == "coverage":
        coverage(g)
    elif step == "hand":
        hand(g, ann)
    elif step == "engine":
        step_engine(g, prices, Path(out))
    else:
        raise SystemExit(f"no step {step}")


if __name__ == "__main__":
    main()
