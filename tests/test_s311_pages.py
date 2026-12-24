"""S311, the audit's leftovers on the pages: a record's date carries its year once the page is in another one, the
Screener's search offers NSE's indices only, and a stale ranking version is not set beside this one (tested in
test_s264_figures_agree.py)."""
from __future__ import annotations

import dataclasses
import re

import numpy as np
import pandas as pd
import pytest

from src.ui.views import portfolio_page as pp


def _p(end: str):
    """A Portfolio page over a year with a fall from 27 Feb to 30 Mar 2026, recovered in the summer."""
    days = pd.bdate_range("2026-01-01", end)
    path = np.interp(days.asi8, pd.to_datetime(["2026-01-01", "2026-02-27", "2026-03-30", "2026-08-31", "2026-12-15",
                                                "2027-03-01"]).asi8, [100, 120, 90, 125, 140, 138.0])
    eq = pd.Series(path, index=days)
    trades = pd.DataFrame({"Symbol": ["W1", "L1", "O1"], "Status": ["Closed", "Closed", "Open"],
                           "Return %": [0.20, -0.10, 0.05], "Holding (Days)": [90, 30, 5],
                           "Reason for Exit": ["Rank Dropped", "Trend Breakdown", ""], "Entry Weight %": [5.0] * 3,
                           "Entry Date": ["2026-01-01", "2025-12-31", "2026-12-31"],
                           "Exit Date": ["2026-03-02", "2026-01-30", ""]})
    ends = eq.groupby(eq.index.to_period("M")).last()
    grid = pd.DataFrame({"Period": ends.index.astype(str), "Benchmark": 0.01,
                         "Strategy Net": (ends / ends.shift(1).fillna(100.0) - 1).to_numpy()})
    blank = {f.name: None for f in dataclasses.fields(pp.Page)}
    blank.update(as_of=days[-1], equity=eq, market=eq * 0.9 + 10, mom=eq * 0.95 + 5, history={"trades": trades, "monthly_grid": grid}, cfg={},
                 indices={}, table=trades.iloc[:0], capital=1e7, system="750")
    return pp.Page(**blank)


def _text(parts) -> str:
    return re.sub(r"<[^>]+>", " ", " ".join(str(x) for x in parts))


def test_the_date_helpers():
    assert pp.dshort("2026-03-05") == "5 Mar" == pp.dshort("2026-03-05", "2026-12-31")
    assert pp.dshort("2026-03-05", "2027-01-01") == "5 Mar ’26"
    assert pp.dspan("2026-02-27", "2026-03-30", "2026-12-31") == "27 Feb → 30 Mar"
    assert pp.dspan("2026-02-27", "2026-03-30", "2027-01-01") == "27 Feb → 30 Mar ’26"        # the year once
    assert pp.dspan("2026-12-15", "2027-01-08", "2027-02-01") == "15 Dec ’26 → 8 Jan"
    assert pp.dspan("2025-12-31", "2026-01-30", "2027-02-01") == "31 Dec ’25 → 30 Jan ’26"


@pytest.mark.parametrize("end, year", [("2026-12-31", ""), ("2027-01-29", " ’26")])
def test_a_drawdown_of_last_year_says_so(end, year):
    """From 1 Jan 2027 Portfolio's "Max DD 27 Feb → 30 Mar" read as this year's; in 2026 nothing changes."""
    text = _text(pp.section_equity(_p(end)))
    assert f"27 Feb → 30 Mar{year}, recovered" in text, text[:1500]
    assert re.search(rf"recovered \d+ [A-Z][a-z]{{2}}{year}(?! ’)", text)
    assert ("March 2026" in text) is bool(year) and "March" in text        # the worst month-end
    assert f"₹100 on 1 Jan{year}, daily" in text


def test_the_day_by_day_tile_says_which_year_it_counts_from():
    assert re.search(r"Since \d+ Jan(?! ’)", _text(pp.day_section(_p("2026-12-31"))))
    assert re.search(r"Since \d+ Jan ’26", _text(pp.day_section(_p("2027-01-29"))))


def test_two_januaries_under_one_axis_carry_their_year():
    assert pp.month_bars_spec(_p("2026-12-31"))["labels"][:2] == ["Jan", "Feb"]
    labels = pp.month_bars_spec(_p("2027-01-29"))["labels"]
    assert labels[0] == "Jan ’26" and labels[-1] == "Jan ’27" and len(set(labels)) == len(labels)


def test_the_reconstructed_month_and_the_common_start_say_last_year():
    from src.engine.systems import SYSTEM_1000
    mem = {"indices": {"nifty_1000": {"baseline": {"date": "2026-10-30"}}}}
    assert " November is reconstructed: its 30 Oct book" in pp.reconstructed_note(SYSTEM_1000, mem, near="2026-12-31")
    later = pp.reconstructed_note(SYSTEM_1000, mem, near="2027-01-04")
    assert " November 2026 is reconstructed: its 30 Oct ’26 book" in later and later.count("’26") == 2
    import inspect
    assert '("common", dshort(common.to_timestamp(), as_of)' in inspect.getsource(pp._systems)


def test_the_search_offers_nse_indices_not_the_systems_own_lists():
    """`NANO` and `NANO250` are the ranking's internal tags for the systems' own lists; the search printed them."""
    from src.ui.screener_table import _SYSTEM_TAGS
    from tests.test_adversarial_audit_2026_09 import _screener_probe
    at = _screener_probe()
    offered = {o.removesuffix(" · index") for o in at.selectbox(key="rank_search_predictive").options
               if o.endswith(" · index")}
    assert offered and not offered & _SYSTEM_TAGS
