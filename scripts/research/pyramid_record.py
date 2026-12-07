"""The owner's pyramid on the record's entry rules, Rs 25 lakh, every profit kept invested (owner, 7 Dec 2026;
read-only research).

Ranks: the record's own. Each rebalance's ranked list is read from the engine itself (`run_backtest` with
`record_kwargs`), at the point it is handed to `_select_holdings`: the composite Sharpe score (weights
.10/.30/.30/.20/.10), only stocks above the 50-day EMA and within 20% of the 52-week high, members of the day.
A stock that fails a filter is not ranked, so it counts as outside the keep rank and is sold.

The pyramid, on those ranks, with the record's 20 names and keep rank 40:
  - sell every holding ranked outside 40 (or failing a filter, or out of the index);
  - a stock ranked 1-20 gains a lot (a new one starts at 1), up to 4 lots; 21-40 held, nothing added;
  - at most 8 names an industry (the record's 40% industry cap at 5% a name), checked on new buys.
  Money, Rs 25 L once, nothing added or taken out:
    S  sale-funded   no trims: money from sales is split equally across the month's buys (new names and adds)
    L  lot-weighted  each holding's target is its lots / all lots; the book is reset to targets each month,
                     so trims of the rest pay for the adds

Compared with the engine's own runs on the same prices and members:
  record rule     today's record throughout: buys at 5%, kept names drift to 15%, reset in March and September
  monthly reset   every holding back to 5% each month
  index           Nifty 500 / Nifty Total Market (price index)
and a harness check: the monthly reset rebuilt here from the captured ranks (equal weight, keep in 40), which
should be close to the engine's.

Costs 15 bps each way on what is traded. Fill at the next session's close after the engine's signal day.

    python scripts/research/pyramid_record.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import src.engine.backtester as bt  # noqa: E402
from _engine_run import hold_rule, record_kwargs  # noqa: E402
from pyramid_top25 import a_year, index_curve, max_dd  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine.model_record import record_sector_map  # noqa: E402

TOP, KEEP, MAX_LOTS, PER_INDUSTRY = 20, 40, 4, 8
COST = 0.0015
MONEY = 25_00_000.0
STALE = 5


def engine(close, key, start, rule, capture=None):
    """One engine run; with `capture` (a dict), every rebalance's signal day -> (ranked symbols, industry map)."""
    membership = iu.index_history(key)
    cols = sorted(iu.ever_members(membership) & set(close.columns))
    frame = close.loc[:, cols].astype("float64")
    bench = pd.read_csv(ROOT / "data/benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    months = (pd.Period(frame.index[-1], "M") - pd.Period(start, "M")).n
    orig = bt._select_holdings

    def spy(full_ranked, *a, **k):
        f = sys._getframe(1).f_locals
        if capture is not None and f.get("full_ranked") is full_ranked:   # the loop, not the pending preview
            capture[f["dates"][f["start_idx"]]] = (list(full_ranked.index), dict(f.get("cap_map") or {}))
        return orig(full_ranked, *a, **k)

    fn = bt.run_backtest
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    bt._select_holdings = spy
    try:
        res = fn(f"pyr-{key}", frame, **record_kwargs(**rule), sector_map=record_sector_map(cols),
                 _benchmark_close=bench, backtest_months=months, _membership=membership,
                 stateful_history=True, history_start=pd.Timestamp(start), _actions=[])
    finally:
        bt._select_holdings = orig
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    return eq, frame


def book(frame, capture, start, design: str):
    """Replay a design on the captured ranks: daily value, monthly one-way turnover, largest weight, holdings."""
    last = frame.ffill()
    fresh = frame.ffill(limit=STALE)
    idx = frame.index
    signals = sorted(d for d in capture if d >= pd.Timestamp(start))
    fills = {}
    for s in signals:
        pos = idx.searchsorted(s, side="right")
        if pos < len(idx):
            fills[idx[pos]] = capture[s]
    days = idx[idx >= min(fills)]
    shares: dict[str, float] = {}
    lots: dict[str, int] = {}
    cash = MONEY
    val, turn, topw, nh = [], [], [], []
    for d in days:
        row = last.loc[d]
        if d in fills:
            ranked, ind = fills[d]
            rank = {s: i + 1 for i, s in enumerate(ranked)}
            account = sum(q * row[s] for s, q in shares.items()) + cash
            traded = 0.0
            for s in [s for s in shares if rank.get(s, KEEP + 1) > KEEP]:
                v = shares.pop(s) * row[s]
                cash += v * (1 - COST)
                traded += v
                lots.pop(s, None)
            count: dict[str, int] = {}
            for s in shares:
                count[ind.get(s, "Other")] = count.get(ind.get(s, "Other"), 0) + 1
            new = []
            for s in ranked[:TOP]:
                if s in shares or pd.isna(fresh.at[d, s]):
                    continue
                g = ind.get(s, "Other")
                if design != "plain" and count.get(g, 0) >= PER_INDUSTRY:
                    continue
                count[g] = count.get(g, 0) + 1
                new.append(s)
            if design == "plain":   # equal weight, keep in 40, fill to 20 from the top
                new = new[: max(TOP - len(shares), 0)]
            adds = [s for s in shares if rank.get(s, KEEP + 1) <= TOP and lots[s] < MAX_LOTS]
            if design == "S":
                buys = new + adds
                unit = cash / len(buys) if buys else 0.0
                for s in buys:
                    shares[s] = shares.get(s, 0.0) + unit * (1 - COST) / fresh.at[d, s]
                    lots[s] = lots.get(s, 0) + 1
                    traded += unit
                cash -= unit * len(buys)
            else:
                for s in adds if design == "L" else []:
                    lots[s] += 1
                for s in new:
                    lots[s] = 1
                    shares[s] = 0.0
                total = sum(lots.values()) if design == "L" else len(shares)
                account = sum(q * row[s] for s, q in shares.items()) + cash
                moved = 0.0
                for s in shares:
                    if pd.isna(fresh.at[d, s]):
                        continue   # no price within 5 sessions: left as it is
                    target = account * (lots[s] if design == "L" else 1) / total
                    delta = target - shares[s] * row[s]
                    moved += abs(delta)
                    shares[s] += delta / row[s]
                traded += moved
                cash = account - sum(q * row[s] for s, q in shares.items()) - moved * COST
            turn.append(traded / account / 2 if account else 0.0)
        mv = [q * row[s] for s, q in shares.items()]
        tot = sum(mv) + cash
        val.append(tot)
        topw.append(max(mv) / tot if mv else 0.0)
        nh.append(len(shares))
    return (pd.Series(val, days), float(np.mean(turn[1:])), pd.Series(topw, days), pd.Series(nh, days))


def stats(curve, extra=None):
    c = curve / curve.iloc[0]
    out = {"Rs 25 L became, Rs L": round(25 * c.iloc[-1], 1), "a year %": round(a_year(c) * 100, 2),
           "worst fall %": round(max_dd(c) * 100, 1)}
    if c.index[0].year < 2015:
        out["2010-17 / 2018-26 a year %"] = [round(a_year(c.loc["2010":"2017"]) * 100, 2),
                                            round(a_year(c.loc["2018":"2026"]) * 100, 2)]
    return {**out, **(extra or {})}


def by_year(curve):
    ye = curve.resample("YE").last()
    r = ye / ye.shift(1) - 1
    r.iloc[0] = ye.iloc[0] / curve.iloc[0] - 1
    r.index = r.index.year
    return r


def study(close, key, start, bench_key):
    capture: dict = {}
    reset, frame = engine(close, key, start, hold_rule(), capture)
    record, _ = engine(close, key, start, hold_rule(hold_cap=0.15, buy_size=0.05, weight_reset_months=[3, 9]))
    first = min(d for d in capture if d >= pd.Timestamp(start))
    res = {"universe": key, "first signal": str(first.date()), "last session": str(frame.index[-1].date()),
           "rebalances": sum(d >= pd.Timestamp(start) for d in capture)}
    curves = {}
    for name, design in (("pyramid S, sale-funded", "S"), ("pyramid L, lot-weighted", "L"),
                         ("harness check: monthly reset rebuilt", "plain")):
        v, t, tw, nh = book(frame, capture, start, design)
        curves[name] = v
        res[name] = stats(v, {"turnover one way a month %": round(t * 100, 1),
                              "largest stock (median / max) %": [round(tw.median() * 100, 1),
                                                                 round(tw.max() * 100, 1)],
                              "holdings (median / max)": [int(nh.median()), int(nh.max())]})
    for name, c in (("record rule (engine)", record), ("monthly reset (engine)", reset)):
        c = c[c.index >= curves["pyramid L, lot-weighted"].index[0]]
        curves[name] = c
        res[name] = stats(c)
    ic = index_curve(bench_key)
    ic = ic[(ic.index >= curves["pyramid L, lot-weighted"].index[0]) & (ic.index <= frame.index[-1])]
    curves["index"] = ic
    res["index"] = {"name": bench_key, **stats(ic)}
    yr = pd.DataFrame({k: by_year(c) for k, c in curves.items()})
    res["by year %"] = {str(y): {k: round(float(v) * 100, 1) for k, v in r.items()} for y, r in yr.iterrows()}
    return res


def main(path, out=None):
    close = pd.read_parquet(path)
    runs = [study(close, "nifty_500", "2010-01-01", "nifty_500"),
            study(close, "nifty_total_market", "2021-11-01", "nifty_total_market"),
            study(close, "nifty_500", "2021-11-01", "nifty_500")]
    runs[2]["universe"] = "nifty_500 (Total Market's window)"
    text = json.dumps(runs, indent=1, default=str)
    print(text)
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
