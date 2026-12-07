"""The owner's pyramid as an investment plan (owner, 7 Dec 2026; read-only research).

Money: Rs 25 lakh at the first rebalance, then Rs 1 lakh at every monthly rebalance.

Rules, each month:
  1. At the last close of the month, rank the index's members of that day by 3-month price return.
  2. At the next session's close, sell whole every holding ranked outside the top 50 (or out of the index).
  3. Money on hand = cash + sale proceeds + this month's new money.
  4. Buy one lot of every stock ranked 1-25 that has had fewer than 4 lots ("4 months or 1 lakh"); a stock
     ranked 26-50 is held and gets nothing; a stock sold and bought again starts at zero lots.
  Lot size, the one choice the owner's words leave open:
    A  fully invested   money on hand split equally across this month's buys (no idle cash)
    B  in quarters      one lot = account value / 100, so 4 lots make a 4% holding; bought from money on
                        hand, all buys cut equally when it is short; the rest waits as cash (0%, or
                        6.5% a year: a liquid fund, the app's RISK_FREE_RATE)

Compared, with exactly the same money on the same days:
  plain rule  25 names, kept while in the top 50, vacancies from the top, equal weight each month
  index       the index itself (price index)

Mechanics as pyramid_top25.py: 15 bps each way, NSE long adjusted closes, members as they stood.

    python scripts/research/pyramid_plan.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pyramid_top25 import (COST, MAX_LOTS, STALE, TOP_BUY, TOP_KEEP, a_year, flows_xirr, index_curve,  # noqa: E402
                           iu, max_dd, run_buffered, schedule, twr, xirr)

FIRST_MONEY = 25_00_000.0
MONTHLY_MONEY = 1_00_000.0
LOT_DIV = 100.0


def run_plan(close, sched, sizing: str, cash_rate: float = 0.0):
    last = close.ffill()
    fresh = close.ffill(limit=STALE)
    fills = {fill: ranks for _, fill, ranks, _, _ in sched}
    days = close.index[close.index >= sched[0][1]]
    daily_cash = (1 + cash_rate) ** (1 / 365.25)
    shares: dict[str, float] = {}
    lots: dict[str, int] = {}
    cash = 0.0
    prev = None
    val, ext, topw, cashw, nhold, flows = [], [], [], [], [], []
    for d in days:
        if prev is not None:
            cash *= daily_cash ** (d - prev).days
        prev = d
        e = 0.0
        if d in fills:
            ranks = fills[d]
            e = FIRST_MONEY if not flows else MONTHLY_MONEY
            flows.append((d, -e))
            keep = set(ranks[ranks <= TOP_KEEP].index)
            for s in [s for s in shares if s not in keep]:
                cash += shares.pop(s) * last.at[d, s] * (1 - COST)
                lots.pop(s, None)
            cash += e
            buys = [s for s in ranks[ranks <= TOP_BUY].index
                    if not pd.isna(fresh.at[d, s]) and lots.get(s, 0) < MAX_LOTS]
            if buys:
                if sizing == "A":
                    lot = cash / len(buys)
                else:
                    account = sum(q * last.at[d, s] for s, q in shares.items()) + cash
                    lot = min(account / LOT_DIV, cash / len(buys))
                for s in buys:
                    shares[s] = shares.get(s, 0.0) + lot * (1 - COST) / fresh.at[d, s]
                    lots[s] = lots.get(s, 0) + 1
                cash -= lot * len(buys)
        row = last.loc[d]
        mv = [q * row[s] for s, q in shares.items()]
        tot = sum(mv) + cash
        val.append(tot)
        ext.append(e)
        topw.append(max(mv) / tot if mv else 0.0)
        cashw.append(cash / tot)
        nhold.append(len(shares))
    ix = days
    return (pd.Series(val, ix), pd.Series(ext, ix), pd.Series(topw, ix), pd.Series(cashw, ix),
            pd.Series(nhold, ix), flows)


def by_year(curve: pd.Series) -> pd.Series:
    ye = curve.resample("YE").last()
    out = ye / ye.shift(1) - 1
    out.iloc[0] = ye.iloc[0] / curve.iloc[0] - 1
    out.index = out.index.year
    return out


def summary(value_end, flows, curve, end):
    put_in = -sum(f for _, f in flows)
    x = xirr([d for d, _ in flows] + [end], [f for _, f in flows] + [value_end])
    return {"money in, Rs L": round(put_in / 1e5, 1), "value at end, Rs L": round(value_end / 1e5, 1),
            "XIRR %": round(x * 100, 2), "time-weighted a year %": round(a_year(curve) * 100, 2),
            "worst fall %": round(max_dd(curve) * 100, 1)}


def study(close_all, key, start, bench_key):
    hist = iu.index_history(key)
    cols = sorted(iu.ever_members(hist) & set(close_all.columns))
    close = close_all[cols].astype("float64")
    sched = schedule(close, hist, pd.Timestamp(start))
    end = close.index[-1]
    res = {"universe": key, "first fill": str(sched[0][1].date()), "last session": str(end.date())}
    years = {}
    halves = {}
    for name, sizing, rate in (("pyramid A fully invested", "A", 0.0), ("pyramid B quarters, cash 0%", "B", 0.0),
                               ("pyramid B quarters, cash 6.5%", "B", 0.065)):
        val, ext, tw, cw, nh, flows = run_plan(close, sched, sizing, rate)
        curve = twr(val, ext)
        res[name] = {**summary(float(val.iloc[-1]), flows, curve, end),
                     "idle cash, share of account (median) %": round(cw.median() * 100, 1),
                     "largest stock, share of account (median / max) %": [round(tw.median() * 100, 1),
                                                                          round(tw.max() * 100, 1)],
                     "holdings (median / max)": [int(nh.median()), int(nh.max())]}
        years[name] = by_year(curve)
        halves[name] = curve
    bcurve, _ = run_buffered(close, sched)
    bx, bend = flows_xirr(bcurve, flows)
    res["plain rule"] = {**summary(bend, flows, bcurve, end)}
    ic = index_curve(bench_key)
    ic = ic[ic.index <= end]
    iend = flows_xirr(ic, flows)[1]
    icw = ic[ic.index >= sched[0][1]]
    res["index"] = {"name": bench_key, **summary(iend, flows, icw, end)}
    years["plain rule"], years["index"] = by_year(bcurve), by_year(icw)
    halves["plain rule"], halves["index"] = bcurve, icw
    res["by year, time-weighted %"] = {k: {int(y): round(v * 100, 1) for y, v in s.items()} for k, s in years.items()}
    if pd.Timestamp(start).year < 2015:
        res["halves, a year %"] = {k: {f"{a}-{b}": round(a_year(c.loc[a:b]) * 100, 2)
                                       for a, b in (("2010", "2017"), ("2018", "2026"))} for k, c in halves.items()}
    return res


def main(path, out=None):
    close = pd.read_parquet(path)
    runs = [study(close, "nifty_500", "2009-12-01", "nifty_500"),
            study(close, "nifty_total_market", "2021-10-01", "nifty_total_market"),
            study(close, "nifty_500", "2021-10-01", "nifty_500")]
    runs[2]["universe"] = "nifty_500 (Total Market's window)"
    text = json.dumps(runs, indent=1, default=lambda o: o.item() if isinstance(o, np.generic) else str(o))
    print(text)
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
