"""S264 C08-016, C08-049: every place that states the monthly trade timing says the S245 rule.

Since S245 (owner, 1 Dec 2026) a Backtest run is ranked on the month's second-last close and
bought at its last close throughout, and the live record follows from the January 2027 book.
The Backtest's settings help, its "What was tested" line, its download's rules and the Guide's
five steps still gave the old rule (the month's last close, bought the next session) while the
same pages' trust table and "Acting on it" gave the new one. They now read one phrase.
"""
from __future__ import annotations

import inspect
import re

import pandas as pd

from src.engine import backtest_export as bx
from src.engine import rebalance_calendar as rc
from src.ui.views import backtest_view as bv
from src.ui.views import guide_view as gv

OLD = re.compile(r"month[’']s last close, the (purchase|trades) (at )?the next|at the month[’']s last close")


def _spec(**kw) -> bx.RunSpec:
    base = dict(mode="Research run", universe="Nifty 500", benchmark="Nifty 500", first_fill=None,
                last_session=None, top_n=20, rebal_freq=21, buffer_n=40, weight_method="Equal Weight",
                cost_bps=30.0, stock_cap=0.1, sector_cap=0.3, weights=(1, 1, 1, 1, 1),
                liquidity_floor_cr=0.0, price_basis="NSE closes", has_industry_map=True)
    return bx.RunSpec(**{**base, **kw})


def _rebalance_note(spec: bx.RunSpec) -> str:
    rules = bx.rules_table(spec, pd.DataFrame(columns=bx.TRADE_COLUMNS))
    row = rules[(rules["Section"] == "Timing") & (rules["Item"] == "Rebalance")]
    return str(row["Note"].iloc[0])


def test_the_backtest_download_states_the_rule_its_run_used():
    note = _rebalance_note(_spec())
    assert note == "Ranked on the month’s second-last close, bought at its last close"
    assert "December 2026" not in note  # a run applied throughout has no earlier rule


def test_a_run_on_the_records_rule_names_the_change_over():
    note = _rebalance_note(_spec(fill_rule_from=rc.LAST_SESSION_FILL_FROM))
    assert note.startswith("Ranked on the month’s second-last close, bought at its last close")
    assert "(to the December 2026 book: ranked on the month’s last close, bought at the next month’s first session)" in note


def test_the_backtest_page_and_the_guide_read_the_one_phrase():
    h = {"name": "Nifty 500", "start": pd.Period("2010-01", "M"), "end": pd.Period("2026-10", "M"), "floor": 0.0,
         "close": pd.DataFrame(index=pd.to_datetime(["2008-01-01"]))}
    from tests.test_backtest_research_options import _form_defaults
    s = _form_defaults()
    assert f"rebalanced monthly, {rc.TIMING}" in bv.tested_items(s, h)
    guide = re.sub(r"\s+", " ", gv._body())
    assert f"<b>Trades.</b> Once a month the book is {rc.TIMING}." in guide
    # The same page's "Acting on it" gives the same days: the second-last close, the last session.
    assert "After the month's second-last close, open <b>Actions</b>" in guide
    assert "Place the orders on the month's last session" in guide


def test_no_page_still_gives_the_old_timing():
    for mod in (bv, gv, bx):
        assert not OLD.search(inspect.getsource(mod)), mod.__name__
