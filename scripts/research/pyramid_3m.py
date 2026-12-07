"""The owner's pyramid, third form (owner, 7 Dec 2026; read-only research).

Ranks: the record's method with the 3-month window alone: the engine's Sharpe score with config_weights
[0, 1, 0, 0, 0], stocks above the 50-day EMA and within 20% of the 52-week high, members of the day, read from
the engine at each rebalance (`pyramid_record.engine`). A stock failing a filter is not ranked: it counts as
outside 50 and is sold.

Money: Rs 25 L at the first rebalance, then Rs 1 L of new money at every monthly rebalance.

Each month (signal at the engine's signal day, fill at the next session's close):
  1. sell every holding ranked outside 50 (or failing a filter, or out of the index);
  2. replacements: the money from sales (and any cash) buys, in equal parts, the best-ranked stocks of the
     top 25 not held, until the book is back to 25 names (at most 10 an industry, the record's 40% cap at 4%);
  3. pyramid ("1 + 3 months"): the month's Rs 1 L is split equally across held stocks ranked 1-25 that have
     adds left (3 after the first buy); ranks 26-50 get nothing. With no stock due an add, the Rs 1 L is split
     across the held stocks ranked 1-25, else across all holdings;
  4. at the fill after each March-end signal the whole account is reset to equal parts and every holding's
     adds start again (3 left).
Compared, same money on the same days:
  no adds       the same rule, the month's Rs 1 L split across all holdings, the same March reset
  engine 3M     the engine's monthly reset with the same ranks, 25 names, keep rank 50
  record        the engine's record rule today (composite score, 20 names, keep 40, drift to 15%, reset Mar/Sep)
  index         Nifty 500 / Nifty Total Market (price index)
Costs 15 bps each way.

    python scripts/research/pyramid_3m.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _engine_run import hold_rule  # noqa: E402
from pyramid_plan import by_year, summary  # noqa: E402
from pyramid_record import engine  # noqa: E402
from pyramid_top25 import a_year, flows_xirr, index_curve, twr  # noqa: E402

TOP, KEEP, ADDS, PER_INDUSTRY = 25, 50, 3, 10
COST = 0.0015
FIRST, MONTHLY = 25_00_000.0, 1_00_000.0
STALE = 5
THREE_MONTHS = {"config_weights": [0.0, 1.0, 0.0, 0.0, 0.0], "top_n": TOP, "buffer_n": KEEP}


def book(frame, capture, start, pyramid: bool):
    last = frame.ffill()
    fresh = frame.ffill(limit=STALE)
    idx = frame.index
    fills = {}
    for s in sorted(d for d in capture if d >= pd.Timestamp(start)):
        pos = idx.searchsorted(s, side="right")
        if pos < len(idx):
            fills[idx[pos]] = (*capture[s], s.month == 3)
    days = idx[idx >= min(fills)]
    shares: dict[str, float] = {}
    left: dict[str, int] = {}
    cash = 0.0
    val, ext, topw, flows, turn, adds_made = [], [], [], [], [], []

    def buy(s, amount, d):
        shares[s] = shares.get(s, 0.0) + amount * (1 - COST) / fresh.at[d, s]

    for d in days:
        row = last.loc[d]
        e = 0.0
        if d in fills:
            ranked, ind, march = fills[d]
            rank = {s: i + 1 for i, s in enumerate(ranked)}
            e = FIRST if not flows else MONTHLY
            flows.append((d, -e))
            before = sum(q * row[s] for s, q in shares.items()) + cash
            traded = 0.0
            for s in [s for s in shares if rank.get(s, KEEP + 1) > KEEP]:
                v = shares.pop(s) * row[s]
                cash += v * (1 - COST)
                traded += v
                left.pop(s, None)
            first = not shares and len(flows) == 1
            if first:
                cash += e
            count: dict[str, int] = {}
            for s in shares:
                count[ind.get(s, "Other")] = count.get(ind.get(s, "Other"), 0) + 1
            new = []
            for s in ranked[:TOP]:
                if len(shares) + len(new) >= TOP:
                    break
                if s in shares or pd.isna(fresh.at[d, s]):
                    continue
                g = ind.get(s, "Other")
                if count.get(g, 0) >= PER_INDUSTRY:
                    continue
                count[g] = count.get(g, 0) + 1
                new.append(s)
            if new and cash > 0:
                part = cash / len(new)
                for s in new:
                    buy(s, part, d)
                    left[s] = ADDS
                traded += cash
                cash = 0.0
            if not first:
                old = [s for s in shares if s not in new and not pd.isna(fresh.at[d, s])]
                due = [s for s in old if rank.get(s, KEEP + 1) <= TOP and left.get(s, 0) > 0] if pyramid else []
                if pyramid and not due:
                    due = [s for s in old if rank.get(s, KEEP + 1) <= TOP] or old
                elif not pyramid:
                    due = [s for s in shares if not pd.isna(fresh.at[d, s])]
                if due:
                    for s in due:
                        buy(s, e / len(due), d)
                        if pyramid and left.get(s, 0) > 0 and rank.get(s, KEEP + 1) <= TOP:
                            left[s] -= 1
                    traded += e
                    adds_made.append(len(due))
                else:
                    cash += e
            if march and shares and not first:
                account = sum(q * row[s] for s, q in shares.items()) + cash
                live = [s for s in shares if not pd.isna(fresh.at[d, s])]
                moved = 0.0
                for s in live:
                    target = (account - sum(shares[x] * row[x] for x in shares if x not in live)) / len(live)
                    delta = target - shares[s] * row[s]
                    moved += abs(delta)
                for s in live:
                    target = (account - sum(shares[x] * row[x] for x in shares if x not in live)) / len(live)
                    shares[s] = target / row[s]
                    left[s] = ADDS
                cash = account - sum(q * row[s] for s, q in shares.items()) - moved * COST
                traded += moved
            turn.append(traded / max(before, 1.0) / 2)
        mv = [q * row[s] for s, q in shares.items()]
        tot = sum(mv) + cash
        val.append(tot)
        ext.append(e)
        topw.append(max(mv) / tot if mv else 0.0)
    return pd.Series(val, days), pd.Series(ext, days), pd.Series(topw, days), flows, float(np.mean(turn[1:]))


def study(close, key, start, bench_key):
    capture: dict = {}
    eng3m, frame = engine(close, key, start, {**hold_rule(), **THREE_MONTHS}, capture)
    rec, _ = engine(close, key, start, hold_rule(hold_cap=0.15, buy_size=0.05, weight_reset_months=[3, 9]))
    end = frame.index[-1]
    res = {"universe": key, "first signal": str(min(d for d in capture if d >= pd.Timestamp(start)).date()),
           "last session": str(end.date())}
    curves = {}
    for name, pyr in (("pyramid", True), ("same rule, no adds", False)):
        v, e, tw, flows, t = book(frame, capture, start, pyr)
        c = twr(v, e)
        curves[name] = c
        res[name] = {**summary(float(v.iloc[-1]), flows, c, end),
                     "largest stock (median / max) %": [round(tw.median() * 100, 1), round(tw.max() * 100, 1)],
                     "turnover one way a month %": round(t * 100, 1)}
    t0 = curves["pyramid"].index[0]
    ic = index_curve(bench_key)
    ic = ic[ic.index <= end]
    for name, c in (("engine 3M, monthly reset", eng3m), ("record rule (composite score)", rec), ("index", ic)):
        c = c[c.index >= t0]
        curves[name] = c
        res[name] = summary(flows_xirr(c, flows)[1], flows, c, end)
    if t0.year < 2015:
        res["halves, a year %"] = {k: [round(a_year(c.loc["2010":"2017"]) * 100, 2),
                                       round(a_year(c.loc["2018":"2026"]) * 100, 2)] for k, c in curves.items()}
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
