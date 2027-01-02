"""S388: what a reader's choice is read as: the address, the ready sets, what cannot run and why, and the 165 changes."""
from __future__ import annotations

import pandas as pd
import pytest

from src.engine.owntest import changes, settings as st


def test_nothing_chosen_is_the_live_rule():
    r = st.make().rules
    assert r == st.Rules() and st.make().key == ""
    assert (r.shares, r.place, r.weights, r.buy_far, r.keep_far, r.buy_average, r.keep_average) == (20, 90, (.1, .3, .3, .2, .1), .2, .2, 50, 200)
    assert (r.share_cap, r.buy_size, r.hold_cap, r.sector_cap, r.sector_slots) == (.05, .05, .15, .40, 8)
    assert r.locked == "close", "a share at its limit waits unless the reader says otherwise"


def test_the_address_is_read_and_written_back():
    t = st.read("1~set_middle~from_126~stop_15~buyhigh_0-10")
    assert t.preset == "middle" and t.text == "1~set_middle~from_126~buyhigh_0-10~stop_15"
    assert (t.rules.place, t.rules.keep_average, t.rules.stop, t.rules.first, t.rules.buy_far) == (60, 100, .15, 126, .10)
    assert st.read(t.text).rules == t.rules


@pytest.mark.parametrize("text, setting", [("", ""), ("2~stop_15", ""), ("1~stopp_15", ""), ("1~set_best", ""), ("1~stop_0", "stop"), ("1~stop_abc", "stop"), ("1~stop_1e9", "stop"),
                                           ("1~months_w10.10.10.10.10", "months"), ("1~rsi_70-60", "rsi"), ("1~cross_100-50", "cross"), ("1~place_10", "place"),
                                           ("1~list_n100~large_n100", "large"), ("1~from_200~to_150", "from"), ("1~from_320~to_325", "from"), ("1~rsi_0-40~rsikeep_45", "rsi"),
                                           ("1~amount_49999", "amount"), ("1~shares_../etc", "shares")])
def test_what_cannot_run_says_why(text, setting):
    with pytest.raises(st.CannotRun) as e:
        st.read(text)
    assert e.value.setting == setting and str(e.value).endswith(".")


def test_the_place_follows_the_number_of_shares_as_it_was_tested():
    assert [st.make({"shares": str(n)}).rules.place for n in (5, 10, 15, 20, 25, 30, 40)] == [22, 45, 68, 90, 112, 135, 180]
    r = st.make({"shares": "10"}).rules
    assert (r.share_cap, r.buy_size, r.hold_cap, r.sector_slots) == (.1, .1, .25, 4)
    assert st.make({"list": "n750"}).rules.shares == 30 and st.make({"list": "n50"}).rules.shares == 5


def test_the_nifty_1000_opens_by_itself_when_its_list_is_a_year_old():
    """The user, 2 January 2027: "Added because in future one can do Backtest" (S454). NSE names its shares from 30 October 2026 on."""
    t = st.make({"list": "n1000"})
    assert (t.rules.list, t.rules.shares, t.rules.place, str(st.FIRST_BOOK + t.rules.first)) == ("nifty_1000", 20, 90, "2026-11")
    for day in ("2026-12-31", "2027-09-30"):
        with pytest.raises(st.CannotRun) as e:
            st.long_enough(t, pd.Timestamp(day))
        assert e.value.setting == "list" and "begins in November 2026." in str(e.value)
    st.long_enough(t, pd.Timestamp("2027-10-29"))
    for other in ({}, {"list": "n750"}, {"list": "n50"}):
        st.long_enough(st.make(other), pd.Timestamp("2026-12-31"))
    with pytest.raises(st.CannotRun) as e:
        st.long_enough(st.make({"from": "325"}), pd.Timestamp("2026-12-31"))
    assert e.value.setting == "from"
    assert "n1000" not in st.SETTINGS["fidx"].choices         # its own index is on file since 16 November 2026 only


def test_a_set_with_a_way_of_its_own_and_a_change_on_top():
    r = st.make({}, "likeindex").rules
    assert (r.shares, r.place, r.every, r.buy_average, r.keep_far) == (30, 45, 6, 0, None)
    assert st.make({"review": "1"}, "likeindex").rules.every == 1
    assert st.make({"months": "12"}, "plain12").rules.score == "sharpe"
    assert st.make({}, "calmest").rules.score == "calm" and st.make({}, "bestmix").rules.large == "nifty_100"


def test_a_setting_that_needs_another_says_so():
    assert st.make({"left": "on"}).idle == ("left",) and st.make({"left": "on", "amount": "50000"}).idle == ()
    assert st.make({"next": "on"}).idle == ("next",) and st.make({"next": "on", "daily": "avg"}).idle == ()


def test_the_same_mix_has_the_same_key():
    assert st.make({"place": "60", "keepavg": "100"}).key == st.make({}, "middle").key
    assert st.make({"place": "90"}).key == "" and st.make({"shares": "20"}).key == ""


def test_every_one_of_the_165_changes_can_be_made():
    assert len(changes.CHANGES) == 165
    keys = {name: st.make(changes.settings(name)).key for name in changes.CHANGES}
    assert all(keys.values())
    twice = [k for k in keys if list(keys.values()).count(keys[k]) > 1]
    assert set(twice) == {"keep to place: 999", "no place rule, average and high only"}, "the study ran one of them under two names"


def test_the_months_of_a_test_are_the_ones_its_address_names():
    """0 as the first month is July 1999, bought at the end of June; 329 as the last is November 2026 (the drawn page's own numbers)."""
    r = st.make({"from": "126", "to": "329"}).rules
    assert (str(st.FIRST_BOOK + r.first), str(st.FIRST_BOOK + r.last)) == ("2010-01", "2026-11")
    assert st.make({"from": "0", "to": "12"}).rules.last == 11          # twelve months are enough, eleven are not
    with pytest.raises(st.CannotRun):
        st.make({"from": "0", "to": "11"})
