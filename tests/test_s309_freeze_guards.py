"""S309 (audit of 23 Dec 2026, L1 and L11): the freeze refuses a night that would strike a month short.

A frozen month is never rewritten, so a freeze run on a frame that silently lacks part of a month is worse than no run:
the next scheduled night (1st to 5th) tries again.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("utr_s309", ROOT / "scripts" / "update_track_record.py")
utr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utr)

START = pd.Period("2026-01", freq="M")


def _bench(last: str) -> pd.Series:
    days = pd.bdate_range("2026-11-02", last)
    return pd.Series(100.0, index=days)


def test_a_benchmark_a_session_behind_on_the_1st_would_drop_december():
    # U03_record-02: prices to Fri 1 Jan 2027, benchmarks.csv to Thu 31 Dec: the backtest is cut to 31 Dec, December
    # is not complete, and the run said "no new closed months" with exit 0.
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-01"), _bench("2026-12-31"), START) == 1


def test_a_benchmark_behind_within_the_month_cuts_nothing():
    # A session behind mid-month changes no completed month: no refusal on an ordinary night.
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-04"), _bench("2027-01-01"), START) == 0
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-01"), _bench("2027-01-01"), START) == 0


def test_a_month_already_frozen_is_not_refused_for_a_late_benchmark():
    # S278 rehearsal 2 (24 Dec 2026): December frozen on the 1st, a 4 Jan run whose benchmark step was late refused with
    # nothing left to freeze: a red run, and an alert naming a month already frozen.
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-04"), _bench("2026-12-31"), START, skip={"2026-12"}) == 0
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-04"), _bench("2026-12-31"), START, skip={"2026-11"}) == 1
    # Two months cut, one of them frozen: the other is still refused.
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-04"), _bench("2026-11-30"), START) == 2
    assert utr.months_cut_by_benchmark(pd.Timestamp("2027-01-04"), _bench("2026-11-30"), START, skip={"2026-12"}) == 1


def test_a_fill_day_missing_from_the_frame_is_named_before_december_is_frozen():
    # U05a-02: 31 Dec (the January book's fill) failed to download and 1 Jan landed.
    days = [d for d in pd.bdate_range("2026-12-01", "2027-01-01") if d != pd.Timestamp("2026-12-31")]
    days = [d for d in days if d != pd.Timestamp("2026-12-25")]          # Christmas: NSE's holiday
    got = utr.missing_sessions(pd.DatetimeIndex(days), pd.Timestamp("2027-01-01"), START, 1)
    assert got == {"2026-12": ["2026-12-31"]}
    # A month already in the ledger is the record: not judged again.
    assert utr.missing_sessions(pd.DatetimeIndex(days), pd.Timestamp("2027-01-01"), START, 1, skip={"2026-12"}) == {}


def test_a_whole_month_passes_and_holidays_are_not_asked_for():
    days = [d for d in pd.bdate_range("2026-12-01", "2027-01-01") if d != pd.Timestamp("2026-12-25")]
    assert utr.missing_sessions(pd.DatetimeIndex(days), pd.Timestamp("2027-01-01"), START, 1) == {}


def test_the_two_year_file_never_lacked_a_session_nses_list_expects():
    """The rule's false alarms on history: none, over every month the cached two-year file covers."""
    path = ROOT / "data_cache" / "nse_prices_closes.parquet"
    if not path.exists():
        import pytest
        pytest.skip("the two-year NSE closes file is not cached here")
    index = pd.read_parquet(path).index
    as_of = pd.Timestamp(index.max())
    assert utr.missing_sessions(index, as_of, pd.Period("2025-01", freq="M"), 30) == {}


def test_the_freeze_runs_both_checks_before_it_backtests():
    src = (ROOT / "scripts" / "update_track_record.py").read_text(encoding="utf-8")
    main = src[src.index("def main() -> int:"):]
    assert main.index("months_cut_by_benchmark(as_of, benchmark, start, skip=in_ledger)") < main.index("run_backtest_kwargs(cfg)")
    assert main.index("missing_sessions(adj_close.index") < main.index("run_backtest_kwargs(cfg)")
    # Both skip the months already in the ledger, and --force (which rewrites them) skips none.
    assert main.index("in_ledger = set() if args.force else") < main.index("months_cut_by_benchmark(as_of")
    assert "missing_sessions(adj_close.index, as_of, start, months, skip=in_ledger)" in main


def test_a_queued_freeze_run_starts_from_the_branch_tip_and_replays_from_there():
    """L2 (U03_record-03): a run queued behind another kept its trigger commit; it now checks out the branch's tip
    when it starts, and replays the months frozen since that commit, not since its trigger."""
    import yaml

    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "monthly_track_record.yml").read_text(encoding="utf-8"))
    steps = wf["jobs"]["freeze"]["steps"]
    checkout = next(s for s in steps if str(s.get("uses", "")).startswith("actions/checkout"))
    assert checkout["with"]["ref"] == "${{ github.ref_name }}"
    noted = next(i for i, s in enumerate(steps) if "CHECKED_OUT=$(git rev-parse HEAD)" in str(s.get("run", "")))
    assert noted == steps.index(checkout) + 1
    replay = next(s for s in steps if s.get("name", "").startswith("Replay the months frozen"))
    assert replay["env"]["REPLAY_SINCE"] == "${{ inputs.replay_since || env.CHECKED_OUT }}"
    assert "github.sha" not in yaml.safe_dump(wf)


# ── L3 (U04-01): January's Ultra Nano Cap list, missing on its signal night, fails the daily sync ─────────────────

def _bxu():
    spec = importlib.util.spec_from_file_location("bxu_s309", ROOT / "scripts" / "build_extra_universe.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ist(text: str):
    from datetime import datetime

    from src.core.market_time import INDIA_TZ
    return datetime.fromisoformat(text).replace(tzinfo=INDIA_TZ)


def test_the_list_is_due_from_the_signal_sessions_evening():
    from datetime import date

    bxu = _bxu()
    assert bxu.due_signal_day(_ist("2026-12-30T21:00")) is None              # before 22:30: not downloadable yet
    assert bxu.due_signal_day(_ist("2026-12-30T23:10")) == date(2026, 12, 30)
    assert bxu.due_signal_day(_ist("2026-12-31T10:00")) == date(2026, 12, 30)  # GitHub's late start, the fill day
    assert bxu.due_signal_day(_ist("2027-01-15T10:00")) == date(2026, 12, 30)
    assert bxu.due_signal_day(_ist("2026-11-30T23:10")) is None              # the old rule: the list waits for the 1st


def test_a_history_without_the_signal_sessions_list_is_missing_and_one_with_it_is_not():
    from datetime import date

    bxu = _bxu()
    night = _ist("2026-12-30T23:10")
    november = {"2026-11-30": {"effective_from": "2026-12-01"}}
    assert bxu.list_missing(november, night) == date(2026, 12, 30)
    assert bxu.list_missing({**november, "2026-12-30": {"rule": "ultra_nano"}}, night) is None
    assert bxu.list_missing(november, _ist("2026-12-20T23:10")) is None


def test_main_says_the_list_is_missing_whatever_the_build_answered(monkeypatch, tmp_path):
    bxu = _bxu()
    history = tmp_path / "nanocap_membership.json"
    history.write_text('{"months": {"2026-11-30": {}}}')
    monkeypatch.setattr(bxu, "HISTORY_PATH", history)
    monkeypatch.setattr(bxu, "due_signal_day", lambda now=None: __import__("datetime").date(2026, 12, 30))
    for answer in (lambda argv=None: 0, lambda argv=None: 1, lambda argv=None: (_ for _ in ()).throw(OSError("R2"))):
        monkeypatch.setattr(bxu, "build", answer)
        assert bxu.main([]) == bxu.LIST_MISSING
    history.write_text('{"months": {"2026-11-30": {}, "2026-12-30": {}}}')
    monkeypatch.setattr(bxu, "build", lambda argv=None: 0)
    assert bxu.main([]) == 0


def test_the_daily_sync_notes_a_missing_list_and_fails_last():
    import yaml

    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "daily_sync.yml").read_text(encoding="utf-8"))["jobs"]["sync"]["steps"]
    build = next(s for s in steps if s.get("name") == "Refresh the extra universe at month-end")
    assert 'rm -f "$N"' in build["run"] and '[ "$rc" = 2 ]' in build["run"] and "nano_list_missing.txt" in build["run"]
    assert "|| echo" not in build["run"].split('[ "$rc" = 2 ]')[0]            # the exit code is read, not swallowed
    last = next(s for s in steps if s.get("name") == "Fail when a ranking was not precomputed")
    assert "nano_list_missing.txt" in last["run"] and '[ -s "$N" ] && exit 1' in last["run"]
