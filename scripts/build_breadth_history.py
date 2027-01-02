#!/usr/bin/env python3
"""Breadth on the members of each date, and the Dashboard's signal tests (S150).

    python scripts/build_breadth_history.py

Writes
    data/breadth_history.csv   date, universe, above_200, above_50, net_new_highs, beat_share, beat_gap,
                               and for "total_market" the Market page's chart readings (CHART_FIELDS)
                               universe "total_market": the 750 ranked here, members of the day,
                               from NSE's first recorded list (29 Oct 2021); "nifty500": from 2010.
    data/signal_tests.json     src/engine/signal_tests.py's results.
    data/qualified_now.json    the share of the Nifty 500 passing the filters on the Dashboard's three
                               dates (today, a month and three months back): read by every system's
                               Dashboard, so the Nano Cap one (no Nifty 500 stock in its prices) shows
                               the same "Stocks that qualify" as the 750's (S193 A6).

Prices: the backtest's long NSE file (src/loaders/nse_long.py), which holds the
stocks that have since left the index. Run by the NSE long price file workflow
(nse_long_prices.yml) straight after it publishes the long file; that workflow
follows the daily sync's night run, so the membership record is updated by then.
Exit 0 with a warning when the long file is unreachable: the committed files are
kept. Exit 1, writing nothing, when Nifty Total Market's series is empty or a
universe has no membership timeline (S264 C10-023): the 750's readings are never
measured against the Nifty 500 instead, and a universe's rows are never dropped
from the file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine import market_questions as mq  # noqa: E402
from src.engine import signal_tests  # noqa: E402
from src.engine.index_universe import index_history  # noqa: E402
from src.engine.pit_breadth import member_mask  # noqa: E402
from src.loaders import nse_long  # noqa: E402

OUT = ROOT / "data" / "breadth_history.csv"
TESTS = ROOT / "data" / "signal_tests.json"
QUALIFIED = ROOT / "data" / "qualified_now.json"
FIELDS = ["date", "universe", "above_200", "above_50", "net_new_highs", "beat_share", "beat_gap"]
# The Market page's "Today's charts" on the members of each day (S263 C-F6), the 750 only: the share above
# each average the chart settings offer, and the new highs and lows for each window (counts and the stocks
# that could make one). The page draws these to their last date and today's members after it.
MA_PERIODS = ("10D", "20D", "50D", "100D", "200D")
HL_WINDOWS = (52, 126, 252)
CHART_FIELDS = [f"{t.lower()}_{p[:-1]}" for t in ("EMA", "SMA") for p in MA_PERIODS] + [
    f"hl{w}_{k}" for w in HL_WINDOWS for k in ("highs", "lows", "total")]
UNIVERSES = {"total_market": "nifty_total_market", "nifty500": "nifty_500"}
# Prices from two years before the start, so the EMAs and the 52W window are full.
WARMUP = pd.DateOffset(years=2)


def readings(close: pd.DataFrame, history: dict, bench: pd.Series) -> pd.DataFrame:
    start = pd.Timestamp(history["baseline"]["date"])
    px = close.loc[start - WARMUP:]
    mask = member_mask(history, px.index, px.columns)
    keep = mask.any(axis=0)
    px, mask = px.loc[:, keep], mask.loc[:, keep]
    out = pd.DataFrame({"above_200": mq._share_above_ema(px, 200, mask),
                        "above_50": mq._share_above_ema(px, 50, mask),
                        "net_new_highs": mq._net_new_highs(px, members=mask)})
    out = out.loc[start:].dropna(how="all")
    # Every session, so the page can read a month and a year back on any date.
    beat = [mq._beat_index_12m(px, bench, t, mask) for t in out.index]
    out["beat_share"] = [b[0] for b in beat]
    out["beat_gap"] = [b[1] for b in beat]
    return out


def chart_readings(close: pd.DataFrame, history: dict) -> pd.DataFrame:
    """CHART_FIELDS by session, counted on the members of each day, by the page's own measures
    (src/engine/breadth.py), from the timeline's first date."""
    from src.engine.breadth import compute_hl_timeseries, compute_ma_breadth
    start = pd.Timestamp(history["baseline"]["date"])
    px = close.loc[start - WARMUP:]
    mask = member_mask(history, px.index, px.columns)
    keep = mask.any(axis=0)
    px, mask = px.loc[:, keep], mask.loc[:, keep]
    n = len(px)
    out = {}
    for t in ("EMA", "SMA"):
        b = compute_ma_breadth(f"build-{t}", px, MA_PERIODS, lookback=n, ma_type=t, _members=mask)
        for p in MA_PERIODS:
            out[f"{t.lower()}_{p[:-1]}"] = b[p]
    for w in HL_WINDOWS:
        h = compute_hl_timeseries(f"build-{w}", px, window=w, lookback=n, _members=mask)
        out[f"hl{w}_highs"], out[f"hl{w}_lows"], out[f"hl{w}_total"] = h["New Highs"], h["New Lows"], h["Total Stocks"]
    return pd.DataFrame(out).loc[start:]


def qualified(close: pd.DataFrame, history: dict) -> dict:
    """{session: share} on the Dashboard's three dates for the last session, by the monthly job's
    rule (`momentum_health.qualified_on`) and the rank trail's dates (`dashboard_insights`)."""
    from src.engine import index_universe as iu
    from src.engine.dashboard_insights import on_or_before, trail_dates
    from src.engine.momentum_health import qualified_on
    if not history or close.empty:
        return {}
    cols = sorted(iu.ever_members(history) & set(close.columns))
    days = [on_or_before(close.index, d) for d in trail_dates(close.index[-1]).values()]
    return qualified_on(close[cols].astype("float64"), [d for d in days if d is not None], history)


def write_qualified(close: pd.DataFrame, history: dict) -> None:
    q = qualified(close, history)
    if len(q) != 3:
        print(f"::warning::Nifty 500 qualified share on {len(q)} of 3 dates; {QUALIFIED.name} kept.")
        return
    QUALIFIED.write_text(json.dumps({"as_of": f"{close.index[-1]:%Y-%m-%d}",
                                     "nifty500": {f"{d:%Y-%m-%d}": round(v, 4) for d, v in sorted(q.items())}},
                                    indent=1) + "\n")
    print(f"{QUALIFIED.name}: " + ", ".join(f"{d:%d %b} {v:.0%}" for d, v in sorted(q.items())))


def main() -> int:
    got = nse_long.load(with_value=False)
    if got is None:
        # Not 0: on 2 Jan 2027 the run said "breadth unchanged" and nobody was told it had not been counted (S426).
        print("::error::The long NSE file is unreachable; breadth_history.csv and signal_tests.json kept.")
        return 1
    close = got[0].sort_index()
    full = json.loads((ROOT / "data" / "membership_history.json").read_text())
    bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
    bench = pd.to_numeric(bench, errors="coerce").dropna()
    # The 750's "ahead of the market" readings against Nifty Total Market (owner, 21 Nov 2026); they start a year
    # after its first session (Nov 2022). The Nifty 500 universe keeps the Nifty 500 (the signal tests, from 2010).
    from src.loaders.total_market import total_market
    benches = {"total_market": total_market(), "nifty500": bench}
    histories = {name: index_history(key, full) for name, key in UNIVERSES.items()}
    labels = {"total_market": "Nifty Total Market's closes (nse_total_market.csv, benchmark_indices.csv)",
              "nifty500": "the Nifty 500's closes (benchmarks.csv)"}
    missing = [f"{labels[name]} are empty" for name, b in benches.items() if not len(b)]
    missing += [f"no membership timeline for {UNIVERSES[name]}" for name, h in histories.items() if not h]
    if missing:
        print(f"::error::Breadth not built: {'; '.join(missing)}. "
              f"{OUT.name}, {TESTS.name} and {QUALIFIED.name} kept as committed.")
        return 1
    parts = {}
    for name, h in histories.items():
        r = readings(close, h, benches[name])
        if name == "total_market":
            r = r.join(chart_readings(close, h), how="left")
        parts[name] = r
        print(f"{name}: {len(r)} sessions, {r.index[0]:%d %b %Y} to {r.index[-1]:%d %b %Y}")
    rows = pd.concat([p.assign(universe=k).rename_axis("date").reset_index() for k, p in parts.items()])
    rows.reindex(columns=FIELDS + CHART_FIELDS).to_csv(OUT, index=False, float_format="%.2f", date_format="%Y-%m-%d")

    write_qualified(close, index_history("nifty_500", full))

    spreads = pd.read_csv(ROOT / "data" / "momentum_health.csv")
    fpi = pd.read_csv(ROOT / "data" / "nsdl_fpi_daily.csv", parse_dates=["date"]).set_index("date")["equity_net"]
    through = pd.Period(str(spreads["month"].iloc[-1]), "M")   # the last completed month
    res = signal_tests.all_tests(spreads, bench, pd.to_numeric(fpi, errors="coerce").dropna(),
                                 parts.get("nifty500"), through)
    TESTS.write_text(json.dumps(res, indent=1) + "\n")
    for t in res["tests"].values():
        print(f"{t['name']}: on {t['on']:+.2f} off {t['off']:+.2f} n {t['n_on']}/{t['n']} "
              f"halves {t['halves']} {'PASS' if t['passed'] else 'not confirmed'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
