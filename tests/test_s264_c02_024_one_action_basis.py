"""S264 C02-024: the two-year NSE store is adjusted for the same corporate actions as the long file.

`scripts/sync_nse_prices.keep_actions` kept only splits, bonuses, consolidations, demergers and rights in
data/nse_prices/actions.parquet, so the two-year closes (the app's "NSE for what Screener lacks", the record's basis
frame) left a scheme NSE filed for a demerger and a dividend of 10% or more in the price, while the long file took
them out (owner, 3 Oct 2026). One list, `nse_adjusted.BASIS_KINDS`, now names the kinds, and `adjusted_close` reads
only those, whoever calls it. Measured 4 Dec 2026 on the two-year closes to 3 Dec against the long file to 2 Dec:
five names differ by more than 0.5%, each at one step (FMGOETZE 4 Sep 2026, JAGRAN 5 Jun 2026, PTC 10 Aug 2026,
CCAVENUE and INFIBEAM 26 Jun 2025); the store takes the new rows at the next sync's action refresh.
"""
from __future__ import annotations

import importlib
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import src.engine.pipeline  # noqa: F401  (import order, as the script does)
from src.loaders import nse_adjusted as na
from src.loaders import nse_bundle as nb
from src.loaders import nse_prices as npx

sync = importlib.import_module("scripts.sync_nse_prices")
ROOT = Path(__file__).resolve().parents[1]


def _acts(rows: list[dict]) -> pd.DataFrame:
    a = pd.DataFrame(rows)
    a["ex_date"] = pd.to_datetime(a["ex_date"])
    parsed = pd.DataFrame([nb.classify_purpose(p) for p in a["purpose"]], index=a.index)
    a[["kind", "price_factor"]] = parsed[["kind", "price_factor"]]
    return a


def test_one_list_names_every_kind_the_basis_reads():
    assert na.BASIS_KINDS == ("split", "bonus", "consolidation", "demerger", "scheme", "rights", "dividend", "bonus_preference")


def test_the_store_keeps_schemes_and_dividends():
    acts = _acts([
        {"symbol": "FMGOETZE", "series": "EQ", "ex_date": "2026-09-04", "purpose": "INTDVSPDVRS 7.50 & 86.50"},
        {"symbol": "GRASIM", "series": "EQ", "ex_date": "2017-05-01", "purpose": "Scheme Of Arrangement"},
        {"symbol": "FMGOETZE", "series": "EQ", "ex_date": "2026-08-01", "purpose": "Annual General Meeting"},
    ])
    kept = sync.keep_actions(acts, {"FMGOETZE", "GRASIM"}, today_fv={})
    assert sorted(kept["kind"]) == ["dividend", "scheme"], "an AGM moves no price and is not kept"


def test_the_two_year_store_takes_out_a_large_dividend_as_the_long_file_does():
    # FMGOETZE, 4 Sep 2026: Rs 7.50 interim and Rs 86.50 special; NSE 613.70 to 501.45 (docs/DATA_CORRECTNESS.md,
    # S213). The long file's factor is 501.45 / (501.45 + 94) = 0.8421.
    days = pd.bdate_range("2026-09-01", "2026-09-08")
    close = pd.DataFrame({"FMGOETZE": [613.70] * 3 + [501.45] * (len(days) - 3)}, index=days)
    acts = _acts([{"symbol": "FMGOETZE", "series": "EQ", "ex_date": "2026-09-04",
                   "purpose": "INTDVSPDVRS 7.50 & 86.50"}])
    kept = sync.keep_actions(acts, {"FMGOETZE"}, today_fv={})
    adj, _ = npx.adjusted_close(close, kept, ["FMGOETZE"])
    assert float(adj["FMGOETZE"].iloc[0]) == pytest.approx(613.70 * 501.45 / 595.45, rel=1e-5)
    assert float(adj["FMGOETZE"].iloc[-1]) == pytest.approx(501.45, rel=1e-6)
    # Every caller gets that basis: the full list as read (the long file's call) gives the same closes.
    every, _ = npx.adjusted_close(close, acts, ["FMGOETZE"])
    pd.testing.assert_frame_equal(adj, every)


def test_a_kind_outside_the_basis_never_moves_a_price():
    days = pd.bdate_range("2026-09-01", "2026-09-08")
    close = pd.DataFrame({"X": [100.0] * 3 + [60.0] * (len(days) - 3)}, index=days)
    other = pd.DataFrame([{"symbol": "X", "series": "EQ", "kind": "other", "ex_date": days[3],
                           "purpose": "Bonus 1:1", "price_factor": 0.5, "face_value": np.nan}])
    adj, rep = npx.adjusted_close(close, other, ["X"])
    assert rep["corporate_action_steps"] == 0
    assert float(adj["X"].iloc[0]) == pytest.approx(100.0)


def test_no_caller_keeps_its_own_list_of_kinds():
    pattern = re.compile(r"ACTION_KINDS\s*\+\s*\(")
    hits = [str(p.relative_to(ROOT)) for d in ("src", "scripts") for p in (ROOT / d).rglob("*.py")
            if p.name != "nse_adjusted.py" and pattern.search(p.read_text(encoding="utf-8"))]
    assert hits == []
