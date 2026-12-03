"""Executable contracts for Section-C historical evidence bootstrap."""

import json
from pathlib import Path

import pandas as pd
import pytest

from scripts import r2_historical_evidence_bootstrap as boot
from scripts.r2_publish import describe_parquet
from scripts.r2_historical_evidence_bootstrap import (
    INDEX_FILES,
    _membership_intervals,
    build_corporate_actions,
    build_membership,
    build_point_in_time_universe,
    build_trading_sessions,
    _sync_date,
)


ROOT = Path(__file__).resolve().parents[1]
# The frozen acceptance date (#152). Production passes the sync date (S264 C12-009: it was the default argument).
MEMBERSHIP_AS_OF = "2026-09-18"


def test_all_index_source_files_exist():
    assert all(path.is_file() for path in INDEX_FILES.values())


def test_membership_intervals_close_removed_symbols_and_stamp_open_intervals():
    history = {
        "index": "TEST",
        "baseline": {"date": "2026-08-01", "symbols": ["AAA", "BBB"]},
        "changes": [
            {"date": "2026-08-10", "removed": ["AAA"], "added": ["CCC"]},
            {"date": "2026-08-20", "removed": [], "added": []},
        ],
    }
    frame = _membership_intervals(history, as_of=MEMBERSHIP_AS_OF)
    aaa = frame.loc[frame["symbol"].eq("AAA")].iloc[0]
    bbb = frame.loc[frame["symbol"].eq("BBB")].iloc[0]
    ccc = frame.loc[frame["symbol"].eq("CCC")].iloc[0]

    assert set(frame["index"]) == {"nifty_total_market"}
    assert set(frame["as_of"]) == {MEMBERSHIP_AS_OF}
    assert aaa["effective_from"] == "2026-08-01"
    assert aaa["effective_to"] == "2026-08-09"
    assert pd.isna(bbb["effective_to"])
    assert pd.isna(ccc["effective_to"])
    assert bbb["evidence_date"] == "2026-08-20"
    assert ccc["evidence_date"] == "2026-08-20"


def test_real_membership_history_is_consistent_and_covers_sync_date(tmp_path):
    # The committed history is appended to by the daily sync, so assert its
    # invariants rather than its contents: a real index change (HEG -> HEGAM on
    # 2026-09-23) must not turn this test red.
    history = json.loads((ROOT / "data/membership_history.json").read_text())
    baseline_date = pd.Timestamp(history["baseline"]["date"])
    change_dates = [pd.Timestamp(change["date"]) for change in history["changes"]]
    assert change_dates == sorted(change_dates)
    assert all(date > baseline_date for date in change_dates)
    for change in history["changes"]:
        assert not set(change.get("added", [])) & set(change.get("removed", []))

    build_membership(tmp_path)
    frame = tmp_path / "membership_nifty_total_market.parquet"
    generated = pd.read_parquet(frame)
    sync_date = pd.Timestamp(_sync_date())
    assert generated["index"].eq("nifty_total_market").all()
    assert generated["as_of"].eq(_sync_date()).all()
    starts = pd.to_datetime(generated["effective_from"])
    ends = pd.to_datetime(generated["effective_to"])
    assert (starts <= sync_date).all()
    # The frozen acceptance date must still be covered (#152).
    assert (starts <= pd.Timestamp(MEMBERSHIP_AS_OF)).any(), "no membership rows cover the acceptance date"
    assert (ends.isna() | (ends >= starts)).all()
    for change in history["changes"]:
        if pd.Timestamp(change["date"]) > sync_date:
            continue
        for symbol in change.get("added", []):
            rows = generated.loc[generated["symbol"].eq(symbol)]
            assert change["date"] in set(rows["effective_from"])
        for symbol in change.get("removed", []):
            rows = generated.loc[generated["symbol"].eq(symbol)]
            assert rows["effective_to"].notna().any()
    assert describe_parquet(frame)["as_of"] == _sync_date()


def test_confirmed_trading_sessions_preserve_sparse_source_contract(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    path = build_trading_sessions(out)
    frame = pd.read_parquet(path)

    assert list(frame.columns) == [
        "date", "market", "is_session", "source", "evidence_date"
    ]
    assert frame["is_session"].all()
    assert frame["date"].is_monotonic_increasing
    payload = json.loads((ROOT / "data/nse_trading_days.json").read_text())
    expected_dates = sorted(set(payload.get("trading_days", [])))
    assert len(frame) == len(expected_dates)
    assert frame["date"].dt.strftime("%Y-%m-%d").tolist() == expected_dates


def _small_repo(tmp_path, monkeypatch, files: dict) -> Path:
    """A repository of a few hand-written data files, which the builders read instead of data/ (S264 T03-005)."""
    root = tmp_path / "repo"
    files = {"data/indices_sync_meta.json": {"timestamp": "2026-11-21T03:05:00+05:30"}, **files}
    for rel, payload in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setattr(boot, "ROOT", root)
    out = tmp_path / "out"
    out.mkdir()
    return out


def test_trading_sessions_from_a_small_file_are_sorted_unique_and_stamped(tmp_path, monkeypatch):
    out = _small_repo(tmp_path, monkeypatch, {"data/nse_trading_days.json": {
        "source": "NSE bhavcopy", "trading_days": ["2026-11-20", "2026-11-18", "2026-11-20"]}})
    frame = pd.read_parquet(boot.build_trading_sessions(out))
    assert frame["date"].dt.strftime("%Y-%m-%d").tolist() == ["2026-11-18", "2026-11-20"]
    assert set(frame["source"]) == {"NSE bhavcopy"} and set(frame["market"]) == {"NSE"}
    assert set(frame["evidence_date"]) == {"2026-11-21"}       # the sync date, not the last session


def test_no_confirmed_trading_session_stops_the_build(tmp_path, monkeypatch):
    out = _small_repo(tmp_path, monkeypatch, {"data/nse_trading_days.json": {"trading_days": []}})
    with pytest.raises(RuntimeError, match="no confirmed NSE trading sessions"):
        boot.build_trading_sessions(out)


def test_corporate_actions_from_a_small_log_keep_when_each_was_seen(tmp_path, monkeypatch):
    out = _small_repo(tmp_path, monkeypatch, {"data/corporate_actions_log.json": {"events": {
        "AAA|2026-10-01": {"symbol": "AAA", "date": "2026-10-01", "first_seen": "2026-10-03"},
        "BBB|2026-10-05": {"symbol": "BBB", "date": "2026-10-05", "first_seen": "2026-10-05"}}}})
    frame = pd.read_parquet(boot.build_corporate_actions(out)).set_index("symbol")
    assert frame["event_date"].dt.strftime("%Y-%m-%d").to_dict() == {"AAA": "2026-10-01", "BBB": "2026-10-05"}
    assert frame["evidence_date"].dt.strftime("%Y-%m-%d").to_dict() == {"AAA": "2026-10-03", "BBB": "2026-10-05"}
    assert set(frame["evidence_uri"]) == {"repo://Pareshking/Paresh/data/corporate_actions_log.json"}


def test_an_empty_corporate_action_log_stops_the_build(tmp_path, monkeypatch):
    out = _small_repo(tmp_path, monkeypatch, {"data/corporate_actions_log.json": {"events": {}}})
    with pytest.raises(RuntimeError, match="corporate-action log is empty"):
        boot.build_corporate_actions(out)


def test_corporate_action_evidence_has_provenance(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    path = build_corporate_actions(out)
    frame = pd.read_parquet(path)

    required = {"event_date", "evidence_date", "source", "evidence_uri", "symbol"}
    assert required <= set(frame.columns)
    assert frame["source"].notna().all()
    assert frame["evidence_uri"].eq(
        "repo://Pareshking/Paresh/data/corporate_actions_log.json"
    ).all()
    assert frame["evidence_date"].notna().all()


def test_build_membership_writes_the_five_research_indices_and_the_total_market(tmp_path):
    """Six files: the five research indices and the legacy Total Market timeline its V1 readers use."""
    paths = build_membership(tmp_path)
    names = {path.name for path in paths}
    expected = {
        "membership_nifty50.parquet",
        "membership_nifty_next50.parquet",
        "membership_nifty_midcap150.parquet",
        "membership_nifty_smallcap250.parquet",
        "membership_nifty_microcap250.parquet",
        "membership_nifty_total_market.parquet",
    }
    assert names == expected
    for name in expected:
        frame = pd.read_parquet(tmp_path / name)
        assert not frame.empty
        assert frame["symbol"].notna().all()
        assert frame["effective_from"].notna().all()
        assert frame["as_of"].eq(_sync_date()).all()



def test_point_in_time_universe_holds_the_five_research_indices_and_the_total_market(tmp_path):
    build_membership(tmp_path)
    path = build_point_in_time_universe(tmp_path)
    frame = pd.read_parquet(path)
    expected = {
        "nifty50", "nifty_next50", "nifty_midcap150",
        "nifty_smallcap250", "nifty_microcap250", "nifty_total_market",
    }
    assert set(frame["index"]) == expected
    assert frame["symbol"].map(lambda s: not str(s).upper().startswith("DUMMY")).all()
    assert frame[["index", "symbol", "effective_from"]].duplicated().sum() == 0
