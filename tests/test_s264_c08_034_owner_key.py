"""S264 C08-034: the owner's key leaves the address bar once read, and a match lasts the session."""
from types import SimpleNamespace

from src.ui.views import config_view as cv


class _Params(dict):
    def get(self, k, d=None):
        return super().get(k, d)


def _fake(monkeypatch, given, key="sekret"):
    st = SimpleNamespace(session_state={}, query_params=_Params({"owner": given} if given is not None else {}),
                         secrets={"OWNER_KEY": key})
    monkeypatch.setattr(cv, "st", st)
    return st


def test_a_right_key_is_taken_out_of_the_url_and_kept_for_the_session(monkeypatch):
    st = _fake(monkeypatch, "sekret")
    assert cv.owner_mode() is True
    assert "owner" not in st.query_params
    assert cv.owner_mode() is True            # the second call that run, and every later rerun


def test_a_wrong_key_is_taken_out_too_and_unlocks_nothing(monkeypatch):
    st = _fake(monkeypatch, "guess")
    assert cv.owner_mode() is False
    assert "owner" not in st.query_params
    assert not st.session_state


def test_no_key_set_means_nobody_is_the_owner(monkeypatch):
    _fake(monkeypatch, "", key="")
    assert cv.owner_mode() is False
