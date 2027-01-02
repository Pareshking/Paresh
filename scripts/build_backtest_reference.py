"""The Backtest page's stored tests of its default run (S174; owner, 21 Nov 2026, decision C).

The page opens on one run: the live rules (backtest_page.DEFAULT_CONFIG) on the Nifty 500 as it stood, from
Jan 2010 to the last completed month, the six-monthly reset applied throughout,
30 bps a round trip (src/engine/backtest_page.py). Re-running it four more times
on every visit would cost a minute of the shared server, so the tests are run
here, once a week after the long file is rebuilt, and stored with the long file's
last session so the page can say which file they belong to, and with the run's own
settings (`settings`), so the page never shows them beside another run's figures:

  - the monthly reset, 60 and 100 bps a round trip (the same window);
  - the rule on the Nifty Total Market universe from Nov 2021, against that index;
  - the default run and those three again from Mar 2012, the first month on NSE's own Nifty 500 closes;
  - after tax, sold at the end: the share-lot replay of src/engine/after_tax.py
    (its RATES: STCG 20.8%, LTCG 13% above Rs 1.25 lakh, today's rates for every
    year, an investor with no other gains), beside a Nifty 500 position bought at the
    start and sold at the end, taxed once (S111, S124; S264 C10-018);
  - the default run and the rule to December 2026 (a holding was sold below its 50D EMA or past rank 40) on five review
    days, the site's own and 4, 8, 12 and 16 sessions before it (S329; backtest_rules.review_day, as
    scripts/research/combination_review.py runs them). Nine more runs: about as many as the rest together.

Every "a year" is compounded over calendar time, as the page and the engine.

    PYTHONPATH=. python scripts/build_backtest_reference.py [--long nse_long_close.parquet] [--out data/backtest_reference.json]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, UTC
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.core.config import BENCHMARK_SYMBOL  # noqa: E402
from src.engine import after_tax  # noqa: E402
from src.engine import backtest_page as bp  # noqa: E402
from src.engine import backtest_rules as br  # noqa: E402
from src.engine import index_universe as iu  # noqa: E402
from src.engine import rebalance_calendar  # noqa: E402
from src.engine.backtester import run_backtest  # noqa: E402
from src.loaders import benchmark_store  # noqa: E402

CFG = bp.DEFAULT_CONFIG             # the default run's rules: the live ones (S329)
OUT = ROOT / "data" / "backtest_reference.json"
LIVE_RULE = after_tax.LIVE_RULE     # the record's rule, from its config; the replay runs the same one
# The replay before tax against the backtest's own figure is the check that the replay prices the
# same book (S264 C10-019): above the first a warning in the run's log, above the second nothing is written.
REPLAY_GAP_WARN_PTS = 0.1
REPLAY_GAP_STOP_PTS = 0.5


def _run(close: pd.DataFrame, key: str, bench: pd.Series, start: pd.Period, rule: dict, cost: float,
         early: int = 0, **settings) -> dict:
    """One run of the default run's rules. `early`: every review that many sessions before the site's own day; `settings`:
    run_backtest keywords in place of the default run's (both S329). The run's cache key names both."""
    membership = iu.index_history(key)
    start = max(start, iu.first_month(membership))
    end = pd.Period(close.index[-1], "M") - 1
    frame = bp.frame_for(close, iu.ever_members(membership), end, to_latest=True)
    settings = {"buffer_n": CFG["buffer_n"], "exit_ema_period": CFG.get("exit_ema_period"), **settings}
    with br.review_day(early):
        return run_backtest(
            f"reference_{key}_{cost}_{bool(rule)}_{early}", frame, top_n=CFG["top_n"], rebal_freq=CFG["rebal_freq"],
            ema_period=CFG["ema_period"], high_pct=CFG["high_pct"], weight_method=CFG["weight_method"],
            config_weights=tuple(CFG["config_weights"]), stock_cap=CFG["stock_cap"], sector_cap=CFG["sector_cap"],
            sector_map=_industries(frame.columns), cost_bps=cost,
            sector_before=bp.industry_history(frame.columns, bp.index_file_industries()),   # as the page (S264 C10-047)
            _benchmark_close=bench, backtest_months=(end - start).n + 1, _membership=membership,
            stateful_history=True, history_start=start.start_time, _actions=[],
            fill_rule_from=rebalance_calendar.THROUGHOUT,   # the page's own fill day (S245)
            members_only_scoring_from=rebalance_calendar.THROUGHOUT, **settings, **rule)   # and its field (audit D1)


def review_days(close: pd.DataFrame, n500: pd.Series, base: pd.Series) -> dict:
    """The default run (`base` on the site's own day) and the rule to December 2026 on br.REVIEW_DAYS, a year, all over
    the default run's own days: an earlier review day buys its first book some sessions before them."""
    t = time.time()
    out: dict = {"early": list(br.REVIEW_DAYS), "from": f"{base.index[0]:%Y-%m-%d}", "to": f"{base.index[-1]:%Y-%m-%d}"}
    for name, settings in (("as_tested", {}), (br.TO_DECEMBER, br.TO_DECEMBER_EXIT)):
        out[name] = []
        for early in br.REVIEW_DAYS:
            eq = base if name == "as_tested" and not early else _curve(
                _run(close, bp.DEFAULT_INDEX, n500, bp.DEFAULT_START, LIVE_RULE, float(CFG["cost_bps"]), early, **settings))
            out[name].append(_r(bp.a_year(eq.loc[base.index[0]:]), 6))   # 0.207474, not 0.2075, which reads 20.8% beside the page's 20.7%
        print("review days", name, out[name], f"{time.time() - t:.0f} s", flush=True)
    return out


def _industries(columns) -> dict[str, str]:
    """The page's industry map (backtest_page.industry_map), so "as tested" is the page's own run."""
    return bp.industry_map(columns, bp.index_file_industries())[0]


def _curve(res: dict) -> pd.Series:
    eq = pd.Series(res["equity_curve"]).dropna()
    eq.index = pd.DatetimeIndex(eq.index)
    return eq


def _r(v, d=4):
    return None if v is None else round(float(v), d)


FROM_2012 = bp.FROM_NSE_FILE   # Mar 2012, the first month after NSE's own Nifty 500 file begins


def build(close: pd.DataFrame) -> dict:
    close.index = pd.DatetimeIndex(close.index)
    n500 = benchmark_store.history(period="max", symbol=BENCHMARK_SYMBOL)
    n500.index = pd.DatetimeIndex(n500.index)
    out: dict = {"long_last_session": f"{close.index[-1]:%Y-%m-%d}",
                 "built": f"{datetime.now(UTC):%Y-%m-%d}", "settings": bp.default_run(), "rows": {}}

    runs = {"as_tested": (LIVE_RULE, float(CFG["cost_bps"])), "monthly_reset": ({}, float(CFG["cost_bps"])),
            "cost_60": (LIVE_RULE, 60.0), "cost_100": (LIVE_RULE, 100.0)}
    base = None
    for name, (rule, cost) in runs.items():
        eq = _curve(_run(close, bp.DEFAULT_INDEX, n500, bp.DEFAULT_START, rule, cost))
        out["rows"][name] = _r(bp.a_year(eq))
        if name == "as_tested":
            base = eq
            out["window"] = [f"{eq.index[0]:%Y-%m-%d}", f"{eq.index[-1]:%Y-%m-%d}"]
            out["rows"]["nifty_500"] = _r(bp.a_year(bp.on_calendar(n500, eq.index)))
        print(name, out["rows"][name], flush=True)

    out["review_days"] = review_days(close, n500, base)

    # Each test again from Mar 2012, the first month after NSE's own Nifty 500 file begins (21 Feb 2012):
    # the closes before it are an outside dataset, equal to NSE's within 0.1% (S331, 27 Dec 2026; owner, 22 Nov 2026, S174
    # "1 a" D1: keep the history, labelled, and also show each test from 2012). Fresh runs, not a slice
    # of the 2010 curve, so no holding bought on the unchecked closes carries in.
    late: dict = {}
    for name, (rule, cost) in runs.items():
        eq = _curve(_run(close, bp.DEFAULT_INDEX, n500, FROM_2012, rule, cost))
        late[name] = _r(bp.a_year(eq))
        if name == "as_tested":
            late["window"] = [f"{eq.index[0]:%Y-%m-%d}", f"{eq.index[-1]:%Y-%m-%d}"]
            late["nifty_500"] = _r(bp.a_year(bp.on_calendar(n500, eq.index)))
        print(name, "from 2012", late[name], flush=True)
    out["from_2012"] = late

    # The rule on the Total Market universe, against Nifty Total Market (NSE's file).
    from src.loaders import nse_indices as ni
    store = ni.read_compact()
    tm = store[store["key"] == bp.TOTAL_MARKET].set_index("date")["close"].sort_index()
    tm.index = pd.DatetimeIndex(tm.index)
    if len(tm):
        teq = _curve(_run(close, bp.TOTAL_MARKET, tm, pd.Period("2021-11", "M"), LIVE_RULE, 30.0))
        w = bp.window(teq, {"total_market": tm, "nifty_500": n500}, teq.index[0])
        out["total_market_universe"] = {
            "from": f"{w['from']:%Y-%m-%d}", "to": f"{w['to']:%Y-%m-%d}",
            "rule": [_r(w["rule"][0]), _r(w["rule"][1])],
            "total_market": [_r(w["total_market"][0]), _r(w["total_market"][1])],
            "nifty_500": [_r(w["nifty_500"][0]), _r(w["nifty_500"][1])]}

    # After tax, sold at the end: the share-lot replay on the same run (S111, S124).
    # The frame stops at the first session after the last completed month, so the engine counts that
    # month as complete; the replay is valued at the curve's own last session (after_tax.valuation_day,
    # S310 F7), not that extra one.
    month = pd.Period(close.index[-1], "M")
    upto = close.loc[:close.index[close.index >= month.start_time][0]]
    res, (pre, post) = after_tax.run(upto, n500, bp.DEFAULT_INDEX, bp.DEFAULT_START.start_time, LIVE_RULE,
                                     fill_rule_from=rebalance_calendar.THROUGHOUT,   # the backtest's own fill day (S245)
                                     members_only_scoring_from=rebalance_calendar.THROUGHOUT,   # and field (audit D1)
                                     cfg=CFG, sector_map=_industries)   # industries capped as the page does
    eq = _curve(res)
    yrs = bp.calendar_years(eq)
    v, v_tax, iyrs = after_tax.index_after_tax(n500, eq.index[0], eq.index[-1])
    out["after_tax"] = {
        "rule": _r(after_tax.cagr(after_tax.CAPITAL, post["after_liquidation"], yrs) / 100),
        "nifty_500": _r(after_tax.cagr(after_tax.CAPITAL, v_tax, iyrs) / 100),
        # The replay before tax, against the backtest's own figure (REPLAY_GAP_*_PTS).
        "replay_before_tax": _r(after_tax.cagr(after_tax.CAPITAL, pre["value"], yrs) / 100),
        "rates": after_tax.RATES,
    }
    gap = abs(out["after_tax"]["replay_before_tax"] - out["rows"]["as_tested"]) * 100
    out["after_tax"]["replay_gap_pts"] = round(gap, 2)
    print("after tax", out["after_tax"], flush=True)
    if base is not None:
        out["check"] = {"as_tested_total": _r(float(base.iloc[-1] / base.iloc[0] - 1))}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--long", help="nse_long_close.parquet (default: the app's loader, R2 then the release)")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    if a.long:
        close = pd.read_parquet(a.long)
        if "date" in close.columns:
            close = close.set_index("date")
    else:
        from src.loaders import nse_long
        loaded = nse_long.load(with_value=False)
        if loaded is None:
            raise SystemExit("The long NSE file could not be read; the stored reference is kept.")
        close = loaded[0]
    out = build(close)
    gap = out["after_tax"]["replay_gap_pts"]
    if gap > REPLAY_GAP_STOP_PTS:
        raise SystemExit(f"The tax replay is {gap} pts a year off the backtest (limit {REPLAY_GAP_STOP_PTS}); not written.")
    if gap > REPLAY_GAP_WARN_PTS:
        print(f"::warning::The tax replay is {gap} pts a year off the backtest (above {REPLAY_GAP_WARN_PTS}); "
              "written, but the replay may not price the same book.")
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
