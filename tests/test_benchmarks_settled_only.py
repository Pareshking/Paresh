"""A Screener row is a benchmark close only once its session has settled (S251, 1 Dec 2026)."""
import importlib.util
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.core.market_time import INDIA_TZ

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("build_benchmarks", ROOT / "scripts" / "build_benchmarks.py")
bb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bb)


def _frame():
    # 1 Dec 2026: the daily sync's 07:30 IST slot ran at 11:28 IST and stored Screener's moving price.
    return pd.DataFrame({"nifty500": [24389.80, 24245.00], "nifty50": [26150.55, 25898.60], "source": ["nse", "screener"]},
                        index=pd.DatetimeIndex(["2026-11-30", "2026-12-01"]))


def test_a_moving_price_is_not_stored_as_the_close():
    kept = bb.settled_only(_frame(), now=datetime(2026, 12, 1, 11, 28, tzinfo=INDIA_TZ))
    assert list(kept.index.date.astype(str)) == ["2026-11-30"]


def test_once_settled_a_screener_row_stays():
    kept = bb.settled_only(_frame(), now=datetime(2026, 12, 1, 16, 30, tzinfo=INDIA_TZ))
    assert len(kept) == 2
    later = bb.settled_only(_frame(), now=datetime(2026, 12, 2, 9, 0, tzinfo=INDIA_TZ))
    assert len(later) == 2


def test_an_nse_row_for_today_is_kept_and_empty_is_empty():
    f = _frame()
    f.loc[pd.Timestamp("2026-12-01"), "source"] = "nse"
    assert len(bb.settled_only(f, now=datetime(2026, 12, 1, 11, 28, tzinfo=INDIA_TZ))) == 2
    assert bb.settled_only(f.iloc[0:0]).empty
