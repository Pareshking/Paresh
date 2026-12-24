"""S310 F19 (audit 23 Dec 2026, U06-04): a Total Market list S295 refuses is not the one ranked that night.

update_membership_history.py refuses a list that moves more of an index than its bound and puts the committed list
back (S295). daily_sync.yml ran it after scripts/sync_data.py, whose 750 precompute (and TradingView reconcile and
market caps) had already read the refused list; the table went to the release and to R2's dated snapshots. sync_data
now calls it once the lists are downloaded, and reads a refused Total Market again from the list put back.
"""

from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

import pandas as pd
import yaml

from src.loaders import indices_loader as il
from tests.test_index_csv_fetch_budget import _seed_meta, counted  # noqa: F401  (the fixture)

ROOT = Path(__file__).resolve().parents[1]


def _sync_data():
    spec = importlib.util.spec_from_file_location("sync_data_s310", ROOT / "scripts" / "sync_data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _first_line(job: ast.FunctionDef, name: str) -> int:
    lines = [n.lineno for n in ast.walk(job) if isinstance(n, ast.Call)
             and (n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)) == name]
    assert lines, f"no call to {name} in run_daily_sync"
    return min(lines)


def test_the_history_is_recorded_after_the_lists_download_and_before_anything_reads_them():
    tree = ast.parse((ROOT / "scripts" / "sync_data.py").read_text(encoding="utf-8"))
    job = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_daily_sync")
    downloaded = max(_first_line(job, "sync_official_nse_indices"), _first_line(job, "fetch_indices_data"))
    recorded = next(n.lineno for n in ast.walk(job) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "main" and getattr(n.func.value, "id", "") == "update_membership_history")
    assert downloaded < recorded
    for reader in ("reconcile_and_update_tv_classification", "fetch_market_caps", "_precompute_rankings"):
        assert recorded < _first_line(job, reader), reader


def test_the_workflow_records_once_inside_the_sync():
    # A second run after the sync would find nothing to record and reset the history's held_back entry to {}.
    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "daily_sync.yml").read_text())["jobs"]["sync"]["steps"]
    runs = "\n".join(s.get("run", "") for s in steps)
    assert "update_membership_history.py" not in runs
    assert "python scripts/sync_data.py" in runs


def test_a_refused_total_market_is_read_again_from_the_list_put_back(counted, monkeypatch):  # noqa: F811
    calls, idx_dir, tmp_path = counted
    _seed_meta(tmp_path, hours_old=23.5)
    il.sync_official_nse_indices(force=True)                                       # step 1
    downloaded = il._fetch_indices_impl(["NIFTY TOTAL MARKET"], prefer_local=False)  # step 2
    asked = sum(calls.values())
    # update_membership_history.put_back: the committed list, here the downloaded one less 200 names.
    path = Path(il.INDICES_LOCAL["NIFTY TOTAL MARKET"])
    frame = pd.read_csv(path)
    frame.columns = [str(c).strip() for c in frame.columns]
    frame.iloc[:-200].to_csv(path, index=False)
    sd = _sync_data()
    monkeypatch.setattr(sd, "fetch_indices_data", il._fetch_indices_impl)          # st.cache_data aside
    held = sd.put_back_universe(downloaded)
    assert held is not None and len(held) == len(downloaded) - 200
    assert set(held["Symbol"]) < set(downloaded["Symbol"])
    assert sum(calls.values()) == asked                                            # read from disk, not downloaded


def test_a_reload_that_is_not_the_list_put_back_is_not_ranked(counted, monkeypatch):  # noqa: F811
    _calls, _idx, tmp_path = counted
    _seed_meta(tmp_path, hours_old=23.5)
    downloaded = il._fetch_indices_impl(["NIFTY TOTAL MARKET"], prefer_local=False)
    sd = _sync_data()
    monkeypatch.setattr(sd, "fetch_indices_data", lambda *a, **k: downloaded.iloc[:10])
    assert sd.put_back_universe(downloaded) is None
