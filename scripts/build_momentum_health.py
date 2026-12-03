#!/usr/bin/env python3
"""Rebuild data/momentum_health.csv: momentum's monthly spread from our ranking (S91).

    python scripts/build_momentum_health.py [--check-against IIMA_MONTHLY.csv]

Each month-end the Nifty 500's point-in-time members (src/engine/index_universe)
are ranked by the site's composite score on NSE's long adjusted closes
(src/loaders/nse_long); the next month's top-fifth minus bottom-fifth return
is that month's spread (src/engine/momentum_health.py). Runs monthly
(.github/workflows/momentum_health.yml). Refuses to write (exit 1) when:
  fewer than 24 months, the newest month older than two months, a month with
  fewer than 100 stocks scored, or a spread that is not a number. Each system's
  file (momentum_health_{750,1000,nano}.csv) is held back on the same guards bar
  the 24 months, without failing the run.
--check-against prints the correlation with IIMA's WML factor (the
independent check in docs/MOMENTUM_HEALTH.md).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data" / "momentum_health.csv"
# The newest month-end's qualified share, which needs no next month
# (audit U-M8): the spreads can only carry a month once its return
# is in, so the card read September on a 9 Nov page.
LATEST = ROOT / "data" / "momentum_health_latest.json"
INDEX_KEY = "nifty_500"


def _long_close() -> pd.DataFrame | None:
    """NSE's long adjusted closes, or None when the file cannot be read."""
    from src.loaders import nse_long

    loaded = nse_long.load(with_value=False)
    return None if loaded is None else loaded[0]


def build_latest(close: pd.DataFrame | None = None) -> dict | None:
    """The newest month-end's qualified share, for the card's headline."""
    from src.engine import index_universe as iu
    from src.engine.momentum_health import latest_qualified

    if close is None:
        close = _long_close()
    if close is None:
        return None
    membership = iu.index_history(INDEX_KEY)
    cols = sorted(iu.ever_members(membership) & set(close.columns))
    return latest_qualified(close[cols].astype("float64"), membership,
                            first_month=iu.first_month(membership))


PORTFOLIO_COLUMNS = ("portfolio", "nifty500")


def keep_previous_portfolio(sp: pd.DataFrame, previous: Path = OUT) -> pd.DataFrame:
    """The spreads with the book's columns carried over from the file they replace, for the months it holds.

    Used when portfolio_months fails: the file used to be rewritten without `portfolio` and `nifty500`, and the
    monthly job committed it (S264 C10-031). A month the old file lacks stays empty."""
    try:
        old = pd.read_csv(previous)
    except (OSError, ValueError):
        return sp
    have = [c for c in PORTFOLIO_COLUMNS if c in old.columns]
    if "month" not in old.columns or not have:
        return sp
    kept = sp.drop(columns=[c for c in have if c in sp.columns]).merge(old[["month", *have]], on="month", how="left")
    print(f"::warning::the book's columns kept from {previous.name} for "
          f"{int(kept[have[0]].notna().sum())} of {len(kept)} months")
    return kept


def build(close: pd.DataFrame | None = None) -> pd.DataFrame:
    from src.engine import index_universe as iu
    from src.engine.momentum_health import monthly_spreads

    if close is None:
        close = _long_close()
    if close is None:
        raise SystemExit("::error::NSE's long file could not be read")
    membership = iu.index_history(INDEX_KEY)
    cols = sorted(iu.ever_members(membership) & set(close.columns))
    sp = monthly_spreads(close[cols].astype("float64"), membership,
                         first_month=iu.first_month(membership))
    # Our strategy's own monthly returns beside the factor's (owner, 8 Nov 2026,
    # TODO S110): Dashboard evidence must hold for the book. A failure here
    # keeps the spreads and the previous file's two columns.
    try:
        from src.engine.portfolio_history import portfolio_months
        bench = pd.read_csv(ROOT / "data" / "benchmarks.csv", parse_dates=["date"]).set_index("date")["nifty500"]
        sp = sp.merge(portfolio_months(close, bench, INDEX_KEY), on="month", how="left")
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::portfolio months not rebuilt: {type(exc).__name__}: {exc}")
        sp = keep_previous_portfolio(sp, OUT)
    return sp


def nano_close(close: pd.DataFrame, screener: pd.DataFrame | None = None,
               former: pd.DataFrame | None = None) -> pd.DataFrame:
    """The long NSE file plus, for each Nano Cap member it lacks, Screener's close (the store the Nano record
    is priced on), then the stored prices of the names that left the list (S263 C-F7: the long file is built
    from index histories and held about three quarters of each Nano list, 323 of 426 on 30 Nov)."""
    from src.engine import index_universe as iu
    from src.engine import system_momentum as sm
    from src.engine.extra_universe import SYSTEM_NANO
    from src.loaders import former_members

    hist = sm.membership(SYSTEM_NANO)
    if not hist:
        return close
    if screener is None:
        import io

        from src.loaders import price_source
        body, where = price_source.fetch_screener_store_bytes()
        try:
            store = pd.read_parquet(io.BytesIO(body)) if body else None
        except Exception:  # noqa: BLE001  the tiles fall back to the long file alone
            store = None
        if store is not None and isinstance(store.columns, pd.MultiIndex):
            screener = store.xs("Close", axis=1, level=-1)
        else:
            print(f"::warning::Screener's store unavailable ({where}); Nano tiles on the long file alone")
    want = iu.ever_members(hist)
    out = close
    if screener is not None and len(screener):
        screener = screener.copy()
        screener.index = pd.DatetimeIndex(screener.index).normalize()
        screener = screener[~screener.index.duplicated(keep="last")].sort_index()
        add = [s for s in sorted(want - set(close.columns)) if s in screener.columns]
        if add:
            out = pd.concat([close, screener[add].reindex(close.index).astype("float64")], axis=1)
    out = former_members.with_former_members(out, hist, stored=former)
    print(f"nano: {len(want & set(out.columns))} of {len(want)} members priced "
          f"({len(want & set(close.columns))} from the long file)")
    return out


def build_systems(close: pd.DataFrame | None = None) -> dict[str, int]:
    """data/momentum_health_{750,1000,nano}.csv from each system's own members; {system: months}."""
    from src.engine import system_momentum as sm

    if close is None:
        close = _long_close()
    if close is None:
        raise SystemExit("::error::NSE's long file could not be read")
    out = {}
    from src.engine.extra_universe import SYSTEM_NANO
    for system in sm.SYSTEMS:
        sp = sm.build(system, nano_close(close) if system == SYSTEM_NANO else close)
        out[system] = len(sp)
        if not len(sp):
            print(f"{system}: no finished month yet; nothing written")
            continue
        if not np.isfinite(sp[["top", "ew"]].to_numpy(dtype=float)).all():
            print(f"::error::{system}: a month's return is not a number; not written")
            continue
        # The Nifty 500's guards bar the 24 months, which a young system does not have yet (S264 C10-031: these
        # files had the number check alone).
        bad = problems(sp, pd.Timestamp.today(), min_months=1)
        if bad:
            print(f"::error::{system}: {'; '.join(bad)}; not written")
            continue
        sp = sp.copy()
        sp["date"] = pd.to_datetime(sp["date"]).dt.strftime("%Y-%m-%d")
        cols = [c for c in ["month", "date", "top", "bottom", "spread", "n", "qualified", "ew"] if c in sp.columns]
        sp[cols].round({"top": 4, "bottom": 4, "spread": 4, "qualified": 4, "ew": 4}).to_csv(sm.path(system), index=False)
        print(f"{system}: {len(sp)} months {sp['month'].iloc[0]}..{sp['month'].iloc[-1]} -> {sm.path(system)}")
    return out


def problems(sp: pd.DataFrame, today: pd.Timestamp, min_months: int = 24) -> list[str]:
    out = []
    if len(sp) < min_months:
        out.append(f"only {len(sp)} months")
        return out
    newest = pd.Period(sp["month"].iloc[-1], freq="M")
    if (pd.Period(today, freq="M") - newest).n > 2:
        out.append(f"newest month {newest} is more than two months old")
    if (sp["n"] < 100).any():
        out.append("a month has fewer than 100 stocks scored")
    if not np.isfinite(sp["spread"].to_numpy(dtype=float)).all():
        out.append("a spread is not a number")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check-against", help="IIMA's monthly four-factor CSV")
    args = ap.parse_args()
    # Read once and passed down: it was loaded three times (S264 C10-031).
    close = _long_close()
    if close is None:
        raise SystemExit("::error::NSE's long file could not be read")
    sp = build(close)
    bad = problems(sp, pd.Timestamp.today())
    for b in bad:
        print(f"::error::{b}")
    if bad:
        return 1
    if args.check_against:
        iima = pd.read_csv(args.check_against)
        m = sp.merge(iima.rename(columns={"Date": "month"})[["month", "WML"]], on="month")
        r12 = m[["spread", "WML"]].rolling(12).sum().dropna()
        print(f"IIMA WML: {len(m)} months {m['month'].iloc[0]}..{m['month'].iloc[-1]}, "
              f"correlation {m['spread'].corr(m['WML']):.3f} monthly, {r12['spread'].corr(r12['WML']):.3f} "
              f"over 12 months, same sign {(np.sign(m['spread']) == np.sign(m['WML'])).mean():.0%}")
    out = sp.copy()
    out["date"] = pd.to_datetime(out["date"]).dt.strftime("%Y-%m-%d")
    out.round({"top": 4, "bottom": 4, "spread": 4, "qualified": 4, "portfolio": 4, "nifty500": 4, "ew": 4}).to_csv(OUT, index=False)
    print(f"{len(out)} months {out['month'].iloc[0]}..{out['month'].iloc[-1]} -> {OUT}")
    # Each system's own record (S217; owner, 23 Nov 2026), written separately so a failure here cannot
    # cost the Nifty 500's. A system without a month yet (the 1000 until its first month closes) writes
    # no file, and its tiles say the record is being collected.
    try:
        build_systems(close)
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::system records not written: {type(exc).__name__}: {exc}")
    # Written separately, so a failure here cannot cost the spreads.
    try:
        latest = build_latest(close)
        if latest:
            LATEST.write_text(json.dumps(latest, indent=1) + "\n", encoding="utf-8")
            print(f"latest qualified {latest['qualified']:.1%} at {latest['date']} -> {LATEST}")
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::latest qualified share not written: {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
