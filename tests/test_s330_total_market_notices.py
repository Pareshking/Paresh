"""S330: the Nifty Total Market's list (the 750) follows NSE's notices, so the list of a day, and a signal night's book, is
the same whether NSE has changed its file before our run, after it, or not at all.

NSE changes the file between the afternoon before a change takes effect and about 04:00 IST on the day; the signal
night's run is inside that (docs/archive/S278_REHEARSAL_2_2026-12-24.md, case "A-late"). The notices' words below are NSE's.
"""
import importlib.util
import itertools
import json
import pathlib

import pandas as pd
import pytest
import yaml

from scripts import check_index_anchor as cia
from scripts import total_market_notices as tm
from src.core import membership_history as mh
from src.engine import index_notices as ix
from src.engine import index_rules as ir
from src.engine import rebalance_calendar as rc
from src.engine.membership import members_on
from src.engine.nifty1000_backfill import members_at
from src.loaders import nse_calendar

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIRST_LEDGER = ROOT / "docs" / "archive" / "S330_total_market_notices.json"
REVIEWS = ROOT / "tests" / "fixtures" / "s330_reviews.json"          # the notices of 23 Feb and 10 Aug 2026
HISTORY = mh.load_history()["indices"]
NO_CHANGES = pd.DataFrame({"old": [], "new": [], "date": pd.to_datetime([])})
NAMES = {k: k.upper().replace("_", " ") for k in ir.SIZES}


def _table(name, out, into):
    def rows(codes):
        return "".join(f"     {i}      {c.title()} Ltd.                        {c}\n" for i, c in enumerate(codes, 1))
    return (f"1) {name}\n\nThe following company is being excluded:\n\n  Sr. No.       Company Name        Symbol\n{rows(out)}\n"
            f"The following company is being included:\n\n  Sr. No.       Company Name        Symbol\n{rows(into)}\n")


HEAD = "PRESS RELEASE\nMumbai, {issued}\n\n  Replacements in indices\n  These changes shall become effective from {day}.\n\n"
SEP_15 = (HEAD.format(issued="September 15, 2025", day="September 23, 2025 (close of September 22, 2025)")
          + _table("Nifty 500", ["PEL"], ["RELINFRA"]) + _table("Nifty Smallcap 250", ["PEL"], ["RELINFRA"])
          + _table("Nifty Microcap 250", ["RELINFRA"], ["KITEX"]) + _table("Nifty Total Market", ["PEL"], ["KITEX"]))
JUN_17 = """PRESS RELEASE
Mumbai, June 17, 2026
      Exclusion of Vedanta Power Ltd. and Vedanta Iron and Steel Ltd. from
                                 Nifty Indices
      NSE Indices Limited vide its press release dated April 23, 2026 had announced inclusion of Vedanta
      Aluminium Metal Ltd. (VAML), Vedanta Power Ltd. (VEDPOWER) and Vedanta Iron and Steel Ltd. (VISL) with dummy
      symbols "DUMMYVEDL1, DUMMYVEDL2 and DUMMYVEDL4" respectively, effective from April 30, 2026 (close of April 29, 2026).
      In accordance with the index methodology, as Vedanta Power Ltd. (VEDPOWER) and Vedanta Iron
      and Steel Ltd. (VISL) have not hit the lower price band, the Index Maintenance Sub-Committee (Equity) of NSE Indices Ltd.
      has decided to exclude Vedanta Power Ltd. (VEDPOWER) and Vedanta Iron and Steel Ltd. (VISL)
      from various indices as listed hereunder effective from June 19, 2026 (close of June 18, 2026).
        Sr. No.                      Index Name
           1      Nifty Next 50
           6      Nifty 500
          10      Nifty Total Market
"""
OCT_28 = """PRESS RELEASE
Mumbai, October 28, 2026
          Exclusion of Triveni Power Transmission Ltd. from Nifty Indices
      NSE Indices Limited vide its press release dated July 17, 2026 had announced inclusion of Triveni
      Power Transmission Ltd. (TRIVENIPT), with dummy symbol "DUMMYTRVN" on account of demerger of power transmission
      business from Triveni Engineering & Industries Ltd. in various indices effective from July 22, 2026.
      In accordance with the index methodology, as Triveni Power Transmission Ltd. has not hit the lower
      price band, the Index Maintenance Sub-Committee (Equity) of NSE Indices Ltd. has decided to exclude the company
      from various indices as listed hereunder effective from October 30, 2026 (close of October 29, 2026).
        Sr. No.          Index Name
           1      Nifty Microcap 250
           4      Nifty Total Market
"""
DEC_3 = OCT_28.replace("has decided to exclude the company\n", "has decided to exclude HEGRAPHITE\n")
SEP_3 = """PRESS RELEASE
Mumbai, September 03, 2026
          Corporate Action Adjustment for HEG Ltd. in Nifty indices
     In accordance with the index methodology, demerged entity HEG Graphite Ltd. with dummy Symbol
     DUMMYHEG shall be included at zero price without divisor adjustment in following indices effective
     from September 07, 2026 (close of September 04, 2026).
       Sr. No.   Index Name
          1      Nifty 500
          6      Nifty Total Market
"""


# --- reading a notice ---------------------------------------------------------------------------------------------

def test_a_replacement_that_moves_a_stock_between_the_parts_is_the_total_markets_own_change():
    r = tm.read(SEP_15, "Replacements in indices w.e.f. September 23, 2025")
    assert (r["effective"], r["kind"], r["excluded"], r["included"]) == ("2025-09-23", "table", ["PEL"], ["KITEX"])
    assert "hold" not in r and r["parts"]["nifty_500"] == {"included": ["RELINFRA"], "excluded": ["PEL"]}
    assert r["parts"]["nifty_microcap_250"] == {"included": ["KITEX"], "excluded": ["RELINFRA"]}


def test_without_its_own_table_the_change_is_its_parts():
    r = tm.read(SEP_15.split("1) Nifty Total Market")[0])
    assert (r["kind"], r["mentions"], r["excluded"], r["included"]) == ("its parts", True, ["PEL"], ["KITEX"])
    only_moves = HEAD.format(issued="May 04, 2026", day="May 12, 2026") + _table("Nifty 500", ["GONE"], ["UP"]) \
        + _table("Nifty Microcap 250", ["UP"], ["GONE"])
    r = tm.read(only_moves)
    assert r["mentions"] is False and not r["included"] + r["excluded"] and set(r["parts"]) == {"nifty_500", "nifty_microcap_250"}


def test_a_notice_whose_parts_disagree_is_not_used(tmp_path):
    r = tm.read(SEP_15.replace("KITEX", "OTHER", 1))       # the Microcap 250 takes another stock than the Total Market's table
    assert "do not agree" in r["hold"] and r["mentions"]
    path = tmp_path / "ledger.json"
    path.write_text(json.dumps({"notices": [{"issued": "2025-09-15", "notice": "n.pdf", **r}]}))
    assert ix.load(path) == []


@pytest.mark.parametrize("text, day, out", [(JUN_17, "2026-06-19", ["VEDPOWER", "VISL"]), (OCT_28, "2026-10-30", ["TRIVENIPT"]),
                                            (DEC_3, "2026-10-30", ["HEGRAPHITE"])])
def test_companies_named_in_a_sentence(text, day, out):
    r = tm.read(text)
    assert (r["effective"], r["kind"], r["excluded"], r["included"]) == (day, "index list", out, []) and "hold" not in r


def test_a_demergers_placeholder_moves_no_stock():
    r = tm.read(SEP_3)
    assert r["placeholders"] == ["DUMMYHEG"] and not r["mentions"] and "hold" not in r and "parts" not in r


@pytest.mark.parametrize("text, why", [
    (OCT_28.replace("(TRIVENIPT)", ""), "1 company name(s), 0 code(s)"),
    (JUN_17.replace("exclude Vedanta Power Ltd. (VEDPOWER)", "exclude Vedanta Power Ltd."), "2 company name(s), 1 code(s)"),
    (SEP_15.replace("effective from September 23, 2025", "effective soon"), "no effective day found"),
    (SEP_15.replace("     1      Kitex Ltd.", "     2      Kitex Ltd."), "a table did not read"),
    (OCT_28.replace("has decided to exclude the company", "has reviewed the company"), "no sentence that decides"),
])
def test_what_does_not_read_is_held_not_guessed(text, why):
    r = tm.read(text)
    assert r["mentions"] and why in r["hold"]


# --- which notices count on a night -------------------------------------------------------------------------------

def test_from_a_signal_on_the_list_is_the_next_books():
    assert [ix.horizon(d).isoformat() for d in ("2027-01-27", "2027-01-28", "2027-01-29", "2027-02-01", "2027-02-02")] == [
        "2027-01-28", "2027-02-02", "2027-02-02", "2027-02-02", "2027-02-03"]
    assert ix.horizon("2027-04-29").isoformat() == "2027-05-03"                 # the 1st is a Saturday
    assert ix.horizon("2026-11-27").isoformat() == ix.next_session("2026-11-27").isoformat()    # the rule before January's book


@pytest.mark.parametrize("month", [str(m) for m in pd.period_range("2027-01", "2027-11", freq="M")])
def test_the_book_is_the_same_whenever_nse_changes_its_file(month):
    """Every session near a month's end as an effective day, NSE's file changed before our run of the evening before, or
    only after it: the list shown on the signal night is the one the record reads for the book at any later time."""
    days = nse_calendar.sessions(pd.Period(month, "M").start_time, (pd.Period(month, "M") + 1).end_time)
    signal = rc.signal_of(month, rc._calendar_sessions(pd.Period(month, "M")))
    book, near = rc.member_day(signal), days.index(signal)
    for effective in days[near - 2:near + 7]:
        notice = {"issued": "2027-01-01", "notice": "n.pdf", "effective": f"{effective:%Y-%m-%d}", "included": ["NEW"], "excluded": ["OLD"]}
        seen = {}
        for late in (False, True):
            lists = {}
            for night in days[near - 4:near + 9]:
                changed = effective <= night if late else effective <= pd.Timestamp(ix.next_session(night))
                lists[night] = ix.follow({"KEPT", "NEW" if changed else "OLD"}, ix.due([notice], night), NO_CHANGES)[0]
            recorded = [v for night, v in lists.items() if night <= book][-1]     # members_on(the book's day)
            assert recorded == lists[signal], (month, effective, late)
            seen[late] = lists
        assert seen[False] == seen[True], (month, effective)


def test_after_its_week_nses_file_rules_once_it_has_carried_the_notice():
    n = {"issued": "2027-01-11", "effective": "2027-01-29", "included": ["NEW"], "excluded": ["OLD"]}
    assert ix.due([n], "2027-06-01") == [n]                                     # NSE's file never followed: the notice stands
    seen = {**n, "in_nse_file": "2027-01-29"}
    assert ix.due([seen], "2027-02-05") == [seen] and ix.due([seen], "2027-02-06") == []


def test_the_last_issued_notice_names_the_day(tmp_path):
    first = {"issued": "2027-01-11", "notice": "a.pdf", "effective": "2027-02-26", "mentions": True, "included": ["NEW"], "excluded": ["OLD", "GONE"],
             "parts": {"nifty_500": {"included": ["NEW"], "excluded": ["OLD"]}}}
    second = {"issued": "2027-01-20", "notice": "b.pdf", "effective": "2027-03-31", "mentions": True, "included": [], "excluded": ["OLD"],
              "parts": {"nifty_500": {"included": [], "excluded": ["OLD"]}}}
    path = tmp_path / "l.json"
    path.write_text(json.dumps({"notices": [second, first]}))
    got = ix.load(path)
    assert [(n["notice"], n["excluded"]) for n in got] == [("a.pdf", ["GONE"]), ("b.pdf", ["OLD"])]
    assert got[0]["parts"]["nifty_500"] == {"included": ["NEW"], "excluded": []}
    again = {**second, "issued": "2027-03-01", "notice": "c.pdf"}                # issued after the first took effect: another event
    path.write_text(json.dumps({"notices": [first, again]}))
    assert ix.load(path)[0]["excluded"] == ["OLD", "GONE"]


# --- a company under another code ---------------------------------------------------------------------------------

def _renamed(*rows):
    return pd.DataFrame([(a, b, pd.Timestamp(d)) for a, b, d in rows], columns=["old", "new", "date"])


@pytest.mark.parametrize("listed, out, into, want", [
    ({"HEGAM", "K"}, "HEG", "NEW", {"K", "NEW"}),            # the code changed between the notice and its day
    ({"HEG", "K"}, "HEGAM", "NEW", {"K", "NEW"}),            # NSE's list is late with the new code
    ({"HEG", "K"}, "HEG", "NEW", {"K", "NEW"}),              # both late
])
def test_a_leaver_under_another_code_leaves(listed, out, into, want):
    n = {"issued": "2026-09-20", "effective": "2026-09-30", "included": [into], "excluded": [out]}
    assert ix.follow(listed, [n], _renamed(("HEG", "HEGAM", "2026-09-22")))[0] == want


def test_a_joiner_under_another_code_is_not_listed_twice():
    n = {"issued": "2026-09-20", "effective": "2026-09-30", "included": ["HEG"], "excluded": []}
    codes = _renamed(("HEG", "HEGAM", "2026-09-22"))
    assert ix.follow({"HEGAM"}, [n], codes)[0] == {"HEGAM"} and ix.follow({"K"}, [n], codes)[0] == {"K", "HEGAM"}
    # A notice issued after the change that says HEG means the company now under that code.
    assert ix.follow({"HEGAM"}, [{**n, "issued": "2026-11-30"}], codes)[0] == {"HEGAM", "HEG"}


# --- the sum rule --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("effective, before, night", [("2026-03-30", "2026-03-29", "2026-03-27"), ("2026-09-30", "2026-09-29", "2026-09-29")])
def test_a_review_with_any_of_the_six_files_changed_is_not_held_and_gives_one_total_market(effective, before, night):
    """NSE's two reviews of 2026 (59 and 53 names), every one of the 64 mixes of old and new files for the parts. 30 March
    2027 has both a review and a signal."""
    notices = [n for n in json.loads(REVIEWS.read_text())["notices"] if n["effective"] == effective]
    assert len(notices) == 1 and ix.due(notices, night) == notices and ix.due(notices, pd.Timestamp(night) - pd.Timedelta(days=1)) == []
    old = {k: set(members_at(HISTORY[k], before)) for k in ir.SIZES if k != "nifty_1000"}
    new = {k: set(members_at(HISTORY[k], effective)) for k in old}
    after = ix.part_lists(notices)
    codes = {"HEG": "HEGAM", "MAHSCOOTER": "BAJAJNIV"}      # the record has the two under both codes, as the nightly is told
    total = after(ix.TOTAL_MARKET, old[ix.TOTAL_MARKET])
    assert total == new[ix.TOTAL_MARKET] == after(ix.TOTAL_MARKET, new[ix.TOTAL_MARKET])
    plain_held = 0
    for mix in itertools.product((False, True), repeat=len(tm.PARTS)):
        tonight = {**{k: new[k] if changed else old[k] for k, changed in zip(tm.PARTS, mix)}, ix.TOTAL_MARKET: total}
        assert ir.judge(tonight, old, after=after, renames=codes) == {}, mix
        plain_held += bool(ir.judge(tonight, old, renames=codes))
    assert plain_held in (62, 63)                                                       # without the notices the sums fail


def test_a_wrong_part_is_still_held_with_a_notice_due():
    notices = [n for n in json.loads(REVIEWS.read_text())["notices"] if n["effective"] == "2026-09-30"]
    old = {k: set(members_at(HISTORY[k], "2026-09-29")) for k in ir.SIZES if k != "nifty_1000"}
    after = ix.part_lists(notices)
    wrong = {**old, "nifty_midcap_150": (old["nifty_midcap_150"] - {sorted(old["nifty_midcap_150"])[5]}) | {"STRANGER"}}
    assert list(ir.judge(wrong, old, after=after)) == ["nifty_midcap_150"]


# --- the nightly step ----------------------------------------------------------------------------------------------

def _script(name):
    spec = importlib.util.spec_from_file_location(f"{name}_s330", ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NOTICE = {"issued": "2027-01-20", "notice": "ind_prs20012027.pdf", "effective": "2027-01-29", "mentions": True, "kind": "table"}


def _world(tmp_path, monkeypatch, notices, before=None, follows=(ix.TOTAL_MARKET,)):
    """The record and NSE's eight files as they stood on 20 Dec 2026, with a ledger of made-up notices."""
    umh = _script("update_membership_history")
    before = before or {k: set(members_at(HISTORY[k], "2026-12-20")) for k in ir.SIZES}
    hist, ledger = tmp_path / "membership_history.json", tmp_path / "total_market_notices.json"
    hist.write_text(json.dumps({"schema_version": 2, "indices": {
        k: {"baseline": {"date": "2026-12-01", "symbols": sorted(v)}, "changes": []} for k, v in before.items()}}))
    ledger.write_text(json.dumps({"notices": notices}))
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "NOTICES", dict.fromkeys(follows, ledger))
    monkeypatch.setattr(umh, "committed_list", lambda path: None)
    monkeypatch.setattr(umh, "RECORDED", {NAMES[k]: str(tmp_path / f"{k}.csv") for k in before})
    monkeypatch.setattr(umh, "TOTAL_MARKET_FILE", str(tmp_path / "nifty_total_market.csv"))

    def night(day, files):
        for k, symbols in files.items():
            (tmp_path / f"{k}.csv").write_text("Company Name,Industry,Symbol,Series,ISIN Code\n"
                                               + "".join(f"{s} Ltd.,Power,{s},EQ,X\n" for s in sorted(symbols)))
        monkeypatch.setattr(umh, "india_today", lambda: day)
        refused = umh.main()
        record = json.loads(hist.read_text())
        listed = set(pd.read_csv(tmp_path / "nifty_total_market.csv")["Symbol"])
        return refused, record, listed
    return before, night


def _swap(lists, out, into, keys):
    return {k: (v - {out}) | {into} if k in keys else v for k, v in lists.items()}


def _joins(before):
    out = sorted(before["nifty_microcap_250"])[3]
    keys = ("nifty_microcap_250", ix.TOTAL_MARKET)
    notice = {**NOTICE, "included": ["ZNEWCO"], "excluded": [out], "parts": {"nifty_microcap_250": {"included": ["ZNEWCO"], "excluded": [out]}}}
    return out, keys, notice


def test_the_signal_nights_list_is_the_same_with_nses_file_changed_before_or_after_the_run(tmp_path, monkeypatch, capsys):
    start = {k: set(members_at(HISTORY[k], "2026-12-20")) for k in ir.SIZES}
    out, keys, notice = _joins(start)
    got = {}
    for case in ("before the run", "after the run"):
        folder = tmp_path / case.replace(" ", "_")
        folder.mkdir()
        before, night = _world(folder, monkeypatch, [notice], start)
        changed = _swap(before, out, "ZNEWCO", keys)
        refused, record, listed = night("2027-01-27", before)
        assert refused == [] and listed == before[ix.TOTAL_MARKET]                # not due yet
        refused, record, listed = night("2027-01-28", changed if case == "before the run" else before)
        assert refused == [] and record["held_back"] == {} and "ZNEWCO" in listed and out not in listed and len(listed) == 750
        signal_night = members_on(record["indices"][ix.TOTAL_MARKET], "2027-02-01")
        refused, record, later = night("2027-01-29", changed)
        assert refused == [] and later == listed
        timeline = record["indices"][ix.TOTAL_MARKET]
        assert members_on(timeline, "2027-02-01") == signal_night == listed
        assert timeline["changes"] == [{"date": "2027-01-28", "added": ["ZNEWCO"], "removed": [out]}]
        got[case] = (listed, timeline)
        said = capsys.readouterr().out
        assert "::error::" not in said and "::warning::" not in said.replace("::warning::nifty_1000 holds", "")
    assert got["before the run"] == got["after the run"]


def test_the_nifty_500s_list_is_the_same_too_and_its_parts_are_recorded_as_served(tmp_path, monkeypatch, capsys):
    """S446: a stock that trades places between the 500 and the Microcap 250 leaves the Total Market as it is, and the
    Nifty 500's own book would hang on the hour NSE changed its file."""
    start = {k: set(members_at(HISTORY[k], "2026-12-20")) for k in ir.SIZES}
    down, up = sorted(start["nifty_smallcap_250"])[3], sorted(start["nifty_microcap_250"])[3]
    big = {"included": [up], "excluded": [down]}
    notice = {**NOTICE, "mentions": False, "included": [], "excluded": [], "parts": {
        "nifty_500": big, "nifty_smallcap_250": big, "nifty_microcap_250": {"included": [down], "excluded": [up]}}}
    assert ix.as_said_of("nifty_500", [notice])[0]["included"] == [up] and ix.as_said_of("nifty_50", [notice]) == []
    got = {}
    for case in ("before the run", "after the run"):
        folder = tmp_path / case.replace(" ", "_")
        folder.mkdir()
        before, night = _world(folder, monkeypatch, [notice], start, follows=(ix.TOTAL_MARKET, "nifty_500"))
        changed = {**_swap(before, down, up, ("nifty_500", "nifty_smallcap_250")),
                   "nifty_microcap_250": (before["nifty_microcap_250"] - {up}) | {down}}
        night("2027-01-27", before)
        refused, record, total = night("2027-01-28", changed if case == "before the run" else before)
        listed = set(pd.read_csv(folder / "nifty_500.csv")["Symbol"])
        assert refused == [] and record["held_back"] == {} and up in listed and down not in listed and len(listed) == 500
        assert total == before[ix.TOTAL_MARKET]
        refused, record, _total = night("2027-01-29", changed)
        timeline = record["indices"]["nifty_500"]
        assert refused == [] and members_on(timeline, "2027-02-01") == listed
        assert timeline["changes"] == [{"date": "2027-01-28", "added": [up], "removed": [down]}]
        got[case] = (listed, timeline)
        said = capsys.readouterr().out
        assert "::error::" not in said and "::warning::nifty_500" not in said
    assert got["before the run"] == got["after the run"]


def test_a_change_no_notice_named_is_recorded_as_nse_serves_it_and_said_after_a_signal(tmp_path, monkeypatch, capsys):
    before, night = _world(tmp_path, monkeypatch, [])
    out, keys, _notice = _joins(before)
    night("2027-01-28", before)
    capsys.readouterr()
    refused, record, listed = night("2027-01-29", _swap(before, out, "ZNEWCO", keys))
    assert refused == [] and "ZNEWCO" in listed
    said = capsys.readouterr().out
    assert f"::warning::{ix.TOTAL_MARKET}: +ZNEWCO -{out} recorded on 2027-01-29, after the signal of 28 Jan 2027" in said
    umh = _script("update_membership_history")
    assert umh.after_the_signal("k", "2027-02-01", ["A"], []) and umh.after_the_signal("k", "2027-02-02", ["A"], []) is None
    assert umh.after_the_signal("k", "2027-01-28", ["A"], []) is None


def test_a_notice_nses_file_never_follows_is_said_after_a_week(tmp_path, monkeypatch, capsys):
    start = {k: set(members_at(HISTORY[k], "2026-12-20")) for k in ir.SIZES}
    out, _keys, notice = _joins(start)
    before, night = _world(tmp_path, monkeypatch, [notice], start)
    night("2027-01-28", before)
    night("2027-02-04", before)
    assert "still does not carry" not in capsys.readouterr().out
    _refused, _record, listed = night("2027-02-08", before)
    assert "ZNEWCO" in listed and "NSE's file still does not carry ind_prs20012027.pdf" in capsys.readouterr().out


def test_without_the_ledger_the_list_is_nses_file_as_before(tmp_path, monkeypatch):
    before, night = _world(tmp_path, monkeypatch, [])
    (tmp_path / "total_market_notices.json").unlink()
    refused, record, listed = night("2027-01-28", before)
    assert refused == [] and listed == before[ix.TOTAL_MARKET] and record["indices"][ix.TOTAL_MARKET]["changes"] == []


# --- today: no list, rank or record moves -------------------------------------------------------------------------

def test_both_scripts_follow_the_same_three_indices():
    want = {"nifty_1000": ix.NIFTY_1000_LEDGER, ix.TOTAL_MARKET: ix.TOTAL_MARKET_LEDGER, "nifty_500": ix.TOTAL_MARKET_LEDGER}
    assert _script("update_membership_history").NOTICES == want == cia.NOTICES


@pytest.mark.parametrize("key, ledger", [(ix.TOTAL_MARKET, FIRST_LEDGER), ("nifty_500", ix.TOTAL_MARKET_LEDGER), ("nifty_1000", ix.NIFTY_1000_LEDGER)])
def test_no_list_of_1_january_moves(key, ledger):
    listed = set(members_at(HISTORY[key], "2027-01-01"))
    notices = ix.load_for(key, ledger)
    assert notices and ix.follow(listed, ix.due(notices, "2027-01-01")) == (listed, {})


def test_the_first_ledger_agrees_with_what_nses_files_said_since_october():
    """The record from 1 Oct 2026 is NSE's files as the nightly saw them, not the notices, so this is two sources."""
    notices = ix.load(FIRST_LEDGER)
    entry = HISTORY[ix.TOTAL_MARKET]
    assert [n["effective"] for n in notices] == ["2026-10-13", "2026-10-30", "2026-11-16", "2026-11-17", "2026-12-07", "2026-12-31"]
    for n in notices:
        on = set(members_at(entry, n["effective"]))
        assert set(n["included"]) <= on and not set(n["excluded"]) & on, n["notice"]
        earlier = set(members_at(entry, f"{pd.Timestamp(n['effective']) - pd.Timedelta(days=5):%Y-%m-%d}"))
        assert not set(n["included"]) & earlier and set(n["excluded"]) <= earlier, n["notice"]
    ledger = json.loads(FIRST_LEDGER.read_text())
    history = {"indices": {ix.TOTAL_MARKET: {**entry, "changes": [c for c in entry["changes"] if c["date"] <= "2027-01-01"]}}}
    assert tm.check(ledger, history, "2027-01-01") == []


# --- the morning's check -------------------------------------------------------------------------------------------

def test_the_check_warns_while_there_is_time():
    entry = {"baseline": {"date": "2026-12-01", "symbols": ["AAA", "BBB"]}, "changes": [{"date": "2027-01-10", "added": ["ODD"], "removed": []}]}
    def n(**kw):
        return {"issued": "2027-01-11", "notice": "n.pdf", "effective": "2027-01-29", "mentions": True, "included": [], "excluded": [], **kw}

    def said(*notices, today="2027-01-12", changes=NO_CHANGES):
        return tm.check({"notices": list(notices)}, {"indices": {ix.TOTAL_MARKET: entry}}, today, changes, {"ODD": pd.Timestamp("2027-01-11")})
    assert said(n(included=["NEW"], excluded=["AAA"])) == []
    assert "NOT used" in said(n(hold="no effective day found"))[0]
    assert "never held it" in said(n(excluded=["STRANGE"]))[0]
    assert said(n(excluded=["STRANGE"]), changes=_renamed(("STRANGE", "AAA", "2027-01-15"))) == []
    assert "no Nifty Total Market table" in said(n(kind="its parts", excluded=["AAA"]))[0]
    late = said(n(included=["NEW"], excluded=["AAA"]), today="2027-02-01")
    assert len(late) == 2 and "does not hold it" in late[0] and "still holds it" in late[1]
    plain = tm.check({"notices": []}, {"indices": {ix.TOTAL_MARKET: entry}}, "2027-01-12", NO_CHANGES, {})
    assert plain == ["2027-01-10: ODD added in the Nifty Total Market's record by NSE's file; no notice names it"]


class _Session:
    def __init__(self, pages):
        self.pages = pages

    def get(self, url, **_kw):
        body = self.pages.get(url.rsplit("/", 1)[1])
        return type("R", (), {"status_code": 200 if body else 404, "content": body or b""})()


def test_one_notice_that_cannot_be_read_does_not_stop_the_others(monkeypatch):
    row = "<li data-date=\"Jan {d}, 2027\"><p>x</p><a href='/Press_Release/{f}'>{t}</a></li>"
    page = row.format(d="11", f="ind_prs11012027.pdf", t="Replacements") + row.format(d="12", f="ind_prs12012027.pdf", t="Other")
    monkeypatch.setattr(tm.nn, "_text", lambda pdf: pdf.decode())
    ledger = {"parser": tm.PARSER, "notices": []}
    added, failed = tm.update(ledger, _Session({"press-release": page.encode(), "ind_prs12012027.pdf": OCT_28.encode()}))
    assert [n["notice"] for n in added] == ["ind_prs12012027.pdf"] == [n["notice"] for n in ledger["notices"]]
    assert len(failed) == 1 and failed[0].startswith("ind_prs11012027.pdf")
    added, failed = tm.update(ledger, _Session({"press-release": page.encode(), "ind_prs11012027.pdf": SEP_15.encode()}))
    assert [n["notice"] for n in added] == ["ind_prs11012027.pdf"] and failed == []      # asked for again the next run


# --- the anchor check marks what both hosts carry ------------------------------------------------------------------

def test_a_notice_both_hosts_carry_is_marked_once(tmp_path):
    path = tmp_path / "l.json"
    path.write_text(json.dumps({"notices": [{**NOTICE, "included": ["NEW"], "excluded": ["OLD"]}, {"notice": "s.pdf", "effective": None, "included": [], "excluded": []}]}))
    assert cia.mark_carried(path, {"a": {"NEW"}, "b": {"OLD"}}, "2027-01-29") == []
    assert cia.mark_carried(path, {"a": {"NEW"}, "b": {"NEW", "K"}}, "2027-01-30") == [NOTICE["notice"]]
    assert cia.mark_carried(path, {"a": {"NEW"}, "b": {"NEW", "K"}}, "2027-01-31") == []
    assert [n.get("in_nse_file") for n in json.loads(path.read_text())["notices"]] == ["2027-01-30", None]
    assert cia.mark_carried(tmp_path / "none.json", {"a": {"NEW"}}, "2027-01-30") == []
    assert set(cia.NOTICES) == set(_script("update_membership_history").NOTICES)


# --- the readers ---------------------------------------------------------------------------------------------------

def test_a_page_that_downloads_the_list_itself_follows_the_notices(tmp_path, monkeypatch):
    from src.loaders import notice_lists
    path = tmp_path / "l.json"
    path.write_text(json.dumps({"notices": [{**NOTICE, "included": ["ZNEWCO"], "excluded": ["BBB"]}]}))
    monkeypatch.setattr(ix, "TOTAL_MARKET_LEDGER", path)
    raw = "Company Name,Industry,Symbol,Series,ISIN Code\r\nA Ltd.,Power,AAA,EQ,X\r\nB Ltd.,Power,BBB,EQ,Y\r\n"
    text = notice_lists.total_market_text(raw, "2027-01-30")
    assert text == "Company Name,Industry,Symbol,Series,ISIN Code\r\nA Ltd.,Power,AAA,EQ,X\r\n,,ZNEWCO,,\r\n"
    assert notice_lists.total_market_text(raw, "2027-01-27") == raw
    monkeypatch.setattr(ix, "load", lambda *a, **k: 1 / 0)
    assert notice_lists.total_market_text(raw, "2027-01-30") == raw              # a page never fails for it
    source = (ROOT / "src" / "loaders" / "indices_loader.py").read_text()
    assert source.index('if prefer_local and idx_name == "NIFTY TOTAL MARKET":') < source.index("# Auto-persist fresh content")


def test_the_ultra_nano_list_leaves_out_what_a_due_notice_puts_in_the_750(tmp_path, monkeypatch):
    from scripts import build_extra_universe as bxu
    listed, ledger = tmp_path / "tm.csv", tmp_path / "l.json"
    listed.write_text("Symbol\nAAA\nBBB\nDUMMYX\n")
    ledger.write_text(json.dumps({"notices": [{**NOTICE, "included": ["ZNEWCO"], "excluded": ["BBB"]}]}))
    monkeypatch.setattr(bxu, "TOTAL_MARKET", listed)
    monkeypatch.setattr(ix, "TOTAL_MARKET_LEDGER", ledger)
    assert bxu._total_market() == {"AAA", "BBB"} == bxu._total_market("2027-01-27")
    assert bxu._total_market("2027-01-28") == {"AAA", "ZNEWCO"}


def test_the_nightly_job_ranks_the_list_the_notices_made():
    source = (ROOT / "scripts" / "sync_data.py").read_text()
    assert source.index("refused = update_membership_history.main()") < source.index("_total_market_on_file() != set(universe_df") \
        < source.index('symbols = universe_df["Symbol"].unique().tolist()')


def test_the_ledger_is_read_each_morning_and_before_the_evenings_lists():
    def steps(name, job):
        return yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text())["jobs"][job]["steps"]
    evening = [s.get("run", "") for s in steps("daily_sync.yml", "sync")]
    at = {word: next(i for i, r in enumerate(evening) if word in r) for word in
          ("total_market_notices.py", "build_extra_universe.py", "scripts/sync_data.py", "git add -A data/")}
    assert at["total_market_notices.py"] < at["build_extra_universe.py"] < at["scripts/sync_data.py"] < at["git add -A data/"]
    morning = [s.get("run", "") for s in steps("nse_reference_sync.yml", "sync")]
    assert next(i for i, r in enumerate(morning) if "total_market_notices.py" in r) < next(
        i for i, r in enumerate(morning) if "git add -A data/reference/nse/" in r)


# --- the rehearsal's case -------------------------------------------------------------------------------------------

def test_the_rehearsals_late_list_case_runs_the_nights_own_steps(tmp_path):
    from scripts import rehearse_january as rj
    labels = [s[0] for s in rj.night_steps(False)]
    for chosen in (rj.LATE_FULL, rj.LATE_LIST_ONLY):
        assert [x for x in labels if x in chosen] == list(chosen)               # the daily sync's order
    compile(rj.PLAN, "plan", "exec")
    text = "Company Name,Industry,Symbol,Series,ISIN Code\r\nA Ltd.,Power,AAA,EQ,X\r\nB Ltd.,Power,BBB,EQ,Y\r\n"
    assert rj.swap_row(text, "AAA", "C Ltd.,Power,CCC,EQ,Z") == (
        "Company Name,Industry,Symbol,Series,ISIN Code\r\nB Ltd.,Power,BBB,EQ,Y\r\nC Ltd.,Power,CCC,EQ,Z\r\n")
    with pytest.raises(SystemExit):
        rj.swap_row(text, "ABSENT", "C Ltd.,Power,CCC,EQ,Z")
    days = pd.bdate_range("2026-01-01", periods=260)
    close = pd.DataFrame({"UP": range(100, 360), "FLAT": 100.0, "NEW": [None] * 200 + [1.0] * 59 + [9.0], "IN": range(100, 620, 2)}, index=days)
    assert rj.strongest_outside(close.astype(float), {"UP", "FLAT", "NEW"}) == "UP"     # NEW has no year of closes, IN is a member
