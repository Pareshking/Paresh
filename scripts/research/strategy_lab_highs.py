"""How far below its 52-week high may a holding fall before it is sold? (S329; user, 24 Dec 2026: "Should we make 25% below
its 52-week high and check results? Share real example of top loss making stocks"). Read-only research on strategy_lab.py.

    python scripts/research/strategy_lab_highs.py DIR levels nifty_500    five review days, seven levels, two base rules
    python scripts/research/strategy_lab_highs.py DIR exits nifty_500     the high, the 200-day average, both or neither
    python scripts/research/strategy_lab_highs.py DIR reasons nifty_500   which rule asked for each sale, and was it right?
    python scripts/research/strategy_lab_highs.py DIR often nifty_500     monthly, weekly, and selling on the day a rule breaks
    python scripts/research/strategy_lab_highs.py DIR rolling nifty_100 [0.10]   one list, holdings a share of it, 1- and 3-year windows
    python scripts/research/strategy_lab_highs.py DIR losses nifty_500    loss per trade with the high alone and the average alone
    python scripts/research/strategy_lab_highs.py DIR trades nifty_500    the largest losing trades, each under 20% and 25%
    python scripts/research/strategy_lab_highs.py DIR parted nifty_500    what a stock did after the 20% rule sold it and 25% kept it

DIR as in strategy_lab_runs.py. Buying stays within 20% of the high unless the name says otherwise. A held stock is ranked
among the stocks that may be bought or kept, as the Backtest engine does.
"""
from __future__ import annotations

import logging
import sys
import warnings
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import strategy_lab as sl  # noqa: E402
import strategy_lab_runs as runs  # noqa: E402

from src.engine.metrics import drawdown  # noqa: E402

KEEP, EXIT_EMA, N = 90, 200, 20


def rule(lab: sl.Lab, leave: float, *, buy_within: float = 0.20, mix: bool = True, ema: int | None = EXIT_EMA, keep: int = KEEP):
    """The best mix (or, with mix=False, only the later selling), sold once `leave` below the 52-week high (1.0: never for that)
    or below its `ema`-day average (None: never for that) or past rank `keep`."""
    top, fast = lab.high(247), lab.ema(50)
    slow = lab.ema(ema) if ema else np.zeros(lab.px.shape)
    small = runs.pct(lab.med_value(60), lab.member) <= 0.8 if mix else np.ones(lab.px.shape, bool)
    weights = runs.MID if mix else None
    cache: dict = {}

    def signal(i, held):
        if i not in cache:
            s = lab.momentum(i, weights)
            base = lab.member[i] & np.isfinite(s) & (lab.silent[i] <= 5)
            buy = base & (lab.px[i] >= (1 - buy_within) * top[i]) & (lab.px[i] > fast[i]) & small[i]
            stay = base & (lab.px[i] >= (1 - leave) * top[i]) & (lab.px[i] > slow[i])
            cache[i] = s, buy, stay
        s, buy, stay = cache[i]
        mine = np.zeros(len(s), bool)
        mine[list(held)] = True
        ok = buy | (stay & mine)
        order = np.argsort(-np.where(ok, s, -np.inf))[:ok.sum()]
        return {int(j) for j in order[:keep] if mine[j]}, [int(j) for j in order if buy[j]]
    return signal


def levels(lab: sl.Lab) -> dict:
    o = dict(n=N, cap=0.15)
    out = {f"best mix, sold {int(v * 100)}% below": (rule(lab, v), o) for v in (0.20, 0.10, 0.15, 0.25, 0.30, 0.40, 1.0)}
    out["best mix, bought and sold 25%"] = rule(lab, 0.25, buy_within=0.25), o
    out |= {f"later only, sold {int(v * 100)}% below": (rule(lab, v, mix=False), o) for v in (0.20, 0.25, 0.30)}
    return out


def exits(lab: sl.Lab) -> dict:
    """Which exit does the work: the distance from the high, the 200-day average, both or neither (user, same day: "Mostly 52W
    distance filer may work vs 200DMA , isn't it for exit")."""
    o = dict(n=N, cap=0.15)
    out = {}
    for ema in (200, None, 100, 50):
        for v in (0.20, 0.25, 0.30, 1.0):
            name = " + ".join(x for x in (f"high {int(v * 100)}%" if v < 1 else "", f"{ema}D average" if ema else "") if x)
            out[name or "rank only"] = rule(lab, v, ema=ema), o
    out |= {f"high {int(v * 100)}%, no rank rule": (rule(lab, v, ema=None, keep=10 ** 6), o) for v in (0.20, 0.25, 0.30)}
    return out


def follow(lab: sl.Lab, make, days=runs.DAYS) -> pd.DataFrame:
    """Every sale of a book: the rules it broke at the signal, and the stock's return after the sale beside the stocks bought that
    day in its place, the ones the book kept, and the average member (user, same day: "which rules trigger exit, return after one
    month of exited stocks, will explain if exit decision was correct?")."""
    out, end = [], int(lab.dates.searchsorted(pd.Timestamp(runs.END)))
    for day in days:
        signal, leave, ema = make()
        lab.run(signal, sl.review_rows(lab, day), end=end, n=N, cap=0.15)
        log = pd.DataFrame(lab.log, columns=["j", "buy", "sell", "ret"])
        opened = lab.bought
        for t, g in log.groupby("sell"):
            i = t - 1
            new, kept = opened.get(t, []), log[(log.buy < t) & (log.sell > t)].j.tolist()
            who = np.flatnonzero(lab.member[i])
            for j, r in zip(g.j, g.ret, strict=True):
                broke = [nm for nm, bad in (("left the index", not lab.member[i, j]), ("high", lab.px[i, j] < (1 - leave) * lab.high(247)[i, j]),
                                            ("average", lab.px[i, j] <= lab.ema(ema)[i, j])) if bad]
                row = {"day": day, "stock": lab.cols[j], "sold": lab.dates[t], "ret": r,
                       "broke": "left the index" if broke[:1] == ["left the index"] else " + ".join(broke) or "rank only"}
                for m, n in (("1M", 21), ("3M", 63)):
                    if t + n < len(lab.dates):
                        go = lab.px[t + n] / lab.px[t] - 1
                        row |= {m: go[j], "new " + m: go[new].mean() if new else np.nan, "kept " + m: go[kept].mean() if kept else np.nan,
                                "market " + m: np.nanmean(go[who])}
                out.append(row)
    return pd.DataFrame(out)


def verdicts(x: pd.DataFrame) -> pd.DataFrame:
    """Per reason: how the sold stock did against its replacements. t reads one number a month, as sales of one month move together."""
    rows = {}
    for nm, g in [*x.groupby("broke"), ("all sales", x)]:
        row = {"sales": len(g), "share %": 100 * len(g) / len(x), "own trade %": 100 * g.ret.mean()}
        for m in ("1M", "3M"):
            gap = (g["new " + m] - g[m]).dropna()
            by = gap.groupby(g.sold.dt.to_period("M")).mean()
            row |= {f"sold {m}": 100 * g[m].mean(), f"new {m}": 100 * g["new " + m].mean(), f"kept {m}": 100 * g["kept " + m].mean(),
                    f"market {m}": 100 * g["market " + m].mean(), f"right {m} %": 100 * (gap > 0).mean(),
                    f"t {m}": by.mean() / by.std(ddof=0) * (len(by) - 1) ** 0.5}
        rows[nm] = row
    return pd.DataFrame(rows).T.sort_values("sales", ascending=False)


MAKERS = {"best mix": lambda lab: (rule(lab, 0.20), 0.20, EXIT_EMA), "today": lambda lab: (rule(lab, 0.20, mix=False, ema=50, keep=40), 0.20, 50)}


def often(lab: sl.Lab) -> dict:
    """How often to look, and selling the day a rule breaks (user, same day: "How about weekly or bi weekly buy/sell using above rules
    or exit on trigger, add on rebalancing day etc"). `rows(lab, k)` is the k-th of five offsets of the same schedule."""
    top, slow = lab.high(247), lab.ema(EXIT_EMA)
    below, under = lab.px < 0.80 * top, lab.px < slow
    o = dict(n=N, cap=0.15)
    mix, now = rule(lab, 0.20), rule(lab, 0.20, mix=False, ema=50, keep=40)

    def every(n):
        def rows(lab, k):
            r = sl.review_rows(lab, every=n) + k * n // 5
            return r[r < len(lab.dates)]
        return rows

    def refill(trigger):
        """A review every session: a full one on the month's day; on others the broken are sold and only their places filled."""
        def rows(lab, k):
            rows.month = set(sl.review_rows(lab, runs.DAYS[k]).tolist())
            return np.arange(lab.start - 1, len(lab.dates))

        def signal(i, held):
            if i in rows.month:
                return mix(i, held)
            keep = {j for j in held if not trigger[i, j]}
            return keep, [j for j in mix(i, held)[1] if not trigger[i, j]] if len(keep) < len(held) or len(held) < N else []
        return signal, dict(**o, rows=rows)

    def weekly_exits(trigger):
        """Broken holdings are looked for once a week; places are filled on the month's day."""
        at = np.zeros(trigger.shape, bool)
        at[::5] = trigger[::5]
        return at
    return {
        "monthly": (mix, o), "every 2 weeks": (mix, dict(**o, rows=every(10))), "every week": (mix, dict(**o, rows=every(5))),
        "every 2 months": (mix, dict(**o, rows=every(42))), "every 3 months": (mix, dict(**o, rows=every(63))),
        "monthly, sold any day: high": (mix, dict(**o, exit_at=below)), "monthly, sold any day: average": (mix, dict(**o, exit_at=under)),
        "monthly, sold any day: either": (mix, dict(**o, exit_at=below | under)),
        "monthly, sold any day: both": (mix, dict(**o, exit_at=below & under)),
        "monthly, sold weekly: either": (mix, dict(**o, exit_at=weekly_exits(below | under))),
        "sold any day: high, filled at once": refill(below), "sold any day: either, filled at once": refill(below | under),
        "today's rules, monthly": (now, o), "today's rules, every 2 weeks": (now, dict(**o, rows=every(10))),
        "today's rules, every week": (now, dict(**o, rows=every(5))),
    }


def schedule(job):
    nm, k, tax = job
    signal, o = runs.RULES[nm]
    o = dict(o)
    rows = o.pop("rows", None) or (lambda lab, k: sl.review_rows(lab, runs.DAYS[k]))
    lab = runs.L
    e, x = lab.run(signal, rows(lab, k), end=int(lab.dates.searchsorted(pd.Timestamp(runs.END))), tax=tax, **o)
    return nm, k, tax, e, x


def often_table(lab: sl.Lab, workers: int = 2) -> None:
    runs.RULES.update(often(lab))
    names = list(runs.RULES)
    with get_context("fork").Pool(workers) as p:
        got = {(n, k, tax): (e, x) for n, k, tax, e, x in p.imap_unordered(schedule, [(n, k, t) for n in names for k in range(5) for t in (False, True)])}
    print("schedule".ljust(38), "a year  after tax   vol  Sharpe  fall   10-17  18-26  turnover  trades  invested  ahead of monthly after tax: offsets, t")
    base = {}
    for n in names:
        es, xs = zip(*(got[n, k, False] for k in range(5)), strict=True)
        net = [sl.cagr(got[n, k, True][0]) for k in range(5)]
        y, v = np.mean([sl.cagr(e) for e in es]), np.mean([e.pct_change().std(ddof=0) for e in es]) * 252 ** 0.5
        part = [np.mean([sl.cagr(sl.cut(e, a, b)) for e in es]) * 100 if es[0].index[0] <= pd.Timestamp(a) else np.nan
                for a, b in (("2010-01-01", "2017-12-31"), ("2018-01-01", runs.END))]
        ahead = sum(a > sl.cagr(got[names[0], k, True][0]) for k, a in enumerate(net))
        base[n] = pd.concat([np.log(got[n, k, True][0]).resample("ME").last().diff() for k in range(5)], axis=1).mean(axis=1).dropna()
        gap = base[n] - base[names[0]]
        t = gap.mean() / gap.std(ddof=0) * (len(gap) - 1) ** 0.5 if n != names[0] else 0
        print(n.ljust(38), f"{y * 100:5.1f} {np.mean(net) * 100:8.1f} {v * 100:8.1f} {(y - sl.RF) / v:6.2f} {np.mean([drawdown(e).min() for e in es]) * 100:6.1f}  "
              + " ".join(f"{q:6.1f}" for q in part) + f" {np.mean([x['turn_yr'] for x in xs]):8.1f} {np.mean([x['trades'] for x in xs]):7.0f} "
              f"{np.mean([x['invested'] for x in xs]) * 100:8.0f} {ahead:6d} {t:5.1f}")


INDEX_KEY = {"nifty_50": "nifty_50", "nifty_100": "nifty_100", "nifty_500": "nifty_500", "nifty_midcap_150": "nifty_midcap_150",
             "nifty_smallcap_250": "nifty_smallcap_250", "nifty_microcap_250": "nifty_microcap_250", "nifty_total_market": "nifty_total_market"}


def index_close(key: str) -> pd.Series:
    """The index's own closes, without dividends, as the books are."""
    d = pd.read_parquet(sl.ROOT / "data" / "nse_indices_history.parquet", columns=["date", "key", "close"])
    recent = pd.read_csv(sl.ROOT / "data" / "nse_indices_recent.csv", usecols=["date", "key", "close"])
    d = pd.concat([d, recent])
    d = d[d.key == INDEX_KEY[key]].assign(date=lambda x: pd.to_datetime(x.date)).drop_duplicates("date", keep="last")
    s = d.set_index("date").close.sort_index()
    if key in ("nifty_50", "nifty_500"):
        old = pd.read_csv(sl.ROOT / "data" / "benchmarks.csv", index_col="date", parse_dates=True)[key.replace("_", "")].dropna()
        s = s.combine_first(old)
    return s


def rolling(lab: sl.Lab, key: str, share: float) -> pd.DataFrame:
    """The same rules on another list, holdings in proportion to it, over every 12 and 36 month window (user, same day: "Does finalize
    strategy works on other indices with proposanate portfolio stocks ? Rolling one year return, 3y rolling returns")."""
    size = int(round(np.median(lab.member[lab.start:].sum(1))))
    n = max(round(size * share), 3)
    o, end = dict(n=n, cap=max(0.15, 2.5 / n)), int(lab.dates.searchsorted(pd.Timestamp(runs.END)))
    books = {"today": rule(lab, 0.20, mix=False, ema=50, keep=2 * n), "sell later": rule(lab, 0.20, mix=False, keep=round(4.5 * n)),
             "best mix": rule(lab, 0.20, keep=round(4.5 * n)), "best mix, 25%": rule(lab, 0.25, keep=round(4.5 * n))}
    got = {nm: [lab.run(r, sl.review_rows(lab, d), end=end, **o)[0] for d in runs.DAYS] for nm, r in books.items()}
    idx = index_close(key).reindex(lab.dates[:end]).ffill().dropna()
    first = max(idx.index[0], got["today"][0].index[0])
    monthly = {nm: [e.loc[first:].resample("ME").last() for e in es] for nm, es in (*got.items(), ("index", [idx]))}
    rows = {}
    for nm, es in monthly.items():
        full = [e.loc[first:] for e in (got.get(nm) or [idx])]
        row = {"stocks": n if nm != "index" else size, "a year": np.mean([sl.cagr(e) for e in full]), "fall": np.mean([drawdown(e).min() for e in full])}
        for y in (1, 3):
            win = [(e / e.shift(12 * y)).dropna() ** (1 / y) - 1 for e in es]
            flat = pd.concat(win)
            row |= {f"{y}Y median": flat.median(), f"{y}Y worst": flat.min(), f"{y}Y best": flat.max(), f"{y}Y rose": (flat > 0).mean()}
            for other in ("index", "today"):
                base = monthly[other]
                pair = [(w - ((b / b.shift(12 * y)).dropna() ** (1 / y) - 1)).dropna() for w, b in zip(win, base * 5 if len(base) == 1 else base, strict=False)]
                row[f"{y}Y beat {other}"] = (pd.concat(pair) > 0).mean() if nm != other else np.nan
        rows[nm] = row
    out = pd.DataFrame(rows).T
    out.attrs["from"] = first
    return out


def losses(lab: sl.Lab) -> pd.DataFrame:
    """Loss per trade when only one exit rule is used beside the rank (user, same day: "200-day average will not results in more losses per
    trade vs 52 w high distance?"). `given back` is the fall from the best close while held to the sale."""
    end, rows = int(lab.dates.searchsorted(pd.Timestamp(runs.END))), {}
    for name, leave, ema in (("20% below high only", 0.20, None), ("25% below high only", 0.25, None), ("200-day average only", 1.0, 200),
                             ("both, 20% (best mix)", 0.20, 200), ("rank only", 1.0, None)):
        logs = []
        for d in runs.DAYS:
            lab.run(rule(lab, leave, ema=ema), sl.review_rows(lab, d), end=end, n=N, cap=0.15)
            logs += [(j, b, s, r, 1 - lab.px[s, j] / lab.px[b:s + 1, j].max(), lab.dates[s]) for j, b, s, r in lab.log]
        x = pd.DataFrame(logs, columns=["j", "buy", "sell", "ret", "back", "day"])
        for part, g in (("all", x), ("without Feb-Apr 2020", x[~x.day.between("2020-02-15", "2020-04-30")])):
            lose = g[g.ret < 0].ret
            rows[name, part] = {"trades": len(g) / 5, "losing %": 100 * (g.ret < 0).mean(), "average loss": 100 * lose.mean(), "loss over 20%, % of trades": 100 * (g.ret < -0.2).mean(),
                                "worst 5% average": 100 * g.ret.nsmallest(max(len(g) // 20, 1)).mean(), "worst": 100 * g.ret.min(),
                                "average gain": 100 * g[g.ret > 0].ret.mean(), "average trade": 100 * g.ret.mean(), "given back": 100 * g.back.mean(), "days held": (g.sell - g.buy).mean()}
    return pd.DataFrame(rows).T


def book(lab: sl.Lab, leave: float, day: int = 0) -> pd.DataFrame:
    end = int(lab.dates.searchsorted(pd.Timestamp(runs.END)))
    lab.run(rule(lab, leave), sl.review_rows(lab, day), end=end, n=N, cap=0.15)
    return pd.DataFrame(lab.log, columns=["j", "buy", "sell", "ret"])


def why(lab: sl.Lab, j: int, t: int, leave: float) -> str:
    """The rules the stock broke at the signal, one close before the sale."""
    i, out = t - 1, []
    if not lab.member[i, j]:
        out.append("left the index")
    if lab.px[i, j] < (1 - leave) * lab.high(247)[i, j]:
        out.append(f"{100 - 100 * lab.px[i, j] / lab.high(247)[i, j]:.0f}% below its high")
    if lab.px[i, j] <= lab.ema(EXIT_EMA)[i, j]:
        out.append("below the 200-day average")
    return ", ".join(out) or "rank"


def trades(lab: sl.Lab, top: int = 25) -> pd.DataFrame:
    """The largest losses of either book, matched on the purchase; blank where the other book did not buy on that day."""
    a, b = (book(lab, v).set_index(["j", "buy"]) for v in (0.20, 0.25))
    both = a.join(b, how="outer", lsuffix="20", rsuffix="25")
    both["worst"] = both[["ret20", "ret25"]].min(axis=1)
    rows = []
    for (j, t), r in both.nsmallest(top, "worst").iterrows():
        row = {"stock": lab.cols[j], "bought": f"{lab.dates[t]:%d %b %Y}", "at": round(lab.px[t, j], 1)}
        for k, v in (("20", 0.20), ("25", 0.25)):
            if np.isfinite(r["sell" + k]):
                s = int(r["sell" + k])
                row |= {f"sold {k}": f"{lab.dates[s]:%d %b %Y}", f"at {k}": round(lab.px[s, j], 1), f"loss {k}": round(100 * r["ret" + k], 1),
                        f"why {k}": why(lab, j, s, v)}
        rows.append(row)
    return pd.DataFrame(rows)


def parted(lab: sl.Lab) -> pd.DataFrame:
    """Each sale only the 20% rule asks for (20-25% below the high, every other rule met), and the stock after it."""
    rows, top, slow = [], lab.high(247), lab.ema(EXIT_EMA)
    for day in runs.DAYS:
        got = book(lab, 0.20, day)
        for j, b, t, _ in got.itertuples(index=False):
            i, fall = t - 1, 1 - lab.px[t - 1, j] / top[t - 1, j]
            if not (0.20 < fall <= 0.25 and lab.member[i, j] and lab.px[i, j] > slow[i, j]):
                continue
            row = {"stock": lab.cols[j], "day": day, "sold": lab.dates[t], "fall": fall, "own": lab.px[t, j] / lab.px[b, j] - 1}
            held = [k for k, x, y, _ in got.itertuples(index=False) if x <= t < y]
            for m, n in (("1M", 21), ("3M", 63), ("6M", 126)):
                if t + n < len(lab.dates):
                    row[m] = lab.px[t + n, j] / lab.px[t, j] - 1
                    row["book " + m] = float(np.mean(lab.px[t + n, held] / lab.px[t, held] - 1)) if held else np.nan
            rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    logging.disable(logging.WARNING)
    folder, what, key = sys.argv[1:4]
    start = {"nifty_50": "2010-01-01", "nifty_microcap_250": "2021-11-01"}.get(key) or runs.LISTS[key][1]
    runs.L = the_lab = sl.Lab(f"{folder}/nse_long_close.parquet", f"{folder}/nse_long_value.parquet", key, start)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
    if what in ("levels", "exits"):
        runs.table({"levels": levels, "exits": exits}[what](the_lab), 1)
    elif what == "reasons":
        for name, make in MAKERS.items():
            print(name, "\n", verdicts(follow(the_lab, lambda make=make: make(the_lab))).round(1).to_string(), "\n")
    elif what == "losses":
        print(losses(the_lab).round(1).to_string())
    elif what == "rolling":
        for part in [float(v) for v in sys.argv[4:]] or [0.04, 0.10]:
            x = rolling(the_lab, key, part)
            print(f"{key}, {part:.0%} of the list, from {x.attrs['from']:%b %Y}\n", (100 * x.drop(columns="stocks")).round(1).assign(stocks=x.stocks).to_string(), "\n")
    elif what == "often":
        often_table(the_lab)
    elif what == "trades":
        print(trades(the_lab).to_string())
    else:
        x = parted(the_lab)
        print(len(x), "sales", x.stock.nunique(), "stocks;", "mean / median % after the sale, and the stocks the book still held")
        for m in ("1M", "3M", "6M"):
            print(m, *(f"{100 * f(x[c]):6.1f}" for c in (m, "book " + m) for f in (np.nanmean, np.nanmedian)))
        print(x[x.day == 0].drop(columns="day").round(3).to_string())
