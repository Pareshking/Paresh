"""S264 X00-007 (round 19): the src/ui, src/core and src/storage functions no test, smoke run or page read ran."""
from __future__ import annotations

import ast
import io
import json
import os
from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest
import streamlit
from streamlit.testing.v1 import AppTest

from tests import _r2_stub as stub
from tests._r2_stub import clean_counter  # noqa: F401  (an autouse fixture)


class _Block:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class _St:
    """A stand-in for one module's `st`: it records each call, and gives back `returns[name]` (a layout block is a
    context manager)."""

    BLOCKS = {"container", "popover", "expander", "status"}

    def __init__(self, secrets=None, **returns):
        self.calls: list[tuple[str, tuple, dict]] = []
        self.returns = returns
        self.secrets = {} if secrets is None else secrets

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)

        def call(*args, **kwargs):
            self.calls.append((name, args, kwargs))
            return _Block() if name in self.BLOCKS else self.returns.get(name)
        return call

    def said(self, name: str) -> list[tuple[tuple, dict]]:
        return [(args, kwargs) for n, args, kwargs in self.calls if n == name]


@pytest.fixture
def session(monkeypatch):
    """Streamlit's session state as a plain dict, for every module that reads `st.session_state`."""
    ss: dict = {}
    monkeypatch.setattr(streamlit, "session_state", ss)
    return ss


# ── missing_words ───────────────────────────────────────────────────────────


def test_system_too_young_names_the_month_the_record_starts():
    """missing_words.system_too_young with a first month (through `_mon`): the Dashboard's "–" note for a month before
    the book's fill (dashboard_home_view, the month section) names that month as "Mon YYYY", from any date form."""
    from src.ui import missing_words as mw

    assert mw.system_too_young(pd.Timestamp("2026-11-02")) == "the system is too young (its record starts Nov 2026)"
    assert mw.system_too_young("2027-01-31") == "the system is too young (its record starts Jan 2027)"
    assert mw.system_too_young() == "the system is too young"
    assert mw.column_notes({"October": mw.system_too_young("2026-11-02")}) == (
        "– in October: the system is too young (its record starts Nov 2026).")


def test_no_groups_is_one_h1_and_one_lede_naming_the_size():
    """missing_words.no_groups: the Sectors page's empty state when no group is big enough to compare (R4)."""
    from src.ui import missing_words as mw

    assert mw.no_groups(5) == (
        "No group has 5 or more ranked stocks to compare.",
        "A group needs 5 ranked stocks for its typical stock to mean something; pick another grouping above.")


# ── page_kit ────────────────────────────────────────────────────────────────


def test_series_of_gives_a_column_or_none_and_never_asks_a_frame_if_it_is_true():
    """page_kit._series_of: Market's fallback benchmark (market_view, when the stored history is empty). A short or
    half-written benchmarks frame gives None, not "The truth value of a DataFrame is ambiguous"."""
    from src.ui import page_kit as kit

    s = pd.Series([24000.5, 24120.0], index=pd.to_datetime(["2026-11-30", "2026-12-01"]))
    frame = pd.DataFrame({"nifty500": s, "nifty50": s / 2})
    pd.testing.assert_series_equal(kit._series_of(frame, "nifty500"), s, check_names=False)
    assert kit._series_of(frame, "nifty_tm") is None              # no such column
    assert kit._series_of(frame.iloc[:0], "nifty500") is None     # the column, no rows
    assert kit._series_of(None, "nifty500") is None               # no frame at all
    assert kit._series_of({"nifty500": s}, "nifty500") is s
    assert kit._series_of([24000.5], "nifty500") is None          # no .get: AttributeError

    class _Refuses:
        def get(self, column):
            raise TypeError(column)

    assert kit._series_of(_Refuses(), "nifty500") is None


def test_page_empty_draws_the_kicker_h1_one_lede_and_the_footer(monkeypatch):
    """page_kit.page_empty (S193 E, R4): the h1 and the lede escaped, the lede's first letter capitalised, the footer
    only when given."""
    from src.ui import page_kit as kit

    page = _St()
    monkeypatch.setattr(kit, "st", page)
    kit.page_empty("No prices <yet>.", "none are loaded & none are due", footer="Data to 2 Dec 2026 · NSE",
                   kicker="Sectors")
    drawn = [a[0] for a, _ in page.said("html")]
    assert len(drawn) == 2 and not page.said("columns")
    assert "<h1>No prices &lt;yet&gt;.</h1>" in drawn[0]
    assert "<p>None are loaded &amp; none are due</p>" in drawn[0]
    assert ">Sectors</p>" in drawn[0]
    assert drawn[1] == '<p class="pg-cap pg-foot">Data to 2 Dec 2026 · NSE</p>'

    bare = _St()
    monkeypatch.setattr(kit, "st", bare)
    kit.page_empty("No index data yet.", "the copy is not in yet")
    (only,), = [a for a, _ in bare.said("html")]
    assert only == '<div class="scr-head"><h1>No index data yet.</h1><p>The copy is not in yet</p></div>'


def test_sectors_with_no_group_of_five_shows_the_no_groups_page(monkeypatch):
    """The real caller of page_empty and no_groups: sector_view.render_sector_view on a list whose industries hold two
    ranked stocks each, under sectors_page.MIN_STOCKS (5). The page is the empty form and draws no section."""
    from src.ui import page_kit as kit
    from src.ui.views import market_questions_view as mqv
    from src.ui.views import sector_view as sv

    days = pd.bdate_range("2025-06-02", periods=300)
    syms = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF"]
    prices = pd.DataFrame({s: 100 * (1 + 0.0005 * (i + 1)) ** np.arange(len(days)) for i, s in enumerate(syms)},
                          index=days)
    rank = pd.DataFrame({"Symbol": syms, "Rank": range(1, 7),
                         "Industry": ["Banks", "Banks", "Power", "Power", "IT", "IT"]})
    page = _St()
    monkeypatch.setattr(sv, "st", page)
    monkeypatch.setattr(kit, "st", page)
    monkeypatch.setattr(mqv, "total_market", lambda: pd.Series(dtype=float))
    monkeypatch.setattr(sv, "emit", lambda parts: pytest.fail("a page with no group to compare drew a section"))
    sv.render_sector_view(rank, prices, system="750")
    heads = [a[0] for a, _ in page.said("html") if "<h1>" in a[0]]
    assert len(heads) == 1
    assert "<h1>No group has 5 or more ranked stocks to compare.</h1>" in heads[0]
    assert ("<p>A group needs 5 ranked stocks for its typical stock to mean something; "
            "pick another grouping above.</p>") in heads[0]
    assert ">Sectors</p>" in heads[0]


# ── actions_view: your holdings ─────────────────────────────────────────────


def _holdings_probe():
    import streamlit as st

    from src.ui import holdings_store
    from src.ui.views import actions_view

    actions_view._edit_holdings()
    st.text(f"HOLDINGS={holdings_store.items()!r}")


def _holdings(at: AppTest) -> list:
    line = next(t.value for t in at.text if t.value.startswith("HOLDINGS="))
    return ast.literal_eval(line[len("HOLDINGS="):])


def _holdings_app(saved: str) -> AppTest:
    at = AppTest.from_function(_holdings_probe, default_timeout=30)
    at.session_state["hl_text"] = saved
    return at.run()


def test_edit_holdings_box_follows_the_store_and_save_parses_what_was_typed():
    """actions_view._edit_holdings and its Save button's `_save_text` (Actions, "My holdings"): the box opens on the
    saved list; Save reads the box, keeps the first of a repeated symbol, and queues the list for the browser."""
    at = _holdings_app("TCS@3000,HFCL")
    assert not at.exception, [e.value for e in at.exception]
    assert at.text_input(key="xw_text").value == "TCS@3000, HFCL"
    at.text_input(key="xw_text").input("hfcl 126.5; QUESS@340, tcs, HFCL 99")
    at.button(key="xw_save").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert _holdings(at) == [("HFCL", 126.5), ("QUESS", 340.0), ("TCS", None)]
    assert at.session_state["_hl_write"] == "HFCL@126.5,QUESS@340,TCS"
    assert at.text_input(key="xw_text").value == "HFCL@126.5, QUESS@340, TCS"


def test_edit_holdings_takes_a_kite_csv_only_when_asked(monkeypatch):
    """_edit_holdings' Kite upload: the series suffix goes (QUESS-BE), a hyphen of the symbol's own stays
    (BAJAJ-AUTO), and nothing is saved until "Use these 2 holdings" is pressed."""
    csv = b"Instrument,Qty.,Avg. cost\nQUESS-BE,10,340\nBAJAJ-AUTO,2,8000.5\n"
    monkeypatch.setattr(streamlit, "file_uploader", lambda *a, **k: io.BytesIO(csv))
    at = _holdings_app("TCS")
    assert not at.exception, [e.value for e in at.exception]
    use = at.button(key="xw_csv_use")
    assert use.label == "Use these 2 holdings"
    assert _holdings(at) == [("TCS", None)]
    use.click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert _holdings(at) == [("QUESS", 340.0), ("BAJAJ-AUTO", 8000.5)]


def test_edit_holdings_says_a_wrong_file_was_not_read_and_keeps_the_list(monkeypatch):
    """_edit_holdings: a CSV with no Instrument or Symbol column is an amber warning note; the saved list stays."""
    monkeypatch.setattr(streamlit, "file_uploader", lambda *a, **k: io.BytesIO(b"Name,Qty\nTCS,1\n"))
    at = _holdings_app("TCS")
    assert not at.exception, [e.value for e in at.exception]
    notes = [h.value for h in at.get("html") if 'class="pg-note"' in h.value]
    assert len(notes) == 1
    assert "Warning:</span> That file could not be read as Kite’s holdings CSV.</b>" in notes[0]
    assert "It needs an Instrument or Symbol column. Your saved holdings are unchanged." in notes[0]
    assert "xw_csv_use" not in [b.key for b in at.button]
    assert _holdings(at) == [("TCS", None)]


# ── backtest_view ───────────────────────────────────────────────────────────


def test_remember_open_mirrors_the_change_the_test_expander(session):
    """backtest_view._remember_open, the expander's on_change: open or shut, it stays so for the session (S219-6)."""
    from src.ui.views import backtest_view as bv

    assert bv.OPEN_MIRROR == "bt_change_open__v"
    session["bt_change_open"] = True
    bv._remember_open()
    assert session[bv.OPEN_MIRROR] is True
    session["bt_change_open"] = False
    bv._remember_open()
    assert session[bv.OPEN_MIRROR] is False
    del session["bt_change_open"]
    bv._remember_open()
    assert session[bv.OPEN_MIRROR] is False


# ── config_view ─────────────────────────────────────────────────────────────


def test_refused_refresh_toasts_the_minutes_left_of_the_shared_window(monkeypatch):
    """config_view._refused_refresh: a second Sync or Clear within GLOBAL_REFRESH_COOLDOWN_S (15 min) is refused with
    the minutes left, rounded, and never "0 min"."""
    from src.ui.views import config_view as cv

    page = _St()
    monkeypatch.setattr(cv, "st", page)
    monkeypatch.setattr(cv, "_last_global_refresh", [float("-inf")])
    assert cv._claim_global_refresh(now=1000.0) == 0.0
    wait = cv._claim_global_refresh(now=1060.0)          # a minute later: 15 min - 1 min
    assert wait == 840.0
    for w in (wait, 10.0, 899.0):
        cv._refused_refresh(w)
    toasts = page.said("toast")
    assert [a[0] for a, _ in toasts] == [
        "Data was refreshed moments ago. Try again in 14 min.",
        "Data was refreshed moments ago. Try again in 1 min.",
        "Data was refreshed moments ago. Try again in 15 min.",
    ]
    assert all(k == {"icon": "⏳"} for _, k in toasts)


def test_index_files_dialog_counts_rows_and_names_nse_placeholders(monkeypatch, tmp_path):
    """config_view._index_files_dialog (the "Index files on disk" button): rows under the header, blank lines left
    out; one DUMMY row named, several counted; the file's time in IST; a missing file said."""
    from src.ui.views import config_view as cv

    head = "Company Name,Industry,Symbol,Series,ISIN Code\n"
    one = tmp_path / "ind_nifty50list.csv"
    one.write_text(head + "Alpha Ltd.,Banks,ALPHA,EQ,INE000A01011\nDummy Heg Ltd.,Capital Goods,DUMMYHEG,EQ,DUM1\n\n",
                   encoding="utf-8")
    two = tmp_path / "ind_niftysmallcap250list.csv"
    two.write_text(head + "A Ltd.,Banks,DUMMYA,EQ,D1\nB Ltd.,Banks,DUMMYB,EQ,D2\nC Ltd.,Power,CEE,EQ,INE3\n",
                   encoding="utf-8")
    stamp = datetime(2026, 11, 20, 10, 0, tzinfo=UTC).timestamp()      # 15:30 in India
    for f in (one, two):
        os.utime(f, (stamp, stamp))
    gone = tmp_path / "ind_niftymicrocap250_list.csv"
    monkeypatch.setattr(cv, "INDICES_LOCAL", {"NIFTY 50": str(one), "NIFTY SMALLCAP 250": str(two),
                                              "NIFTY MICROCAP 250": str(gone)})
    page = _St()
    monkeypatch.setattr(cv, "st", page)
    cv._index_files_dialog.__wrapped__()        # the body the @st.dialog opens
    lines = [a[0] for a, _ in page.said("caption")]
    kb = {f: f"{f.stat().st_size / 1024:.1f}" for f in (one, two)}
    assert lines[:3] == [
        f"**Nifty 50**: `2` rows in NSE's file (one is NSE's placeholder DUMMYHEG) ({kb[one]} KB) · 20 Nov 2026, 15:30 IST",
        f"**Nifty Smallcap 250**: `3` rows in NSE's file (2 are NSE's placeholders) ({kb[two]} KB) · 20 Nov 2026, 15:30 IST",
        f"**Nifty Microcap 250**: File missing at `{gone}`",
    ]
    assert len(lines) == 4 and lines[3].startswith("A list can hold more rows than its name:")


def test_index_files_dialog_reads_a_quoted_name_with_a_comma_as_one_field(monkeypatch, tmp_path):
    """S264 X00-010: split on bare commas, "Heg, Ltd." pushed the Symbol to the fourth column, so the DUMMY row went
    unnamed. Read as CSV it is named. None of NSE's six files on 3 Dec has a quoted field, so no count moves today."""
    from src.ui.views import config_view as cv

    f = tmp_path / "ind_nifty50list.csv"
    f.write_text('Company Name,Industry,Symbol,Series,ISIN Code\n"Dummy Heg, Ltd.",Capital Goods,DUMMYHEG,EQ,DUM1\n'
                 'Alpha Ltd.,Banks,ALPHA,EQ,INE000A01011\n', encoding="utf-8")
    monkeypatch.setattr(cv, "INDICES_LOCAL", {"NIFTY 50": str(f)})
    page = _St()
    monkeypatch.setattr(cv, "st", page)
    cv._index_files_dialog.__wrapped__()
    assert "`2` rows in NSE's file (one is NSE's placeholder DUMMYHEG)" in page.said("caption")[0][0][0]


def test_spike_sessions_dialog_says_how_each_is_handled_and_lists_every_row(monkeypatch):
    """config_view._spike_sessions_dialog (the "All sessions, by date" button): two captions on how a flagged session
    is handled, then every row in the order Data health passed them (newest first)."""
    from src.ui.views import config_view as cv

    said, shown = [], []
    monkeypatch.setattr(cv.kit, "caption", said.append)
    monkeypatch.setattr(cv, "render_saas_table", shown.append)
    rows = [{"Date": "2 Dec 2026", "Symbol": "AAA", "Move": "−50.0%", "Ratio": "0.5000", "Looks Like": "1:1 bonus",
             "Kind": "Split / bonus"},
            {"Date": "1 Oct 2026", "Symbol": "BBB", "Move": "−31.2%", "Ratio": "–", "Looks Like": "–",
             "Kind": "Possible demerger"}]
    cv._spike_sessions_dialog.__wrapped__(rows)
    assert len(said) == 2
    assert said[0].startswith("Each is neutralised in memory before ranking and in the backtest")
    assert "Stored prices are never edited" in said[0]
    assert said[1].startswith("A split or bonus should have been adjusted away by the data provider")
    assert len(shown) == 1
    pd.testing.assert_frame_equal(shown[0], pd.DataFrame(rows))


class _NoSecrets:
    def get(self, *args):
        raise FileNotFoundError("no secrets.toml")


def _sync_row(monkeypatch, *, secrets, pressed: bool, claim: float = 0.0, start=(True, "")):
    from src.core import sync_all
    from src.ui.views import config_view as cv

    page = _St(secrets=secrets, button=pressed)
    notes, started = [], []
    monkeypatch.setattr(cv, "st", page)
    monkeypatch.setattr(cv.kit, "note", lambda lead, text="", *, kind: notes.append((lead, text, kind)))
    monkeypatch.setattr(sync_all, "claim", lambda now=None: claim)
    monkeypatch.setattr(sync_all, "start", lambda token, repo, post=None: started.append((token, repo)) or start)
    cv._sync_all_row()
    return page, notes, started


def test_sync_all_row_without_a_token_is_disabled_and_says_what_it_needs(monkeypatch):
    """config_view._sync_all_row (owner only): with no GITHUB_DISPATCH_TOKEN, or no secrets file, the button is
    disabled and a caption names the secret; nothing starts."""
    for secrets in (_NoSecrets(), {"GITHUB_DISPATCH_TOKEN": ""}):
        page, notes, started = _sync_row(monkeypatch, secrets=secrets, pressed=False)
        ((label,), kw), = page.said("button")
        assert label == "Sync everything behind" and kw["key"] == "btn_sync_all" and kw["disabled"] is True
        assert [a[0] for a, _ in page.said("caption")] == [
            "Needs GITHUB_DISPATCH_TOKEN in the app’s secrets: this repository, Actions read and write."]
        assert notes == [] and started == []


def test_sync_all_row_press_starts_once_and_says_what_happened(monkeypatch):
    """_sync_all_row with a token: a press inside the ten-minute window says the minutes left and starts nothing; a
    press outside it dispatches with the token and the repository, then says started (with the runs link) or why
    not, in amber."""
    from src.core.config import PRICE_SNAPSHOT_REPO

    page, notes, started = _sync_row(monkeypatch, secrets={"GITHUB_DISPATCH_TOKEN": "tok"}, pressed=False)
    assert page.said("button")[0][1]["disabled"] is False and not page.said("caption") and notes == []

    _, notes, started = _sync_row(monkeypatch, secrets={"GITHUB_DISPATCH_TOKEN": "tok"}, pressed=True, claim=125.0)
    assert notes == [("Started moments ago.", "Try again in 2 min.", "info")] and started == []

    page, notes, started = _sync_row(monkeypatch, secrets={"GITHUB_DISPATCH_TOKEN": "tok"}, pressed=True,
                                     start=(True, "Each job whose files are behind runs in turn."))
    assert started == [("tok", PRICE_SNAPSHOT_REPO)]
    assert notes == [("Started.", "Each job whose files are behind runs in turn.", "info")]
    assert [a[0] for a, _ in page.said("caption")] == [
        f"[What it started](https://github.com/{PRICE_SNAPSHOT_REPO}/actions/workflows/screener_catchup.yml)"]

    page, notes, _ = _sync_row(monkeypatch, secrets={"GITHUB_DISPATCH_TOKEN": "tok"}, pressed=True,
                               start=(False, "GitHub refused (403)."))
    assert notes == [("The sync could not start.", "GitHub refused (403).", "warning")]
    assert not page.said("caption")


# ── watchlist_view ──────────────────────────────────────────────────────────


def test_save_from_input_saves_the_box_and_an_empty_box_empties_the_list(session):
    """watchlist_view._save_from_input, the Save button's on_click: symbols upper-cased, a repeat kept once, any of
    , ; or a new line between them; an emptied box saved empties the list ("clear the box and save")."""
    from src.ui import watchlist_store
    from src.ui.views import watchlist_view as wv

    session["wl_input_main"] = " tcs, abb;TCS\nm&m "
    wv._save_from_input()
    assert watchlist_store.symbols() == ["TCS", "ABB", "M&M"]
    assert session["_wl_write"] == "TCS,ABB,M&M"
    session["_wl_seen"] = "TCS,ABB,M&M"              # the browser has reported the list back
    session["wl_input_main"] = ""
    wv._save_from_input()
    assert watchlist_store.symbols() == [] and session["_wl_write"] == ""


def test_remove_picked_takes_the_picked_stock_off_and_clears_the_pick(session):
    """watchlist_view._remove_picked, the "Remove a stock" pills' on_change; no pick changes nothing."""
    from src.ui import watchlist_store
    from src.ui.views import watchlist_view as wv

    session["wl_text"] = "TCS,ABB,INFY"
    session["wl_remove_pick"] = "ABB"
    wv._remove_picked()
    assert watchlist_store.symbols() == ["TCS", "INFY"] and "wl_remove_pick" not in session
    assert session.pop("_wl_write") == "TCS,INFY"
    wv._remove_picked()
    assert watchlist_store.symbols() == ["TCS", "INFY"] and "_wl_write" not in session


def test_replace_swaps_a_renamed_symbol_in_place(session):
    """watchlist_view._replace, the "Replace with NEW" button: the new ticker takes the old one's place; when it is
    already listed it is kept once, at its first place."""
    from src.ui import watchlist_store
    from src.ui.views import watchlist_view as wv

    session["wl_text"] = "TCS,OLDCO,INFY"
    wv._replace("OLDCO", "NEWCO")
    assert watchlist_store.symbols() == ["TCS", "NEWCO", "INFY"]
    session["wl_text"] = "NEWCO,TCS,OLDCO"
    wv._replace("OLDCO", "NEWCO")
    assert watchlist_store.symbols() == ["NEWCO", "TCS"]


# ── core.membership_history (frozen 1-5 Dec: tests only) ────────────────────


@pytest.fixture
def history_file(monkeypatch, tmp_path):
    from src.core import membership_history as mh

    path = tmp_path / "membership_history.json"
    monkeypatch.setattr(mh, "HISTORY_FILE", str(path))
    return path


def _clock(monkeypatch, instant: datetime) -> None:
    from src.core import membership_history as mh

    class _Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return instant.astimezone(tz)

    monkeypatch.setattr(mh, "datetime", _Clock)


def test_india_today_is_the_date_in_india_not_on_the_server(monkeypatch):
    """membership_history.india_today: 20:00 UTC on 30 Nov 2026 is 01:30 on 1 Dec in India."""
    from src.core import membership_history as mh

    _clock(monkeypatch, datetime(2026, 11, 30, 20, 0, tzinfo=UTC))
    assert mh.india_today() == "2026-12-01"
    _clock(monkeypatch, datetime(2026, 11, 30, 18, 29, tzinfo=UTC))      # 23:59 in India
    assert mh.india_today() == "2026-11-30"


def test_clean_drops_placeholders_and_junk_and_sorts_once():
    """membership_history._clean: upper case, stripped, one each, sorted; NSE's DUMMY rows, a one-letter cell, a blank
    and a NaN are not members (tickers.is_tradeable_symbol)."""
    from src.core import membership_history as mh

    assert mh._clean([" tcs", "TCS", "abb ", "DummyHEG", "x", "", float("nan"), "M&M"]) == ["ABB", "M&M", "TCS"]
    assert mh._clean([]) == []


def test_load_history_migrates_the_single_index_shape_through_clean(history_file):
    """membership_history.load_history's migration, _clean's one reader today: the old one-index file becomes the
    `indices` shape, its baseline cleaned, its changes kept as they were."""
    from src.core import membership_history as mh

    changes = [{"date": "2021-11-01", "added": ["CCC"], "removed": []}]
    history_file.write_text(json.dumps({"index": " NIFTY TOTAL MARKET ", "changes": changes,
                                        "baseline": {"date": "2021-10-29", "symbols": ["tcs", "DUMMYX", "abb", "TCS"]}}))
    assert mh.load_history() == {"schema_version": 2, "indices": {"NIFTY TOTAL MARKET": {
        "baseline": {"date": "2021-10-29", "symbols": ["ABB", "TCS"]}, "changes": changes}}}


def test_record_snapshot_sets_a_baseline_then_appends_real_changes(history_file, monkeypatch):
    """membership_history.record_snapshot: first sight of an index sets its baseline from the previous list; a change
    is (added, removed) without placeholders; a second change the same day joins that day's entry; no change adds
    nothing; with no date given, the day is India's."""
    from src.core import membership_history as mh

    def saved():
        return json.loads(history_file.read_text(encoding="utf-8"))

    assert mh.record_snapshot("NIFTY 50", ["AAA", "bbb", "DUMMYZ"], ["BBB", "CCC"], observed_on="2026-11-02") == (
        ["CCC"], ["AAA"])
    assert saved() == {"schema_version": 2, "indices": {"NIFTY 50": {
        "baseline": {"date": "2026-11-02", "symbols": ["AAA", "BBB"]},
        "changes": [{"date": "2026-11-02", "added": ["CCC"], "removed": ["AAA"]}]}}}
    assert history_file.read_text(encoding="utf-8").endswith("}\n")

    assert mh.record_snapshot("NIFTY 50", ["BBB", "CCC"], ["BBB", "CCC", "DDD"], observed_on="2026-11-02") == (
        ["DDD"], [])
    assert mh.record_snapshot("NIFTY 50", ["BBB", "CCC", "DDD"], ["DDD", "CCC", "BBB"], observed_on="2026-11-03") == (
        [], [])
    assert mh.record_snapshot("NIFTY 50", ["BBB", "CCC", "DDD"], ["BBB", "DDD"], observed_on="2026-11-04") == (
        [], ["CCC"])
    assert saved()["indices"]["NIFTY 50"]["changes"] == [
        {"date": "2026-11-02", "added": ["CCC", "DDD"], "removed": ["AAA"]},
        {"date": "2026-11-04", "added": [], "removed": ["CCC"]}]

    _clock(monkeypatch, datetime(2026, 11, 30, 20, 0, tzinfo=UTC))
    assert mh.record_snapshot("NIFTY NEXT 50", ["AAA"], ["AAA", "EEE"]) == (["EEE"], [])
    nxt = saved()["indices"]["NIFTY NEXT 50"]
    assert nxt == {"baseline": {"date": "2026-12-01", "symbols": ["AAA"]},
                   "changes": [{"date": "2026-12-01", "added": ["EEE"], "removed": []}]}
    assert set(saved()["indices"]) == {"NIFTY 50", "NIFTY NEXT 50"}


# ── storage.reader (frozen 1-5 Dec: tests only) ─────────────────────────────


def _published(monkeypatch, tmp_path):
    """One parquet published by scripts/r2_publish.py over the shared stub S3 client (tests/_r2_stub.py)."""
    from scripts import r2_publish
    from src.storage import publish as storage_publish   # publish() lives here (S264 C12-016)

    client = stub.Client()
    adapter = stub.archive(client)
    monkeypatch.setattr(storage_publish, "R2Archive", lambda _config: adapter)
    monkeypatch.setattr(storage_publish.R2Config, "from_env", classmethod(lambda cls: None))
    frame = pd.DataFrame({"Symbol": ["AAA", "BBB"], "Close": [100.5, 2001.25]},
                         index=pd.to_datetime(["2026-12-01", "2026-12-01"]))
    path = tmp_path / "prices.parquet"
    frame.to_parquet(path)
    sha = r2_publish.publish(path, dataset="prices/screener", source="screener", key_root="archive/prices/screener",
                             pipeline_version="test", release_tag="data-latest")
    return client, adapter, frame, sha


def test_read_parquet_gives_back_the_published_frame(monkeypatch, tmp_path):
    """R2DatasetReader.read_parquet: the frame a publication wrote, read back through its current pointer and its
    manifest's SHA and size checks."""
    from src.storage.reader import R2DatasetReader

    _, adapter, frame, sha = _published(monkeypatch, tmp_path)
    reader = R2DatasetReader(adapter)
    ref = reader.resolve_current("prices/screener")
    assert ref.revision_sha256 == sha and ref.as_of == "2026-12-01"
    pd.testing.assert_frame_equal(reader.read_parquet(ref), frame)


def test_read_parquet_refuses_an_object_changed_after_publication(monkeypatch, tmp_path):
    """R2DatasetReader.read_parquet: one byte changed in the stored object (same size, so HEAD passes) raises the
    integrity error before any parquet is parsed."""
    from src.storage.reader import R2DatasetIntegrityError, R2DatasetReader

    client, adapter, _, _ = _published(monkeypatch, tmp_path)
    reader = R2DatasetReader(adapter)
    ref = reader.resolve_current("prices/screener")
    body = client.store[ref.object_key]
    client.store[ref.object_key] = body[:-1] + bytes([body[-1] ^ 0xFF])
    with pytest.raises(R2DatasetIntegrityError, match="SHA mismatch"):
        reader.read_parquet(ref)
