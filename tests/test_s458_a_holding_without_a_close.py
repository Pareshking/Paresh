"""S458: the plan of a check day names every share of the book, also one without a close that day.

Rehearsed for 28 January 2027: a smaller company held, with no close on the day of the check. ELCIDIN has had no price since 30 December, and one
stock without a price for weeks stops the "ranked on its last print" rule for the whole list, so the held share had no row in the ranking. Actions then
said "sells one and buys two, the other 18 are not touched": nineteen of twenty. The record sold it, as its filters read that day's close (S309 L4)."""
import numpy as np
import pandas as pd

from src.engine.exit_watch import SELL, UNKNOWN, assess
from src.engine.pipeline import carried_symbols
from src.ui import model_plan as mp

CHECK = pd.Timestamp("2027-01-28")
DAYS = pd.bdate_range("2027-01-04", CHECK)


def _row(sym, rank):
    return {"Symbol": sym, "Rank": rank, "% 50 EMA": 5.0, "% High": -2.0, "Above 50 EMA": True, "% 200 EMA": 9.0, "Above 200 EMA": True,
            "Near 52W High": True, "CMP": 100.0, "Industry": f"I{rank}", "Short History": "No", "Data Gap": ""}


def _prices():
    px = pd.DataFrame(100.0, index=DAYS, columns=["KEPT", "SHUT", "YOUNG", "NEW", "GONE", *(f"O{i}" for i in range(40))])
    px.loc[CHECK, "SHUT"] = np.nan
    px.loc[DAYS[1]:, "GONE"] = np.nan       # as ELCIDIN: its last price is weeks old, inside the month the coverage is measured on
    return px


def _plan(monkeypatch, off=()):
    import src.engine.backtester as bt
    monkeypatch.setattr(bt, "hold_cap_on", lambda *a: False)
    monkeypatch.setattr(mp, "off_list_sells", lambda symbols, system, check: {s: "off the list" for s in off})
    book = pd.DataFrame({"Symbol": ["KEPT", "SHUT", "YOUNG"], "Weight %": [33.0] * 3})
    return mp.model_plan(book, {}, pd.DataFrame([_row("KEPT", 1), _row("NEW", 2)]), _prices(), None, "nano", CHECK)


def test_one_stock_without_prices_for_weeks_takes_the_mark_from_the_others():
    """Why the ranking has no row at all: with GONE in the frame nothing is ranked on its last print; without it SHUT is."""
    px = _prices()
    assert carried_symbols(px) == [] and carried_symbols(px.drop(columns="GONE")) == ["SHUT"]


def test_a_held_share_without_a_close_is_sold_in_the_plan(monkeypatch):
    plan = _plan(monkeypatch)
    assert plan.sells == ["SHUT"] and plan.no_close == ["SHUT"] and plan.off_list == {}
    assert plan.holds == ["KEPT"] and plan.buys == ["NEW"]
    # YOUNG has a close and no row: it cannot be judged, and nothing is said of it, as before
    assert "YOUNG" not in [*plan.sells, *plan.buys, *plan.holds]


def test_a_share_off_its_list_keeps_that_reason(monkeypatch):
    plan = _plan(monkeypatch, off=("SHUT",))
    assert plan.sells == ["SHUT"] and plan.no_close == [] and plan.off_list == {"SHUT": "off the list"}


def test_the_assessment_says_why_and_the_new_actions_page_reads_it():
    from src.newlook.figures.actions import why_leaves
    rank = pd.DataFrame([_row("KEPT", 1)])
    a = assess(rank, ["KEPT", "SHUT", "YOUNG"], day=CHECK, no_close_of=["SHUT"]).set_index("Symbol")
    assert a.loc["SHUT", "status"] == SELL and a.loc["SHUT", "why"] == "without a close on 28 Jan, so the record cannot hold it"
    assert a.loc["YOUNG", "status"] == UNKNOWN
    assert why_leaves(a.loc["SHUT"], None, None) == "no close on the day of the check"


def test_every_page_with_a_plan_asks_for_it():
    import inspect

    from src.newlook.lib import systems
    from src.ui.views import actions_page, dashboard_home_view
    assert "no_close_of=getattr(plan, \"no_close\", ())" in inspect.getsource(actions_page.gather)
    assert "no_close_of=without_a_close(" in inspect.getsource(dashboard_home_view) and "no_close_of=without_a_close(" in inspect.getsource(systems)


def test_a_frame_without_the_day_or_without_prices_names_nobody():
    rank = pd.DataFrame([_row("KEPT", 1)])
    assert mp.without_a_close(["SHUT"], rank, None) == [] and mp.without_a_close(["SHUT"], rank, pd.DataFrame()) == []
    assert mp.without_a_close(["KEPT"], rank, _prices()) == []


def test_a_share_that_left_the_list_is_not_called_one_without_a_close():
    """It is not in the list's prices at all (Manaksia Steels, 28 January, rehearsed: below the floor, with a close of 138.69)."""
    assert mp.without_a_close(["LEFT", "SHUT"], pd.DataFrame([_row("KEPT", 1)]), _prices()) == ["SHUT"]
