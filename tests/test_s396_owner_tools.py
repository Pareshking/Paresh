"""S396 (S383; Configuration rows 20 to 24): the owner's three buttons on Data. A browser can send any message, so the server asks each time whether this
visitor has the owner's key. No list is fetched and no file is cleared here: both are made up."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace as NS

import pytest
import streamlit as st

from src.core import sync_all
from src.newlook import frame
from src.newlook.figures import data
from src.newlook.lib import owner_tools as ot
from src.ui.views import config_view as cv

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "static" / "newlook" / "pages" / "data"


@pytest.fixture
def site(monkeypatch):
    """The server with its outside effects counted: who is the owner, what was done, what was sent."""
    s = NS(owner=True, done=[], sent=[], state={}, sync={"last_attempt_ok": True, "total_stocks": 751}, key="made-up-start-key", jobs=(True, "Each job ..."))
    monkeypatch.setattr(cv, "owner_mode", lambda: s.owner)
    monkeypatch.setattr(cv, "_last_global_refresh", [float("-inf")])
    monkeypatch.setattr(st, "session_state", s.state)
    monkeypatch.setattr(st.cache_data, "clear", lambda: s.done.append("data"))
    monkeypatch.setattr(st.cache_resource, "clear", lambda: s.done.append("resource"))
    monkeypatch.setattr("src.core.disk_memo.clear", lambda *names: s.done.append(names))
    monkeypatch.setattr("src.loaders.indices_loader.sync_official_nse_indices", lambda force=True: s.done.append("sync") or s.sync)
    monkeypatch.setattr(sync_all, "_last", [float("-inf")])
    monkeypatch.setattr(sync_all, "key_of_app", lambda: s.key)
    monkeypatch.setattr(sync_all, "start", lambda key, repo: s.done.append(("start", repo)) or s.jobs)
    monkeypatch.setattr(frame, "_send", lambda kind, what: s.sent.append((kind, what["test"])))

    def says(do, n="1"):
        s.state["newlook_test"] = NS(ask={"do": do, "n": n})
        ot.answer()
        return s.sent[-1][1] if s.sent else None
    s.says = says
    return s


def test_nobody_else_gets_an_answer_whatever_he_sends(site):
    site.owner = False
    assert ot.TOOLS == ("lists", "all", "clear")
    for do in (*ot.TOOLS, "state", "owner", None):
        site.says(do)
    ot.answer()
    assert site.done == [] and site.sent == [] and set(site.state) == {"newlook_test"} and cv._last_global_refresh == [float("-inf")]


def test_the_key_is_asked_for_at_every_press_not_once(site):
    assert site.says("lists", "1")["said"]["how"] == "done"
    done, site.owner = list(site.done), False
    cv._last_global_refresh[0] = float("-inf")
    site.says("clear", "2")
    assert site.done == done and len(site.sent) == 1


def test_a_press_does_what_the_button_on_configuration_does(site):
    got = site.says("lists")
    assert site.done == ["sync", "data", "resource"] and site.state["force_refresh"] is True
    assert got["said"] == {"do": "lists", "how": "done", "n": 751, "at": got["said"]["at"]} and got["again"] and 890 < got["rest"] <= 901 and got["n"] == "1"
    src = (ROOT / "src" / "ui" / "views" / "config_view.py").read_text(encoding="utf-8")
    assert 'disk_memo.clear("resolved_prices", "daily_history")' in src and "sync_official_nse_indices(force=True)" in src        # the same calls stand there


def test_both_buttons_and_both_pages_share_one_rest(site):
    site.says("clear", "1")
    assert site.done == ["data", "resource", ("resolved_prices", "daily_history")]
    assert site.says("lists", "2")["said"]["how"] == "wait" and "sync" not in site.done
    assert cv._claim_global_refresh() > 0                                # Configuration's buttons rest too


def test_a_run_again_does_not_press_again_and_the_result_stays(site):
    site.says("lists", "7")
    cv._last_global_refresh[0] = float("-inf")
    again = site.says("lists", "7")
    assert site.done.count("sync") == 1 and again["said"]["how"] == "done" and again["again"] is None and again["rest"] == 0
    asked = site.says("state", "8")
    assert asked["said"]["how"] == "done" and site.done.count("sync") == 1       # the page only asks how things stand
    assert asked["ask"] == "8" and asked["n"] == "7"                             # and the answer differs from the last one, or it would not be sent


def test_what_did_not_come_is_said(site, caplog):
    site.sync = {"last_attempt_ok": False, "last_attempt_fetched": 3, "last_attempt_errors": {"a": 1, "b": 2}}
    assert {k: v for k, v in site.says("lists", "1")["said"].items() if k != "at"} == {"do": "lists", "how": "part", "n": 3, "failed": 2}
    cv._last_global_refresh[0] = float("-inf")
    site.sync = None                                                     # a fault on the way
    assert site.says("lists", "2")["said"]["how"] == "fault"


@pytest.mark.parametrize("odd", [None, 5, "clear", ["clear"], {"do": ["clear"]}, {"do": {"clear": 1}}, {"n": 3}])
def test_an_odd_message_is_no_press(site, odd):
    site.state["newlook_test"] = NS(ask=odd)
    ot.answer()
    assert site.done == [] and site.sent[-1][1]["said"] is None


def test_nothing_of_the_key_is_sent_or_logged(site, monkeypatch, caplog):
    monkeypatch.setattr(st, "secrets", {"OWNER_KEY": "a-made-up-key"})
    site.sync = None
    sent = site.says("lists")
    assert "a-made-up-key" not in json.dumps(sent) and "a-made-up-key" not in caplog.text
    text = (ROOT / "src" / "newlook" / "lib" / "owner_tools.py").read_text(encoding="utf-8")
    assert "st.secrets" not in text and "query_params" not in text        # the key is read in one place, config_view.owner_mode


def test_the_page_stands_when_the_buttons_cannot_be_answered(monkeypatch):
    monkeypatch.setattr(ot, "answer", lambda: 1 / 0)
    monkeypatch.setattr(data.pieces, "ready", lambda kept: None)
    assert data.kept() is None


def test_every_reader_sees_the_lists_on_disk_and_only_the_owner_his_part(monkeypatch):
    for owner in (False, True):
        monkeypatch.setattr(cv, "owner_mode", lambda owner=owner: owner)
        d = data._seen_by_owner({"as_of": "2026-12-31", "D": {}})["D"]
        assert [r[0] for r in d["disk"]["rows"]] == ["Nifty 50", "Nifty Next 50", "Nifty Midcap 150", "Nifty Smallcap 250", "Nifty Microcap 250", "Nifty Total Market"]
        assert ("own" in d) is owner


def test_a_list_that_is_missing_says_so_and_a_placeholder_is_named(monkeypatch, tmp_path):
    from src.newlook.lib import version
    (tmp_path / "indices").mkdir()
    (tmp_path / "indices" / "ind_nifty50list.csv").write_text('Company Name,Industry,Symbol,Series\n"Made, Up Ltd",A,MADEUP,EQ\nX,A,DUMMYX,EQ\n\n', encoding="utf-8")
    (tmp_path / "indices_sync_meta.json").write_text(json.dumps({"timestamp": "2026-12-31T21:31:25+00:00", "local_csv_fetched": {"NIFTY 50": "2026-12-31T21:31:22+00:00"}}), encoding="utf-8")
    monkeypatch.setattr(version, "held", lambda name: tmp_path / name)
    d = ot.on_disk()
    assert d["at"] == "2027-01-01T03:01" and d["rows"][0] == ["Nifty 50", 2, 0.1, ["DUMMYX"], "2027-01-01T03:01"] and d["rows"][1] == ["Nifty Next 50", None, None, [], None]
    assert {f"indices/{f}" for f in ("ind_nifty50list.csv", "ind_niftymicrocap250_list.csv")} <= set(data.FILES)


def test_the_page_has_no_way_to_press_by_its_address():
    js, html = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html"))
    part = js[js.index("function tools(){"):js.index("/* ---- the rest, looked up")]
    assert "location" not in part and "QS" not in part and "if(D.own){$('#owner').hidden=false;tools()" in js
    assert 'id="tools"' in html and 'id="ondisk"' in html and "the owner" not in html[html.index('id="ondisk"'):html.index('id="failed"')]
    assert "Sync everything behind" in part


def test_the_nightly_jobs_are_started_once_and_rest_ten_minutes_of_their_own(site):
    got = site.says("all", "1")
    assert got["said"]["how"] == "done" and got["said"]["see"].startswith("https://github.com/") and got["all"]["key"] is True and 590 < got["all"]["rest"] <= 601
    assert got["rest"] == 0 and site.says("lists", "2")["said"]["how"] == "done"            # the other two do not wait for it
    assert site.says("all", "3")["said"]["how"] == "wait" and len([d for d in site.done if d[0] == "start"]) == 1


def test_a_start_that_fails_says_why_and_shows_no_key(site, monkeypatch):
    for jobs, how in (((False, "GitHub refused (403: Resource not accessible). The token lacks"), {"how": "refused", "code": 403}), ((False, "GitHub could not be reached (ConnectionError)."), {"how": "offline"})):
        site.jobs = jobs
        monkeypatch.setattr(sync_all, "_last", [float("-inf")])
        said = site.says("all", how["how"])["said"]
        assert {k: v for k, v in said.items() if k in ("how", "code")} == how and "made-up-start-key" not in json.dumps(site.sent)
    site.key = ""
    monkeypatch.setattr(sync_all, "_last", [float("-inf")])
    assert site.says("all", "9")["said"]["how"] == "nokey" and site.sent[-1][1]["all"] == {"key": False, "again": None, "rest": 0}
