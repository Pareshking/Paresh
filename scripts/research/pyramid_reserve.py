"""The owner's pyramid with a reserve (owner, 7 Dec 2026; read-only research).

Ranks: as pyramid_3m.py (the record's method with the 3-month window alone, from the engine).
Money: Rs 25 L once; nothing added. Each holding is built from a first buy plus up to 3 monthly adds while it
ranks 1-25 ("1 + 3 months"), to a full holding of 4% of the account (Rs 1 L on Rs 25 L). Two readings of the
owner's words:
  A  "only 25K per stock"   first buy 1%, each add 1%     (25% invested at a reset, 75% kept for adds)
  B  "start with 50%"       first buy 2%, each add 2/3%   (50% invested at a reset, 50% kept for adds)
Each month: sell outside 50 (or failing a filter, or out of the index); fill back to 25 names from the top 25
not held, each at the first-buy size (at most 10 an industry); held names ranked 1-25 with adds left get one add,
best rank first; short of cash, the last buys are cut. Sizes are fixed at each yearly reset: at the fill after
the March-end signal the account's value sets the first-buy and add sizes, every holding goes back to the
first-buy size, and every holding's 3 adds start again. Cash earns 0% or 6.5% a year (a liquid fund).

Compared: the same ranks fully invested (the engine, 25 names, keep rank 50, monthly reset); that run held at the
pyramid's median stock share with the rest in cash at the same rate (the same risk budget); the record's rule;
the index. 15 bps each way.

    python scripts/research/pyramid_reserve.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _engine_run import hold_rule  # noqa: E402
from pyramid_3m import THREE_MONTHS  # noqa: E402
from pyramid_plan import blend, by_year  # noqa: E402
from pyramid_record import engine  # noqa: E402
from pyramid_top25 import a_year, index_curve, max_dd  # noqa: E402

TOP, KEEP, ADDS, PER_INDUSTRY = 25, 50, 3, 10
COST, STALE, MONEY = 0.0015, 5, 25_00_000.0
SIZES = {"A": (0.01, 0.01), "B": (0.02, 0.02 / 3)}


def book(frame, capture, start, reading: str, cash_rate: float):
    first_size, add_size = SIZES[reading]
    last = frame.ffill()
    fresh = frame.ffill(limit=STALE)
    idx = frame.index
    fills = {}
    for s in sorted(d for d in capture if d >= pd.Timestamp(start)):
        pos = idx.searchsorted(s, side="right")
        if pos < len(idx):
            fills[idx[pos]] = (*capture[s], s.month == 3)
    days = idx[idx >= min(fills)]
    daily = (1 + cash_rate) ** (1 / 365.25)
    shares: dict[str, float] = {}
    left: dict[str, int] = {}
    cash, entry, add, prev = MONEY, MONEY * first_size, MONEY * add_size, None
    val, cashw, topw, turn = [], [], [], []

    def trade(s, amount, d):
        """Buy (amount > 0) or sell (< 0) `amount` of s at the fill; returns the cash it takes, costs included."""
        shares[s] = shares.get(s, 0.0) + amount / last.at[d, s]
        return amount + abs(amount) * COST

    for i, d in enumerate(days):
        if prev is not None:
            cash *= daily ** (d - prev).days
        prev = d
        row = last.loc[d]
        if d in fills:
            ranked, ind, march = fills[d]
            rank = {s: k + 1 for k, s in enumerate(ranked)}
            account = sum(q * row[s] for s, q in shares.items()) + cash
            traded = 0.0
            for s in [s for s in shares if rank.get(s, KEEP + 1) > KEEP]:
                v = shares.pop(s) * row[s]
                cash += v * (1 - COST)
                traded += v
                left.pop(s, None)
            reset = march and bool(shares)
            if reset:
                account = sum(q * row[s] for s, q in shares.items()) + cash
                entry, add = account * first_size, account * add_size
                for s in shares:
                    if pd.isna(fresh.at[d, s]):
                        continue
                    delta = entry - shares[s] * row[s]
                    cash -= trade(s, delta, d)
                    traded += abs(delta)
                    left[s] = ADDS
            new_now: set[str] = set()
            count: dict[str, int] = {}
            for s in shares:
                count[ind.get(s, "Other")] = count.get(ind.get(s, "Other"), 0) + 1
            for s in ranked[:TOP]:
                if len(shares) >= TOP or cash <= 0:
                    break
                if s in shares or pd.isna(fresh.at[d, s]) or count.get(ind.get(s, "Other"), 0) >= PER_INDUSTRY:
                    continue
                count[ind.get(s, "Other")] = count.get(ind.get(s, "Other"), 0) + 1
                amt = min(entry, cash / (1 + COST))
                cash -= trade(s, amt, d)
                traded += amt
                left[s] = ADDS
                new_now.add(s)
            if not reset:
                for s in sorted(shares, key=lambda x: rank.get(x, KEEP + 1)):
                    if s in new_now or rank.get(s, KEEP + 1) > TOP or left.get(s, 0) <= 0:
                        continue
                    if pd.isna(fresh.at[d, s]) or cash <= 0:
                        continue
                    amt = min(add, cash / (1 + COST))
                    cash -= trade(s, amt, d)
                    traded += amt
                    left[s] -= 1
            if i:
                turn.append(traded / account / 2)
        mv = [q * row[s] for s, q in shares.items()]
        tot = sum(mv) + cash
        val.append(tot)
        cashw.append(cash / tot)
        topw.append(max(mv) / tot if mv else 0.0)
    return pd.Series(val, days), pd.Series(cashw, days), pd.Series(topw, days), float(np.mean(turn))


def stats(c):
    c = c / c.iloc[0]
    out = {"Rs 25 L became, Rs L": round(25 * float(c.iloc[-1]), 1), "a year %": round(a_year(c) * 100, 2),
           "worst fall %": round(max_dd(c) * 100, 1)}
    if c.index[0].year < 2015:
        out["2010-17 / 2018-26 %"] = [round(a_year(c.loc["2010":"2017"]) * 100, 2),
                                      round(a_year(c.loc["2018":"2026"]) * 100, 2)]
    return out


def study(close, key, start, bench_key):
    capture: dict = {}
    eng3m, frame = engine(close, key, start, {**hold_rule(), **THREE_MONTHS}, capture)
    rec, _ = engine(close, key, start, hold_rule(hold_cap=0.15, buy_size=0.05, weight_reset_months=[3, 9]))
    res = {"universe": key, "last session": str(frame.index[-1].date())}
    curves = {}
    for reading in ("A", "B"):
        for rate in (0.0, 0.065):
            v, cw, tw, t = book(frame, capture, start, reading, rate)
            name = f"pyramid {reading}, cash {rate * 100:g}%"
            share = 1 - float(cw.median())
            curves[name] = v
            bl = blend(eng3m[eng3m.index >= v.index[0]], share, rate)
            res[name] = {**stats(v), "cash, share of account (median / max) %": [round(cw.median() * 100, 1),
                                                                                 round(cw.max() * 100, 1)],
                         "largest stock (median / max) %": [round(tw.median() * 100, 1), round(tw.max() * 100, 1)],
                         "turnover one way a month %": round(t * 100, 1),
                         "plain 3M rule at the same stock share (month ends)": stats(bl)}
    t0 = curves["pyramid A, cash 0%"].index[0]
    ic = index_curve(bench_key)
    for name, c in (("plain 3M rule, fully invested (engine)", eng3m), ("record rule (engine)", rec), ("index", ic)):
        c = c[(c.index >= t0) & (c.index <= frame.index[-1])]
        curves[name] = c
        res[name] = stats(c)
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
