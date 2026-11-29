"""What S243 left unchecked about the loose exits (owner, 29 Nov 2026: "Whatever is not checked, do it").

Books (Nifty 500 as it stood, Jan 2010 - Nov 2026, 20 holdings, 30 bps, the record's buying rules):
  today       keep within the top 40, sell below the 50D EMA (the live exits)
  loose       keep within the top 90, sell below the 200D EMA (shadow "Loose exits")
  skip 5      today's exits, score read 5 sessions early (shadow "Skip 5 days")
  loose+s5    both (shadow "Loose exits + skip 5 days")

Checks, each with its bar fixed BEFORE running:
  1 THE LIVE REBALANCE RULE. Research so far used the monthly reset; the record uses the six-monthly one (winners
    run to 15%, buys 5%, reset in March and September). Bar: loose ahead of today under the six-monthly rule in the
    whole run and in both halves (2010-17, 2018-26).
  2 TAX. A share-lot replay of every rebalance (rebalance_rules_after_tax.Replay: short term 20.8%, long term 13%
    above Rs 1.25 lakh, losses carried, today's rates for every year, Rs 1 crore). Bar: loose's lead after tax
    (tax paid each year, and sold at the end) is at least its lead before tax minus 0.5 pts.
  3 INDUSTRY CONCENTRATION. At each rebalance, the largest industry's weight, the top three's, and the number of
    industries held, from the book's own weights and the record's industry map. Flag if loose's largest industry
    is on average more than 5 pts heavier than today's.
  4 "OTHER" AS ONE CAPPED INDUSTRY. Stocks with no industry in the map are one group "Other", capped like an
    industry; most 2010-12 leavers are in it. The runs again with no industry cap at all. Bar: loose's lead with no
    cap within 1.5 pts a year of its lead with the cap, and positive in 2010-12 both ways.

    python scripts/research/loose_exit_checks.py <nse_long_close.parquet>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import src.engine.backtester as bt  # noqa: E402
from rebalance_rules_after_tax import CAPITAL, Replay  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine.metrics import drawdown  # noqa: E402
from src.engine.model_record import record_sector_map  # noqa: E402
from src.engine.track_record import TRACK_RECORD_CONFIG as cfg  # noqa: E402

START = pd.Timestamp("2010-01-01")
HALF = pd.Timestamp("2018-01-01")
BOOKS = {"today": {}, "loose": {"buffer_n": 90, "exit_ema_period": 200}, "skip 5": {"score_skip": 5},
         "loose+s5": {"buffer_n": 90, "exit_ema_period": 200, "score_skip": 5}}
RULES = {"monthly reset": {},
         "six-monthly reset": {"hold_cap": cfg["hold_cap"], "hold_cap_from": None, "buy_size": cfg["buy_size"],
                               "weight_reset_months": tuple(cfg["weight_reset_months"])}}


def cagr(s: pd.Series) -> float:
    if len(s) < 2:
        return float("nan")
    y = (s.index[-1] - s.index[0]).days / 365.25
    return ((s.iloc[-1] / s.iloc[0]) ** (1 / y) - 1) * 100


def run(close, bench, rule: dict, book: dict, sector_cap: float = cfg["sector_cap"]):
    membership = iu.index_history("nifty_500")
    cols = sorted(iu.ever_members(membership) & set(close.columns))
    frame = close.loc[:, cols].astype("float64")
    smap = record_sector_map(cols)
    months = (pd.Period(frame.index[-1], "M") - pd.Period(START, "M")).n
    fn = bt.run_backtest
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    replays = [Replay(START, taxed=False), Replay(START, taxed=True)]
    seen, conc = {}, []
    orig_drift, orig_step = bt._drift_holdings, bt._step_portfolio_allocation

    def drift(prev_weights, prices, from_idx, to_idx):
        seen["prices"], seen["idx"] = prices, to_idx
        return orig_drift(prev_weights, prices, from_idx, to_idx)

    def step(wts, prev_weights, columns, cost_bps):
        out = orig_step(wts, prev_weights, columns, cost_bps)
        p, i = seen["prices"], seen["idx"]
        d = pd.Timestamp(p.index[i])
        for r in replays:
            r.rebalance(d, p.iloc[i], out[0])
        w = pd.Series(out[0], dtype=float)
        w = w[w > 1e-9]
        if len(w):
            ind = w.groupby(lambda s: smap.get(s) or "Other").sum().sort_values(ascending=False)
            conc.append({"date": d, "largest %": ind.iloc[0] * 100, "top 3 %": ind.iloc[:3].sum() * 100,
                         "industries": len(ind), "largest is Other": ind.index[0] == "Other",
                         "Other %": ind.get("Other", 0.0) * 100})
        return out

    bt._drift_holdings, bt._step_portfolio_allocation = drift, step
    try:
        kw = dict(top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"], high_pct=cfg["high_pct"],
                  weight_method=cfg["weight_method"], config_weights=cfg["config_weights"], cost_bps=cfg["cost_bps"],
                  buffer_n=cfg["buffer_n"], stock_cap=cfg["stock_cap"], sector_cap=sector_cap, sector_map=smap,
                  _benchmark_close=bench, backtest_months=months, _membership=membership, stateful_history=True,
                  history_start=START, _actions=[])
        kw.update(rule)
        kw.update(book)
        res = fn("loose-checks", frame, **kw)
    finally:
        bt._drift_holdings, bt._step_portfolio_allocation = orig_drift, orig_step
    end, last = pd.Timestamp(frame.index[-1]), frame.ffill().iloc[-1]
    pre, post = (r.finish(end, last) for r in replays)
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    row = {"a year %": cagr(eq), "2010-17 %": cagr(eq[eq.index < HALF]), "2018-26 %": cagr(eq[eq.index >= HALF]),
           "2010-12 %": cagr(eq[eq.index < pd.Timestamp("2013-01-01")]),
           "max drawdown %": drawdown(eq).min() * 100, "turnover %/mo": res["stats"]["avg_turnover"],
           "replay pre-tax %": ((pre["value"] / CAPITAL) ** (1 / yrs) - 1) * 100,
           "after tax paid %": ((post["value"] / CAPITAL) ** (1 / yrs) - 1) * 100,
           "after tax, sold at end %": ((post["after_liquidation"] / CAPITAL) ** (1 / yrs) - 1) * 100,
           "tax paid, Rs lakh": post["tax_paid"] / 1e5}
    c = pd.DataFrame(conc).set_index("date")
    row.update({"largest industry %": c["largest %"].mean(), "top 3 industries %": c["top 3 %"].mean(),
                "industries held": c["industries"].mean(), "largest is Other, % of months": c["largest is Other"].mean() * 100,
                "Other % 2010-12": c.loc[c.index < "2013-01-01", "Other %"].mean()})
    return row


def main(path: str) -> None:
    pd.set_option("display.width", 250)
    close = pd.read_parquet(path)
    if "date" in close.columns:
        close = close.set_index("date")
    close.index = pd.DatetimeIndex(close.index)
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    rows = {}
    for rname, rule in RULES.items():
        for bname, book in BOOKS.items():
            rows[(rname, bname)] = run(close, bench, rule, book)
            print(rname, bname, {k: round(v, 2) for k, v in rows[(rname, bname)].items()}, flush=True)
    for bname in ("today", "loose"):
        rows[("monthly, no industry cap", bname)] = run(close, bench, {}, BOOKS[bname], sector_cap=1.0)
        print("no cap", bname, {k: round(v, 2) for k, v in rows[("monthly, no industry cap", bname)].items()}, flush=True)
    df = pd.DataFrame(rows).T
    print("\n" + df.round(2).to_string())

    def lead(r, b, col):
        return df.loc[(r, b), col] - df.loc[(r, "today"), col]

    print("\n1. SIX-MONTHLY RESET: each book against today's exits, pts a year (run / 2010-17 / 2018-26; max drawdown)")
    for b in ("loose", "skip 5", "loose+s5"):
        r = "six-monthly reset"
        print(f"   {b:9s} {lead(r, b, 'a year %'):+.2f} / {lead(r, b, '2010-17 %'):+.2f} / {lead(r, b, '2018-26 %'):+.2f};"
              f" dd {lead(r, b, 'max drawdown %'):+.1f}  (monthly reset: {lead('monthly reset', b, 'a year %'):+.2f})")
    ok1 = all(lead("six-monthly reset", "loose", c) > 0 for c in ("a year %", "2010-17 %", "2018-26 %"))
    print(f"   bar (loose ahead in the run and both halves): {'PASS' if ok1 else 'FAIL'}")

    print("\n2. TAX: lead over today's exits before and after tax, pts a year")
    for r in RULES:
        for b in ("loose", "skip 5", "loose+s5"):
            pre = lead(r, b, "replay pre-tax %")
            paid, sold = lead(r, b, "after tax paid %"), lead(r, b, "after tax, sold at end %")
            print(f"   {r:18s} {b:9s} before {pre:+.2f}  tax paid each year {paid:+.2f}  sold at the end {sold:+.2f}  "
                  f"{'PASS' if min(paid, sold) >= pre - 0.5 else 'FAIL'}")
    print("   replay against the engine (pre-tax, a year): " + ", ".join(
        f"{r[0][:3]}/{r[1]} {df.loc[r, 'replay pre-tax %'] - df.loc[r, 'a year %']:+.2f}" for r in df.index))

    print("\n3. INDUSTRY CONCENTRATION (average over rebalances)")
    for r in RULES:
        for b in BOOKS:
            x = df.loc[(r, b)]
            print(f"   {r:18s} {b:9s} largest {x['largest industry %']:.1f}%  top three {x['top 3 industries %']:.1f}%  "
                  f"industries {x['industries held']:.1f}  largest is 'Other' in {x['largest is Other, % of months']:.0f}% of months")
    d3 = df.loc[("monthly reset", "loose"), "largest industry %"] - df.loc[("monthly reset", "today"), "largest industry %"]
    print(f"   flag (loose's largest industry > 5 pts heavier than today's, monthly): {'YES' if d3 > 5 else 'no'} ({d3:+.1f})")

    print("\n4. 'OTHER' AS ONE CAPPED INDUSTRY: loose's lead with and without the industry cap (monthly reset)")
    for r in ("monthly reset", "monthly, no industry cap"):
        print(f"   {r:25s} run {lead(r, 'loose', 'a year %'):+.2f}  2010-12 {lead(r, 'loose', '2010-12 %'):+.2f}  "
              f"Other's average weight 2010-12: today {df.loc[(r, 'today'), 'Other % 2010-12']:.1f}%, loose "
              f"{df.loc[(r, 'loose'), 'Other % 2010-12']:.1f}%")
    a, b2 = lead("monthly reset", "loose", "a year %"), lead("monthly, no industry cap", "loose", "a year %")
    ok4 = abs(a - b2) <= 1.5 and lead("monthly reset", "loose", "2010-12 %") > 0 and \
        lead("monthly, no industry cap", "loose", "2010-12 %") > 0
    print(f"   bar: {'PASS' if ok4 else 'FAIL'}")
    _ = np


if __name__ == "__main__":
    main(sys.argv[1])
