"""S264 r10, group 7 (2 Dec 2026 code audit): silent failures on the freeze and daily-sync path.

Shipped after the 1-5 Dec freeze. Each test fails on the code before this change (main at 070fdf6).
The rankings, the default backtest and the track record were measured before and after: identical.
"""

from __future__ import annotations

import json
import os
import threading
import warnings
from datetime import UTC, date, datetime

import numpy as np
import pandas as pd
import pytest

from src.core import logger as log_mod


def _capture(monkeypatch, level: str) -> list[str]:
    said: list[str] = []
    monkeypatch.setattr(log_mod.logger, level, lambda msg, *a, **k: said.append(msg % a if a else msg))
    return said


# ══ src/core ════════════════════════════════════════════════════════════════


def test_a_relative_gitdir_pointer_is_read_from_the_checkout(tmp_path, monkeypatch):
    """C01-014: `gitdir: ../x/.git` is relative to the pointer's folder, not to the working directory."""
    from src.core.build_info import deployed_revision
    sha = "a" * 40
    (tmp_path / "r10_store" / ".git").mkdir(parents=True)
    (tmp_path / "r10_store" / ".git" / "HEAD").write_text(sha + "\n")
    checkout = tmp_path / "app"
    checkout.mkdir()
    (checkout / ".git").write_text("gitdir: ../r10_store/.git\n")
    monkeypatch.chdir(tmp_path)                          # not the checkout, nor a sibling of the store
    assert deployed_revision(str(checkout)) == sha


def test_a_blank_json_date_reads_as_no_date(tmp_path):
    """C01-016: an empty value used to come back as NaT, which compares False with every day."""
    from src.core.datasets import read_date
    p = tmp_path / "state.json"
    p.write_text(json.dumps({"d": ""}))
    assert read_date(str(p), "d") is None


def test_session_checks_read_an_aware_time_on_india_s_clock():
    """C01-018: 11:00 UTC is 16:30 IST, after the session settles; a naive time is read as IST."""
    from src.core import market_time as mt
    day = date(2026, 12, 2)
    assert mt.session_is_complete(day, now=datetime(2026, 12, 2, 11, 0, tzinfo=UTC))
    assert not mt.session_is_complete(day, now=datetime(2026, 12, 2, 10, 0, tzinfo=UTC))
    mt.last_due_session(now=datetime(2026, 12, 2, 20, 0))    # raised TypeError (naive against aware)


def test_a_missing_value_is_not_a_ticker():
    """C01-022: str(None) is "NONE" and str(pd.NA) is "<NA>", which passed as symbols."""
    from src.core.tickers import is_tradeable_symbol
    assert not is_tradeable_symbol(None)
    assert not is_tradeable_symbol(pd.NA)
    assert not is_tradeable_symbol("NONE")
    assert is_tradeable_symbol("TCS") and is_tradeable_symbol("NAT")


def _nse_factory(answers):
    """answers: {url: (status, body) or an exception}; anything else is a 404."""
    class Resp:
        def __init__(self, code, body):
            self.status_code, self.content = code, body

    class S:
        def __init__(self):
            self.headers = {}

        def get(self, url, params=None, timeout=None):
            a = answers.get(url, (404, b""))
            if isinstance(a, Exception):
                raise a
            return Resp(*a)
    return S


def test_nse_api_is_asked_when_its_page_fails():
    """C01-025: a page that timed out skipped its host's API call."""
    import requests

    from src.core import nse_web
    _, base = nse_web.get("/api/x", page="/p", factory=_nse_factory({
        "https://www.nseindia.in/p": requests.Timeout("slow"),
        "https://www.nseindia.in/api/x": (200, b'{"ok": 1}'),
    }))
    assert base == "https://www.nseindia.in"


def test_a_200_block_page_is_not_data():
    """C01-025: a 200 carrying HTML was returned as data, and .com was never asked."""
    from src.core import nse_web
    r, base = nse_web.get("/api/x", page="/p", factory=_nse_factory({
        "https://www.nseindia.in/p": (200, b"<html>"),
        "https://www.nseindia.in/api/x": (200, b"<html>Access Denied</html>"),
        "https://www.nseindia.com/p": (200, b"<html>"),
        "https://www.nseindia.com/api/x": (200, b"[1, 2]"),
    }))
    assert base == "https://www.nseindia.com" and r.content == b"[1, 2]"


def test_the_served_snapshot_names_no_vendor():
    """C01-027: counter names and fact values carried the vendor into view-source."""
    from src.core import startup_metrics as sm
    sm.reset_for_tests()
    try:
        sm.incr("memo_miss_screener_shape")
        sm.note("store_label", "yfinance fallback")
        snap = json.dumps(sm.public_snapshot()).lower()
        assert "screener" not in snap and "yfinance" not in snap
        assert "memo_miss_store_shape" in snap
    finally:
        sm.reset_for_tests()


def test_the_r2_client_says_its_own_timeouts():
    """C01-028: botocore's 60 s connect timeout, from boto3's shared default session."""
    from src.storage.r2 import R2Archive, R2Config
    cfg = R2Config.from_values({"account_id": "a", "access_key_id": "k", "secret_access_key": "s",
                                "endpoint": "https://a.r2.cloudflarestorage.com", "bucket": "b"})
    conf = R2Archive(cfg).client.meta.config
    assert conf.connect_timeout == 10
    assert conf.retries["total_max_attempts"] == 3


# ══ src/loaders ═════════════════════════════════════════════════════════════


def test_a_served_read_clears_an_earlier_r2_failure(monkeypatch):
    """C02-002: one failure early in the process called every later page the backup copy."""
    from src.loaders import app_source

    class Ref:
        as_of = "2026-12-01"

    class Reader:
        def __init__(self, archive):
            pass

        def resolve_current(self, dataset):
            return Ref()

        def read_bytes(self, ref):
            return b"body"

    monkeypatch.setattr(app_source, "R2DatasetReader", Reader)
    app_source.UNREACHED.add("r10_label")
    try:
        assert app_source.fetch_latest("ds", "r10_label", archive=object()) == b"body"
        assert "r10_label" not in app_source.UNREACHED
    finally:
        app_source.UNREACHED.discard("r10_label")
    # and the note outlives a code reload, as SOURCES does: it sits in the store the
    # module took from code_reload (another test may have reloaded code_reload since).
    assert app_source.UNREACHED is app_source._PERSISTENT.get("app_source.UNREACHED")


class _PackR2:
    def __init__(self, body):
        self.body = body

    def resolve_current(self, dataset):
        from src.loaders import app_pack as ap

        class Ref:
            revision_sha256 = ap.sha256(self.body)
        return Ref()

    def read_bytes(self, ref):
        return self.body


@pytest.fixture
def _held_pack(monkeypatch, tmp_path):
    from src.loaders import app_pack as ap
    from src.loaders import app_source
    monkeypatch.setitem(ap.__dict__, "_STATE", {"dir": None, "revision": None, "checked": 0.0, "files": {}})
    monkeypatch.setenv("APP_PACK_DIR", str(tmp_path / "packdir"))
    (tmp_path / "data").mkdir()
    (tmp_path / "data/benchmarks.csv").write_text("from the pack\n")
    body = ap.build(tmp_path, files=("data/benchmarks.csv",))
    assert ap.refresh(_PackR2(body), force=True) == ap.sha256(body)
    yield ap.sha256(body)
    app_source.UNREACHED.discard(ap.LABEL)


def test_a_failed_pack_refresh_keeps_the_pack_it_holds(_held_pack):
    """C02-003: the foot line named the committed files while the pages read the earlier pack."""
    from src.loaders import app_pack as ap
    from src.loaders import app_source
    assert ap.refresh(_PackR2(b"not a zip"), force=True) == _held_pack
    assert ap.LABEL not in app_source.UNREACHED
    assert app_source.SOURCES[ap.LABEL] == "r2"


def test_a_page_does_not_wait_on_another_s_pack_refresh(_held_pack):
    """C02-003: with a pack held, every page thread waited on the one asking R2."""
    from src.loaders import app_pack as ap
    got: list = []
    ap._LOCK.acquire()
    try:
        t = threading.Thread(target=lambda: got.append(ap.refresh(force=True)), daemon=True)
        t.start()
        t.join(2)
        assert got == [_held_pack]
    finally:
        ap._LOCK.release()
        t.join(5)


# ── C02-007: a short or broken constituent list is refused before it is written ──


_HEADER = "Company Name,Industry,Symbol,Series,ISIN Code\n"


def _rows(n, prefix="SYM"):
    return "".join(f"Co {i},Financial Services,{prefix}{i},EQ,INE{i:09d}\n" for i in range(n))


class _Resp:
    status_code = 200

    def __init__(self, body):
        self.content = body.encode()


@pytest.fixture
def _indices(tmp_path, monkeypatch):
    from src.loaders import indices_loader as il
    idx_dir = tmp_path / "indices"
    idx_dir.mkdir()
    monkeypatch.setattr(il, "SYNC_META_FILE", str(tmp_path / "meta.json"))
    monkeypatch.setattr(il, "INDICES_LOCAL",
                        {n: str(idx_dir / os.path.basename(p)) for n, p in il.INDICES_LOCAL.items()})
    monkeypatch.setattr(il, "RECORDED_INDICES_LOCAL",
                        {n: str(idx_dir / os.path.basename(p)) for n, p in il.RECORDED_INDICES_LOCAL.items()})
    monkeypatch.setattr(il.time, "sleep", lambda *_: None)
    il.reset_download_memo()
    yield il
    il.reset_download_memo()


def _commit(il, name, text):
    path = il.INDICES_LOCAL[name]
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def test_a_short_list_does_not_replace_the_committed_one(_indices, monkeypatch):
    il = _indices
    committed = _HEADER + _rows(150, "MID")
    path = _commit(il, "NIFTY MIDCAP 150", committed)
    monkeypatch.setattr(il.requests, "get", lambda *a, **k: _Resp(_HEADER + _rows(40)))
    meta = il.sync_official_nse_indices()
    assert open(path, encoding="utf-8").read() == committed
    assert "NIFTY MIDCAP 150" in meta["last_attempt_errors"]
    assert "40 rows" in meta["last_attempt_errors"]["NIFTY MIDCAP 150"]


def test_a_list_without_an_industry_column_is_refused(_indices, monkeypatch):
    il = _indices
    committed = _HEADER + _rows(50, "BIG")
    path = _commit(il, "NIFTY 50", committed)
    body = "Company Name,Symbol,Series\n" + "".join(f"Co {i},S{i},EQ\n" for i in range(300))
    monkeypatch.setattr(il.requests, "get", lambda *a, **k: _Resp(body))
    meta = il.sync_official_nse_indices()
    assert open(path, encoding="utf-8").read() == committed
    assert "industry" in meta["last_attempt_errors"]["NIFTY 50"]


def test_a_reader_neither_writes_nor_memoises_a_short_list(_indices, monkeypatch):
    il = _indices
    committed = _HEADER + _rows(150, "MID")
    path = _commit(il, "NIFTY MIDCAP 150", committed)
    monkeypatch.setattr(il.requests, "get", lambda *a, **k: _Resp(_HEADER + _rows(40)))
    il._fetch_indices_impl(prefer_local=False)
    assert open(path, encoding="utf-8").read() == committed
    assert il.INDICES_URLS["NIFTY MIDCAP 150"] not in il._DOWNLOAD_MEMO


def test_the_sync_stamps_are_written_back_from_the_file_not_the_pack(_indices, monkeypatch, tmp_path):
    """C02-018: a writer that read the pack's older copy wrote it back over stamps committed since."""
    il = _indices
    with open(il.SYNC_META_FILE, "w", encoding="utf-8") as f:
        json.dump({"last_synced": "now", il.LOCAL_FETCH_KEY: {"NIFTY 50": "2026-12-02T01:00:00"}}, f)
    stale = tmp_path / "pack_meta.json"
    stale.write_text(json.dumps({"last_synced": "old"}))
    monkeypatch.setattr(il, "_pack", lambda p: str(stale) if str(p) == il.SYNC_META_FILE else p)
    il._record_local_fetches({"NIFTY NEXT 50": "2026-12-02T01:05:00"})
    meta = json.load(open(il.SYNC_META_FILE, encoding="utf-8"))
    assert meta["last_synced"] == "now"
    assert set(meta[il.LOCAL_FETCH_KEY]) == {"NIFTY 50", "NIFTY NEXT 50"}


def test_a_trading_day_writer_keeps_dates_the_pack_lacks(tmp_path, monkeypatch):
    """C02-018: record_confirmed read the pack's copy and dropped dates committed after it."""
    from src.loaders import trading_days as td
    target = tmp_path / "trading_days.json"
    target.write_text(json.dumps({"schema_version": 1, "trading_days": ["2026-11-30", "2026-12-01"]}))
    stale = tmp_path / "pack.json"
    stale.write_text(json.dumps({"schema_version": 1, "trading_days": ["2026-11-30"]}))
    monkeypatch.setattr(td, "_pack", lambda p: str(stale))
    td.record_confirmed(["2026-12-02"], str(target))
    kept = json.loads(target.read_text())["trading_days"]
    assert kept == ["2026-11-30", "2026-12-01", "2026-12-02"]


_MIRROR = """SYMBOL, SERIES, DATE1, PREV_CLOSE, OPEN_PRICE, HIGH_PRICE, LOW_PRICE, LAST_PRICE, CLOSE_PRICE, AVG_PRICE, TTL_TRD_QNTY, TURNOVER_LACS, NO_OF_TRADES, DELIV_QTY, DELIV_PER
TIL, EQ, 10-Aug-2026, 232.10, 233.00, 236.00, 231.00, 232.40, 232.50, 233.10, 51234, 119.43, 1500, 30000, 58.55
"""


def test_a_mirror_file_with_an_unreadable_date_is_refused(tmp_path):
    """C02-015: dates that did not parse skipped the holiday-copy check without a word."""
    from src.loaders import nse_backfill as bf
    p = tmp_path / "sec_bhavdata_full_10082026.csv"
    p.write_text(_MIRROR.replace("10-Aug-2026", "2026/08/10"))
    with pytest.raises(bf.NotThatDay):
        bf.mirror_prices(p, date(2026, 8, 10))


class _Answer:
    def __init__(self, code):
        self.status_code, self.content = code, b""


def test_a_bundle_server_error_is_not_a_holiday(tmp_path, monkeypatch):
    """C02-021: a 503 was flagged "no bundle" like a 404, and the day was never asked again."""
    from src.loaders import nse_bundle as nb
    from src.loaders import nse_history as nh

    class Session:
        def get(self, *a, **k):
            return _Answer(503)

    monkeypatch.setattr(nh.requests, "Session", Session)
    tally = nh.fetch_days([date(2026, 12, 1)], tmp_path, pause=0, log=lambda _m: None)
    assert not nh._paths(tmp_path, date(2026, 12, 1))[2].exists()
    assert tally["failed"] == 1 and tally["no_bundle"] == 0
    assert nb.fetch_bundle_status(date(2026, 12, 1), session=Session()) == (None, "http 503")


def test_a_broken_nse_middle_source_is_said(monkeypatch):
    """C02-025: an exception fell to Screener alone without a word."""
    from src.loaders import nse_prices
    said = _capture(monkeypatch, "warning")
    monkeypatch.setattr(nse_prices, "load", lambda *a, **k: (_ for _ in ()).throw(KeyError("factor")))
    assert nse_prices.middle_close(["TCS"]) is None
    assert any("middle source" in s for s in said)


def test_the_regime_is_unknown_without_enough_closes_for_its_average(monkeypatch):
    """C02-028: under 160 closes the 200D EMA is NaN, and the header read BEARISH."""
    from src.core.types import MarketRegime
    from src.loaders import price_loader as pl
    closes = pd.Series(np.linspace(100, 120, 100), index=pd.bdate_range("2026-06-01", periods=100))
    monkeypatch.setattr(pl, "_regime_close", lambda sym: (closes, "Nifty 500"))
    assert pl._market_regime("^CRSLDX").status == MarketRegime.UNKNOWN


def test_a_failed_store_fetch_is_not_kept_for_the_hour(monkeypatch):
    """C02-031: st.cache_resource kept a returned (None, ...) like a success."""
    from r2.consumers import r2_streamlit

    from src.loaders import price_source
    from src.loaders import screener_cache as sc
    monkeypatch.setattr(r2_streamlit, "enabled", lambda: False)
    answers = [None, pd.DataFrame({"A": [1.0]}, index=pd.DatetimeIndex(["2026-12-01"]))]
    monkeypatch.setattr(price_source, "fetch_screener_store", lambda: answers.pop(0))
    sc._fetch_https_store.clear()
    try:
        frame, rev = sc.fetch_screener_store("r10-test")
        assert frame is None and rev == "published_screener_https:none"
        frame, rev = sc.fetch_screener_store("r10-test")
        assert frame is not None and rev != "published_screener_https:none"
    finally:
        sc._fetch_https_store.clear()


def test_an_unreadable_store_is_not_written_over(tmp_path):
    """C02-032: "starting fresh" wrote tonight's one year over the archive."""
    from src.loaders import screener_loader as sl
    p = tmp_path / "screener_prices.parquet"
    p.write_bytes(b"not a parquet file")
    fresh = pd.DataFrame({"TCS": [1.0]}, index=pd.DatetimeIndex(["2026-12-01"], name="Date"))
    with pytest.raises(Exception) as caught:
        sl.merge_into_store(fresh, str(p))
    assert type(caught.value).__name__ == "StoreUnreadable"
    assert p.read_bytes() == b"not a parquet file"


@pytest.mark.parametrize("reader", ["benchmark_store", "benchmark_indices", "nse_identity"])
def test_an_unreadable_reference_file_is_said(monkeypatch, tmp_path, reader):
    """C02-035: absent and broken read alike, as empty, without a word."""
    import importlib
    mod = importlib.import_module(f"src.loaders.{reader}")
    read = mod.symbol_changes if reader == "nse_identity" else mod.read
    said = _capture(monkeypatch, "warning")
    broken = tmp_path / "file.csv"
    broken.mkdir()                                        # read_csv raises IsADirectoryError
    assert read(broken).empty
    assert any("could not be read" in s for s in said)


# ══ src/engine ══════════════════════════════════════════════════════════════


def test_a_sale_inside_the_buffer_does_not_claim_a_rank_past_it():
    """C04-003: "#3 > Buffer 8" was written for a name held back by the industry cap."""
    from src.engine.backtester import _exit_reason
    ranked = pd.Series([3.0, 2.0, 1.0], index=["A", "B", "C"])
    yes = pd.Series(True, index=ranked.index)
    assert _exit_reason("C", ranked, yes, yes, 50, 0.8, 8) == "Rank Dropped (#3, within Buffer 8; book full)"
    banks = {"A": "Banks", "B": "Banks", "C": "Banks"}
    why = _exit_reason("C", ranked, yes, yes, 50, 0.8, 8, new_book=["A", "B"], sector_map=banks, max_per_sector=2)
    assert why == "Rank Dropped (#3, within Buffer 8; industry cap: Banks full)"
    # One other bank in the book is not a full industry when it may hold two.
    why = _exit_reason("C", ranked, yes, yes, 50, 0.8, 8, new_book=["A"], sector_map=banks, max_per_sector=2)
    assert why == "Rank Dropped (#3, within Buffer 8; book full)"
    tata = pd.Series([2.0, 1.0], index=["TATAMOTORS", "TMPV"])
    yes2 = pd.Series(True, index=tata.index)
    why = _exit_reason("TMPV", tata, yes2, yes2, 50, 0.8, 8, new_book=["TATAMOTORS"])
    assert why == "Rank Dropped (#2, within Buffer 8; other share line held)"
    # Past the buffer the old wording stands, and every case keeps the lead the Portfolio page counts by.
    assert _exit_reason("C", ranked, yes, yes, 50, 0.8, 2) == "Rank Dropped (#3 > Buffer 2)"


def _bt_prices(n_days=700, n=40, seed=5):
    idx = pd.bdate_range("2022-01-03", periods=n_days)
    rng = np.random.default_rng(seed)
    lr = rng.normal(rng.normal(0.0004, 0.0006, n), rng.uniform(0.008, 0.03, n), (n_days, n))
    return pd.DataFrame(100 * np.exp(np.cumsum(lr, axis=0)), index=idx, columns=[f"S{i:02d}" for i in range(n)])


def _bt(**kw):
    from src.engine.backtester import run_backtest
    run = run_backtest
    while hasattr(run, "__wrapped__"):
        run = run.__wrapped__
    return run("t", _bt_prices(), backtest_months=12, stateful_history=True, **kw)


def test_a_run_without_an_index_reports_no_index_figures():
    """C04-006: a flat 0% index curve read as a real benchmark, and alpha as the whole return."""
    s = _bt()["stats"]
    for k in ("bench_return", "ann_bench", "alpha", "bench_volatility", "bench_sortino"):
        assert np.isnan(s[k]), k
    assert np.isfinite(s["sharpe"]) and np.isfinite(s["max_drawdown"])
    # C04-023: the Calmar is NaN only because a 12-month run is under a year of calendar time, not for the index.
    assert np.isnan(s["calmar"]) == (s["window_years"] < 1)


def test_the_research_gate_binds_the_pending_book():
    """C04-010: the current book was struck without the gate every earlier book obeyed."""
    prices = _bt_prices()
    fail_all = pd.DataFrame(False, index=prices.index, columns=prices.columns)
    r = _bt(extra_gate=fail_all, extra_gate_mode="both")
    assert r["live_book"].empty and r["live_meta"]["n_bought"] == 0


def test_a_stale_or_late_liquidity_record_is_said(monkeypatch):
    """C04-014: a signal before the record emptied the book, and a stopped file was read as current."""
    from src.engine import liquidity
    said = _capture(monkeypatch, "warning")
    days = pd.bdate_range("2026-01-01", periods=20)
    tv = pd.DataFrame({"A": 10.0, "B": 1.0}, index=days)
    cols = pd.Index(["A", "B"])
    assert not liquidity.passes(tv, cols, "2025-12-01", 5).any()
    assert list(liquidity.passes(tv, cols, "2026-03-02", 5)) == [True, False]
    assert any("starts on" in s for s in said) and any("latest traded value" in s for s in said)


def test_book_exposure_reads_the_pack_s_copy_when_the_checkout_lacks_the_file(monkeypatch, tmp_path):
    """C04-024: the pack's copy was never read, because the missing checkout file was looked for first."""
    from src.engine import book_exposure as be
    packed = tmp_path / "packed.csv"
    packed.write_text("date,kind,name,weight\n2026-11-30,industry,Banks,0.2\n")
    monkeypatch.setattr(be, "_pack", lambda p: packed)
    assert len(be.load(tmp_path / "absent.csv")) == 1


def test_the_corporate_action_log_is_read_from_the_pack(monkeypatch, tmp_path):
    """C04-036 (b): the same order: a checkout without the log read as no log."""
    from src.engine import corporate_actions as ca
    packed = tmp_path / "packed.json"
    packed.write_text(json.dumps({"events": {"X:2026-11-02": {"symbol": "X", "kind": "split/bonus"}}}))
    monkeypatch.setattr(ca, "_pack", lambda p: packed)
    assert [e["symbol"] for e in ca.load_events(tmp_path / "absent.json", fo_symbols=set())] == ["X"]


def _walk(n_days, n=5, seed=3):
    idx = pd.bdate_range("2025-01-01", periods=n_days)
    rng = np.random.default_rng(seed)
    return pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.02, (n_days, n)), axis=0)), index=idx,
                        columns=[f"S{i}" for i in range(n)])


def test_breadth_refuses_an_unknown_average_and_reads_no_prices_as_none(monkeypatch):
    """C04-029: an unknown label was read as 50 days, a mask with no prices raised, a priceless day read 0%."""
    from src.engine import breadth
    prices = _walk(80)
    with pytest.raises(ValueError, match="7D"):
        breadth.compute_ma_breadth("r10-ma", prices, ("7D",))
    assert breadth.compute_ma_breadth("r10-none", None, ("50D",),
                                      _members=pd.DataFrame(True, index=prices.index, columns=prices.columns)).empty
    prices.iloc[-1] = np.nan
    hl = breadth.compute_hl_timeseries("r10-hl", prices, window=20, lookback=10)
    assert hl["Total Stocks"].iloc[-1] == 0
    assert np.isnan(hl["% New Highs"].iloc[-1]) and np.isnan(hl["% New Lows"].iloc[-1])


def test_spliced_highs_and_lows_read_no_stocks_as_none():
    """C04-029: the same for the members-of-the-day history."""
    from src.engine.pit_breadth import splice_highs_lows
    days = pd.bdate_range("2026-11-02", periods=3)
    live = pd.DataFrame({"New Highs": 1.0, "New Lows": 0.0, "Total Stocks": 10.0, "% New Highs": 10.0,
                         "% New Lows": 0.0, "Net New Highs": 1.0}, index=days)
    history = pd.DataFrame({"hl252_highs": [0, 2], "hl252_lows": [0, 1], "hl252_total": [0, 20]}, index=days[:2])
    out = splice_highs_lows(live, history, 252)
    assert np.isnan(out["% New Highs"].iloc[0]) and out["% New Highs"].iloc[1] == 10.0


def test_new_high_events_walk_the_year_once(monkeypatch):
    """C04-029 (d): the 52-week extremes were computed twice per call; the counts are unchanged."""
    from src.engine import breadth
    prices = _walk(420)
    expected = breadth.new_extreme_counts(prices, 252)["high"]
    calls = []
    real = breadth._rolling_extremes
    monkeypatch.setattr(breadth, "_rolling_extremes", lambda *a, **k: calls.append(1) or real(*a, **k))
    ev = breadth.get_recent_hl_events(prices, pd.DataFrame({"Symbol": prices.columns}), 252, lookback=20)
    assert len(calls) == 1
    for _, r in ev[ev["Event"].str.contains("high")].iterrows():
        assert r["Count 3M"] == expected.at[r["Symbol"], "3M"]


def test_the_score_matrix_leaves_the_process_warning_filters_alone():
    """C04-032: warnings.catch_warnings() changed the process-wide filters from a session thread."""
    from src.engine.calendar_momentum import _winsorise_z_matrix

    def refuse(*a, **k):
        raise AssertionError("the process-wide warning filters were touched")
    rng = np.random.default_rng(1)
    a = rng.normal(0, 1, (6, 30))
    a[:2] = np.nan                                     # warm-up rows: no observation at all
    real = warnings.catch_warnings
    with real():
        warnings.simplefilter("error")                 # and no warning is raised either
        warnings.catch_warnings = refuse
        try:
            z = _winsorise_z_matrix(a)
        finally:                                       # before pytest reports: it uses them too
            warnings.catch_warnings = real
    assert np.isnan(z[:2]).all() and np.isfinite(z[2:]).all()


def test_a_long_wait_for_the_compute_gate_is_logged(monkeypatch):
    """C04-033: a hung holder showed only after it ended, if ever."""
    from src.engine import compute_gate as cg
    monkeypatch.setattr(cg, "WAIT_NOTE_S", 0.05, raising=False)
    said = _capture(monkeypatch, "warning")
    held, release = threading.Event(), threading.Event()

    def hold():
        with cg._GATE:
            held.set()
            release.wait(5)
    t = threading.Thread(target=hold, daemon=True)
    t.start()
    held.wait(5)
    threading.Timer(0.3, release.set).start()

    @cg.serialised
    def job():
        return 7
    try:
        assert job() == 7
    finally:
        release.set()
        t.join(5)
    assert any("waited" in s and "compute gate" in s for s in said)


def test_a_company_whose_name_holds_bees_is_not_a_fund():
    """C04-044: "Brainbees Solutions" (FIRSTCRY) was dropped as a fund."""
    from src.engine.extra_universe import _is_fund
    assert not _is_fund("FIRSTCRY", "Brainbees Solutions Limited")
    assert not _is_fund("LETFX", "Aletfin Industries Limited")
    assert _is_fund("NIFTYBEES", "Nippon India ETF Nifty BeES")
    assert _is_fund("ABC", "ABC Nifty 50 ETF")
    assert _is_fund("XYZ", "XYZ Mutual Fund - Gold")


def test_a_baseline_on_the_first_answers_for_the_last_session_before_it():
    """C04-047: a list from 1 May 2022 stood for 30 Apr, a Saturday; the signal was the 29th's close."""
    from src.engine.index_universe import _stored
    full = {"indices": {"nifty_50": {"baseline": {"date": "2022-05-01", "symbols": ["A"]}, "changes": []}}}
    assert _stored(full, "nifty_50")["baseline"]["date"] == "2022-04-29"
    full = {"indices": {"nifty_50": {"baseline": {"date": "2010-01-01", "symbols": ["A"]}, "changes": []}}}
    assert _stored(full, "nifty_50")["baseline"]["date"] == "2009-12-31"


def test_stops_are_read_from_the_last_day_with_closes():
    """C05-009: on a partial day the close came from the day before, the ATR and 22-day high from the partial row."""
    from src.engine.momentum import MomentumEngine
    days = pd.bdate_range("2026-09-01", periods=41)
    rng = np.random.default_rng(4)
    close = pd.DataFrame(100 + np.cumsum(rng.normal(0, 1, (41, 3)), axis=0), index=days, columns=["A", "B", "C"])
    high, low = close + 1.0, close - 1.0

    def engine(c, h, lo):
        e = object.__new__(MomentumEngine)
        e.close, e.high, e.low = c, h, lo
        return e
    whole = engine(close.iloc[:-1], high.iloc[:-1], low.iloc[:-1]).compute_atr_and_stops()
    partial_close = close.copy()
    partial_close.iloc[-1] = np.nan
    partial_high = high.copy()
    partial_high.iloc[-1] = close.iloc[-2] * 1.5            # a stray high on the partial row
    got = engine(partial_close, partial_high, low).compute_atr_and_stops()
    pd.testing.assert_frame_equal(got, whole)


def test_membership_changes_are_read_in_date_order(tmp_path, monkeypatch):
    """C05-021: members_on stops at the first change after its date, so an unsorted file lost changes."""
    from src.engine import membership as m
    said = _capture(monkeypatch, "warning")
    p = tmp_path / "membership.json"
    p.write_text(json.dumps({"baseline": {"date": "2020-01-01", "symbols": ["A"]},
                             "changes": [{"date": "2021-06-01", "added": ["C"], "removed": []},
                                         {"date": "2021-01-01", "added": ["B"], "removed": []}]}))
    h = m.load_history(p)
    assert m.members_on(h, "2021-03-01") == {"A", "B"}
    assert any("out of date order" in s for s in said)


def test_the_breadth_history_s_absence_is_said(monkeypatch, tmp_path):
    """C05-030: without the file the past is read from today's members, and it fell back silently."""
    from src.engine import pit_breadth
    said = _capture(monkeypatch, "warning")
    assert pit_breadth.load("nifty_500", tmp_path / "absent.csv") is None
    assert any("today's members" in s for s in said)


def test_the_odd_source_in_a_chain_is_the_farthest_not_the_first():
    """C05-039: with every neighbour close, the source outvoted was the first in dict order."""
    from src.engine.reconcile import vote
    days = pd.bdate_range("2026-11-02", periods=2)
    moves = {"nse": 0.0, "a": 0.001, "b": 0.004, "c": 0.0055}
    sources = {n: pd.DataFrame({"X": [100.0, 100.0 * (1 + mv)]}, index=days) for n, mv in moves.items()}
    row = vote(sources).iloc[0]
    assert row["verdict"] == "majority" and row["odd"] == "c"
    assert row["used"] == pytest.approx(0.001)


def test_a_screener_store_without_nse_s_day_is_flagged():
    """C05-044: a stale store gave no flags, which read as full agreement."""
    from src.engine.source_check import compare
    nse = pd.DataFrame({"date": ["2026-12-02"] * 2, "series": ["EQ", "EQ"], "mkt": ["N", "N"],
                        "symbol": ["A", "B"], "close": [100.0, 50.0], "prev_close": [99.0, 50.0]})
    stale = pd.DataFrame({"A": [99.0], "B": [50.0]}, index=pd.DatetimeIndex(["2026-12-01"]))
    out = compare(nse, stale, None, ["A", "B"])
    assert list(out["check"]) == ["screener_missing_day"]


@pytest.mark.parametrize("which", ["membership", "ledger"])
def test_a_failed_write_leaves_the_old_file_whole(tmp_path, which):
    """C05-049: the file was opened for writing first, so a failed dump left it truncated."""
    if which == "membership":
        from src.engine.membership import save_history as save
        good = {"baseline": {"date": "2020-01-01", "symbols": ["A"]}, "changes": []}
        bad = {"baseline": good["baseline"], "changes": [{"date": object()}]}
    else:
        from src.engine.track_record import save_ledger as save
        good = {"months": {"2026-10": {"strategy": 0.01}}}
        bad = {"months": {"2026-11": {"strategy": object()}}}
    p = tmp_path / "file.json"
    save(good, p)
    before = p.read_text()
    with pytest.raises(TypeError):
        save(bad, p)
    assert p.read_text() == before
    assert [f.name for f in tmp_path.iterdir()] == ["file.json"]
