"""The ranking and the record keep the price rules of 31 December 2026 while the long file has the newest (S342, parts 3 and 6)."""
import json
import re
from pathlib import Path

import pandas as pd
import pytest

from src.loaders import nse_adjusted as na
from src.loaders import nse_prices as npx
from src.loaders import price_rules
from src.loaders.nse_bundle import classify_purpose

ROOT = Path(__file__).resolve().parents[1]
ASKS = re.compile(r"price_rules\.(?:use_newest|newest_rules)\(")
# The programs that build the long file or judge it. A file added here must not rank, freeze or write what either reads.
MAY_ASK = {"scripts/build_nse_long_prices.py", "scripts/nse_history_audit.py", "scripts/audit_raw_bars.py"}


def _frame(prices):
    return pd.DataFrame({"AAA": [float(p) for p in prices]}, index=pd.bdate_range("2026-01-05", periods=len(prices)))


def _acts(close, *rows):
    return pd.DataFrame([{"symbol": "AAA", "ex_date": close.index[i], "purpose": p, "face_value": 10.0, **classify_purpose(p)} for i, p in rows])


def _step(prices, day, purpose):
    close = _frame(prices)
    out, _ = npx.adjusted_close(close, _acts(close, (day, purpose)), ["AAA"])
    return [round(float(x), 2) for x in out["AAA"]]


def test_only_the_long_files_programs_ask_for_the_newest_rules():
    asks = {p.relative_to(ROOT).as_posix() for folder in ("src", "scripts", "nse_index_rebuild") for p in (ROOT / folder).rglob("*.py")
            if p.name != "price_rules.py" and ASKS.search(p.read_text(encoding="utf-8"))}
    asks |= {p.name for p in ROOT.glob("*.py") if ASKS.search(p.read_text(encoding="utf-8"))}
    assert asks == MAY_ASK
    assert price_rules.newest() is False


@pytest.mark.parametrize("prices,day,purpose", [
    ([880, 880, 96, 91.2, 86.65, 82.3, 84], 2, "Demerger"),                       # the days locked at the limit stay a fall
    ([300, 300, 12, 12.5, 12.4], 2, "Demerger"),                                  # a demerger that keeps 4%
    ([640, 647.55, 606.35, 588.45], 2, "Scheme Of Arrangement - Bonus Ncrps 7:1"),      # a bonus of preference shares
    ([100, 100, 82, 83], 2, "RGHTS 1:1 @PRM RS 50/-"),                            # NSE's short words
    ([400, 400, 300, 301], 2, "De-Merger")])
def test_the_ranking_reads_an_action_as_it_did_in_december(prices, day, purpose):
    old = _step(prices, day, purpose)
    with price_rules.newest_rules():
        new = _step(prices, day, purpose)
    assert old != new and old[-1] == new[-1] == prices[-1]
    assert _step(prices, day, purpose) == old                                     # no factor is kept from the other set
    if "Ncrps" in purpose or purpose in ("De-Merger",) or "RGHTS" in purpose:
        assert old == [round(float(p), 2) for p in prices]                        # left in the price


def test_the_kinds_and_the_factors_are_not_kept_across_the_two_sets():
    assert classify_purpose("De-Merger")["kind"] == "other" and classify_purpose("Demerger")["kind"] == "demerger"
    with price_rules.newest_rules():
        assert classify_purpose("De-Merger")["kind"] == "demerger" and "bonus_preference" in set(na.basis_actions(
            pd.DataFrame({"kind": ["bonus_preference"]}))["kind"])
    assert na.basis_actions(pd.DataFrame({"kind": ["bonus_preference"]})).empty


def test_a_correction_that_waits_is_read_by_the_long_file_alone():
    close = _frame([100, 100, 102])
    notes = {"corrections": [{"symbol": "AAA", "before": str(close.index[2].date()), "factor": 0.5, "long_file_only": "why"}]}
    none = pd.DataFrame(columns=["symbol", "ex_date", "purpose", "kind", "price_factor"])
    assert npx.adjusted_close(close, none, ["AAA"], notes=notes)[0]["AAA"].tolist() == [100, 100, 102]
    with price_rules.newest_rules():
        assert npx.adjusted_close(close, none, ["AAA"], notes=notes)[0]["AAA"].tolist() == [50, 50, 102]


def test_every_correction_in_the_rankings_years_was_there_in_december_or_waits():
    """The two-year closes begin on 30 Sep 2024: a correction before it has no close to move there."""
    noted = json.loads((ROOT / "data" / "nse_prices" / "notes.json").read_text(encoding="utf-8"))["corrections"]
    there = {("SHRIRAMFIN", "2025-01-10"), ("CCAVENUE", "2025-06-26"), ("UTKARSHBNK", "2025-10-14"), ("DHANBANK", "2024-12-27"),
             ("JSLL", "2025-06-12"), ("KESORAMIND", "2025-03-10"), ("SHILCTECH", "2025-06-06")}
    now = {(c["symbol"], c["before"]) for c in noted if c["before"] > "2024-09-30" and not c.get("long_file_only")}
    assert now == there
    assert [c["symbol"] for c in noted if c.get("long_file_only")] == ["GENUSPOWER"]
