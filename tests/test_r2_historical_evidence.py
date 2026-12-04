"""Executable contracts for Section-C historical evidence bootstrap.

S264 T03-005: the builders' contract is tested on small hand-written files (ROOT monkeypatched); the committed data,
which the nightly sync rewrites, gets one invariant-only check that never pins its contents.
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from src.core.market_time import ist_today
from scripts import r2_historical_evidence_bootstrap as boot
from scripts.r2_publish import describe_parquet
from scripts.r2_historical_evidence_bootstrap import (
    INDEX_FILES,
    RESEARCH_INDEXES,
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
ALL_INDEXES = (*RESEARCH_INDEXES, "nifty_total_market")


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


def test_the_committed_files_build_and_keep_their_invariants(tmp_path):
    """The one check on the committed data (T03-005). The daily sync appends to it, so this asserts invariants and
    never its contents: a real index change (HEG -> HEGAM on 2026-09-23) must not turn it red."""
    assert all(path.is_file() for path in INDEX_FILES.values())
    sync = _sync_date()
    sync_date = pd.Timestamp(sync)

    history = json.loads((ROOT / "data/membership_history.json").read_text(encoding="utf-8"))
    baseline_date = pd.Timestamp(history["baseline"]["date"])
    change_dates = [pd.Timestamp(change["date"]) for change in history["changes"]]
    assert change_dates == sorted(change_dates)
    assert all(date > baseline_date for date in change_dates)
    for change in history["changes"]:
        assert not set(change.get("added", [])) & set(change.get("removed", []))

    # Membership: six timelines, each stamped with the sync date, every interval well formed. Total Market's comes
    # from the committed JSON, so it starts no later than the sync. The five research timelines are rebuilt from the
    # git snapshots of their lists plus the working tree (stamped `ist_today()`), so a start can be any day up to today:
    # on CI's one-commit checkout every member starts on the merge commit's day, after the sync (#787's first run).
    latest_start = {"membership_nifty_total_market.parquet": sync_date}
    paths = build_membership(tmp_path)
    assert {path.name for path in paths} == {f"membership_{index}.parquet" for index in ALL_INDEXES}
    for path in paths:
        frame = pd.read_parquet(path)
        assert not frame.empty and frame["symbol"].notna().all(), path.name
        starts, ends = pd.to_datetime(frame["effective_from"]), pd.to_datetime(frame["effective_to"])
        bound = latest_start.get(path.name, pd.Timestamp(ist_today()))
        assert starts.notna().all() and (starts <= bound).all(), path.name
        assert (ends.isna() | (ends >= starts)).all(), path.name
        assert frame["as_of"].eq(sync).all(), path.name
    legacy = tmp_path / "membership_nifty_total_market.parquet"
    generated = pd.read_parquet(legacy)
    assert generated["index"].eq("nifty_total_market").all()
    # The frozen acceptance date must still be covered (#152).
    assert (pd.to_datetime(generated["effective_from"]) <= pd.Timestamp(MEMBERSHIP_AS_OF)).any(), \
        "no membership rows cover the acceptance date"
    for change in history["changes"]:
        if pd.Timestamp(change["date"]) > sync_date:
            continue
        for symbol in change.get("added", []):
            assert change["date"] in set(generated.loc[generated["symbol"].eq(symbol), "effective_from"])
        for symbol in change.get("removed", []):
            assert generated.loc[generated["symbol"].eq(symbol), "effective_to"].notna().any()
    assert describe_parquet(legacy)["as_of"] == sync

    # The point-in-time universe: the six timelines, real symbols, no interval twice.
    universe = pd.read_parquet(build_point_in_time_universe(tmp_path))
    assert set(universe["index"]) == set(ALL_INDEXES)
    assert universe["symbol"].map(lambda s: not str(s).upper().startswith("DUMMY")).all()
    assert universe[["index", "symbol", "effective_from"]].duplicated().sum() == 0

    # Trading sessions: exactly the confirmed days the file lists, once each, in order.
    sessions = pd.read_parquet(build_trading_sessions(tmp_path))
    payload = json.loads((ROOT / "data/nse_trading_days.json").read_text(encoding="utf-8"))
    assert sessions["date"].dt.strftime("%Y-%m-%d").tolist() == sorted(set(payload.get("trading_days", [])))

    # Corporate actions: every row says where it came from and when it was seen.
    actions = pd.read_parquet(build_corporate_actions(tmp_path))
    assert {"event_date", "evidence_date", "source", "evidence_uri", "symbol"} <= set(actions.columns)
    assert actions["source"].notna().all() and actions["evidence_date"].notna().all()
    assert actions["evidence_uri"].eq("repo://Pareshking/Paresh/data/corporate_actions_log.json").all()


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
    assert list(frame.columns) == ["date", "market", "is_session", "source", "evidence_date"]
    assert frame["date"].dt.strftime("%Y-%m-%d").tolist() == ["2026-11-18", "2026-11-20"]
    assert frame["is_session"].all()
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


# ── Membership and the point-in-time universe on small histories (T03-005) ──────────────────────────────────────
# The sync date is 21 Nov 2026 (_small_repo); a change after it is evidence the build must not use yet.

LEGACY = {"baseline": {"date": "2026-01-01", "symbols": ["AAA", "BBB"]},
          "changes": [{"date": "2026-06-01", "removed": ["BBB"], "added": ["CCC"]},
                      {"date": "2026-12-01", "removed": ["AAA"], "added": ["DDD"]}]}


def _index_history(n: int) -> dict:
    """Index n's own timeline: two founders, one swapped out on 4 May, one more change after the sync date."""
    return {"baseline": {"date": "2026-02-02", "symbols": [f"X{n}A", f"X{n}B"]},
            "changes": [{"date": "2026-05-04", "removed": [f"X{n}A"], "added": [f"X{n}C"]},
                        {"date": "2026-11-30", "removed": [f"X{n}B"], "added": []}]}


def _small_membership(tmp_path, monkeypatch, legacy=LEGACY, histories=None) -> tuple[Path, list]:
    """A small repo whose research indices answer from `histories`, not from git: (output folder, calls made)."""
    out = _small_repo(tmp_path, monkeypatch, {"data/membership_history.json": legacy})
    histories = histories or {index: _index_history(n) for n, index in enumerate(RESEARCH_INDEXES)}
    calls = []

    def fake_build_history(path, history_path, *, index_name, include_working_tree, write):
        calls.append((path, Path(history_path), index_name, include_working_tree, write))
        return {"history": histories[index_name]}

    monkeypatch.setattr(boot, "build_history", fake_build_history)
    return out, calls


def _rows(frame: pd.DataFrame) -> list[tuple]:
    return [tuple(None if pd.isna(v) else v for v in row)
            for row in frame[["symbol", "effective_from", "effective_to", "evidence_date"]].itertuples(index=False)]


def test_build_membership_writes_each_index_from_its_own_history(tmp_path, monkeypatch):
    out, calls = _small_membership(tmp_path, monkeypatch)
    paths = boot.build_membership(out)
    assert [path.name for path in paths] == [f"membership_{index}.parquet"
                                             for index in ("nifty_total_market", *RESEARCH_INDEXES)]
    # Each research index is rebuilt from its own tracked file and history, read only (write=False).
    assert calls == [(boot.TRACKED_INDEX_PATHS[index], boot.ROOT / "data" / "membership" / f"{index}.json", index,
                      True, False) for index in RESEARCH_INDEXES]
    for n, index in enumerate(RESEARCH_INDEXES):
        frame = pd.read_parquet(out / f"membership_{index}.parquet")
        assert set(frame["index"]) == {index} and set(frame["as_of"]) == {"2026-11-21"}
        assert set(frame["source"]) == {"repository membership history"}
        assert _rows(frame) == [(f"X{n}A", "2026-02-02", "2026-05-03", "2026-05-04"),
                                (f"X{n}B", "2026-02-02", None, "2026-05-04"),
                                (f"X{n}C", "2026-05-04", None, "2026-05-04")]


def test_build_membership_leaves_out_changes_after_the_sync_date(tmp_path, monkeypatch):
    out, _ = _small_membership(tmp_path, monkeypatch)
    boot.build_membership(out)
    frame = pd.read_parquet(out / "membership_nifty_total_market.parquet")
    # 1 Dec's change (AAA out, DDD in) is after the 21 Nov sync: AAA is still a member and DDD is not yet one.
    assert set(frame["index"]) == {"nifty_total_market"} and set(frame["as_of"]) == {"2026-11-21"}
    assert _rows(frame) == [("AAA", "2026-01-01", None, "2026-06-01"),
                            ("BBB", "2026-01-01", "2026-05-31", "2026-06-01"),
                            ("CCC", "2026-06-01", None, "2026-06-01")]


@pytest.mark.parametrize("legacy,message", [
    ({"changes": []}, "membership history has no baseline"),
    ({"baseline": {"date": "2026-01-01", "symbols": ["AAA"]},
      "changes": [{"date": "2026-03-02", "removed": ["ZZZ"], "added": []}]}, "removal without active start: ZZZ"),
    ({"baseline": {"date": "2026-01-01", "symbols": ["AAA"]},
      "changes": [{"date": "2026-03-02", "removed": [], "added": ["AAA"]}]}, "addition already active: AAA"),
], ids=["no-baseline", "removal-never-added", "addition-already-in"])
def test_a_history_that_contradicts_itself_stops_the_build(tmp_path, monkeypatch, legacy, message):
    out, _ = _small_membership(tmp_path, monkeypatch, legacy=legacy)
    with pytest.raises(RuntimeError, match=message):
        boot.build_membership(out)


def test_the_point_in_time_universe_is_every_timeline_in_date_order(tmp_path, monkeypatch):
    out, _ = _small_membership(tmp_path, monkeypatch)
    boot.build_membership(out)
    universe = pd.read_parquet(boot.build_point_in_time_universe(out))
    parts = pd.concat([pd.read_parquet(out / f"membership_{index}.parquet") for index in ALL_INDEXES])
    key = ["effective_from", "index", "symbol"]
    assert len(universe) == len(parts) == 3 * len(ALL_INDEXES)
    assert sorted(map(tuple, universe[key].to_numpy())) == sorted(map(tuple, parts[key].to_numpy()))
    assert list(map(tuple, universe[key].to_numpy())) == sorted(map(tuple, universe[key].to_numpy()))


def test_a_missing_timeline_stops_the_point_in_time_universe(tmp_path, monkeypatch):
    out, _ = _small_membership(tmp_path, monkeypatch)
    boot.build_membership(out)
    (out / "membership_nifty_midcap150.parquet").unlink()
    with pytest.raises(FileNotFoundError):
        boot.build_point_in_time_universe(out)
    assert not (out / "point_in_time_universe.parquet").exists()
