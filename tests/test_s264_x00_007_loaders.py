"""S264 X00-007: src/loaders functions no test ran (coverage, 3 Dec 2026).

Each test names the function it covers. No network, no R2 and no file in the repository's data folder:
downloads are faked at the HTTP layer and every path is a tmp_path.
"""
from __future__ import annotations

import hashlib
import importlib
import io
import json
from datetime import date

import pandas as pd
import pytest
import requests

# Other tests reload some loaders (code_reload), so each test takes the live module.
_live = importlib.import_module


class _Resp:
    def __init__(self, status: int, content: bytes = b"", etag: str = "", payload=None):
        self.status_code, self.content, self._payload = status, content, payload
        self.headers = {"ETag": etag} if etag else {}

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def close(self):
        pass


def _parquet(frame: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    frame.to_parquet(buf)
    return buf.getvalue()


# ── extra_universe_loader ───────────────────────────────────────────────────


@pytest.fixture
def _no_cache():
    eul = _live("src.loaders.extra_universe_loader")
    eul.fetch_nifty_1000_members.clear()
    yield eul
    eul.fetch_nifty_1000_members.clear()


def test_extra_universe_loader_fetch_nifty_1000_members(monkeypatch, tmp_path, _no_cache):
    """extra_universe_loader.fetch_nifty_1000_members (through extra_members for the 1000): NSE's Nifty 1000
    list with symbols cleaned, DUMMY rows and repeats dropped, the industry in the 750's spelling, and every row
    tagged NANO250; the 750 adds no list."""
    eul = _no_cache
    xu = _live("src.engine.extra_universe")
    csv = tmp_path / "ind_nifty1000_list.csv"
    csv.write_text("Company Name, Industry, Symbol,Series,ISIN Code\n"
                   'Alpha Ltd,"Oil, Gas & Consumable Fuels", alpha ,EQ,INE000A01011\n'
                   "Dummy Ltd,Capital Goods,DUMMYABC,EQ,DUM000A01011\n"
                   "Beta Ltd,,BETA,EQ,INE000B01011\n"
                   "Alpha Again,Banks,ALPHA,EQ,INE000A01011\n")
    monkeypatch.setattr(eul.nifty_1000_members, "__defaults__", (str(csv),))
    monkeypatch.setattr(eul, "_LABELS_750", {eul._industry_key("Oil Gas & Consumable Fuels"): "Oil Gas & Consumable Fuels"})
    monkeypatch.setattr(eul, "_UNMATCHED", set())
    got = eul.extra_members(xu.SYSTEM_1000)
    assert got.to_dict("records") == [
        {"Symbol": "ALPHA", "Company Name": "Alpha Ltd", "Industry": "Oil Gas & Consumable Fuels",
         "Indices": "NANO250"},
        {"Symbol": "BETA", "Company Name": "Beta Ltd", "Industry": "Unclassified", "Indices": "NANO250"},
    ]
    pd.testing.assert_frame_equal(eul.fetch_nifty_1000_members(), got)
    assert eul.extra_members(xu.SYSTEM_750).empty


def test_extra_universe_loader_fetch_nifty_1000_members_without_the_file(monkeypatch, tmp_path, _no_cache):
    """extra_universe_loader.fetch_nifty_1000_members: no list on disk is an empty list in the loader's shape."""
    eul = _no_cache
    monkeypatch.setattr(eul.nifty_1000_members, "__defaults__", (str(tmp_path / "absent.csv"),))
    got = eul.fetch_nifty_1000_members()
    assert got.empty and list(got.columns) == ["Symbol", "Company Name", "Industry", "Indices"]


# ── former_members ──────────────────────────────────────────────────────────


def test_former_members_unavailable(monkeypatch, tmp_path):
    """former_members.unavailable: the names the sync found no usable prices for; [] when the file, the key or
    the JSON is missing or bad."""
    fm = _live("src.loaders.former_members")
    meta = tmp_path / "former_member_prices.json"
    monkeypatch.setattr(fm, "META_FILE", meta)
    assert fm.unavailable() == []
    meta.write_text(json.dumps({"unavailable": ["GONE1", "GONE2"], "symbols": ["KEPT"]}))
    assert fm.unavailable() == ["GONE1", "GONE2"]
    meta.write_text(json.dumps({"symbols": ["KEPT"]}))
    assert fm.unavailable() == []
    meta.write_text("{broken")
    assert fm.unavailable() == []


# ── nse_adjusted ────────────────────────────────────────────────────────────


def _adjusted() -> dict[str, pd.DataFrame]:
    idx = pd.bdate_range("2024-01-01", periods=3)

    def frame(base: float) -> pd.DataFrame:
        return pd.DataFrame({"A": [base, base + 1, base + 2], "B": [base * 2] * 3, "C": [base * 3] * 3}, index=idx)

    return {"close": frame(10.0), "high": frame(11.0), "low": frame(9.0), "volume": frame(1000.0)}


def test_nse_adjusted_as_price_frames_closes_only():
    """nse_adjusted.as_price_frames: the engine's input from NSE's adjusted frames; the symbols asked for in
    their order, those NSE lacks dropped; on closes, high and low are None (intraday off)."""
    na = _live("src.loaders.nse_adjusted")
    adj = _adjusted()
    pf = na.as_price_frames(adj, ["C", "ZZZ", "A"])
    assert list(pf.close.columns) == ["C", "A"]
    pd.testing.assert_frame_equal(pf.close, adj["close"][["C", "A"]])
    pd.testing.assert_frame_equal(pf.adj_close, pf.close)
    pd.testing.assert_frame_equal(pf.volume, adj["volume"][["C", "A"]])
    assert pf.high is None and pf.low is None
    assert pf.source == "nse" and pf.intraday is False


def test_nse_adjusted_as_price_frames_intraday():
    """nse_adjusted.as_price_frames: intraday on carries the highs and lows; no symbols means every column."""
    na = _live("src.loaders.nse_adjusted")
    adj = _adjusted()
    pf = na.as_price_frames(adj, intraday=True)
    assert list(pf.close.columns) == ["A", "B", "C"]
    pd.testing.assert_frame_equal(pf.high, adj["high"])
    pd.testing.assert_frame_equal(pf.low, adj["low"])
    assert pf.intraday is True


# ── nse_backfill ────────────────────────────────────────────────────────────


_SPLIT = {"symbol": " alpha", "series": "EQ", "comp": "Alpha Ltd",
          "subject": "Face Value Split (Sub-Division) - From Rs 10/- Per Share To Re 1/- Per Share",
          "exDate": "15-Mar-2024", "recDate": "15-Mar-2024", "bcStartDate": "-", "bcEndDate": "-",
          "ndStartDate": "-", "ndEndDate": "-", "faceVal": "10"}
_BONUS = {"symbol": "BETA", "series": "SM", "comp": "Beta Ltd", "subject": "Bonus 1:1",
          "exDate": "02-Aug-2024", "recDate": "02-Aug-2024", "bcStartDate": "-", "bcEndDate": "-",
          "ndStartDate": "-", "ndEndDate": "-", "faceVal": "5"}


class _NSESession:
    """requests.Session as nse_web.get uses it: the page first (cookies), then the API."""

    def __init__(self, status: int, calls: list):
        self.headers: dict = {}
        self.status, self.calls = status, calls

    def get(self, url, params=None, timeout=None):
        if params is None:
            return _Resp(200, b"<html>")
        self.calls.append((url, dict(params)))
        # NSE answers the equities list as a bare list and the SME list under "data".
        payload = [_SPLIT] if params["index"] == "equities" else {"data": [_BONUS]}
        return _Resp(self.status, b"{}", payload=payload)


def test_nse_backfill_fetch_actions_year_both_lists(monkeypatch):
    """nse_backfill.fetch_actions_year: the equity and SME lists for the calendar year, a pause between them,
    each row read as an action (a 10 -> 1 split prices at 0.1, a 1:1 bonus at 0.5)."""
    nb = _live("src.loaders.nse_backfill")
    calls, sleeps = [], []
    got = nb.fetch_actions_year(2024, session=_NSESession(200, calls), sleep=sleeps.append)
    assert [c[1] for c in calls] == [{"index": "equities", "from_date": "01-01-2024", "to_date": "31-12-2024"},
                                     {"index": "sme", "from_date": "01-01-2024", "to_date": "31-12-2024"}]
    assert all(url.endswith("/api/corporates-corporateActions") for url, _ in calls)
    assert sleeps == [nb.API_DELAY_S]
    assert got["symbol"].tolist() == ["ALPHA", "BETA"]
    assert got["kind"].tolist() == ["split", "bonus"]
    assert got["price_factor"].tolist() == pytest.approx([0.1, 0.5])
    assert got["ex_date"].tolist() == [pd.Timestamp("2024-03-15"), pd.Timestamp("2024-08-02")]
    assert got["face_value"].tolist() == [10.0, 5.0]


def test_nse_backfill_fetch_actions_year_refused(monkeypatch):
    """nse_backfill.fetch_actions_year: NSE refusing every host (403) stops the run with NSEBlocked."""
    nb = _live("src.loaders.nse_backfill")
    sleeps = []
    with pytest.raises(nb.nb.NSEBlocked):
        nb.fetch_actions_year(2024, session=_NSESession(403, []), sleep=sleeps.append)
    assert sleeps == []


# ── nse_history ─────────────────────────────────────────────────────────────


def test_nse_history_fetch_days_tally_and_files(monkeypatch, tmp_path):
    """nse_history.fetch_days: a held day is not asked again; no bundle leaves a flag; a fetched day keeps
    NSE's price series and the price columns only; a network error is retried next run; NSE refusing stops."""
    nh = _live("src.loaders.nse_history")
    days = [date(2024, 1, d) for d in (1, 2, 3, 4, 5, 8)]
    cache = tmp_path / "nse_cache"
    cache.mkdir()
    (cache / "prices_2024-01-01.parquet").write_bytes(b"held")
    asked = []
    prices = pd.DataFrame({"date": pd.Timestamp("2024-01-03"), "mkt": "N", "series": ["EQ", "BE", "N1", "GB"],
                           "symbol": ["AAA", "BBB", "BOND1", "GOLD"], "close": [10.0, 20.0, 100.0, 60.0],
                           "prev_close": 9.0, "high": 11.0, "low": 8.0, "volume": 5.0, "value": 50.0,
                           "trades": 3.0, "security": "x"})
    actions = pd.DataFrame({"symbol": ["AAA"], "purpose": ["Bonus 1:1"]})

    def fetch_bundle_status(day, session=None):
        asked.append(day)
        if day.day == 2:
            return None, "none"
        if day.day == 4:
            raise requests.ConnectionError("reset")
        if day.day == 5:
            raise nh.nb.NSEBlocked("HTTP 403")
        return {"files": True}, "ok"

    monkeypatch.setattr(nh.nb, "fetch_bundle_status", fetch_bundle_status)
    monkeypatch.setattr(nh.nb, "parse_bundle", lambda files, day: {"prices": prices.copy(),
                                                                  "corporate_actions": actions})
    log: list[str] = []
    tally = nh.fetch_days(days, cache, pause=0, log=log.append)
    assert tally == {"cached": 1, "fetched": 1, "no_bundle": 1, "blocked": 1, "failed": 0}
    assert asked == days[1:5]                                   # 1 Jan held; 8 Jan never asked
    assert (cache / "none_2024-01-02.flag").exists()
    kept = pd.read_parquet(cache / "prices_2024-01-03.parquet")
    assert list(kept.columns) == nh.KEEP
    assert kept["symbol"].tolist() == ["AAA", "BBB"]           # EQ and BE are price series, N1 and GB are not
    pd.testing.assert_frame_equal(pd.read_parquet(cache / "actions_2024-01-03.parquet"), actions)
    assert not (cache / "prices_2024-01-04.parquet").exists() and not (cache / "none_2024-01-04.flag").exists()
    assert any(line.startswith("blocked") for line in log)


# ── nse_long ────────────────────────────────────────────────────────────────


def test_nse_long_load_value(monkeypatch, tmp_path):
    """nse_long.load_value: the traded-value file as a float32 frame on a DatetimeIndex; None when it cannot
    be fetched or read."""
    nl = _live("src.loaders.nse_long")
    f = tmp_path / "nse_long_value.parquet"
    pd.DataFrame({"AAA": [1.5, 2.25], "BBB": [None, 4.0]}, index=["2024-01-01", "2024-01-02"]).to_parquet(f)
    asked = []

    def fetch(name, base, cache, *a, **k):
        asked.append((name, base, cache))
        return f

    monkeypatch.setattr(nl, "_fetch", fetch)
    monkeypatch.setattr(_live("src.loaders.price_history"), "on", lambda: False)     # the file it goes back to (S402)
    got = nl.load_value("https://example.invalid/rel", str(tmp_path))
    assert asked == [("nse_long_value.parquet", "https://example.invalid/rel", tmp_path)]
    assert isinstance(got.index, pd.DatetimeIndex) and list(got.index) == [pd.Timestamp("2024-01-01"),
                                                                           pd.Timestamp("2024-01-02")]
    assert set(map(str, got.dtypes)) == {"float32"}
    assert got["AAA"].tolist() == [1.5, 2.25]
    monkeypatch.setattr(nl, "_fetch", lambda *a, **k: None)
    assert nl.load_value() is None
    f.write_bytes(b"not a parquet file")
    monkeypatch.setattr(nl, "_fetch", lambda *a, **k: f)
    assert nl.load_value() is None


# ── nse_prices ──────────────────────────────────────────────────────────────


def test_nse_prices_release_revision_falls_back_to_the_sha256(monkeypatch, tmp_path):
    """nse_prices._sha_of (through _from_release): a release answer with no ETag is filed under the SHA-256
    of the bytes downloaded; an ETag, the full GET's first, names the revision when there is one."""
    npx = _live("src.loaders.nse_prices")
    monkeypatch.setattr(_live("src.loaders.app_source"), "record", lambda *a, **k: None)
    body = _parquet(pd.DataFrame({"AAA": [1.0, 2.0]}, index=pd.bdate_range("2026-11-02", periods=2)))
    cache = tmp_path / "closes" / "nse_closes.parquet"

    def serve(probe_etag: str, full_etag: str):
        def get(url, **kw):
            if (kw.get("headers") or {}).get("Range") == "bytes=0-0":
                return _Resp(200, body[:1], etag=probe_etag)
            return _Resp(200, body, etag=full_etag)
        return get

    monkeypatch.setattr("requests.get", serve("", ""))
    revision, path = npx._from_release(cache)
    assert revision == "release:" + hashlib.sha256(body).hexdigest()
    assert path == cache and cache.read_bytes() == body
    assert cache.with_name(cache.name + ".revision").read_text() == revision
    monkeypatch.setattr("requests.get", serve('"probe"', ""))
    assert npx._from_release(cache)[0] == 'release:"probe"'
    monkeypatch.setattr("requests.get", serve('"probe2"', '"full"'))
    assert npx._from_release(cache)[0] == 'release:"full"'


# ── price_source ────────────────────────────────────────────────────────────


def _screener_source(monkeypatch, r2_body, release):
    ps = _live("src.loaders.price_source")
    asked = {"r2": [], "http": []}

    def fetch_latest(dataset, label, **k):
        asked["r2"].append((dataset, label))
        return r2_body

    def get(url, timeout=None, **k):
        asked["http"].append((url, timeout))
        if isinstance(release, Exception):
            raise release
        return release

    monkeypatch.setattr(ps.app_source, "fetch_latest", fetch_latest)
    monkeypatch.setattr(ps.requests, "get", get)
    return ps, asked


def test_price_source_fetch_screener_store_bytes_r2_first(monkeypatch):
    """price_source.fetch_screener_store_bytes: R2's newest verified bytes when R2 serves; the release is not asked."""
    ps, asked = _screener_source(monkeypatch, b"r2-bytes", _Resp(200, b"release-bytes"))
    assert ps.fetch_screener_store_bytes() == (b"r2-bytes", "r2")
    assert asked["r2"] == [(ps.app_source.SCREENER_STORE, "screener_store")] and asked["http"] == []


@pytest.mark.parametrize("r2_body", [None, b""])
def test_price_source_fetch_screener_store_bytes_release_when_r2_cannot(monkeypatch, r2_body):
    """price_source.fetch_screener_store_bytes: no bytes from R2 (none, or empty) reads the release asset."""
    ps, asked = _screener_source(monkeypatch, r2_body, _Resp(200, b"release-bytes"))
    assert ps.fetch_screener_store_bytes() == (b"release-bytes", "release")
    assert asked["http"] == [(ps.SCREENER_STORE_URL, ps.DOWNLOAD_TIMEOUT_S)]


def test_price_source_fetch_screener_store_bytes_failures_and_explicit_url(monkeypatch):
    """price_source.fetch_screener_store_bytes: (None, why) on an HTTP error or a failed request; a URL given
    is read directly, without R2."""
    ps, asked = _screener_source(monkeypatch, None, _Resp(404))
    assert ps.fetch_screener_store_bytes() == (None, "http_404")
    ps, asked = _screener_source(monkeypatch, None, requests.ConnectionError("reset"))
    assert ps.fetch_screener_store_bytes() == (None, "ConnectionError")
    ps, asked = _screener_source(monkeypatch, b"r2-bytes", _Resp(200, b"mirror"))
    assert ps.fetch_screener_store_bytes("https://example.invalid/store.parquet") == (b"mirror", "release")
    assert asked["r2"] == [] and asked["http"][0][0] == "https://example.invalid/store.parquet"


# ── tv_loader ───────────────────────────────────────────────────────────────


@pytest.fixture
def _tv(monkeypatch, tmp_path):
    tv = _live("src.loaders.tv_loader")
    path = tmp_path / "reference" / "nse_tv_classification.csv"
    monkeypatch.setattr(tv, "TV_CLASSIFICATION_FILE", str(path))
    tv.load_tv_classification.clear()
    yield tv, path
    tv.load_tv_classification.clear()


def test_tv_loader_load_tv_classification(_tv):
    """tv_loader.load_tv_classification: {SYMBOL: {TV_Sector, TV_Industry}}, symbols cleaned, rows missing
    either label dropped, the first of a repeated symbol kept; {} without the file."""
    tv, path = _tv
    assert tv.load_tv_classification() == {}
    path.parent.mkdir(parents=True)
    path.write_text("Symbol,TV_Sector,TV_Industry\n"
                    " tcs ,Technology Services,Information Technology Services\n"
                    "HDFCBANK,Finance,Major Banks\n"
                    "NOSECTOR,,Major Banks\n"
                    "TCS,Finance,Regional Banks\n")
    tv.load_tv_classification.clear()
    assert tv.load_tv_classification() == {
        "TCS": {"TV_Sector": "Technology Services", "TV_Industry": "Information Technology Services"},
        "HDFCBANK": {"TV_Sector": "Finance", "TV_Industry": "Major Banks"},
    }


def test_tv_loader_reconcile_appends_only_missing_symbols(_tv):
    """tv_loader.reconcile_and_update_tv_classification: a universe stock missing from the file is added once,
    with blank labels for classify_missing to fill, never NSE's industry in TradingView's columns (S264
    C02-034); rows already there are kept as written; junk symbols are skipped."""
    tv, path = _tv
    universe = pd.DataFrame({"Symbol": [" newco ", "HDFCBANK", "nan", "X", "NEWCO", "OTHERCO"],
                             "Industry": ["Capital Goods", "Banks", "Banks", "Banks", "Banks", " Chemicals "]})
    tv.reconcile_and_update_tv_classification(universe)               # no file yet: it is created
    first = pd.read_csv(path, keep_default_na=False)
    assert first.to_dict("records") == [
        {"Symbol": "NEWCO", "TV_Sector": "", "TV_Industry": ""},
        {"Symbol": "HDFCBANK", "TV_Sector": "", "TV_Industry": ""},
        {"Symbol": "OTHERCO", "TV_Sector": "", "TV_Industry": ""},
    ]
    tv.load_tv_classification.clear()
    assert tv.load_tv_classification() == {}                           # blank rows read as unclassified
    path.write_text("Symbol,TV_Sector,TV_Industry\nHDFCBANK,Finance,Major Banks\n")
    tv.reconcile_and_update_tv_classification(universe)
    again = pd.read_csv(path).set_index("Symbol")
    assert again.loc["HDFCBANK"].tolist() == ["Finance", "Major Banks"]
    assert sorted(again.index) == ["HDFCBANK", "NEWCO", "OTHERCO"]


def test_tv_loader_reconcile_writes_nothing_without_a_universe(_tv):
    """tv_loader.reconcile_and_update_tv_classification: no universe, an empty one, or one without symbols
    leaves the file alone."""
    tv, path = _tv
    for universe in (None, pd.DataFrame(), pd.DataFrame({"Name": ["Alpha"]})):
        tv.reconcile_and_update_tv_classification(universe)
    assert not path.exists()
    path.parent.mkdir(parents=True)
    path.write_text("Symbol,TV_Sector,TV_Industry\nTCS,Technology Services,IT Services\n")
    tv.reconcile_and_update_tv_classification(pd.DataFrame({"Symbol": ["TCS"], "Industry": ["IT"]}))
    assert path.read_text() == "Symbol,TV_Sector,TV_Industry\nTCS,Technology Services,IT Services\n"
