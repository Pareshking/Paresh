"""BSE's weekly table never skips a session for good (scripts/bse_bhavcopy.py, S264 C10-016).

The weekly refresh (bse_daily.yml) downloads only the sessions after the published table's last day, so a day
left out of a run is never asked again: a file that does not parse, and a run where BSE served a page for every day
(read as "no file"), must stop the run instead of publishing a table that is short or unchanged.
"""
from __future__ import annotations

import argparse

import pandas as pd
import pytest

from scripts import bse_bhavcopy as bb

UDIFF = ("FinInstrmId,FinInstrmNm,SctySrs,OpnPric,HghPric,LwPric,ClsPric,PrvsClsgPric,TtlNbOfTxsExctd,"
         "TtlTradgVol,TtlTrfVal,ISIN\n500325,RELIANCE INDUSTRIES LTD.,A,1500,1510,1490,1505,1498,100,1000,1505000,"
         "INE002A01018\n")


def test_a_file_that_does_not_parse_stops_the_build_and_nothing_is_written(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "U20261123.csv").write_text(UDIFF)
    (raw / "U20261124.csv").write_text("<html><body>Access denied</body></html>\n")
    args = argparse.Namespace(raw=str(raw), out=str(tmp_path / "bse_daily.parquet"), base=None)
    with pytest.raises(SystemExit) as stop:
        bb.build(args)
    assert stop.value.code == 1
    assert not (tmp_path / "bse_daily.parquet").exists()

    (raw / "U20261124.csv").unlink()            # every file parses: the table is built
    bb.build(args)
    assert list(pd.read_parquet(args.out)["date"].dt.strftime("%Y-%m-%d").unique()) == ["2026-11-23"]


def _download(monkeypatch, tmp_path, answer, start, end):
    monkeypatch.setattr(bb, "fetch_day", lambda day, out: answer(day))
    bb.download(argparse.Namespace(out=str(tmp_path), start=start, end=end, calendar=None, workers=2))


def test_a_week_with_no_file_on_every_day_is_bse_refusing_us(monkeypatch, tmp_path):
    with pytest.raises(SystemExit) as stop:
        _download(monkeypatch, tmp_path, lambda day: "none", "2026-11-28", "2026-12-04")
    assert stop.value.code == 1


def test_four_sessions_in_a_row_with_no_file_stop_the_run_holidays_not_counted(monkeypatch, tmp_path):
    # 24 Nov 2026 is an NSE holiday (Guru Nanak): 23, 25 and 26 Nov are three sessions in a row, not four.
    three = {pd.Timestamp(d) for d in ("2026-11-23", "2026-11-24", "2026-11-25", "2026-11-26")}
    _download(monkeypatch, tmp_path, lambda day: "none" if day in three else "udiff", "2026-11-20", "2026-11-30")
    four = three | {pd.Timestamp("2026-11-27")}
    with pytest.raises(SystemExit):
        _download(monkeypatch, tmp_path, lambda day: "none" if day in four else "udiff", "2026-11-20", "2026-11-30")


def test_what_bse_really_lacks_still_passes(monkeypatch, tmp_path):
    # 2, 3 and 6 Oct 2014: three weekday holidays in a row, the longest run since 2008 (data/benchmarks.csv), in a
    # year NSE's holiday list does not cover (2 Oct is a fixed holiday, so the check sees two); and a last day whose
    # file is not out yet.
    no_file = {pd.Timestamp(d) for d in ("2014-10-02", "2014-10-03", "2014-10-06", "2014-10-10")}
    _download(monkeypatch, tmp_path, lambda day: "none" if day in no_file else "udiff", "2014-09-29", "2014-10-10")
    # BSE's own 20 no-file sessions, June 2008 - January 2010, are not judged.
    _download(monkeypatch, tmp_path, lambda day: "none", "2009-06-01", "2009-06-30")
    status = pd.read_csv(tmp_path / "status.csv", index_col=0)
    assert len(status) == len(pd.bdate_range("2009-06-01", "2009-06-30"))


# --- the rest of C10-016: one to MAX_NO_FILE_RUN sessions with no file pass the download, and were lost for good ---

def _sessions_csv(tmp_path, days):
    path = tmp_path / "sessions.csv"
    pd.DataFrame({"nifty50": 1.0}, index=pd.DatetimeIndex(days, name="date")).to_csv(path)
    return str(path)


def test_a_session_inside_the_run_with_no_file_stops_the_build(tmp_path):
    """23 to 27 Nov 2026 (24 Nov a holiday): BSE served a page for 25 Nov, read as "no file", which the download
    lets through (one day, not more than MAX_NO_FILE_RUN). The next run starts after 27 Nov, so 25 Nov would never
    be asked again: the build writes nothing instead, and the next run asks for the week again."""
    raw = tmp_path / "raw"
    raw.mkdir()
    for d in ("20261123", "20261126", "20261127"):
        (raw / f"U{d}.csv").write_text(UDIFF)
    sessions = _sessions_csv(tmp_path, ["2026-11-20", "2026-11-23", "2026-11-25", "2026-11-26", "2026-11-27"])
    args = argparse.Namespace(raw=str(raw), out=str(tmp_path / "bse_daily.parquet"), base=None, sessions=sessions)
    with pytest.raises(SystemExit) as stop:
        bb.build(args)
    assert stop.value.code == 1
    assert not (tmp_path / "bse_daily.parquet").exists()
    (raw / "U20261125.csv").write_text(UDIFF)            # asked again: BSE's file this time
    bb.build(args)
    assert pd.read_parquet(args.out)["date"].nunique() == 4


def test_a_session_between_the_table_and_the_first_file_counts_too(tmp_path):
    base = tmp_path / "base.parquet"
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "U20261120.csv").write_text(UDIFF)
    bb.build(argparse.Namespace(raw=str(raw), out=str(base), base=None,
                                sessions=_sessions_csv(tmp_path, ["2026-11-20"])))
    (raw / "U20261120.csv").unlink()
    (raw / "U20261126.csv").write_text(UDIFF)            # 23 and 25 Nov: a page each; 24 Nov a holiday
    sessions = _sessions_csv(tmp_path, ["2026-11-20", "2026-11-23", "2026-11-25", "2026-11-26"])
    with pytest.raises(SystemExit):
        bb.build(argparse.Namespace(raw=str(raw), out=str(tmp_path / "new.parquet"), base=str(base),
                                    sessions=sessions))
    assert bb.lost_sessions([pd.Timestamp("2026-11-26")], pd.Timestamp("2026-11-21"), sessions) == [
        pd.Timestamp("2026-11-23"), pd.Timestamp("2026-11-25")]


def test_what_bse_has_never_had_is_not_called_lost(tmp_path):
    """BSE's own no-file days end in January 2010, and a missing weekend session is asked for again each week: neither
    is a session lost by a run."""
    sessions = _sessions_csv(tmp_path, ["2009-09-08", "2009-09-09", "2009-09-10", "2026-11-06", "2026-11-08",
                                        "2026-11-09"])
    assert bb.lost_sessions([pd.Timestamp("2009-09-07"), pd.Timestamp("2009-09-10")], None, sessions) == []
    assert bb.lost_sessions([pd.Timestamp("2026-11-06"), pd.Timestamp("2026-11-09")], None, sessions) == []


def test_after_the_session_file_ends_the_holiday_list_says_what_was_a_session(tmp_path):
    sessions = _sessions_csv(tmp_path, ["2026-11-20"])
    got = bb.lost_sessions([pd.Timestamp("2026-11-20"), pd.Timestamp("2026-11-27")], None, sessions)
    assert got == [pd.Timestamp(d) for d in ("2026-11-23", "2026-11-25", "2026-11-26")]   # 24 Nov: Guru Nanak


def test_an_announced_weekend_session_is_asked_for_and_asked_again_when_missing(tmp_path):
    """F98: BSE has a file for the Sunday Muhurat of 8 Nov 2026; the weekly walk took weekdays only."""
    muhurat = pd.Timestamp("2026-11-08")
    assert muhurat in bb.sessions("2026-11-06", "2026-11-10", None)
    assert pd.Timestamp("2026-11-07") not in bb.sessions("2026-11-06", "2026-11-10", None)
    base = tmp_path / "base.parquet"
    pd.DataFrame({"date": pd.to_datetime(["2026-11-06", "2026-11-09"])}).to_parquet(base)
    assert bb.missed_weekend_sessions(base, "2026-12-24") == [muhurat]
    pd.DataFrame({"date": pd.to_datetime(["2026-11-06", "2026-11-08", "2026-11-09"])}).to_parquet(base)
    assert bb.missed_weekend_sessions(base, "2026-12-24") == []


def _table(days: dict[str, list[float]]) -> pd.DataFrame:
    return pd.DataFrame([(pd.Timestamp(d), c) for d, x in days.items() for c in x], columns=["date", "close"])


def test_a_damaged_table_is_not_copied_over_a_good_one(tmp_path):
    """User, 28 Dec 2026: three monthly copies on R2 "with safety check"."""
    good = {"2026-11-02": [10.0, 20.0], "2026-11-03": [11.0, 21.0]}
    old = _table(good)
    assert bb.faults(_table({**good, "2026-11-04": [12.0]}), old) == []
    assert "1 sessions lost: 2026-11-02" in bb.faults(_table({"2026-11-03": [11.0, 21.0]}), old)[0]
    assert "fewer rows" in bb.faults(_table({**good, "2026-11-03": [32.0]}), old)[0]
    assert "fewer rows" in bb.faults(_table({**good, "2026-11-03": [32.0, float("nan")]}), old)[0]
    assert "closes changed on 1 of 2" in bb.faults(_table({**good, "2026-11-03": [11.0, 2100.0]}), old)[0]
    assert bb.faults(_table(good), old.iloc[:0]) == ["the copy it is compared with is empty"]
    new, base = tmp_path / "new.parquet", tmp_path / "old.parquet"
    _table({"2026-11-03": [11.0, 21.0]}).to_parquet(new)
    old.to_parquet(base)
    with pytest.raises(SystemExit, match="the last good copy stays"):
        bb.check(argparse.Namespace(out=str(new), base=str(base)))


def test_the_monthly_copy_is_checked_against_r2_before_it_is_published():
    step = (bb.ROOT / ".github/workflows/bse_daily.yml").read_text().split("- name: Publish to R2")[1]
    assert step.index("last/bse_daily.parquet'") < step.index("--mode check") < step.index("r2_publish.py")
