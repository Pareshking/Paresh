"""The owner's pyramid as he defined it on 7 Dec 2026, a small grid fixed before the run (read-only research).

"Exact website rules but only lookback 3 months ... top up the winners ... for next 1+3 months ... till 4 times of
initial investment." Stock A ranked 1 is bought at X; ranked 26 next month it gets nothing; ranked 6 the month
after it gets another X; and so on until 4X. Losers get no more money and are sold when they leave the keep rank.

Every run: the record's method (Sharpe score, above the 50-day EMA, within 20% of the 52-week high, members of
the day) with the 3-month window alone, ranks read from the engine; Rs 25 L once; cash under 10%; at most 4X a
stock and 10% of the account; at most 40% of the names in one industry; 15 bps each way. The book is
`pyramid_design.book`: a stock's level (1 to 4) goes up by one in each later month it ranks inside the add zone,
in any month, not only in a row; its weight is its level over all levels.

The grid (8 pyramids):
  add zone   top 10, or the whole buy zone
  book       25 names, keep rank 50 (the owner's); 20 names, keep rank 40 (the website's)
  holding    monthly   every stock back to level / all levels each month
             drift     the record's way: full reset in March and September; between, winners run and the money
                       from sales pays for new buys and adds
Each against the same code with every level held at 1 (equal weight; only the pyramid differs).

How the best is chosen, fixed before the run: return per risk = a year's return / the worst fall (Calmar), on the
Nifty 500 since 2010; the winner is reported only with its two halves and the Total Market window beside it, and
it counts only if it beats its own no-pyramid twin by 0.5 points a year in the run and both halves with a worst
fall no deeper (research_common's pass rule).

    python scripts/research/pyramid_grid.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _engine_run import hold_rule  # noqa: E402
from pyramid_design import book  # noqa: E402
from pyramid_record import engine  # noqa: E402
from pyramid_top25 import a_year, index_curve, max_dd  # noqa: E402

RISK_FREE = 0.065
THREE_MONTHS = [0.0, 1.0, 0.0, 0.0, 0.0]
BOOKS = {"25/50": (25, 50), "20/40": (20, 40)}


def stats(c):
    c = c / c.iloc[0]
    r = c.pct_change().dropna()
    yr = a_year(c)
    vol = float(r.std(ddof=0) * np.sqrt(252))
    dd = max_dd(c)
    out = {"a year %": round(yr * 100, 2), "worst fall %": round(dd * 100, 1), "volatility %": round(vol * 100, 1),
           "Sharpe": round((yr - RISK_FREE) / vol, 2), "return / worst fall": round(yr / -dd, 3),
           "Rs 25 L became, Rs L": round(25 * float(c.iloc[-1]), 1)}
    if c.index[0].year < 2015:
        out["2010-17 / 2018-26 %"] = [round(a_year(c.loc["2010":"2017"]) * 100, 2),
                                      round(a_year(c.loc["2018":"2026"]) * 100, 2)]
    return out


def study(close, key, start, bench_key):
    capture: dict = {}
    _, frame = engine(close, key, start, {**hold_rule(), "config_weights": THREE_MONTHS, "top_n": 25,
                                          "buffer_n": 50}, capture)
    res = {"universe": key, "last session": str(frame.index[-1].date()), "runs": {}}
    for bname, (top, keep) in BOOKS.items():
        for how in ("monthly", "drift"):
            base, *_ = book(frame, capture, start, how, max_level=1, top=top, keep=keep)
            b = stats(base)
            res["runs"][f"{bname} {how}, no pyramid"] = b
            for zone in (10, top):
                v, tw, cw, t, lv = book(frame, capture, start, how, top=top, keep=keep, add_top=zone)
                p = stats(v)
                gain = [round(p["a year %"] - b["a year %"], 2)]
                if "2010-17 / 2018-26 %" in p:
                    gain += [round(x - y, 2) for x, y in zip(p["2010-17 / 2018-26 %"], b["2010-17 / 2018-26 %"])]
                res["runs"][f"{bname} {how}, adds in top {zone}"] = {
                    **p, "points a year over no pyramid (run, halves)": gain,
                    "passes": all(g >= 0.5 for g in gain) and p["worst fall %"] >= b["worst fall %"],
                    "largest stock (median / max) %": [round(tw.median() * 100, 1), round(tw.max() * 100, 1)],
                    "turnover one way a month %": round(t * 100, 1), "average level": round(lv, 2)}
    t0 = min(d for d in capture if d >= pd.Timestamp(start))
    rec, _ = engine(close, key, start, hold_rule(hold_cap=0.15, buy_size=0.05, weight_reset_months=[3, 9]))
    rec = rec[rec.index > t0]
    res["runs"]["record rule (website, composite score)"] = stats(rec)
    ic = index_curve(bench_key)
    res["runs"]["index"] = stats(ic[(ic.index >= rec.index[0]) & (ic.index <= frame.index[-1])])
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
