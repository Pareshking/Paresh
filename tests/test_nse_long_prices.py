"""The long 2010+ backtest's data: index timelines (Nifty 100) and the long NSE price file."""
import pandas as pd
import pytest

from scripts import build_nse_long_prices as long
from src.engine import index_universe as iu
from src.engine.membership import members_on

FULL = {
    "schema_version": 2,
    "baseline": {"date": "2021-10-29", "symbols": ["AAA", "BBB", "CCC", "DDD"]},
    "changes": [],
    "aliases": {"OLDB": {"new_symbol": "BBB", "effective": "2015-06-01"}},
    "indices": {
        "nifty_50": {"baseline": {"date": "2010-01-01", "symbols": ["AAA", "OLDB"]},
                     "changes": [{"date": "2014-03-28", "added": ["CCC"], "removed": ["AAA"]}]},
        "nifty_next_50": {"baseline": {"date": "2010-01-01", "symbols": ["CCC", "DDD"]},
                          "changes": [{"date": "2014-03-28", "added": ["AAA"], "removed": ["CCC"]}]},
        "nifty_midcap_150": {"baseline": {"date": "2016-04-01", "symbols": ["EEE"]}, "changes": []},
        "nifty_total_market": {"baseline": {"date": "2021-10-29", "symbols": ["AAA"]}, "changes": []},
    },
}


def test_nifty_100_is_nifty_50_plus_next_50_on_every_date():
    h = iu.index_history("nifty_100", FULL)
    # Built on current tickers (OLDB is filed as BBB), as the backtester asks.
    assert members_on(h, "2012-01-02", canonical=True) == {"AAA", "BBB", "CCC", "DDD"}
    # A stock moving from one half to the other on the same day stays in the 100.
    assert members_on(h, "2014-03-28", canonical=True) == {"AAA", "BBB", "CCC", "DDD"}
    # The 1 Jan 2010 list also answers for the 31 Dec close that signals January's book.
    assert members_on(h, "2009-12-31", canonical=True) == {"AAA", "BBB", "CCC", "DDD"}
    assert members_on(h, "2009-12-30") is None


def test_an_index_starts_at_its_own_first_whole_month():
    assert iu.first_month(iu.index_history("nifty_50", FULL)) == pd.Period("2010-01", "M")
    assert iu.first_month(iu.index_history("nifty_midcap_150", FULL)) == pd.Period("2016-04", "M")
    # Total Market's list begins 29 Oct 2021: its first whole month is November.
    assert iu.first_month(iu.index_history("nifty_total_market", FULL)) == pd.Period("2021-11", "M")
    assert iu.index_history("nifty_microcap_250", FULL) is None


def test_ever_members_covers_every_index_and_current_tickers():
    assert iu.all_ever_members(FULL) == {"AAA", "BBB", "CCC", "DDD", "EEE", "OLDB"}


DAYS = list(pd.bdate_range("2010-01-04", "2010-02-26"))


def _prices():
    """AAA splits 1:5 on 18 Jan; OLDX trades until 29 Jan, then as NEWX."""
    rows = []
    for s in ("AAA", "OLDX", "NEWX", "ZZZ"):
        last = 100.0
        for d in DAYS:
            if s == "OLDX" and d > pd.Timestamp("2010-01-29"):
                continue
            if s == "NEWX" and d <= pd.Timestamp("2010-01-29"):
                continue
            close = last * 1.01
            if s == "AAA" and d == pd.Timestamp("2010-01-18"):
                close = last * 0.2
            if s == "NEWX" and d == pd.Timestamp("2010-02-01"):
                close = 100.0 * 1.01 ** 19        # continues OLDX's level
            rows.append({"date": d, "mkt": "N", "series": "EQ", "symbol": s, "close": close,
                         "prev_close": last, "high": close, "low": close,
                         "volume": 1000.0, "value": close * 1000.0})
            last = close
    return pd.DataFrame(rows)


SPLIT = pd.DataFrame([{"symbol": "AAA", "ex_date": pd.Timestamp("2010-01-18"), "kind": "split",
                       "price_factor": 0.2, "purpose": "FACE VALUE SPLIT FROM RS 10 TO RS 2"}])
RENAMES = {"OLDX": {"new_symbol": "NEWX"}}


def test_the_long_file_adjusts_splits_joins_renames_and_keeps_traded_value():
    close, value, report = long.build(_prices(), SPLIT, {"renames": RENAMES}, RENAMES, ["AAA", "NEWX"])
    assert list(close.columns) == ["AAA", "NEWX"]
    # The split is folded back: the 80% fall on 18 Jan is gone, the 1% days stay.
    aaa = close["AAA"]
    assert abs(aaa.loc["2010-01-18"] / aaa.loc["2010-01-15"] - 1.0) < 1e-4
    assert abs(aaa.loc["2010-01-15"] / aaa.loc["2010-01-14"] - 1.01) < 1e-4
    # One series under today's ticker, from the first session.
    assert close["NEWX"].first_valid_index() == DAYS[0]
    assert close["NEWX"].notna().all()
    # Traded value is rupees traded / 1e7, not adjusted for the split, joined like the closes.
    assert abs(value.loc["2010-01-04", "AAA"] - 101.0 * 1000 / 1e7) < 1e-9
    assert value["NEWX"].notna().all()
    assert report["value_over_close_x_volume_by_year"] == {2010: 1.0}


def test_a_refused_rename_is_not_joined_for_traded_value_either():
    """Traded value is joined by the closes' own landed map (nse_prices.join_landed on report["renames_landed"]), so
    a rename the close join refused is not in the map and its value stays apart (S264 C10-034: joined_renames, a
    second copy of that rule the build never called, went)."""
    from src.loaders import nse_prices as npx
    value = pd.DataFrame({"OLDX": [1.0, None], "NEWX": [None, 2.0]})
    assert list(npx.join_landed(value, {}).columns) == ["OLDX", "NEWX"]              # refused: not landed
    assert npx.join_landed(value, {"OLDX": "NEWX"})["NEWX"].tolist() == [1.0, 2.0]   # landed: one series


def test_the_raw_read_includes_the_old_tickers_of_kept_names(monkeypatch):
    monkeypatch.setattr(long, "all_ever_members", lambda: {"NEWX"})
    monkeypatch.setattr(long, "SAME_COMPANY", {})
    keep, raw = long.wanted_symbols({}, {"OLDX": {"new_symbol": "NEWX"}, "QQQ": {"new_symbol": "RRR"}})
    assert keep == ["NEWX"] and raw == {"NEWX", "OLDX"}


def test_the_loader_reads_the_three_files_from_the_cache(tmp_path):
    from src.loaders import nse_long

    close, value, report = long.build(_prices(), SPLIT, {"renames": RENAMES}, RENAMES, ["AAA", "NEWX"])
    close.to_parquet(tmp_path / nse_long.CLOSE_FILE)
    value.to_parquet(tmp_path / nse_long.VALUE_FILE)
    (tmp_path / nse_long.REPORT_FILE).write_text('{"sessions": %d}' % len(close))
    out = nse_long.load(base="http://127.0.0.1:9/unreachable", cache=tmp_path)
    assert out is not None
    c, v, r = out
    assert c.shape == close.shape and r["sessions"] == len(close)
    avg = nse_long.average_value(v)
    assert avg["AAA"].iloc[:14].isna().all() and avg["AAA"].iloc[20:].notna().all()


def test_the_loader_returns_none_when_nothing_is_reachable(tmp_path):
    from src.loaders import nse_long

    assert nse_long.load(base="http://127.0.0.1:9/unreachable", cache=tmp_path) is None



def test_the_long_file_drops_a_holiday_copied_from_the_day_before():
    p = _prices()
    copy = p[p["date"] == pd.Timestamp("2010-01-20")].assign(date=pd.Timestamp("2010-01-21"))
    p = pd.concat([p[p["date"] != pd.Timestamp("2010-01-21")], copy], ignore_index=True)
    close, _value, report = long.build(p, SPLIT, {"renames": RENAMES}, RENAMES, ["AAA", "NEWX"])
    assert report["copied_sessions_dropped"] == ["2010-01-21"]
    assert pd.Timestamp("2010-01-21") not in close.index


def test_a_day_whose_value_is_1e5_too_large_is_scaled_back():
    p = _prices()
    bad = p["date"].dt.year.eq(2010) & p["date"].dt.month.eq(2)
    p.loc[bad, "value"] *= 1e5                      # R2's mirror rows for 2010-2018
    _close, value, report = long.build(p, SPLIT, {"renames": RENAMES}, RENAMES, ["AAA", "NEWX"])
    assert report["value_days_rescaled_from_x1e5"] == int(p.loc[bad, "date"].nunique())
    assert value.loc["2010-02-01":].max().max() < 1.0          # Rs Cr, not Rs 1e5 Cr
    assert report["value_over_close_x_volume_by_year"] == {2010: 1.0}


def test_tejhq_fills_only_gaps_in_nses_list(tmp_path):
    from scripts.build_nse_long_prices import with_tejhq

    path = tmp_path / "t.csv"
    pd.DataFrame([
        {"symbol": "ABC", "isin": "X", "ex_date": "2016-07-14", "kind": "bonus",
         "price_factor": 2 / 3, "purpose": "Bonus 1:2"},             # NSE has it: skipped
        {"symbol": "SUPRAJIT", "isin": "Y", "ex_date": "2010-03-18", "kind": "split",
         "price_factor": 0.1, "purpose": "Bon 1:1/Fv Spl Rs.5tore.1"},  # a gap: added
    ]).to_csv(path, index=False)
    nse = pd.DataFrame([{"symbol": "ABC", "ex_date": pd.Timestamp("2016-07-15"), "kind": "bonus",
                         "price_factor": 2 / 3, "purpose": "BONUS 1:2"}])
    out, n = with_tejhq(nse, path)
    assert n == 1 and out["symbol"].tolist() == ["ABC", "SUPRAJIT"]
    assert out.iloc[1]["price_factor"] == pytest.approx(0.1)
    assert with_tejhq(nse, tmp_path / "missing.csv") == (nse, 0)


def test_the_historical_industries_use_nse_sector_names_and_fill_the_gaps():
    import src.engine.pipeline  # noqa: F401
    from src.loaders import former_members
    from src.ui.views import backtest_view

    frame = pd.read_csv(backtest_view.HISTORICAL_INDUSTRIES)
    assert not frame["NSE_SYMBOL"].duplicated().any()
    allowed = {
        "Automobile and Auto Components", "Capital Goods", "Chemicals", "Construction",
        "Construction Materials", "Consumer Durables", "Consumer Services", "Diversified",
        "Fast Moving Consumer Goods", "Financial Services", "Forest Materials", "Healthcare",
        "Information Technology", "Media Entertainment & Publication", "Metals & Mining",
        "Oil Gas & Consumable Fuels", "Power", "Realty", "Services", "Telecommunication",
        "Textiles", "Utilities",
    }
    assert set(frame["SECTOR"]) <= allowed and (frame["SOURCE_URL"] != "").all()
    # Every stock any index ever listed now has an industry for the cap.
    syms = sorted(iu.all_ever_members())
    known = former_members.industry_for(syms)
    past = dict(zip(frame["NSE_SYMBOL"], frame["SECTOR"]))
    left = [s for s in syms if known.get(s, "Other") == "Other" and s not in past]
    assert len(left) <= 5, left


# --- R2 first, the release as fallback (S142, owner 17 Nov 2026: "Yes weekly") ---

class _Ref:
    def __init__(self, dataset, as_of, revision_sha256="0" * 64):
        self.dataset, self.as_of, self.revision_sha256 = dataset, as_of, revision_sha256


def _fake_r2(monkeypatch, objects, calls):
    """objects: {(dataset, as_of): bytes}; the newest as_of is current."""
    from r2.consumers import r2_streamlit
    from src.storage import r2 as r2mod
    from src.storage import reader as readmod

    class Reader:
        def __init__(self, _archive):
            pass

        def resolve_current(self, dataset, as_of=None):
            calls.append((dataset, as_of))
            dates = sorted(d for (ds, d) in objects if ds == dataset)
            if as_of is None:
                if not dates:
                    raise FileNotFoundError(dataset)
                as_of = dates[-1]
            if (dataset, as_of) not in objects:
                raise FileNotFoundError(f"{dataset} {as_of}")
            import hashlib

            return _Ref(dataset, as_of, hashlib.sha256(objects[(dataset, as_of)]).hexdigest())

        def read_bytes(self, ref):
            calls.append(("read", ref.dataset, ref.as_of))
            return objects[(ref.dataset, ref.as_of)]

    monkeypatch.setattr(r2_streamlit, "enabled", lambda: True)
    monkeypatch.setattr(readmod, "R2DatasetReader", Reader)
    monkeypatch.setattr(r2mod, "R2Archive", lambda cfg: None)
    monkeypatch.setattr(r2mod.R2Config, "from_env", classmethod(lambda cls: None))
    # The loader reads its R2 keys through app_source.r2_config(), as every loader does (S264 C02-023).
    from src.loaders import app_source
    monkeypatch.setattr(app_source, "r2_config", lambda: object())


def _build_bytes(tmp_path, nse_long):
    close, value, _ = long.build(_prices(), SPLIT, {"renames": RENAMES}, RENAMES, ["AAA", "NEWX"])
    close.to_parquet(tmp_path / "c.parquet")
    value.to_parquet(tmp_path / "v.parquet")
    (tmp_path / "r.json").write_text('{"sessions": %d, "last_session": "2026-11-13"}' % len(close))
    nse_long.report_to_parquet(tmp_path / "r.json", tmp_path / "r.parquet")
    return close, {name: (tmp_path / f).read_bytes() for name, f in
                   ((nse_long.CLOSE_FILE, "c.parquet"), (nse_long.VALUE_FILE, "v.parquet"),
                    (nse_long.REPORT_FILE, "r.parquet"))}


def test_the_loader_reads_r2_first_and_pins_every_file_to_the_closes_build(tmp_path, monkeypatch):
    from src.loaders import nse_long

    close, files = _build_bytes(tmp_path, nse_long)
    ds = nse_long.R2_DATASETS
    objects = {(ds[n], "2026-11-13"): b for n, b in files.items()}
    # A newer value file than the closes' build must NOT be picked up with them.
    objects[(ds[nse_long.VALUE_FILE], "2026-11-20")] = b"not this one"
    calls = []
    _fake_r2(monkeypatch, objects, calls)
    cache = tmp_path / "cache"
    out = nse_long.load(base="http://127.0.0.1:9/unreachable", cache=cache)
    assert out is not None
    c, v, r = out
    assert c.shape == close.shape and v is not None
    assert r == {"sessions": len(close), "last_session": "2026-11-13"}
    assert (ds[nse_long.CLOSE_FILE], None) in calls
    assert (ds[nse_long.VALUE_FILE], "2026-11-13") in calls
    assert (ds[nse_long.REPORT_FILE], "2026-11-13") in calls


def test_the_loader_falls_back_to_the_release_when_r2_cannot_serve(tmp_path, monkeypatch):
    from src.loaders import nse_long

    calls = []
    _fake_r2(monkeypatch, {}, calls)          # R2 on, but nothing published yet
    assert nse_long.load(base="http://127.0.0.1:9/unreachable", cache=tmp_path) is None
    assert calls, "R2 was not asked"


def test_the_report_round_trips_through_its_parquet(tmp_path):
    from src.loaders import nse_long

    text = '{"built": "2026-11-14", "last_session": "2026-11-13", "unpriced": ["X"]}'
    (tmp_path / "r.json").write_text(text)
    out = nse_long.report_to_parquet(tmp_path / "r.json", tmp_path / "r.parquet")
    assert pd.read_parquet(out)["as_of"].tolist() == ["2026-11-13"]
    assert nse_long._report_text(out.read_bytes()).decode() == text
    (tmp_path / "bad.json").write_text("{}")
    with pytest.raises(ValueError):
        nse_long.report_to_parquet(tmp_path / "bad.json", tmp_path / "bad.parquet")


def test_the_long_file_logs_to_the_apps_own_log():
    """Its lines must reach the Streamlit Cloud log, where "from R2" is read (17 Nov 2026)."""
    from src.core.logger import logger as app_logger
    from src.loaders import nse_long

    assert nse_long.logger is app_logger


def test_a_copy_is_kept_while_it_is_the_published_revision_and_replaced_within_the_day(tmp_path, monkeypatch):
    """S214: the long file was kept 24 h whatever was published; a republish inside
    the day must be picked up, and an unchanged revision must not be downloaded again."""
    from src.loaders import nse_long

    close, files = _build_bytes(tmp_path, nse_long)
    ds = nse_long.R2_DATASETS
    objects = {(ds[n], "2026-11-13"): b for n, b in files.items()}
    calls = []
    _fake_r2(monkeypatch, objects, calls)
    cache = tmp_path / "cache"
    assert nse_long.load(base="http://127.0.0.1:9/unreachable", cache=cache, with_value=False) is not None
    reads = [c for c in calls if c[0] == "read"]
    assert len(reads) == 2                                   # closes and report, first time

    calls.clear()
    assert nse_long.load(base="http://127.0.0.1:9/unreachable", cache=cache, with_value=False) is not None
    assert not [c for c in calls if c[0] == "read"]          # same revision: nothing downloaded

    # A republish of the same week minutes later (new bytes, new SHA-256): replaced at once.
    shorter = close.iloc[:-1]
    shorter.to_parquet(tmp_path / "c2.parquet")
    objects[(ds[nse_long.CLOSE_FILE], "2026-11-13")] = (tmp_path / "c2.parquet").read_bytes()
    calls.clear()
    c, _, _ = nse_long.load(base="http://127.0.0.1:9/unreachable", cache=cache, with_value=False)
    assert ("read", ds[nse_long.CLOSE_FILE], "2026-11-13") in calls
    assert len(c) == len(shorter)


def test_the_release_copy_follows_the_assets_etag(tmp_path, monkeypatch):
    from src.loaders import nse_long

    monkeypatch.setattr(nse_long, "_from_r2", lambda *a, **k: (None, None))
    served = {"etag": '"v1"', "body": b"one", "gets": 0}

    class Resp:
        def __init__(self, code, body, etag):
            self.status_code, self.content, self.headers = code, body, {"ETag": etag}

        def close(self):
            pass

    def get(url, headers=None, timeout=None, stream=False):
        if headers and headers.get("Range"):
            return Resp(206, served["body"][:1], served["etag"])
        served["gets"] += 1
        return Resp(200, served["body"], served["etag"])

    monkeypatch.setattr(nse_long.requests, "get", get)
    path = nse_long._fetch(nse_long.REPORT_FILE, "http://x", tmp_path)
    assert path.read_bytes() == b"one" and served["gets"] == 1
    nse_long._fetch(nse_long.REPORT_FILE, "http://x", tmp_path)
    assert served["gets"] == 1                               # same ETag: kept
    served.update(etag='"v2"', body=b"two")
    assert nse_long._fetch(nse_long.REPORT_FILE, "http://x", tmp_path).read_bytes() == b"two"


def test_the_report_is_stamped_with_the_ist_date(monkeypatch):
    # S264 C10-033: `built` was the runner's UTC date (date.today()), a day behind the IST `until` after 00:00 IST.
    import inspect
    from datetime import date, datetime

    from src.core import market_time
    late = datetime(2030, 1, 2, 4, 30, tzinfo=market_time.INDIA_TZ)  # 23:00 UTC on 1 Jan
    monkeypatch.setattr(market_time, "ist_now", lambda: late)
    fields = long.run_fields(False, date(2010, 1, 1), date(2030, 1, 1), ["2030-01-01"])
    assert fields == {"actions_from_tejhq": False, "built": "2030-01-02", "since": "2010-01-01",
                      "until": "2030-01-01", "sessions_on_r2": 1,
                      "basis": "nse_raw_adjusted_split_bonus_consolidation_demerger_rights_large_dividends"}
    assert "date.today()" not in inspect.getsource(long)
