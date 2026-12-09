"""S296: the top of every page names the selected system's stocks the ranking cannot score for lack of prices.

Owner, 9 Dec 2026: "If our of what ever universe selected 10% stocks don't have price history we should show it. This
is valid for whatever is selected site wide", and option A: under 10% a grey line names them; from 10% the amber band.
"""
import pandas as pd

from src.ui import site_notice as sn


def _ranked(symbols) -> pd.DataFrame:
    return pd.DataFrame({"Symbol": list(symbols), "Score": range(len(symbols))})


def _system(n: int) -> list[str]:
    return [f"S{i:04d}" for i in range(n)]


def test_every_member_ranked_draws_nothing():
    members = _system(750)
    assert sn.notice_html(members, _ranked(members)) == ""


def test_dummy_placeholders_are_not_stocks():
    members = _system(750) + ["DUMMYINXGN"]
    assert sn.members_of(members) == sorted(_system(750))
    assert sn.notice_html(members, _ranked(_system(750))) == ""


def test_a_new_listing_with_no_prices_gets_the_grey_line():
    # 9 Oct 2026: TRIVENIPT, listed that day, had no prices anywhere (tests/test_prices_due_and_pending_history.py).
    members = _system(749) + ["TRIVENIPT"]
    band = sn.notice_html(members, _ranked(_system(749)))
    assert band == ('<div class="stale-notice stale-notice-info" role="status">1 of 750 stocks has under 3 months of '
                    "prices, so it is not ranked yet: TRIVENIPT.</div>")


def test_under_ten_percent_is_the_grey_line_naming_five():
    members = _system(1163)
    band = sn.notice_html(members, _ranked(members[8:]))       # 8 of 1,163 unranked
    assert 'class="stale-notice stale-notice-info"' in band
    assert "8 of 1,163 stocks have under 3 months of prices, so they are not ranked yet: S0000, S0001, S0002, " \
           "S0003, S0004 and 3 more." in band
    assert "Data not available" not in band


def test_ten_percent_or_more_is_the_amber_band():
    members = _system(1163)
    band = sn.notice_html(members, _ranked(members[120:]))     # 120 of 1,163 = 10.3%
    assert band == ('<div class="stale-notice" role="status"><span class="warn-word">Data not available for 120 of '
                    "1,163 stocks (10%).</span> They are not ranked until their prices arrive: S0000, S0001, S0002, "
                    "S0003, S0004 and 115 more.</div>")


def test_the_threshold_is_the_share_not_the_rounded_figure():
    members = _system(1000)
    assert "stale-notice-info" in sn.notice_html(members, _ranked(members[99:]))      # 9.9%
    assert "Data not available for 100 of 1,000 stocks (10%)." in sn.notice_html(members, _ranked(members[100:]))


def test_a_ranked_stock_outside_the_system_does_not_hide_a_missing_member():
    members = _system(10)
    ranked = _ranked(members[1:] + ["OTHER"])
    assert sn.unranked(members, ranked) == ["S0000"]


def test_no_ranking_or_no_members():
    assert sn.notice_html(None, None) == ""
    assert sn.notice_html([], _ranked(["A"])) == ""
    members = _system(20)
    assert sn.unranked(members, None) == members                  # nothing ranked: every member is missing
    assert "Data not available for 20 of 20 stocks (100%)." in sn.notice_html(members, pd.DataFrame())


def test_text_is_escaped():
    band = sn.notice_html(["A&B<I>"] + _system(99), _ranked(_system(99)))
    assert "A&amp;B&lt;I&gt;" in band and "<I>" not in band


def test_the_grey_line_gives_the_screener_footnote_s_reason():
    # One reason in the same words on the line and in the Screener's footnote for the systems beyond the 750.
    from src.engine.momentum import MIN_OBSERVATIONS
    from src.ui.views.ranking_view import NOT_RANKED_REASON
    assert sn.REASON == NOT_RANKED_REASON and MIN_OBSERVATIONS == 63              # 63 sessions, about 3 months


def test_three_names_read_as_a_list():
    members = _system(1163)
    assert ": S0000, S0001 and S0002.</div>" in sn.notice_html(members, _ranked(members[3:]))
