"""S448, Backtest: what its sentences say is what the code does (the finds of 2 January 2027, docs of the check on claude/b-unfinished)."""
from __future__ import annotations

from src.engine.owntest import changes, panel, settings
from src.newlook.figures import backtest
from tests.test_s388_backtest_page import PAGE, SCRIPT, WHOLE

HTML = (PAGE / "page.html").read_text(encoding="utf-8")


def test_changes_of_two_rules_are_counted_from_what_each_sets():
    two = backtest.make(WHOLE)["DATA"]["J"]["ch"]["two"]
    named = [c[0] for c in WHOLE["chg"]]
    assert set(named) <= set(changes.CHANGES) and two == sum(";" in changes.CHANGES[n] for n in named)
    assert two > sum(n.startswith("grid") for n in named)           # pairs outside the grid count too


def test_the_calm_shares_are_measured_over_the_days_the_sentence_names():
    assert f"The less a share moved in the last {panel.SWING_DAYS} days" in SCRIPT
    assert changes.settings("size: by inverse volatility")["parts"] == "calm"


def test_the_750_keep_the_shares_of_the_rule_and_do_not_call_them_4_per_cent():
    rule = settings.make({}, "live").rules
    assert rule.shares == 20 and "AUTO=n=>n===500||n===750?U.shares" in SCRIPT
    assert "own=AUTO(L[1])===U.shares" in SCRIPT and "AUTO(listOf(d)[1])===U.shares?'':" in SCRIPT


def test_no_sentence_of_the_finds_is_back():
    for old in ("1,539", "last 63 days", "highest price of the last year", "Two counts that did not wait"):
        assert old not in SCRIPT, old
    assert "Everything on this page" not in HTML and "since July 1999 and since 2010" in HTML
