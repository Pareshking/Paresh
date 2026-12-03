
import pandas as pd
import pytest

from scripts.r2_session_continuity_audit import audit_sessions


def _write(tmp_path, rows):
    path = tmp_path / "sessions.parquet"
    pd.DataFrame(rows).to_parquet(path, index=False)
    return path


def test_valid_sessions(tmp_path):
    path = _write(
        tmp_path,
        [
            {"date": "2026-01-02", "market": "NSE", "is_session": True},
            {"date": "2026-01-05", "market": "NSE", "is_session": True},
        ],
    )
    result = audit_sessions(path)
    assert result["status"] == "PASS"
    assert result["rows"] == 2


_D2 = {"date": "2026-01-02", "market": "NSE", "is_session": True}
_D5 = {"date": "2026-01-05", "market": "NSE", "is_session": True}


# Each case must fail for its own reason: a bare RuntimeError would also be
# satisfied by an earlier check tripping on a malformed fixture.
@pytest.mark.parametrize(
    ("rows", "reason"),
    [
        ([_D5, _D2], "not monotonic"),
        ([_D2, _D2], "duplicated"),
        ([_D2 | {"market": "BSE"}], "non-NSE"),
        ([_D2 | {"is_session": False}], "non-session"),
        ([{"date": "2026-01-02", "market": "NSE"}], "missing required columns"),
    ],
)
def test_invalid_session_contracts(tmp_path, rows, reason):
    with pytest.raises(RuntimeError, match=reason):
        audit_sessions(_write(tmp_path, rows))


# S264 C12-013: the audit read no gaps, and an empty dataset passed.
def _sessions(tmp_path, dates):
    return _write(tmp_path, [{"date": d, "market": "NSE", "is_session": True} for d in dates])


def test_an_empty_dataset_fails(tmp_path):
    path = tmp_path / "sessions.parquet"
    pd.DataFrame({"date": pd.Series([], dtype="datetime64[ns]"), "market": pd.Series([], dtype=str),
                  "is_session": pd.Series([], dtype=bool)}).to_parquet(path, index=False)
    with pytest.raises(RuntimeError, match="no sessions"):
        audit_sessions(path)


def test_a_hole_in_the_last_year_fails_and_names_its_dates(tmp_path):
    days = pd.bdate_range("2026-01-01", "2026-11-30")
    kept = [d.date().isoformat() for d in days if not pd.Timestamp("2026-06-08") <= d <= pd.Timestamp("2026-06-26")]
    with pytest.raises(RuntimeError, match=r"1 gap\(s\) over 5 days .*2026-06-05 to 2026-06-29 \(24 days\)"):
        audit_sessions(_sessions(tmp_path, kept))


def test_a_holiday_gap_of_5_days_passes(tmp_path):
    # Thursday to Tuesday: a Friday holiday, the weekend and a Monday holiday.
    result = audit_sessions(_sessions(tmp_path, ["2026-03-26", "2026-03-31", "2026-04-01"]))
    assert result["gaps_over_max"] == 0 and result["longest_gap"] is None
    assert result["first_daily_date"] == "2026-03-26" and result["daily_dates"] == 3


def test_a_6_day_gap_in_the_last_year_fails(tmp_path):
    with pytest.raises(RuntimeError, match=r"2026-03-26 to 2026-04-01 \(6 days\)"):
        audit_sessions(_sessions(tmp_path, ["2026-03-26", "2026-04-01"]))


def test_an_older_hole_is_reported_not_failed(tmp_path):
    early = ["2023-01-06", "2023-01-13", "2023-01-20"]          # weekly, then 12 days to the daily stretch
    daily = [d.date().isoformat() for d in pd.bdate_range("2023-02-01", "2024-06-28")]
    result = audit_sessions(_sessions(tmp_path, early + daily))
    assert result["gaps_over_max"] == 3
    assert result["longest_gap"] == {"from": "2023-01-20", "to": "2023-02-01", "days": 12}
    assert result["first_daily_date"] == "2023-02-01" and result["daily_dates"] == len(daily)


def test_the_window_runs_back_365_days_from_the_last_session(tmp_path):
    # A hole that ends 366 days before the last session is outside the window; one that ends 365 days before is in it.
    last = pd.Timestamp("2026-12-01")
    for back, fails in ((366, False), (365, True)):
        end = last - pd.Timedelta(days=back)
        before = (end - pd.Timedelta(days=10)).date().isoformat()
        after = [d.date().isoformat() for d in pd.bdate_range(end + pd.Timedelta(days=1), last)]
        path = _sessions(tmp_path, [before, end.date().isoformat(), *after])
        if fails:
            with pytest.raises(RuntimeError, match="over 5 days within 365 days"):
                audit_sessions(path)
        else:
            assert audit_sessions(path)["gaps_over_max"] == 1
