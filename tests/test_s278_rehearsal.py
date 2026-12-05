"""S278: the rehearsal's synthetic sessions (scripts/rehearse_january.py)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("s278_rehearse", ROOT / "scripts" / "rehearse_january.py")
rj = importlib.util.module_from_spec(_spec)
sys.modules.setdefault(_spec.name, rj)
_spec.loader.exec_module(rj)


def _holidays(tmp_path, rows):
    p = tmp_path / "holidays.csv"
    pd.DataFrame(rows, columns=["date", "description", "special_session", "source"]).to_csv(p, index=False)
    return p


def test_sessions_skip_weekends_and_holidays_and_name_an_uncovered_year(tmp_path):
    hol = _holidays(tmp_path, [["2026-12-25", "Christmas", "", "x"]])
    days, uncovered = rj.sessions("2026-12-23", "2027-01-01", hol)
    assert [d.strftime("%m-%d") for d in days] == ["12-24", "12-28", "12-29", "12-30", "12-31", "01-01"]
    assert uncovered == [2027]


def test_a_wide_frame_gains_copies_of_its_last_row_and_keeps_the_rest(tmp_path):
    idx = pd.DatetimeIndex(["2026-12-03", "2026-12-04"])
    cols = pd.MultiIndex.from_tuples([("AAA", "Close"), ("AAA", "Volume")])
    f = pd.DataFrame([[10.0, 5.0], [11.0, 6.0]], index=idx, columns=cols)
    g = rj.extend_wide(f, [pd.Timestamp("2026-12-04"), pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-08")])
    assert list(g.index.strftime("%m-%d")) == ["12-03", "12-04", "12-07", "12-08"]
    assert g.loc["2026-12-08", ("AAA", "Close")] == 11.0 and g.loc["2026-12-07", ("AAA", "Volume")] == 6.0
    pd.testing.assert_frame_equal(g.iloc[:2], f)


def test_the_made_up_step_depends_only_on_the_name_and_the_date():
    days = [pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-31"), pd.Timestamp("2027-01-01")]
    a, b = rj.path("AAA", days, 0.015), rj.path("AAA", days[1:], 0.015)
    assert len(set(a.round(12))) == 3  # 30 Dec, 31 Dec and 1 Jan all differ: a fill a session off shows
    assert (rj.path("AAA", days, 0.015) == a).all() and not (rj.path("BBB", days, 0.015) == a).all()
    assert a[1] / a[0] == pytest.approx(b[0])  # the same step on 31 Dec whatever the start
    assert (rj.path("AAA", days, 0.0) == 1).all()


def test_a_wide_frame_moves_prices_but_not_volumes():
    idx = pd.DatetimeIndex(["2026-12-04"])
    cols = pd.MultiIndex.from_tuples([("AAA", "Close"), ("AAA", "Volume")])
    f = pd.DataFrame([[100.0, 5.0]], index=idx, columns=cols)
    days = [pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-08")]
    g = rj.extend_wide(f, days, 0.015)
    assert list(g[("AAA", "Close")].iloc[1:]) == pytest.approx(list(100 * rj.path("AAA", days, 0.015)))
    assert (g[("AAA", "Volume")] == 5.0).all()


def test_an_index_moves_the_same_under_each_files_name():
    f = pd.DataFrame({"date": ["2026-12-04"], "index": ["nifty50"], "close": [100.0], "source": ["nse"]})
    days = [pd.Timestamp("2026-12-07")]
    g = rj.extend_long(f, days, "index", 0.015, rj.benchmark_index_names())
    assert g["close"].iloc[-1] == pytest.approx(100 * rj.path("nifty_50", days, 0.015)[0])


def test_a_long_file_extends_only_the_series_still_current():
    f = pd.DataFrame({"date": ["2026-12-03", "2026-12-04", "2026-11-02"], "index": ["tm", "tm", "gone"],
                      "close": [1.0, 2.0, 9.0], "source": ["nse", "nse", "nse"]})
    g = rj.extend_long(f, [pd.Timestamp("2026-12-07")], "index")
    new = g.iloc[len(f):]
    assert new.to_dict("records") == [{"date": "2026-12-07", "index": "tm", "close": 2.0, "source": "rehearsal"}]


def test_prepare_writes_only_into_a_marked_sandbox(tmp_path):
    with pytest.raises(SystemExit, match="not a rehearsal sandbox"):
        rj.prepare(tmp_path, tmp_path / "s.parquet", tmp_path / "c.parquet", "2026-12-30")


def test_no_workflow_runs_the_rehearsal():
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "rehearse_january" not in wf.read_text(encoding="utf-8"), wf.name
