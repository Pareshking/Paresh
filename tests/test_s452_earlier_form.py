"""S452 (the user, 2 January 2027): a link at the foot of each new page to the site as it was: in a tab of its own, nothing of it asked for before the
press, and that tab stays in the earlier form."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from src.core import new_look
from src.ui import system_param

ROOT = Path(__file__).resolve().parents[1]
FRAME = (ROOT / "static/newlook/frame.js").read_text(encoding="utf-8")


class Query(dict):
    def to_dict(self):
        return dict(self)


@pytest.fixture
def tab(monkeypatch):
    """One tab: its address and what its session holds."""
    said: list[str] = []
    st = SimpleNamespace(query_params=Query(), session_state={}, html=said.append)
    monkeypatch.setattr(new_look, "st", st)
    monkeypatch.setattr(system_param, "st", st)
    monkeypatch.setattr("src.engine.systems.retired", lambda system: False)
    return SimpleNamespace(q=st.query_params, kept=st.session_state, said=said)


def test_a_tab_that_asked_once_stays_in_the_earlier_form(tab):
    assert not new_look.asks_earlier() and system_param.stock_href("TCS") == "screener?stock=TCS" and system_param.page_href("actions") == "actions"
    tab.q["look"] = "today"
    assert new_look.asks_earlier()
    tab.q.clear()                                   # the menu of the earlier pages writes an address without it
    assert new_look.asks_earlier()
    system_param.sync_url(system_param.current())   # and it is put back, so that a reload keeps the form
    assert tab.q == {"look": "today"}


def test_its_links_lead_to_earlier_pages_with_the_portfolio_chosen(tab):
    tab.q.update(look="today", sys="nano")
    new_look.asks_earlier()
    assert system_param.stock_href("M&M") == "screener?stock=M%26M&sys=nano&look=today"
    assert system_param.page_href("actions") == "actions?sys=nano&look=today"
    assert system_param.url_params() == {"sys": "nano", "look": "today"}


def test_an_earlier_page_says_what_it_is_and_leads_back(tab):
    new_look.say_earlier()
    assert tab.said == []                           # nothing on the site of today, before the opening
    tab.q.update(look="today", sys="nano")
    new_look.asks_earlier()
    new_look.say_earlier()
    assert 'href="?sys=nano"' in tab.said[0] and "the new page is right" in tab.said[0]


def test_it_says_that_it_has_no_nifty_500(tab):
    """The link keeps the portfolio chosen; the earlier form knows three, and showed the Total Market without a word (S446)."""
    tab.q.update(look="today", list="nifty500")
    new_look.asks_earlier()
    new_look.say_earlier()
    assert "It has no portfolio of the Nifty 500" in tab.said[0] and 'href="?list=nifty500"' in tab.said[0]
    tab.q["list"] = "nifty1000"
    new_look.say_earlier()
    assert "no portfolio" not in tab.said[1]


def test_with_the_switch_off_the_address_does_nothing(tab, monkeypatch):
    monkeypatch.setattr(new_look, "position", lambda: new_look.OFF)
    monkeypatch.setattr(new_look, "_say", lambda where: None)
    tab.q["look"] = "today"
    assert new_look.begin(lambda: False) is None and not new_look.in_earlier() and system_param.page_href("actions") == "actions"


def test_the_link_opens_a_tab_of_its_own_and_loads_nothing_before():
    part = FRAME.split("function earlier()")[1].split("\n}")[0]
    assert "a.target = '_blank'" in part and "searchParams.set('look', 'today')" in part
    assert "(!a.target || a.target === '_self')" in FRAME.split("const link = e =>")[1].split("\n")[0]        # what is got ready under the finger takes no such link
    assert "fetch(" not in part and "prefetch" not in FRAME
