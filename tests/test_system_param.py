"""The chosen system survives a stock link's reload via ?sys=."""

import pytest

from src.ui import system_param as sp


class _Params(dict):
    def from_dict(self, d):
        self.clear()
        self.update(d)


class _St:
    def __init__(self, query):
        self.session_state = {}
        self.query_params = _Params(query)


@pytest.fixture
def fake(monkeypatch):
    def make(query=None):
        st = _St(query or {})
        monkeypatch.setattr(sp, "st", st)
        return st
    return make


# The example system is the 1000, not Combined: Combined retires at 00:00 IST on 1 Jan 2027 and current() then
# turns it into the 750 (S198 (e) D4, tested in test_s198e_pr3), which turned these tests red that night (S309, U15-02).
def test_a_fresh_session_adopts_the_system_in_the_address(fake):
    st = fake({"sys": "1000", "stock": "ABB"})
    assert sp.current() == "1000"
    assert st.session_state["cfg_system"] == "1000"


def test_an_unknown_value_falls_back_to_the_750(fake):
    fake({"sys": "bogus"})
    assert sp.current() == "750"


def test_the_session_wins_over_the_address_once_chosen(fake):
    st = fake({"sys": "nano"})
    st.session_state["cfg_system"] = "1000"
    assert sp.current() == "1000"


def test_stock_links_carry_a_non_default_system_only(fake):
    st = fake()
    st.session_state["cfg_system"] = "750"
    assert sp.stock_href("M&M") == "screener?stock=M%26M"
    st.session_state["cfg_system"] = "nano"
    assert sp.stock_href("ABB") == "screener?stock=ABB&sys=nano"


def test_sync_and_back_keep_only_the_system(fake):
    st = fake({"stock": "ABB"})
    st.session_state["cfg_system"] = "1000"
    sp.sync_url("1000")
    assert st.query_params == {"stock": "ABB", "sys": "1000"}
    sp.keep_system_only()
    assert st.query_params == {"sys": "1000"}
    st.session_state["cfg_system"] = "750"
    sp.sync_url("750")
    assert "sys" not in st.query_params


def test_a_value_that_is_not_a_system_never_reaches_a_link(fake):
    """S264 C06-025: suffix() read the session's value without current()'s check, so a stale value went into links."""
    st = fake()
    st.session_state["cfg_system"] = "bogus"
    assert sp.stock_href("ABB") == "screener?stock=ABB"
    assert sp.page_href("actions") == "actions"
    assert sp.url_params() == {}


def test_page_links_carry_sys_not_system(fake):
    st = fake()
    st.session_state["cfg_system"] = "nano"
    assert sp.page_href("actions") == "actions?sys=nano"
