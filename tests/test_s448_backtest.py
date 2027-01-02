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
    assert rule.shares == 20 and "AUTO=n=>[500,750,1000].includes(n)?U.shares" in SCRIPT
    assert "own=AUTO(L[1])===U.shares" in SCRIPT and "AUTO(listOf(d)[1])===U.shares?'':" in SCRIPT


def test_no_sentence_of_the_finds_is_back():
    for old in ("1,539", "last 63 days", "highest price of the last year", "Two counts that did not wait",
                "1,080", "off by more than", "Seven sales from 2010"):           # no note holds these counts (A, 2 January 2027)
        assert old not in SCRIPT, old
    assert "Everything on this page" not in HTML and "since July 1999 and since 2010" in HTML


def test_what_three_years_leave_open_is_counted_to_the_point():
    """"about 15 points" stood for 14.0: rounded to fives."""
    gap = WHOLE["R"]["jan"]["gap"][-36:]
    spread = (sum((v - sum(gap) / 36) ** 2 for v in gap) / 36) ** .5
    got = backtest.make(WHOLE)["DATA"]["R"]
    assert got["jan"]["either"] == round(1.96 * spread * 12 ** .5 / 3 ** .5) == 14 and isinstance(got["old"]["either"], int)
