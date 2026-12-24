"""S304 B: the nightly job builds the Sectors and Market daily history and publishes it; the app reads it.

Owner, 13 Dec 2026: "Build it in the nightly job and publish it". The app takes the published copy only
when the ranking frame, the long file's columns and the code are the ones it was built from, and the
frame it read hashes to the result's own fingerprint. Anything else builds the fill as before.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.core import disk_memo
from src.core import startup_metrics as metrics
from src.engine.pipeline import price_fingerprint
from src.loaders import daily_history_store as store
from src.loaders import nse_long
from src.loaders import price_source as ps

ROOT = Path(__file__).resolve().parents[1]


def _truth(n_stocks: int = 40, sessions: int = 500, seed: int = 3) -> pd.DataFrame:
    """Daily closes, the long file's stand-in (as tests/test_s193_b_history_daily.py)."""
    idx = pd.bdate_range("2023-01-06", periods=sessions)
    rng = np.random.default_rng(seed)
    steps = rng.normal(0.0004, 0.02, size=(sessions, n_stocks))
    return pd.DataFrame(100 * np.exp(np.cumsum(steps, axis=0)), index=idx,
                        columns=[f"S{i:03d}" for i in range(n_stocks)])


def _sparse(truth: pd.DataFrame, daily_from: int) -> pd.DataFrame:
    """Screener's shape: Fridays only before `daily_from`, every session after."""
    keep = (np.arange(len(truth.index)) >= daily_from) | (truth.index.day_of_week == 4)
    return truth[keep]


@pytest.fixture
def frames(monkeypatch):
    truth = _truth()
    prices = _sparse(truth, 380)
    monkeypatch.setattr(nse_long, "load_columns", lambda cols, start=None: truth.loc[start:, list(cols)])
    return prices, truth


@pytest.fixture
def notes(monkeypatch):
    seen: dict[str, str] = {}
    monkeypatch.setattr(metrics, "note", lambda key, value: seen.__setitem__(key, value))
    return seen


def _published_bytes(prices, tmp_path) -> tuple[bytes, dict]:
    path = tmp_path / "daily_history.parquet"
    terms = store.build(prices, str(path))
    return path.read_bytes(), terms


def _inputs(prices):
    _long, long_fp = store.long_columns(prices)
    return price_fingerprint(prices), long_fp, disk_memo.code_fingerprint()


# ── The round trip ───────────────────────────────────────────────────────────

def test_the_published_copy_is_the_fill_the_app_would_build(frames, notes, tmp_path):
    prices, truth = frames
    body, terms = _published_bytes(prices, tmp_path)
    assert len(body) > store.MIN_PLAUSIBLE_BYTES
    want, _report = ps.daily_history(prices, truth.loc[prices.index[0]:, list(prices.columns)])
    got = store.published(*_inputs(prices), fetch=lambda: body)
    assert got is not None and notes["daily_history_published"] == "hit"
    frame, fp = got
    # Parquet keeps no index freq; the synthetic bdate_range has one, a real store's index does not.
    pd.testing.assert_frame_equal(frame, want, check_freq=False)
    assert fp == price_fingerprint(want) == terms["out_fingerprint"]
    assert terms["as_of"] == str(prices.index[-1].date())


@pytest.mark.parametrize("term", ["frame", "long", "code"])
def test_a_copy_built_from_other_inputs_is_not_used(frames, notes, tmp_path, term):
    prices, _truth_ = frames
    body, _terms = _published_bytes(prices, tmp_path)
    inputs = dict(zip(("frame", "long", "code"), _inputs(prices)))
    inputs[term] = "something else"
    assert store.published(inputs["frame"], inputs["long"], inputs["code"], fetch=lambda: body) is None
    assert notes["daily_history_published"] == f"miss_{term}"


def test_a_copy_whose_frame_does_not_hash_to_its_stamp_is_not_used(frames, notes, tmp_path):
    prices, truth = frames
    filled, _report = ps.daily_history(prices, truth.loc[prices.index[0]:, list(prices.columns)])
    path = tmp_path / "daily_history.parquet"
    terms = store.build(prices, str(path))
    tampered = filled.copy()
    tampered.iloc[5, 3] *= 1.01
    store.write(str(path), tampered, terms)              # the right stamp on the wrong values
    assert store.published(*_inputs(prices), fetch=path.read_bytes) is None
    assert notes["daily_history_published"] == "miss_out"


@pytest.mark.parametrize("body, why", [(None, "none"), (b"tiny", "none"),
                                       (b"not a parquet file " * 1000, "unreadable")])
def test_no_copy_or_a_broken_one_is_not_used(frames, notes, body, why):
    prices, _truth_ = frames
    assert store.published(*_inputs(prices), fetch=lambda: body) is None
    assert notes["daily_history_published"] == f"miss_{why}"


def test_a_parquet_without_the_contract_is_not_used(frames, notes, tmp_path):
    prices, _truth_ = frames
    path = tmp_path / "plain.parquet"
    _truth_.to_parquet(path)
    assert store.published(*_inputs(prices), fetch=path.read_bytes) is None
    assert notes["daily_history_published"] == "miss_unreadable"


def test_nothing_is_written_when_the_long_file_adds_nothing(monkeypatch, tmp_path):
    prices = _truth(5, 300)
    monkeypatch.setattr(nse_long, "load_columns", lambda cols, start=None: None)
    path = tmp_path / "daily_history.parquet"
    assert store.build(prices, str(path)) is None
    assert not path.exists()


def test_r2_not_configured_is_a_quiet_none(monkeypatch, notes):
    from src.loaders import app_source

    monkeypatch.setattr(app_source, "r2_config", lambda: None)
    assert store._from_r2() is None
    assert notes["daily_history_r2"] == "not_configured"


def test_an_r2_failure_is_a_quiet_none_and_marks_no_footer(monkeypatch, notes):
    from src.loaders import app_source

    def boom():
        raise ConnectionError("down")
    monkeypatch.setattr(app_source, "r2_config", boom)
    before = set(app_source.UNREACHED)
    assert store._from_r2() is None
    assert notes["daily_history_r2"] == "ConnectionError"
    assert set(app_source.UNREACHED) == before          # the pages' "backup copy" note is for shown data


# ── The app's reader ────────────────────────────────────────────────────────

def _app_build(monkeypatch, prices, published, fetch):
    from src.ui import daily_history as dh

    filled = []
    real_fill = dh._fill
    monkeypatch.setattr(dh, "_fill", lambda p, long: filled.append(1) or real_fill(p, long))
    monkeypatch.setattr(store, "_from_r2", fetch)
    monkeypatch.setattr(store.published, "__kwdefaults__", {"fetch": fetch})
    out, fp = dh._built.__wrapped__(price_fingerprint(prices), prices, published)
    return out, fp, filled


def test_the_app_reads_the_published_copy_and_does_not_fill(frames, notes, tmp_path, monkeypatch):
    prices, _truth_ = frames
    body, terms = _published_bytes(prices, tmp_path)
    out, fp, filled = _app_build(monkeypatch, prices, True, lambda: body)
    assert filled == [] and notes["daily_history_published"] == "hit"
    assert fp == terms["out_fingerprint"] == price_fingerprint(out)


def test_the_app_fills_when_the_copy_does_not_match(frames, notes, tmp_path, monkeypatch):
    prices, _truth_ = frames
    body, terms = _published_bytes(prices.iloc[:-1], tmp_path)      # built from yesterday's frame
    out, fp, filled = _app_build(monkeypatch, prices, True, lambda: body)
    assert filled == [1] and notes["daily_history_published"] == "miss_frame"
    assert fp == price_fingerprint(out) != terms["out_fingerprint"]


def test_other_frames_never_fetch_the_copy(frames, notes, monkeypatch):
    prices, _truth_ = frames
    fetched = []
    out, _fp, filled = _app_build(monkeypatch, prices, False, lambda: fetched.append(1))
    assert fetched == [] and filled == [1] and "daily_history_published" not in notes
    assert out is not None


def test_only_the_ranking_frame_asks_for_the_published_copy():
    # Only the 750's frame on the default indices, the one the nightly job publishes (S310 P5, audit U11-06): Nano,
    # the 1000 and Combined downloaded ~10 MB to miss it, and overwrote S304's reading.
    text = (ROOT / "app.py").read_text(encoding="utf-8")
    body = text.split("def _daily_history() -> pd.DataFrame:")[1].split("\ndef ")[0]
    assert "daily_history.frame(adj_close, published=system == SYSTEM_750 and _default_universe(system, " in body
    assert text.count(", published=") == 1


# ── The nightly job ─────────────────────────────────────────────────────────

@pytest.fixture
def job(monkeypatch, frames, tmp_path):
    """scripts/build_daily_history.py with the 750's frame stubbed by the test's own."""
    from scripts import build_daily_history as bdh
    from scripts import sync_data

    prices, _truth_ = frames
    monkeypatch.setattr(bdh, "symbols_750", lambda: list(prices.columns))
    monkeypatch.setattr(sync_data, "ranking_source", lambda symbols: (None, {"adj_close": prices}, []))
    return bdh, tmp_path / store.FILE


def test_the_job_writes_the_history_of_the_ranking_frame(job, frames, capsys):
    bdh, out = job
    prices, _truth_ = frames
    terms = bdh.build(str(out))
    assert out.exists() and terms["frame_fingerprint"] == price_fingerprint(prices)
    assert store.read(out.read_bytes())[1] == terms
    assert "Daily history built" in capsys.readouterr().out


def test_a_failed_build_warns_and_leaves_no_file_not_even_an_old_one(job, monkeypatch, capsys):
    bdh, out = job
    out.write_bytes(b"an earlier night's copy")

    def half_written(_prices, path):
        Path(path).write_bytes(b"partial")
        raise OSError("disk full")
    monkeypatch.setattr(store, "build", half_written)
    assert bdh.build(str(out)) is None                         # never raises: the job goes on
    assert not out.exists()
    assert "::warning::Daily history not built: OSError" in capsys.readouterr().out
    assert bdh.main(["--out", str(out)]) == 0


def test_the_job_ranks_the_frame_the_precompute_ranks():
    """One function builds the frame for both, so the history is filled on the frame that was ranked."""
    text = (ROOT / "scripts" / "sync_data.py").read_text(encoding="utf-8")
    body = text.split("def _precompute_rankings(")[1].split("\ndef ")[0]
    assert "ranking_source(symbols)" in body
    assert "ranking_frames(" not in body and "adjust_ohlc(" not in body


def _step(workflow: str, name: str) -> str:
    text = (ROOT / ".github" / "workflows" / workflow).read_text(encoding="utf-8")
    return text.split(f"- name: {name}")[1].split("\n      - ")[0]


def test_it_is_built_after_the_long_file_is_published_and_before_the_breadth_commit():
    """The fill reads the long file, which the nightly long build updates after the daily sync."""
    text = (ROOT / ".github" / "workflows" / "nse_long_prices.yml").read_text(encoding="utf-8")
    at = text.index("- name: The Sectors and Market daily history (S304 B)")
    assert text.index("- name: Publish to R2") < at < text.index("- name: Commit breadth")
    step = _step("nse_long_prices.yml", "The Sectors and Market daily history (S304 B)")
    assert "steps.r2.outcome == 'success'" in step and "continue-on-error: true" in step
    assert "scripts/build_daily_history.py" in step
    assert "--dataset snapshots/daily_history" in step and "--key-root snapshots/daily_history" in step
    assert '|| echo "::warning::' in step
    daily = (ROOT / ".github" / "workflows" / "daily_sync.yml").read_text(encoding="utf-8")
    assert "snapshots/daily_history" not in daily


# ── R2 retention ─────────────────────────────────────────────────────────────

def test_retention_keeps_the_newest_two_copies_only():
    from scripts import r2_retention as rr

    assert rr.RETAINED_DATASETS[store.DATASET] == store.DATASET
    assert rr.KEEP_LATEST_ONLY[store.DATASET] == 2
    assert not rr._protected(store.DATASET)
    assert store.DATASET in rr.deleted_from()                 # the recovery audit reads what is left


def test_retention_plans_nothing_before_the_first_publish_and_then_keeps_two_dates():
    from scripts import r2_retention as rr
    from tests.test_r2_retention import FakeArchive, publish

    only = {store.DATASET: store.DATASET}
    archive = FakeArchive()
    assert sum(len(p.delete_keys) for p in rr.make_plan(archive, datasets=only, retired={})) == 0
    dates = ["2026-12-10", "2026-12-11", "2026-12-14", "2026-12-15"]
    for n, day in enumerate(dates):
        publish(archive, store.DATASET, store.DATASET, day, n)
    (plan,) = [p for p in rr.make_plan(archive, datasets=only, retired={}) if p.dataset == store.DATASET]
    assert sorted(plan.keep) == dates[-2:] and sorted(plan.drop) == dates[:2]
