"""A pyramid designed to stay invested (owner, 7 Dec 2026: "We don't need to have cash, limit it to max 10% ...
first make a strategy yourself for having pyramid"; read-only research).

Why this shape. A pyramid adds money to stocks that keep ranking. With no new money and cash at most 10%, every
add is paid for by selling something, so a pyramid is a weighting rule: a stock that has stayed in the top 25
longer holds more. The idea in the literature closest to it is that momentum built steadily over months lasts
longer than momentum from one jump (Da, Gurun and Warachka 2014, "Frog in the Pan"); rank persistence is a
plain proxy for that.

The rule (fixed before any run):
  ranks     the record's method (Sharpe score, above the 50-day EMA, within 20% of the 52-week high, members
            of the day), read from the engine; two scores: the record's composite and the 3-month window alone
  names     25, kept while ranked in the top 50; outside 50, failing a filter or out of the index: sold;
            vacancies filled from the top 25 not held, at most 10 an industry (the 40% cap at 4% a name)
  level     a new holding starts at 1; each later month it ranks 1-25 it goes up 1, to at most 4
            ("1 + 3 months"); ranked 26-50 it keeps its level
  weight    level / sum of levels, at most 10% a stock (the excess shared by the others in proportion)
  money     Rs 25 L once, nothing added; cash only what cannot be placed, kept under 10%
  two ways to hold the weights:
    P-monthly  every holding back to its target each month (trims of the rest pay for the adds)
    P-drift    the record's own way (S111): targets set in full in March and September; between, holdings
               drift, and the money from sales pays for new buys and level-ups (each brought up to its
               target, cut in proportion when short); cash over 10% is shared out by target
Baselines, the same score, 25 names and keep rank 50, from the engine: equal weight reset monthly, and equal
weight drifting to 15% with the March / September reset (the record's rule at 25 names); the record itself
(composite score, 20 names, keep 40); the index.

Pass rule (research_common.beats): +0.5 points a year over the same code with every level held at 1 (equal
weight, the same fills, sells and costs: only the pyramid differs), over the run and in 2010-17 and 2018-26,
and a worst fall no deeper. Measured on 7 Dec 2026, this code's equal-weight runs land 0.3-1.4 points a year
above the engine's (it fills vacancies only from the top 25 and ignores the one-company rule), which is larger
than the pyramid's effect, so the engine's runs are shown but not used as the baseline. Costs 15 bps each way.

    python scripts/research/pyramid_design.py <nse_long_close.parquet> [out.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _engine_run import hold_rule  # noqa: E402
from pyramid_plan import by_year  # noqa: E402
from pyramid_record import engine  # noqa: E402
from pyramid_top25 import a_year, index_curve, max_dd  # noqa: E402

TOP, KEEP, MAX_LEVEL, PER_INDUSTRY, CAP, CASH_MAX = 25, 50, 4, 10, 0.10, 0.10
COST, STALE, MONEY = 0.0015, 5, 25_00_000.0
SCORES = {"composite": [0.10, 0.30, 0.30, 0.20, 0.10], "3-month": [0.0, 1.0, 0.0, 0.0, 0.0]}


def targets(levels: dict[str, int]) -> dict[str, float]:
    """level / sum of levels, capped at CAP a stock, the excess shared in proportion among the rest."""
    w = {s: float(v) for s, v in levels.items()}
    total = sum(w.values())
    w = {s: v / total for s, v in w.items()}
    for _ in range(20):
        over = {s for s, v in w.items() if v > CAP + 1e-12}
        if not over:
            break
        excess = sum(w[s] - CAP for s in over)
        rest = sum(v for s, v in w.items() if s not in over)
        for s in w:
            w[s] = CAP if s in over else w[s] + (excess * w[s] / rest if rest else 0.0)
    return w


def book(frame, capture, start, how: str, max_level: int = MAX_LEVEL, top: int = TOP, keep: int = KEEP,
         add_top: int | None = None):
    """`add_top`: the ranks that earn a level (default `top`); the grid in pyramid_grid.py varies it and the book
    size."""
    add_top = top if add_top is None else add_top
    per_industry = max(1, int(0.4 * top + 1e-9))   # the 40% industry cap at 1/top a name
    last = frame.ffill()
    fresh = frame.ffill(limit=STALE)
    idx = frame.index
    fills = {}
    for s in sorted(d for d in capture if d >= pd.Timestamp(start)):
        pos = idx.searchsorted(s, side="right")
        if pos < len(idx):
            fills[idx[pos]] = (*capture[s], s.month in (3, 9))
    days = idx[idx >= min(fills)]
    shares: dict[str, float] = {}
    level: dict[str, int] = {}
    cash = MONEY
    val, topw, cashw, turn, meanlvl = [], [], [], [], []
    for i, d in enumerate(days):
        row = last.loc[d]
        if d in fills:
            ranked, ind, reset_month = fills[d]
            rank = {s: k + 1 for k, s in enumerate(ranked)}
            account = sum(q * row[s] for s, q in shares.items()) + cash
            traded = 0.0
            for s in [s for s in shares if rank.get(s, keep + 1) > keep]:
                v = shares.pop(s) * row[s]
                cash += v * (1 - COST)
                traded += v
                level.pop(s)
            ups = []
            for s in shares:
                if rank.get(s, keep + 1) <= add_top and level[s] < max_level:
                    level[s] += 1
                    ups.append(s)
            count: dict[str, int] = {}
            for s in shares:
                count[ind.get(s, "Other")] = count.get(ind.get(s, "Other"), 0) + 1
            new = []
            held = len(shares)
            for s in ranked[:top]:
                if held + len(new) >= top:
                    break
                g = ind.get(s, "Other")
                if s in shares or pd.isna(fresh.at[d, s]) or count.get(g, 0) >= per_industry:
                    continue
                count[g] = count.get(g, 0) + 1
                new.append(s)
                level[s] = 1
                shares[s] = 0.0
            live = [s for s in shares if not pd.isna(fresh.at[d, s])]
            if live:
                tw = targets({s: level[s] for s in live})
                account = sum(q * row[s] for s, q in shares.items()) + cash
                full = how == "monthly" or reset_month or i == 0
                if full:
                    want = {s: tw[s] * account - shares[s] * row[s] for s in live}
                else:
                    # drift: only new names and level-ups are brought up to target, from cash
                    want = {s: max(tw[s] * account - shares[s] * row[s], 0.0) for s in set(new) | set(ups)
                            if s in tw}
                    need = sum(want.values())
                    if need > cash:
                        want = {s: v * cash / need for s, v in want.items()} if need else want
                moved = 0.0
                for s, delta in want.items():
                    shares[s] += delta / row[s]
                    moved += abs(delta)
                cash = account - sum(q * row[s] for s, q in shares.items()) - moved * COST
                if cash > CASH_MAX * account:   # cash over 10% is shared out by target
                    extra = (cash - CASH_MAX * account) / (1 + COST)
                    for s in live:
                        shares[s] += extra * tw[s] / row[s]
                    moved += extra
                    cash -= extra * (1 + COST)
                traded += moved
            for s in [s for s in shares if shares[s] <= 0 and s in new]:
                shares.pop(s)
                level.pop(s)
            if i:
                turn.append(traded / account / 2)
            meanlvl.append(np.mean(list(level.values())) if level else 0.0)
        mv = [q * row[s] for s, q in shares.items()]
        tot = sum(mv) + cash
        val.append(tot)
        topw.append(max(mv) / tot if mv else 0.0)
        cashw.append(cash / tot)
    return (pd.Series(val, days), pd.Series(topw, days), pd.Series(cashw, days), float(np.mean(turn)),
            float(np.mean(meanlvl)))


def stats(c):
    c = c / c.iloc[0]
    out = {"Rs 25 L became, Rs L": round(25 * float(c.iloc[-1]), 1), "a year %": round(a_year(c) * 100, 2),
           "worst fall %": round(max_dd(c) * 100, 1)}
    if c.index[0].year < 2015:
        out["2010-17 / 2018-26 %"] = [round(a_year(c.loc["2010":"2017"]) * 100, 2),
                                      round(a_year(c.loc["2018":"2026"]) * 100, 2)]
    return out


def verdict(p, base):
    gain = [round(p["a year %"] - base["a year %"], 2)]
    if "2010-17 / 2018-26 %" in p:
        gain += [round(a - b, 2) for a, b in zip(p["2010-17 / 2018-26 %"], base["2010-17 / 2018-26 %"])]
    ok = all(g >= 0.5 for g in gain) and p["worst fall %"] >= base["worst fall %"]
    return {"points a year over its baseline (run, halves)": gain, "passes": ok}


def study(close, key, start, bench_key):
    res = {"universe": key}
    curves = {}
    for score, w in SCORES.items():
        cfg = {"config_weights": w, "top_n": TOP, "buffer_n": KEEP}
        capture: dict = {}
        eq_m, frame = engine(close, key, start, {**hold_rule(), **cfg}, capture)
        eq_d, _ = engine(close, key, start, {**hold_rule(hold_cap=0.15, buy_size=0.04, weight_reset_months=[3, 9]),
                                             **cfg})
        res["last session"] = str(frame.index[-1].date())
        for how, base_curve, base_name in (("monthly", eq_m, "equal weight, monthly reset"),
                                           ("drift", eq_d, "equal weight, drift, Mar/Sep reset")):
            v, tw, cw, t, lv = book(frame, capture, start, how)
            p = stats(v)
            same, *_ = book(frame, capture, start, how, max_level=1)
            b = stats(same)   # the pass rule's baseline: this code with every level held at 1
            res[f"{score}: equal weight {how}, this code (levels at 1)"] = b
            name = f"{score}: P-{how}"
            curves[name] = v
            curves[f"{score}: {base_name}"] = base_curve[base_curve.index >= v.index[0]]
            res[name] = {**p, "largest stock (median / max) %": [round(tw.median() * 100, 1),
                                                                 round(tw.max() * 100, 1)],
                         "cash (median / max) %": [round(cw.median() * 100, 1), round(cw.max() * 100, 1)],
                         "turnover one way a month %": round(t * 100, 1), "average level": round(lv, 2),
                         **verdict(p, b)}
            res[f"{score}: {base_name} (engine)"] = b
    rec, frame = engine(close, key, start, hold_rule(hold_cap=0.15, buy_size=0.05, weight_reset_months=[3, 9]))
    t0 = curves["composite: P-monthly"].index[0]
    res["record rule (engine)"] = stats(rec[rec.index >= t0])
    ic = index_curve(bench_key)
    ic = ic[(ic.index >= t0) & (ic.index <= frame.index[-1])]
    res["index"] = stats(ic)
    curves["record"], curves["index"] = rec[rec.index >= t0], ic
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
