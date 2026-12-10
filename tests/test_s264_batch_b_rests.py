"""S264 batch b: the rests of the findings the 1-5 Dec freeze held back (lifted by the owner on 4 Dec).

Each test pins one finding's remaining part and fails on 97722ce, the commit before it. The C12-021 tests are in
tests/test_r2_recovery_audit.py, C10-016's in tests/test_bse_bhavcopy.py, T04-014's in
tests/test_the_ranking_source_is_chosen_once.py and T01-020's in tests/test_contract_round_trip.py, beside the
tests of the same code.
"""
from __future__ import annotations

import ast
import json
import os
import shutil
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _tree(rel: str) -> ast.Module:
    return ast.parse((ROOT / rel).read_text(encoding="utf-8"))


def _calls(tree: ast.AST) -> list[str]:
    """Every call's dotted name ("subprocess.run", "date.today")."""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            parts, f = [], n.func
            while isinstance(f, ast.Attribute):
                parts.append(f.attr)
                f = f.value
            if isinstance(f, ast.Name):
                parts.append(f.id)
            out.append(".".join(reversed(parts)))
    return out


def _defs(tree: ast.AST) -> set[str]:
    return {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


# ── C10-028: one way the builders read Git ──────────────────────────────────

GIT_READERS = ("scripts/build_classification_history.py", "scripts/build_membership_history.py",
               "scripts/data_dictionary.py", "scripts/replay_frozen_month.py")


def test_c10_028_the_path_in_git_show_has_forward_slashes_on_every_system():
    from scripts import _git

    assert _git.repo_path("data\\indices\\nifty50.csv") == "data/indices/nifty50.csv"   # a Windows path
    assert _git.repo_path(ROOT / "data" / "track_record.json") == "data/track_record.json"   # absolute
    assert _git.show_spec("abc123", ROOT / "data" / "x.csv") == "abc123:data/x.csv"


@pytest.mark.parametrize("rel", GIT_READERS)
def test_c10_028_no_builder_runs_git_itself(rel):
    tree = _tree(rel)
    spawned = [c for c in _calls(tree) if c.startswith("subprocess.") and c != "subprocess.CalledProcessError"]
    assert spawned == [], f"{rel} runs a process itself: {spawned}"
    imported = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert "scripts._git" in imported


def test_c10_028_git_show_reads_a_committed_file():
    from scripts import _git

    body = _git.git_show("HEAD", ROOT / "requirements.txt")
    assert body.strip(), "git show returned nothing for a committed file"


# ── C12-024: a frozen month records the defaults it ran with ────────────────

def _meta(kwargs: dict, defaults: dict | None) -> dict:
    rb = {"kwargs": kwargs, "tuple_kwargs": []}
    if defaults is not None:
        rb["defaults"], rb["tuple_defaults"] = defaults, []
    return {"run_backtest": rb, "code_sha": "f" * 40, "as_of": "2026-12-01"}


def test_c12_024_the_defaults_a_freeze_leaves_to_the_code_are_named():
    """C04-046's run_defaults is the one list (agent C's parallel copy was dropped when the two batches met)."""
    from src.engine import freeze_bundle as fb
    from src.engine.rebalance_calendar import LAST_SESSION_FILL_FROM

    left = fb.run_defaults({"top_n": 20})
    assert left["fill_rule_from"] == LAST_SESSION_FILL_FROM
    assert "top_n" not in left
    held = {"prices_hash", "sector_map", "sector_before", "backtest_months"}
    assert not (held & set(left)) and not any(k.startswith("_") for k in left), "an argument replay passes itself"


def test_c12_024_a_changed_default_is_named_and_replayed_as_frozen():
    from src.engine import freeze_bundle as fb

    today = fb._jsonable(fb.run_defaults({}))
    frozen = dict(today, fill_rule_from="2025-01", gone_since=1)
    meta = _meta({}, frozen)
    lines = fb.default_changes(meta)
    assert any(line.startswith("fill_rule_from: frozen with '2025-01'") for line in lines), lines
    assert any(line.startswith("gone_since:") and "no longer" in line for line in lines), lines
    replayed = fb.run_kwargs(meta)
    assert replayed["fill_rule_from"] == "2025-01"
    assert replayed["gone_since"] == 1, "a setting the code dropped is passed, so the replay raises, not drifts"
    assert fb.default_changes(_meta({}, today)) == []


def test_c12_024_an_old_bundle_says_it_replayed_on_todays_defaults():
    from src.engine import freeze_bundle as fb

    meta = _meta({}, None)
    # Today's defaults, except a rule added since the bundle, replayed as the code ran before it (S185 phase 2).
    assert fb.run_kwargs(meta) == {name: "2026-12-02" for name in fb.AS_BEFORE_ADDED}
    assert "records no defaults" in fb.default_changes(meta)[0]


def test_c12_024_a_failed_replay_names_the_commit_against_head():
    import scripts.replay_frozen_month as rfm

    lines = rfm.code_changes(_meta({}, None), head="a" * 40)
    assert lines[0] == f"frozen by code {'f' * 12}, replayed by HEAD {'a' * 12} (a different commit)"
    assert rfm.code_changes(_meta({}, None), head="f" * 40)[0].endswith("(the same commit)")


# ── C12-026: one Sharpe ratio ───────────────────────────────────────────────

def test_c12_026_the_sweep_takes_the_engines_sharpe_per_column():
    from scripts.research import lookback_sweep as ls
    from src.engine import metrics

    rng = np.random.default_rng(3)
    daily = rng.normal(0.0006, 0.012, (400, 3))
    daily[:, 2] = 0.0                                   # no volatility: no ratio
    got = metrics.sharpe_by_column(daily)
    for j in range(2):
        assert got[j] == pytest.approx(metrics.sharpe(pd.Series(daily[:, j])), rel=1e-12)
    assert np.isnan(got[2])
    np.testing.assert_array_equal(ls.sharpe(daily, metrics.RISK_FREE_RATE), got)


# ── C04-037: one "on or before" rule ────────────────────────────────────────

def test_c04_037_every_page_reads_the_one_on_or_before():
    from src.engine import dashboard_insights as di
    from src.engine import market_questions as mq
    from src.engine import peer_index as pi
    from src.engine import sector_breadth as sb

    assert mq.on_or_before is pi.on_or_before
    assert di.on_or_before is pi.on_or_before
    assert sb.on_or_before is pi.on_or_before
    assert not hasattr(pi, "_session_on_or_before") and not hasattr(sb, "_session_on_or_before")
    assert not hasattr(mq, "_on_or_before")
    idx = pd.DatetimeIndex(["2026-11-02", "2026-11-03", "2026-11-05"])
    assert pi.on_or_before(idx, pd.Timestamp("2026-11-04")) == pd.Timestamp("2026-11-03")
    assert pi.on_or_before(idx, pd.Timestamp("2026-11-01")) is None
    assert pi.on_or_before(pd.Index(["2026-11-02", "x"]), pd.Timestamp("2026-11-04")) is None   # not dates


def test_c04_037_the_dashboards_market_months_leave_out_the_first_month_by_rule():
    from src.engine.track_record import calendar_month_returns

    days = pd.bdate_range("2026-01-05", "2026-04-30")
    curve = pd.Series(np.linspace(100, 130, len(days)), index=days)
    full = calendar_month_returns(curve)
    assert list(calendar_month_returns(curve, base=False).index) == list(full.index[1:])
    curve.iloc[0] = 0.0                                 # a first close of 0: no first month at all
    assert list(calendar_month_returns(curve, base=False).index) == list(full.index[1:])


# ── C06-021: the hold-cap rule is public ────────────────────────────────────

def test_c06_021_no_page_imports_a_private_backtester_name():
    from src.engine import backtester

    assert callable(backtester.hold_cap_on) and not hasattr(backtester, "_hold_cap_on")
    for rel in ("src/ui/model_plan.py", "scripts/canonical_parity_check.py"):
        for n in ast.walk(_tree(rel)):
            if isinstance(n, ast.ImportFrom) and n.module == "src.engine.backtester":
                assert not [a.name for a in n.names if a.name.startswith("_")], rel


# ── C11-011, C12-034: one settle time, one aware reading of a stamp ─────────

def test_c11_011_a_stamp_with_no_zone_reads_as_utc():
    from src.core.market_time import parse_instant

    assert parse_instant("2026-12-03T20:45:00") == datetime(2026, 12, 3, 20, 45, tzinfo=UTC)
    assert parse_instant("2026-12-03T20:45:00Z") == datetime(2026, 12, 3, 20, 45, tzinfo=UTC)
    assert parse_instant("2026-12-04T02:15:00+05:30") == datetime(2026, 12, 3, 20, 45, tzinfo=UTC)
    assert parse_instant("") is None and parse_instant(None) is None and parse_instant("soon") is None


def test_c11_011_both_catch_up_scripts_read_market_time():
    import scripts.data_catchup as dc
    import scripts.screener_catchup as sc
    from src.core import market_time

    assert dc._when is market_time.parse_instant and not hasattr(dc, "SETTLE")
    assert sc._when("2026-12-03T20:45:00").tzinfo is not None      # was naive: compared with an aware time
    assert sc.settled_at(date(2026, 12, 3)).timetz().replace(tzinfo=None) == market_time.DOWNLOAD_SETTLES
    assert not {"time", "_time"} & set(_calls(_tree("scripts/screener_catchup.py")))   # 22:30 typed again


# ── C01-020, C02-008: the index sync's stamps say their zone; a load is not a sync ──

def test_c01_020_the_index_sync_stamps_say_their_zone():
    from src.loaders import indices_loader as il

    assert il._now().tzinfo is not None
    assert datetime.fromisoformat(il._stamp()).utcoffset().total_seconds() == 0
    nows = [n for n in ast.walk(_tree("src/loaders/indices_loader.py")) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == "now"]
    assert nows and all(n.args for n in nows), "a datetime.now() with no zone"


def test_c01_020_an_aware_stamp_keeps_its_date():
    from src.core import datasets

    assert datasets._day("2026-12-03T20:45:00+00:00") == pd.Timestamp("2026-12-03")
    assert datasets._day("2026-12-03T20:45:00") == pd.Timestamp("2026-12-03")


def test_c01_020_a_naive_stamp_is_still_aged_on_this_machines_clock(monkeypatch):
    from src.loaders import indices_loader as il

    an_hour_ago = (datetime.now() - pd.Timedelta(hours=1)).isoformat()
    meta = {il.LOCAL_FETCH_KEY: {"NIFTY 50": an_hour_ago}}
    assert il.committed_copy_age_s("NIFTY 50", meta) == pytest.approx(3600, abs=60)
    meta = {il.LOCAL_FETCH_KEY: {"NIFTY 50": (datetime.now(UTC) - pd.Timedelta(hours=2)).isoformat()}}
    assert il.committed_copy_age_s("NIFTY 50", meta) == pytest.approx(7200, abs=60)


REPO_INDICES = ROOT / "data" / "indices"


class _Resp:
    def __init__(self, body: bytes):
        self.status_code = 200
        self.content = body


def test_c02_008_a_first_load_records_each_index_and_no_sync(tmp_path, monkeypatch):
    """The first load used to write last_synced and timestamp (a load, possibly of committed copies, called a sync)
    and the universe's size as every index's count (Nifty 50 with 752)."""
    import requests

    from src.loaders import indices_loader as il

    def fake_request(self, method, url, *a, **kw):  # noqa: ANN001
        assert "niftyindices.com" in url, url
        path = REPO_INDICES / url.rsplit("/", 1)[-1]
        assert path.exists(), url
        return _Resp(path.read_bytes())

    monkeypatch.setattr(requests.sessions.Session, "request", fake_request)
    idx_dir = tmp_path / "indices"
    shutil.copytree(REPO_INDICES, idx_dir)
    monkeypatch.setattr(il, "INDICES_LOCAL",
                        {n: str(idx_dir / os.path.basename(p)) for n, p in il.INDICES_LOCAL.items()})
    monkeypatch.setattr(il, "SYNC_META_FILE", str(tmp_path / "indices_sync_meta.json"))
    monkeypatch.setattr(il, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(il.time, "sleep", lambda *_: None)
    il.reset_download_memo()
    try:
        full = il._fetch_indices_impl(prefer_local=False)
    finally:
        il.reset_download_memo()
    meta = json.loads((tmp_path / "indices_sync_meta.json").read_text(encoding="utf-8"))
    assert not meta.get("last_synced") and not meta.get("timestamp"), "a load recorded as a sync"
    assert meta["total_stocks"] == len(full)
    counts = {k: v["count"] for k, v in meta["indices"].items()}
    assert counts["NIFTY 50"] <= 50 < counts["NIFTY TOTAL MARKET"] <= len(full)
    assert counts["NIFTY 50"] + counts["NIFTY NEXT 50"] <= counts["NIFTY TOTAL MARKET"]


# ── C07-039: the ignored --extra-prices and the dead basis branch ───────────

def test_c07_039_update_track_record_has_no_ignored_option_and_one_basis_path():
    tree = _tree("scripts/update_track_record.py")
    flags = [a.value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_argument"
             for a in n.args if isinstance(a, ast.Constant)]
    assert "--extra-prices" not in flags and "--prices" in flags
    tests_on_basis = [n for n in ast.walk(tree) if isinstance(n, ast.If) and isinstance(n.test, ast.Compare)
                      and isinstance(n.test.left, ast.Name) and n.test.left.id == "basis"
                      and isinstance(n.test.ops[0], ast.In)]
    assert tests_on_basis == []


# ── C10-041: India's date, not the runner's ─────────────────────────────────

def test_c10_041_check_corporate_actions_dates_by_india():
    calls = _calls(_tree("scripts/check_corporate_actions.py"))
    assert "date.today" not in calls and "ist_today" in calls


# ── C04-035: a column of fractions is not headed "%" ────────────────────────

def test_c04_035_the_move_column_holds_a_fraction_under_its_own_name():
    from src.engine.corporate_actions import detect

    days = pd.bdate_range("2026-01-01", periods=30)
    frame = pd.DataFrame({"AAA": np.r_[np.full(20, 100.0), np.full(10, 50.0)]}, index=days)
    found = detect(frame)
    assert "Move %" not in found.columns
    assert found.iloc[0]["Move"] == pytest.approx(-0.5)


# ── T02-013, C11-035: no Yahoo argument, and the boards' rank is public ─────

def test_t02_013_the_source_check_takes_no_yahoo_frame():
    import inspect

    from src.engine import source_check

    assert list(inspect.signature(source_check.compare).parameters) == ["nse_prices", "screener_close", "symbols"]
    assert "yahoo_return" not in source_check.CHECK_COLUMNS
    assert isinstance(source_check.RANK, dict) and not hasattr(source_check, "_RANK")
    assert "_RANK" not in (ROOT / "scripts/nse_sample_check.py").read_text(encoding="utf-8")


# ── C05-010: the high frame nothing reads ───────────────────────────────────

def test_c05_010_the_ranking_takes_no_high_frame():
    import inspect

    from src.engine import pipeline
    from src.engine.momentum import MomentumEngine

    assert "high_prices_df" not in inspect.signature(MomentumEngine.get_rankings).parameters
    assert "high_prices" not in inspect.signature(pipeline.rank_with_weights).parameters


# ── C05-029: a ranking date that cannot be read is logged ───────────────────

def test_c05_029_ranking_as_of_says_why_it_gives_no_date(monkeypatch):
    from src.core import logger as log
    from src.engine import pipeline

    said = []
    monkeypatch.setattr(log.logger, "warning", lambda msg, *a: said.append(msg % a))
    assert pipeline.ranking_as_of(pd.DataFrame({"A": [1.0, 2.0]}, index=["x", "y"])) == ""
    assert said and "ranking_as_of could not date" in said[0]


# ── a file touched here: its --help must build on CI's Python 3.14 (a bare % in a help string, as #794) ──

@pytest.mark.parametrize("rel", ["scripts/build_membership_history.py", "scripts/bse_bhavcopy.py",
                                 "scripts/r2_recovery_audit.py", "scripts/update_track_record.py"])
def test_the_scripts_changed_here_print_their_help(rel):
    import subprocess
    import sys

    env = {k: v for k, v in os.environ.items() if not k.startswith("AWS_")} | {"PYTHONPATH": str(ROOT)}
    done = subprocess.run([sys.executable, str(ROOT / rel), "--help"], cwd=ROOT, env=env,
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr[-400:]
