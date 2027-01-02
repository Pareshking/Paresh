"""S197 (b): once a month every change in our eight index lists is set against NSE's notices. Nothing is written or switched on."""
import json
import pathlib
from datetime import date

import pandas as pd
import pytest
import yaml

from scripts import index_notices_month as im

nn, tm = im.nn, im.tm          # the same modules the script reads, whatever name they were imported under
ROOT = pathlib.Path(__file__).resolve().parents[1]
NOV, DEC = date(2026, 11, 25), date(2026, 12, 25)
NO_CHANGES = pd.DataFrame({"old": [], "new": [], "date": pd.to_datetime([])})
NOTICE = {"notice": "ind_prs01122026.pdf", "issued": "2026-12-01", "effective": "2026-12-10", "included": ["NEWCO"], "excluded": ["OLDCO"],
          "parts": {"nifty_500": {"included": ["NEWCO"], "excluded": ["OLDCO"]}}}


def _list(anchor, *changes):
    return {"current": {"date": "2026-12-20", "symbols": sorted(anchor)}, "anchor": {"date": "2026-12-20", "symbols": sorted(anchor)},
            "first": "2026-01-01", "changes": [{"date": d, "added": a, "removed": r} for d, a, r in changes]}


def _compare(monkeypatch, entry, notices, changes=NO_CHANGES, listings=None):
    from src.engine import membership
    monkeypatch.setattr(im, "LISTS", {"nifty_500": "Nifty 500"})
    monkeypatch.setattr(membership, "members_on", lambda e, day: set(e["anchor"]["symbols"]))
    return im.compare({"indices": {"nifty_500": entry}}, {"nifty_500": notices}, NOV, DEC, changes, listings or {})["Nifty 500"]


def _said(got):
    return {k: len(v) for k, v in got.items() if v}


def test_a_change_a_notice_names_is_accounted_for(monkeypatch):
    got = _compare(monkeypatch, _list({"NEWCO"}, ("2026-12-10", ["NEWCO"], ["OLDCO"])), [NOTICE])
    assert _said(got) == {"named": 2} and "ind_prs01122026.pdf" in got["named"][0]


def test_a_change_no_notice_names_is_for_a_person(monkeypatch):
    got = _compare(monkeypatch, _list({"OTHER"}, ("2026-12-10", ["OTHER"], [])), [])
    assert _said(got) == {"no notice": 1}


def test_a_notice_of_another_month_does_not_cover_it(monkeypatch):
    got = _compare(monkeypatch, _list({"NEWCO"}, ("2026-12-24", ["NEWCO"], ["OLDCO"])), [NOTICE | {"effective": "2026-10-10"}])
    assert _said(got) == {"no notice": 2}


def test_a_new_code_and_a_new_listing_need_no_notice(monkeypatch):
    codes = pd.DataFrame({"old": ["WAS"], "new": ["IS"], "date": pd.to_datetime(["2026-12-09"])})
    got = _compare(monkeypatch, _list({"IS", "SPLITOFF"}, ("2026-12-09", ["IS"], ["WAS"]), ("2026-12-15", ["SPLITOFF"], [])), [], codes,
                   {"SPLITOFF": pd.Timestamp("2026-12-15")})
    assert _said(got) == {"new code": 2, "new listing": 1}


def test_a_notice_the_list_never_took_in_is_a_warning_only_while_it_stands_against_it(monkeypatch):
    against = _compare(monkeypatch, _list({"OLDCO"}), [NOTICE])
    assert _said(against) == {"against a notice": 2}
    never = _compare(monkeypatch, _list({"NEWCO"}), [NOTICE])        # as if it had always been so: a line, not a warning
    assert _said(never) == {"never taken in": 2}


def test_a_held_notice_says_nothing(monkeypatch):
    assert _said(_compare(monkeypatch, _list({"OLDCO"}), [NOTICE | {"hold": "two lists"}])) == {}


def test_the_month_ends_on_the_25th():
    assert im.month_before(DEC) == NOV and im.month_before(date(2027, 1, 25)) == DEC and im.month_before(date(2027, 1, 2)) == DEC


def test_the_empty_boxes_of_the_workflow_are_the_defaults(monkeypatch):
    asked = []
    monkeypatch.setattr(im, "compare", lambda history, ledgers, since, today, changes, listings: asked.append((since, today)) or {})
    assert im.main(["--since", "", "--today", "2027-01-25"]) == 0 and im.main(["--since", "", "--today", ""]) == 0
    assert asked[0] == (DEC, date(2027, 1, 25)) and asked[1][0] == im.month_before(asked[1][1])


def test_december_as_it_was(capsys):
    """The real ledgers and the real lists, 25 November to 25 December 2026: nothing is left for a person."""
    assert im.main(["--today", "2026-12-25", "--since", "2026-11-25"]) == 0
    said = capsys.readouterr().out
    assert "Every change of the month is accounted for" in said and "::warning::" not in said
    assert "Nifty Total Market: " in said and "Nifty 1000: " in said and len([x for x in said.splitlines() if x[:5] == "Nifty"]) == 8


def test_read_again_finds_a_file_nse_changed_and_a_notice_we_lack(monkeypatch, tmp_path):
    ledger = tmp_path / "ledger.json"
    held = {"notice": "ind_prs01122026.pdf", "issued": "2026-12-01", "url": "u", "sha256": "other", "title": "t", "effective": "2026-12-10"}
    ledger.write_text(json.dumps({"notices": [held]}))
    monkeypatch.setattr(tm, "LEDGER", ledger)
    monkeypatch.setattr(nn, "LEDGER", ledger)
    monkeypatch.setattr(nn, "_get", lambda url, session: b"pdf")
    monkeypatch.setattr(nn, "_text", lambda pdf: "text")
    monkeypatch.setattr(nn, "listing", lambda html, since: [{"notice": "ind_prs01122026.pdf", "issued": "2026-12-01"}, {"notice": "ind_prs20122026.pdf", "issued": "2026-12-20"}])
    for module in (tm, nn):
        monkeypatch.setattr(module, "read", lambda text, title: {"effective": "2026-12-11"})
    count, differs = im.read_again(NOV)
    assert count == 2 and len(differs) == 6
    assert sum("NSE has changed the file" in d for d in differs) == 2 and sum("effective differ" in d for d in differs) == 2
    assert sum("ind_prs20122026.pdf is on NSE's page and not in" in d for d in differs) == 2


def test_an_empty_page_is_a_fault_not_a_clean_month(monkeypatch):
    monkeypatch.setattr(nn, "_get", lambda url, session: b"")
    monkeypatch.setattr(nn, "listing", lambda html, since: [])
    with pytest.raises(RuntimeError):
        im.read_again(NOV)


def test_it_is_started_by_hand_only_and_the_daily_readings_stay():
    """On a signal night the day's readings decide the list that is ranked (S309, S330): the monthly check never replaces them."""
    flow = yaml.safe_load((ROOT / ".github/workflows/index_notices_month.yml").read_text(encoding="utf-8"))
    assert list(flow[True]) == ["workflow_dispatch"] and flow["permissions"] == {"contents": "read"}
    for name in ("daily_sync.yml", "nse_reference_sync.yml"):
        text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
        assert "python scripts/total_market_notices.py" in text and "python scripts/nifty1000_notices.py" in text, name
