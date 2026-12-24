"""NSE's holiday list refreshes itself, and a year it does not cover is "cannot tell" (owner, 15 Nov 2026)."""
import importlib.util
import sys
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import pytest

from src.core import market_time
from src.core.market_time import INDIA_TZ
from src.loaders import nse_calendar

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("sync_nse_holidays", ROOT / "scripts" / "sync_nse_holidays.py")
sh = importlib.util.module_from_spec(_spec)
sys.modules["sync_nse_holidays"] = sh
_spec.loader.exec_module(sh)

TODAY = date(2026, 11, 15)


def _api(*items):
    return {"CM": [{"tradingDate": d, "weekDay": "", "description": desc, "morning_session": None,
                    "evening_session": None, "Sr_no": i} for i, (d, desc) in enumerate(items, 1)]}


def _row(d, desc="Holiday", special=""):
    return {"date": d, "description": desc, "special_session": special, "source": "x"}


def test_parse_reads_nse_dates_and_its_muhurat_star():
    rows = sh.parse(_api(("26-Jan-2027", "Republic Day"), ("29-Oct-2027", "Diwali Laxmi Pujan*"),
                         ("bad", "skip me")), TODAY)
    assert [r["date"] for r in rows] == ["2027-01-26", "2027-10-29"]
    assert rows[1]["description"] == "Diwali Laxmi Pujan" and rows[1]["special_session"] == "muhurat"
    assert rows[0]["special_session"] == "" and "fetched 2026-11-15" in rows[0]["source"]


def test_the_committed_file_is_exactly_what_the_parser_writes_from_nse():
    # The 3 Oct file was made by hand; NSE's live list matched it on 15 Nov, date for
    # date, with the "*" on 8 Nov. Rebuilt through the parser, nothing may change.
    old = sh.read()
    as_api = _api(*[(pd.Timestamp(r["date"]).strftime("%d-%b-%Y"),
                     r["description"] + ("*" if r["special_session"] else "")) for r in old])
    merged, changes = sh.merge(old, sh.parse(as_api, TODAY), TODAY)
    assert changes == [] and merged == old


def test_merge_adds_a_new_year_and_never_rewrites_the_past():
    old = [_row("2026-10-20", "Dussehra"), _row("2026-12-25", "Christmas")]
    new = [_row("2026-10-20", "Dasara (renamed)"), _row("2026-12-25", "Christmas"), _row("2027-01-26", "Republic Day")]
    rows, changes = sh.merge(old, new, TODAY)
    assert [r["date"] for r in rows] == ["2026-10-20", "2026-12-25", "2027-01-26"]
    assert rows[0]["description"] == "Dussehra"                      # past: untouched
    assert changes == ["added 2027-01-26 Republic Day"]


def test_a_cancelled_future_holiday_goes_only_when_nse_gave_a_full_year():
    old = [_row("2027-03-04", "Holi"), _row("2027-01-26")]
    full = [_row(f"2027-{m:02d}-15") for m in range(1, 12) if m != 3]           # 10 days of 2027, no Holi
    rows, changes = sh.merge(old, full, TODAY)
    assert "2027-03-04" not in {r["date"] for r in rows} and any("removed 2027-03-04" in c for c in changes)
    half = [_row("2027-01-26")]                                              # a thin reply strips nothing
    rows, changes = sh.merge(old, half, TODAY)
    assert "2027-03-04" in {r["date"] for r in rows} and changes == []


def test_an_empty_reply_changes_nothing():
    try:
        sh.merge([_row("2026-12-25")], [], TODAY)
    except ValueError:
        return
    raise AssertionError("an empty NSE reply must be refused")


def test_coverage_warns_for_the_current_year_and_next_year_from_mid_december():
    only_2026 = [_row("2026-12-25")]
    assert sh.coverage_warnings(only_2026, date(2026, 11, 15)) == []
    assert any("2027" in w for w in sh.coverage_warnings(only_2026, date(2026, 12, 15)))
    assert any("does not cover 2027" in w for w in sh.coverage_warnings(only_2026, date(2027, 1, 4)))


def _lists_for(years):
    hol = {date(y, 1, 26): "Republic Day" for y in years}
    return lambda: (hol, set(), set())


def test_an_uncovered_year_is_cannot_tell_not_a_stale_chip(monkeypatch):
    monkeypatch.setattr(nse_calendar, "_lists", _lists_for([2026]))
    # Mon 4 Jan 2027, mid-morning: Fri 1 Jan would be "due", but 2027 is not on NSE's list, so the newest session the
    # list covers is judged (S309 L12: None handed the check to a flat rule that turned the chip amber at 01:00 on
    # Tue 5 Jan over Friday's prices).
    now = datetime(2027, 1, 4, 11, 0, tzinfo=INDIA_TZ)
    assert market_time.last_due_session(now=now) == date(2026, 12, 31)
    assert market_time.last_due_session(now=datetime(2027, 1, 5, 1, 0, tzinfo=INDIA_TZ)) == date(2026, 12, 31)
    assert market_time.last_due_session(now=datetime(2027, 1, 22, 10, 0, tzinfo=INDIA_TZ)) == date(2026, 12, 31)
    monkeypatch.setattr(nse_calendar, "_lists", _lists_for([2026, 2027]))
    assert market_time.last_due_session(now=now) == date(2027, 1, 1)


def test_the_rebalance_caveat_appears_only_for_an_uncovered_year(monkeypatch):
    monkeypatch.setattr(nse_calendar, "_lists", _lists_for([2026]))
    assert nse_calendar.holiday_caveat(pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-01")) == ""
    note = nse_calendar.holiday_caveat(pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-01"))
    assert "2027" in note and "assumes none" in note
    assert nse_calendar.covers(2026) and not nse_calendar.covers(2027)


def test_the_sync_dates_its_run_by_indias_clock(monkeypatch, capsys):
    # S264 C01-020: today was the UTC clock plus a typed 5:30; it is market_time's Asia/Kolkata date.
    late = datetime(2030, 1, 1, 2, 0, tzinfo=INDIA_TZ)          # 20:30 UTC on 31 Dec 2029
    monkeypatch.setattr(market_time, "ist_now", lambda: late)
    monkeypatch.setattr(sh, "fetch", lambda: _api(("26-Jan-2030", "Republic Day")))
    monkeypatch.setattr(sh, "read", lambda path=sh.OUT: [])

    def write(*_a, **_k):
        raise AssertionError("a dry run writes nothing")

    monkeypatch.setattr(sh, "write", write)
    seen, parse = [], sh.parse
    monkeypatch.setattr(sh, "parse", lambda payload, today: seen.append(today) or parse(payload, today))
    assert sh.main(["--dry-run"]) == 0
    assert seen == [date(2030, 1, 1)]
    assert "1 days for 2030" in capsys.readouterr().out
    for name in ("sync_nse_holidays.py", "sync_nse_reference.py"):
        assert "minutes=30" not in (ROOT / "scripts" / name).read_text(encoding="utf-8"), name


def test_the_nightly_reference_sync_fetches_the_list_without_going_red():
    wf = (ROOT / ".github" / "workflows" / "nse_reference_sync.yml").read_text(encoding="utf-8")
    assert "python scripts/sync_nse_holidays.py || echo" in wf
    assert wf.index("sync_nse_holidays.py") < wf.index("git add -A data/reference/nse/")


# NSE/CMTR/78111, 22 Dec 2026, as pdftotext -layout prints it (shortened: the notes and the signature left out).
CIRCULAR = """National Stock Exchange of India Limited
Circular
  Department: CAPITAL MARKET SEGMENT
  Download Ref No: NSE/CMTR/78111                              Date: December 22, 2026

 Trading holidays for the calendar year 2027

        Sr. no.             Date               Day               Holiday Description
           1      January 26,2027          Tuesday                   Republic Day
           2      March 10,2027            Wednesday           Id-Ul-Fitr (Ramadan Eid)
           3      March 22,2027            Monday                         Holi
           4      March 26,2027            Friday                    Good Friday
           5      April 14,2027            Wednesday      Dr. Baba Saheb Ambedkar Jayanti
           6      April 15,2027            Thursday                Shri Ram Navami
           7      April 19, 2027           Monday                Shri Mahavir Jayanti
           8      May 17,2027              Monday                       Bakri Id
           9      June 16,2027             Wednesday                  Muharram
          10      October 29,2027          Friday                Diwali Laxmi Pujan*
 *Muhurat Trading will be conducted on Friday, October 29,2027. Timings of Muhurat Trading shall be notified

         Sr.no.            Date                Day              Holiday Description
            1      March 06, 2027           Saturday               Mahashivratri
            2      May 01, 2027             Saturday              Maharashtra Day
            3      August 15, 2027          Sunday               Independence Day
            4      September 04, 2027       Saturday              Ganesh Chaturthi
            5      October 02, 2027         Saturday           Mahatma Gandhi Jayanti
National Stock Exchange of India Limited
          6       October 09, 2027      Saturday               Dussehra
          7       October 30, 2027      Saturday          Diwali-Balipratipada
          8       November 14, 2027     Sunday     Prakash Gurpurb Sri Guru Nanak Dev
          9       December 25, 2027     Saturday               Christmas
"""


def test_nse_s_circular_gives_the_committed_2027_rows():
    """The owner's find (24 Dec 2026): the circular was out while the API still returned 2026 alone."""
    rows = sh.parse_circular(CIRCULAR)
    held = {r["date"]: r["special_session"] for r in sh.read() if r["date"].startswith("2027")}
    assert len(rows) == 19 and {r["date"]: r["special_session"] for r in rows} == held
    assert [r["date"] for r in rows if r["special_session"]] == ["2027-10-29"]
    assert rows[0]["source"] == "NSE circular NSE/CMTR/78111, December 22, 2026"


def test_a_misread_circular_is_refused():
    for bad, why in ((CIRCULAR.replace("Tuesday ", "Monday  ", 1), "a wrong weekday"),
                     (CIRCULAR.replace("CAPITAL MARKET SEGMENT", "FUTURES & OPTIONS"), "another segment"),
                     (CIRCULAR.replace("           3      March 22,2027            Monday                         Holi\n", ""), "a line lost"),
                     (CIRCULAR.split("         Sr.no.")[0], "the weekend table lost"), ("", "nothing read")):
        with pytest.raises(ValueError):
            sh.parse_circular(bad)
            pytest.fail(why)


def test_the_circular_s_year_outlives_an_api_that_lacks_it():
    """The nightly run after it: the API still returns 2026 alone, and strips nothing of 2027; once it has 2027 it leads."""
    today = date(2026, 12, 24)
    old = [_row("2026-12-25", "Christmas"), *sh.parse_circular(CIRCULAR)]
    rows, changes = sh.merge(old, [_row(f"2026-{m:02d}-15") for m in range(1, 13)], today)
    assert [r for r in rows if r["date"] > "2027"] == old[1:] and not any("2027" in c for c in changes)
    rows, changes = sh.merge(old, [{**r, "source": "api"} for r in old[1:] if r["date"] != "2027-06-16"], today)
    assert changes == ["removed 2027-06-16 Muharram (no longer on NSE's 2027 list)"]
