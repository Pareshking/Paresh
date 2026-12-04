"""S264's page-wording findings, decided by rule on 4 Dec 2026 (owner, 4 Dec: "Unless you feel it's my mistake,
don't ask"): C06-028's missing FFill, C08-043 the foreign-buying row and a failed test's reason, C08-052 one sentence
for the statutory costs, C08-056 one word at a high and the value table's cap said."""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from src.engine import signal_tests as sgt
from src.ui import formats as fmt
from src.ui import screener_table

ROOT = Path(__file__).resolve().parents[1]


# ── C08-043 (b): a failed test says why, by the rule that failed it ────────────────────────────────────────────

@pytest.mark.parametrize("test, why", [
    ({"claim": "stronger", "halves": [0.7, -0.6]}, "the halves disagree"),
    ({"claim": "weaker", "halves": [3.37, -1.73]}, "the halves disagree"),             # the 52W rebound, Nov 2026
    ({"claim": "weaker", "halves": [1.2, 0.4]}, "both halves point the other way"),   # read "under the bar" before
    ({"claim": "stronger", "halves": [-0.2, -0.9]}, "both halves point the other way"),
    ({"claim": "stronger", "halves": [0.4, math.nan]}, "a half of the record has no months on or none off"),
    ({"claim": "stronger", "halves": [0.4, None]}, "a half of the record has no months on or none off"),
    ({"claim": "stronger", "halves": [0.4, 0.3]}, "under the 1-point bar"),
    ({"claim": "weaker", "halves": [-0.4, -0.3]}, "under the 1-point bar"),
    ({"halves": [0.4, 0.3]}, "under the 1-point bar"),                                 # no claim stored: "stronger"
])
def test_a_failed_test_names_the_rule_it_failed(test, why):
    assert sgt.fail_reason(test) == why


def test_every_stored_failure_reads_a_reason_its_numbers_support():
    import json
    tests = json.loads((ROOT / "data/signal_tests.json").read_text())["tests"]
    for t in tests.values():
        if not t["passed"]:
            assert sgt.fail_reason(t) in {"the halves disagree", "both halves point the other way",
                                          "a half of the record has no months on or none off", "under the 1-point bar"}


def test_the_dashboard_reads_the_reason_from_signal_tests():
    src = (ROOT / "src/ui/views/dashboard_home_view.py").read_text(encoding="utf-8")
    assert "sgt.fail_reason(t)" in src and '"the halves disagree" if' not in src


# ── C08-043 (a): the foreign-buying row says what turns it on ──────────────────────────────────────────────────

def test_the_foreign_buying_label_names_the_month_so_far():
    src = (ROOT / "src/ui/views/dashboard_home_view.py").read_text(encoding="utf-8")
    assert '"FPI net, last 20 sessions, ₹ thousand Cr · month so far in the top quarter of months: on"' in src
    assert "flows.mtd >= cut" in src   # the state the label now names


# ── C08-056 (a): one word at a high, the Screener's ───────────────────────────────────────────────────────────

@pytest.mark.parametrize("v, said", [(0.0, "New high"), (0.3, "New high"), (-0.04, "0.0%"), (-0.05, "−0.1%"),
                                     (-3.24, "−3.2%"), (-12.35, "−12.4%"), (None, "–"), (math.nan, "–")])
def test_from_high(v, said):
    assert fmt.from_high(v) == said


@pytest.mark.parametrize("page", ["src/ui/views/indices_view.py", "src/ui/views/sector_view.py",
                                  "src/ui/views/actions_page.py", "src/ui/screener_table.py"])
def test_every_page_says_new_high_through_one_rule(page):
    src = (ROOT / page).read_text(encoding="utf-8")
    assert "_fmt.from_high(" in src
    assert '"at high"' not in src and '"at the high"' not in src


# ── C08-056 (b): the value table says it holds ten years ─────────────────────────────────────────────────────

def test_the_value_table_says_its_cap():
    from src.ui.views import indices_view as iv
    src = (ROOT / "src/ui/views/indices_view.py").read_text(encoding="utf-8")
    assert iv.VALUE_TABLE_WEEKS == 520
    assert "[:VALUE_TABLE_WEEKS]" in src and "[:520]" not in src
    assert 'f"The table lists the latest {VALUE_TABLE_WEEKS} weeks, ten years; the chart has every week."' in src


# ── C08-052: one sentence for the statutory costs on both pages ───────────────────────────────────────────────

def test_the_guide_and_the_backtest_name_the_same_statutory_charges():
    from src.ui.views import guide_view as gv
    body = gv._body()
    assert f"{fmt.STATUTORY_CHARGES} take about 22 bps of it;" in body
    bt = (ROOT / "src/ui/views/backtest_view.py").read_text(encoding="utf-8")
    assert "{_fmt.STATUTORY_CHARGES}" in bt and "(S123)" not in bt
    assert "exchange and SEBI fees" in fmt.STATUTORY_CHARGES and "stamp duty (0.015% on the buy)" in fmt.STATUTORY_CHARGES


def test_about_22_bps_holds_with_every_statutory_part():
    """zerodha.com/charges, read 4 Dec 2026: STT 0.1% each side, stamp 0.015% on the buy, NSE 0.00307% a side,
    SEBI ₹10 a crore, GST 18% of the exchange and SEBI fees (no brokerage on delivery)."""
    from src.core.config import STATUTORY_COST_BPS
    stt, stamp, nse, sebi = 2 * 10.0, 1.5, 2 * 0.307, 2 * 0.01
    total = stt + stamp + nse + sebi + 0.18 * (nse + sebi)
    assert round(total) == STATUTORY_COST_BPS == 22


# ── C06-028: a missing FFill is not a clean 0.0% ─────────────────────────────────────────────────────────────

def _ffill_cell(value) -> str:
    row = {"Symbol": "AAA", "FFill %": value}
    return screener_table._row_html(row, [("ffill", "FFill %", None)], {})


def test_a_missing_ffill_reads_a_dash_with_no_sort_value():
    assert '<td class="n muted" data-v="">–</td>' in _ffill_cell(None)


def test_a_measured_ffill_reads_one_decimal_half_up():
    assert '<td class="n" data-v="2.25">2.3%</td>' in _ffill_cell(2.25)
    assert '<td class="n" data-v="0.0">0.0%</td>' in _ffill_cell(0.0)
