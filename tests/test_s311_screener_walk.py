"""S311, audit F3 (U04-03): a walk Screener cut short is recorded in the store's file, and the catch-up walks again,
at most twice a session. No record, or an unreadable one, decides as before."""
from __future__ import annotations

import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from scripts import screener_backfill, sync_screener as sync
from scripts import screener_catchup as sc
from src.core import startup_metrics as metrics
from src.core.market_time import INDIA_TZ
from src.loaders.screener_walk import cut_short_session, mark_cut_short

ROOT = Path(__file__).resolve().parents[1]
TARGET = date(2026, 12, 22)
SETTLED = datetime(2026, 12, 22, 22, 30, tzinfo=INDIA_TZ)
DAYS = pd.bdate_range("2026-12-07", "2026-12-22")


def _frame(symbols, days=DAYS, value=100.0) -> pd.DataFrame:
    cols = pd.MultiIndex.from_product([list(symbols), ["Close", "Volume"]])
    return pd.DataFrame(np.full((len(days), len(cols)), value), index=pd.DatetimeIndex(days), columns=cols)


# ── the record ───────────────────────────────────────────────────────────────

def test_the_record_touches_no_price_and_the_next_write_drops_it(tmp_path):
    store = str(tmp_path / "s.parquet")
    frame = _frame(["AAA", "BBB"])
    frame.to_parquet(store, compression="zstd")
    before = Path(store).read_bytes()
    assert cut_short_session(store) is None
    mark_cut_short(store, TARGET)
    assert cut_short_session(store) == TARGET and sc.store_last_session(store) == TARGET
    pd.testing.assert_frame_equal(pd.read_parquet(store), frame, check_freq=False)
    frame.to_parquet(store, compression="zstd")     # any pandas write: the next walk's
    assert cut_short_session(store) is None and Path(store).read_bytes() == before
    assert cut_short_session(str(tmp_path / "missing.parquet")) is None
    (tmp_path / "bad.parquet").write_bytes(b"not a parquet")
    assert cut_short_session(str(tmp_path / "bad.parquet")) is None


def test_the_fold_at_the_top_of_a_run_keeps_the_record(tmp_path, monkeypatch):
    store, published = str(tmp_path / "s.parquet"), str(tmp_path / "r.parquet")
    _frame(["AAA"]).to_parquet(store)
    _frame(["AAA"]).to_parquet(published)
    mark_cut_short(published, TARGET)
    argv = ["x", "--store", store, "--source-file", published, "--apply"]
    monkeypatch.setattr(sys, "argv", argv)
    assert screener_backfill.main() == 0
    assert cut_short_session(store) is None            # the working copy came from a finished walk
    mark_cut_short(store, TARGET)
    assert screener_backfill.main() == 0
    assert cut_short_session(store) == TARGET          # its own record outlives the fold's write
    Path(store).unlink()
    assert screener_backfill.main() == 0
    assert cut_short_session(store) == TARGET          # no working copy: the published store's


# ── the walk ─────────────────────────────────────────────────────────────────

def _run(monkeypatch, tmp_path, stored_days, stop_at: str | None):
    """run() on a two-stock 750 and one extra; Screener stops at `stop_at`. Returns (rc, the store's record)."""
    store = tmp_path / "screener_prices.parquet"
    if not store.exists():
        _frame(["AAA", "BBB", "XTRA"], stored_days).to_parquet(store)
    monkeypatch.setattr(sync, "PENDING_FILE", tmp_path / "pending.json")
    extra = tmp_path / "ind_nanocap_list.csv"
    pd.DataFrame({"Symbol": ["AAA", "BBB", "XTRA"]}).to_csv(extra, index=False)
    monkeypatch.setattr(sync, "EXTRA_LIST", str(extra))
    band = tmp_path / "band.csv"
    pd.DataFrame({"Symbol": ["BAND"], "AsOf": ["2026-12-21"]}).to_csv(band, index=False)
    monkeypatch.setattr(sync, "BAND_LIST", str(band))
    for name, path in (("RECORDED_LIST", "none.csv"), ("BAND_STORE", "none.parquet")):
        monkeypatch.setattr(sync, name, str(tmp_path / path))
    monkeypatch.setattr(sync, "fetch_indices_data", lambda selected: pd.DataFrame({"Symbol": ["AAA", "BBB"]}))
    monkeypatch.setattr(sync, "ist_now", lambda: datetime(2026, 12, 23, 3, 0, tzinfo=INDIA_TZ))
    monkeypatch.setattr(sync, "_deep_check_due", lambda: False)
    monkeypatch.setattr(sync, "SCREENER_DELAY_S", 0)
    monkeypatch.setattr(sync.sl, "SCREENER_PRICES_FILE", str(store))
    monkeypatch.setattr(sync.sl, "load_ids", lambda: {s: s for s in ("AAA", "BBB", "XTRA", "BAND")})
    monkeypatch.setattr(sync.sl, "save_ids", lambda ids: None)
    nse = pd.DataFrame(100.0, index=DAYS, columns=["AAA", "BBB", "XTRA", "BAND"])
    monkeypatch.setattr(sync, "band_nse_closes", lambda a, b: nse)

    def series(cid, session, days=365):
        if cid == stop_at:
            raise sync.sl.ScreenerBlocked("HTTP 429")
        return (pd.Series(100.0, index=DAYS), pd.Series(1000.0, index=DAYS))
    monkeypatch.setattr(sync.sl, "fetch_series", series)
    metrics.note("screener_run_complete", "yes")
    rc = sync.run()
    return rc, cut_short_session(str(store))


def test_a_walk_the_site_cut_short_says_which_session(monkeypatch, tmp_path, capsys):
    assert _run(monkeypatch, tmp_path, DAYS[:-1], stop_at="BBB") == (0, TARGET)
    assert "::warning::Screener stopped the walk partway: the store holds 2026-12-22" in capsys.readouterr().out
    # The second walk is cut in the extras: the session is no longer new to the store, and still unfinished.
    assert _run(monkeypatch, tmp_path, None, stop_at="XTRA") == (0, TARGET)
    # A walk that finishes clears it.
    assert _run(monkeypatch, tmp_path, None, stop_at=None) == (0, None)


def test_a_walk_cut_at_its_first_stock_keeps_the_record(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, DAYS[:-1], stop_at="BBB") == (0, TARGET)
    assert _run(monkeypatch, tmp_path, None, stop_at="AAA") == (1, TARGET)


def test_no_record_when_nothing_was_lost(monkeypatch, tmp_path):
    # A weekend walk (the session was complete before it), and a stop in the best-effort band after the ranked lists.
    assert _run(monkeypatch, tmp_path, DAYS, stop_at="BBB") == (0, None)
    (tmp_path / "screener_prices.parquet").unlink()
    assert _run(monkeypatch, tmp_path, DAYS[:-1], stop_at="BAND") == (0, None)


# ── the catch-up ─────────────────────────────────────────────────────────────

def _decide(cut, walks, daily=None, published=None):
    return sc.decide(TARGET, TARGET, published, daily, cut_short=cut, walks=walks)


def test_an_unfinished_session_is_walked_again_once_then_waits():
    one, two = SETTLED + timedelta(hours=1), SETTLED + timedelta(hours=4)
    published = SETTLED + timedelta(hours=2)
    assert _decide(TARGET, [one, SETTLED - timedelta(hours=9)], published=published)[0] == "screener"
    # Two walks made: the store is taken as it is, and the daily sync still gets its turn; no third walk.
    assert _decide(TARGET, [one, two], published=published)[0] == "daily"
    action, why = _decide(TARGET, [one, two], daily=two + timedelta(hours=1), published=published)
    assert action == "none" and "Screener stopped the walk" in why
    # A refused walk after the cut one counts as a walk (S310 P3's cap is not widened).
    assert sc.decide(TARGET, TARGET, None, None, cut_short=TARGET, walks=[one, two], refused=[two])[0] == "none"


def test_without_a_record_or_the_run_list_it_decides_as_before():
    one = SETTLED + timedelta(hours=1)
    assert _decide(None, [one])[0] == "none"
    assert _decide(date(2026, 12, 21), [one])[0] == "none"           # an older session's record
    assert _decide(TARGET, [])[0] == "none"                          # GitHub's run list could not be read
    assert _decide(TARGET, [None, SETTLED - timedelta(hours=3)])[0] == "none"


def test_the_catch_up_reads_the_record_with_pandas_and_pyarrow_only(tmp_path):
    """Its job installs those two; screener_loader needs requests."""
    store = tmp_path / "s.parquet"
    _frame(["AAA"]).to_parquet(store)
    code = ("import sys; sys.modules['requests'] = None; sys.modules['streamlit'] = None\n"
            "sys.argv = ['screener_catchup.py', '--store', sys.argv[1], '--walks', '']\n"
            "import runpy; runpy.run_path('scripts/screener_catchup.py', run_name='__main__')")
    got = subprocess.run([sys.executable, "-c", code, str(store)], cwd=ROOT, capture_output=True, text=True)
    assert got.stdout.strip() in ("screener", "daily", "none"), got.stderr


def test_the_workflow_passes_the_finished_runs():
    wf = (ROOT / ".github/workflows/screener_catchup.yml").read_text(encoding="utf-8")
    assert '--walks "$walks"' in wf and "--status completed" in wf
