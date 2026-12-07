"""NSE's daily bundle: parsing, the collection loop, and the source check."""
import io
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts import nse_collect as nc
from src.engine import source_check
from src.loaders import nse_bundle as nb

DAY = date(2026, 9, 25)

PD = (
    "MKT,SERIES,SYMBOL,SECURITY,PREV_CL_PR,OPEN_PRICE,HIGH_PRICE,LOW_PRICE,CLOSE_PRICE,"
    "NET_TRDVAL,NET_TRDQTY,IND_SEC,CORP_IND,TRADES,HI_52_WK,LO_52_WK\n"
    "Y, , ,Nifty 50,     25000.00,25010,25100,24900,     25050.00,0,0,Y, ,0,26000,22000\n"
    "N,EQ,RELIANCE,Reliance Industries,1400,1401,1420,1395,1414.00,1,1,Y, ,1,1600,1200\n"
    "N,EQ,IRCTC,Indian Railway Catering,455.00,456,462,450.5,459.00,1234567.5,2690,N, ,5000,920,420\n"
    "N,BE,IRCTC,Indian Railway Catering,455.00,456,462,450.5,458.00,1,1,N, ,1,920,420\n"
    "N,EQ,J&KBANK,Jammu & Kashmir Bank,100,101,103,99,102,1,1,N,XD,1,150,90\n"
)
BC = (
    "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"
    "EQ,ABC,Abc Ltd,26-Sep-2026, , ,26-Sep-2026, , ,BONUS 1:1\n"
    "EQ,DEF,Def Ltd,29-Sep-2026, , ,29-Sep-2026, , ,"
    "FACE VALUE SPLIT (SUB-DIVISION) - FROM RS 10/- PER SHARE TO RS 2/- PER SHARE\n"
    "EQ,GHI,Ghi Ltd,30-Sep-2026, , ,30-Sep-2026, , ,INTERIM DIVIDEND - RS 5.50 PER SHARE\n"
)
MCAP = (
    "Trade Date,Symbol,Series,Security Name,Category,Last Trade Date,Face Value(Rs.),"
    "Issue Size,Close Price/Paid up value(Rs.),Market Cap(Rs.)\n"
    "25 Sep 2026,IRCTC,EQ,Indian Railway Catering,Listed,25 Sep 2026,2,800000000,459,367200000000\n"
    "25 Sep 2026,TINY,SM,Tiny SME,Listed,25 Sep 2026,10,1000000,50,50000000\n"
)


def _zip(files: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, text in files.items():
            zf.writestr(name, text)
    return buf.getvalue()


BUNDLE = {"Pd250926.csv": PD.encode(), "Bc250926.csv": BC.encode(),
          "mcap25092026.csv": MCAP.encode(), "Pr250926.txt": b"press"}


def test_prices_keep_every_series_and_the_index_rows_unadjusted():
    p = nb.parse_prices(PD.encode(), DAY)
    assert list(p.columns) == nb.PRICE_COLUMNS
    assert len(p) == 5
    irctc = p[(p.symbol == "IRCTC") & (p.series == "EQ")].iloc[0]
    assert irctc.close == 459.0 and irctc.prev_close == 455.0 and irctc.volume == 2690
    assert irctc.value == pytest.approx(1234567.5)
    index_row = p[p.mkt == "Y"].iloc[0]
    assert index_row.security == "Nifty 50" and index_row.symbol == "" and index_row.close == 25050
    assert p[p.symbol == "J&KBANK"].iloc[0].corp_ind == "XD"


def test_purposes_become_kinds_and_price_factors():
    c = nb.classify_purpose
    assert c("BONUS 1:1")["price_factor"] == 0.5
    assert c("BONUS 2:1")["price_factor"] == pytest.approx(1 / 3)
    split = c("FACE VALUE SPLIT (SUB-DIVISION) - FROM RS 10/- PER SHARE TO RS 2/- PER SHARE")
    assert split["kind"] == "split" and split["price_factor"] == pytest.approx(0.2)
    div = c("INTERIM DIVIDEND - RS 5.50 PER SHARE")
    assert div["kind"] == "dividend" and div["amount"] == 5.5 and np.isnan(div["price_factor"])
    # A split and a dividend in one purpose: the split decides the kind.
    assert c("FACE VALUE SPLIT FROM RS 10 TO RS 5 / DIVIDEND RS 2")["kind"] == "split"
    assert c("RIGHTS 1:5 @ PREMIUM RS 100/-")["kind"] == "rights"
    assert np.isnan(c("RIGHTS 1:5 @ PREMIUM RS 100/-")["price_factor"])
    assert c("ANNUAL GENERAL MEETING")["kind"] == "other"


def test_corporate_actions_parse_dates_and_purpose():
    a = nb.parse_corporate_actions(BC.encode(), DAY)
    assert list(a.columns) == nb.ACTION_COLUMNS
    assert list(a["kind"]) == ["bonus", "split", "dividend"]
    assert a.loc[0, "ex_date"] == pd.Timestamp("2026-09-26")
    assert pd.isna(a.loc[0, "bc_start"])


def test_market_caps_keep_every_series_in_rupees():
    m = nb.parse_market_caps(MCAP.encode(), DAY)
    assert list(m["symbol"]) == ["IRCTC", "TINY"]
    assert m.loc[0, "mcap"] == 367_200_000_000 and m.loc[1, "series"] == "SM"
    assert m.loc[0, "last_trade_date"] == pd.Timestamp("2026-09-25")


def test_a_missing_column_comes_back_empty_not_as_an_error():
    p = nb.parse_prices(b"SERIES,SYMBOL,CLOSE_PRICE\nEQ,ABC,10\n", DAY)
    assert p.loc[0, "close"] == 10 and np.isnan(p.loc[0, "high"])


class _Resp:
    def __init__(self, status, content=b""):
        self.status_code, self.content = status, content


class _Session:
    def __init__(self, resp):
        self.resp, self.urls = resp, []

    def get(self, url, **kw):
        self.urls.append(url)
        return self.resp


def test_fetch_reads_the_zip_and_names_the_right_file():
    s = _Session(_Resp(200, _zip({k: v.decode("latin-1") for k, v in BUNDLE.items()})))
    files = nb.fetch_bundle(DAY, session=s)
    assert s.urls == ["https://archives.nseindia.com/archives/equities/bhavcopy/pr/PR250926.zip"]
    assert set(nb.parse_bundle(files, DAY)) == {"prices", "corporate_actions", "market_caps"}


def test_fetch_returns_none_for_a_missing_day_and_raises_on_a_refusal():
    assert nb.fetch_bundle(DAY, session=_Session(_Resp(404))) is None
    with pytest.raises(nb.NSEBlocked):
        nb.fetch_bundle(DAY, session=_Session(_Resp(403)))


# ── The collection loop ──────────────────────────────────────────────────────

def test_collect_publishes_each_table_and_stops_at_a_refusal(tmp_path):
    published = []

    def publish(path, **kw):
        published.append((Path(path).name, kw["dataset"], kw["key_root"]))
        assert pd.read_parquet(path)["date"].nunique() == 1

    d1, d2, d3, d4 = date(2026, 9, 25), date(2026, 9, 24), date(2026, 9, 23), date(2026, 9, 22)

    def fetch(day):
        if day == d2:
            return None                        # holiday
        if day == d3:
            raise nb.NSEBlocked("HTTP 403")
        return BUNDLE

    sleeps = []
    stats = nc.collect([d1, d2, d3, d4], fetch=fetch, publish=publish, workdir=tmp_path,
                       sleep=sleeps.append, log=lambda *_: None)
    assert stats["published"] == [d1] and stats["absent"] == [d2] and stats["blocked"]
    assert d4 not in stats["published"]       # nothing after the refusal
    assert {p[1] for p in published} == {"nse/prices_daily", "nse/corporate_actions",
                                         "nse/market_caps"}
    assert all(p[2].startswith("archive/nse/") for p in published)
    assert len(sleeps) == 2                   # a pause between requests, none before the first


def test_backfill_takes_missing_sessions_newest_first():
    cal = [date(2016, 1, 4), date(2020, 5, 5), date(2026, 9, 24), date(2026, 9, 25)]
    have = {date(2026, 9, 25)}
    assert nc.backfill_dates(cal, have, 2, start=date(2016, 1, 1)) == [
        date(2026, 9, 24), date(2020, 5, 5)]
    # The default reaches back three years only (owner, 2026-09-27).
    assert nc.backfill_dates(cal, have, 9) == [date(2026, 9, 24)]
    assert nc.backfill_dates(cal, have, 9, start=date(2017, 1, 1)) == [
        date(2026, 9, 24), date(2020, 5, 5)]


def test_present_dates_reads_only_this_datasets_pointers():
    class A:
        def list_keys(self, prefix):
            return iter([prefix + "2026-09-25/current.json",
                         prefix + "2026-09-25/revisions/abc.json",
                         prefix + "2026-09-24/current.json"])
    assert nc.present_dates(A()) == {date(2026, 9, 25), date(2026, 9, 24)}


def test_recent_weekdays_skip_weekends():
    assert nc.recent_weekdays(3, date(2026, 9, 27)) == [
        date(2026, 9, 25), date(2026, 9, 24), date(2026, 9, 23)]


# ── Source check ─────────────────────────────────────────────────────────────

def _frame(day_prev, day, values: dict[str, tuple[float, float]]):
    return pd.DataFrame({s: [a, b] for s, (a, b) in values.items()},
                        index=pd.DatetimeIndex([day_prev, day]))


def test_source_check_flags_level_and_return_gaps_only():
    nse = nb.parse_prices(PD.encode(), DAY)
    prev, day = pd.Timestamp("2026-09-24"), pd.Timestamp("2026-09-25")
    # IRCTC: NSE 455 -> 459 (+0.9%). J&KBANK: 100 -> 102 (+2%).
    screener = _frame(prev, day, {"IRCTC": (455, 459), "J&KBANK": (100, 112)})
    # Yahoo, the third source until 2 Oct 2026, is no longer an argument (S264 T02-013).
    flags = source_check.compare(nse, screener, ["IRCTC", "J&KBANK", "GONE"])
    got = {(r.symbol, r.check) for r in flags.itertuples()}
    assert got == {("J&KBANK", "screener_level"), ("J&KBANK", "screener_return"),
                   ("GONE", "missing_at_nse")}
    assert not [c for c in flags.columns if c.startswith("yahoo")]


def test_source_check_uses_eq_before_be_and_keeps_index_members():
    closes = source_check.nse_closes(nb.parse_prices(PD.encode(), DAY))
    assert closes.at["IRCTC", "close"] == 459.0
    # IND_SEC = Y marks a Nifty member; the first live run dropped all fifty.
    assert closes.at["RELIANCE", "close"] == 1414.0
    assert "" not in closes.index and "NIFTY 50" not in closes.index


@pytest.mark.parametrize("purpose,kind,factor", [
    # NSE's own Bc wording, from the 2025-04 to 2026-09 sample.
    ("FVSPLT FRM RS 10 TO RE 1", "split", 0.1),
    ("FV SPLT FRM RS 10 TO RS 2", "split", 0.2),
    ("FVSPLT FRMRS 100 TO RE 1", "split", 0.01),
    ("FV SPLT FRM RS 10 TO 1", "split", 0.1),
    ("FV SPLT FRM RS 10 TO RE1", "split", 0.1),
    ("FV SPLT FRM RS 4 TO RS 2", "split", 0.5),
    ("BONUS 17:25", "bonus", 25 / 42),
    ("SCH AGMT-BONUS NCRPS 4:1", "bonus_preference", None),
    ("SCH AGMT-BONUS NCRPS46:1", "bonus_preference", None),
    ("MERGER/DEMERGER", "demerger", None),
    # NSE's yearly list: no "from" (95 splits 2008-2021 went unapplied).
    ("Face Value Split Rs 10 To Re 1", "split", 0.1),
    ("FV SPLIT RS.10/- TO RE.1/", "split", 0.1),
    ("FV SPLIT-RS2/- TO RE.1/-", "split", 0.5),
    ("FV SPLIT RS.10/- TO RS.2/RD DATE REVISED", "split", 0.2),
    ("Bonus 1:1 / Face Value Split From 10/- To Face Value 2/-", "split", 0.1),
    # A bonus and a split in one row: both apply.
    ("Bonus 1:1 And Face Value Split From Rs.10/- To Rs.2/-", "split", 0.1),
    ("Bonus 1:2 And Face Value Split Rs.10/- To Rs.5/-", "split", 1 / 3),
    ("Face Value Split From Rs.5/- To Re.1/- And Bonus 1:1", "split", 0.1),
    ("Bonus 1:2/Face Value Split (Sub-Division) From Rs 2/- Per Share To Re 1/- Per Share",
     "split", 1 / 3),
    ("Dividend Rs 8/- Per Share / Face Value Split From Rs 10 To Rs 5", "split", 0.5),
])
def test_nse_bc_wording(purpose, kind, factor):
    got = nb.classify_purpose(purpose)
    assert got["kind"] == kind
    if factor is None:
        assert np.isnan(got["price_factor"])
    else:
        assert got["price_factor"] == pytest.approx(factor)


def test_iso_dates_are_not_read_day_first():
    got = nb._day(pd.Series(["2025-12-05", "05-12-2025", "05-Dec-2025", "26-Sep-2026", ""]))
    assert list(got[:4]) == [pd.Timestamp("2025-12-05")] * 3 + [pd.Timestamp("2026-09-26")]
    assert pd.isna(got[4])


def test_stored_swapped_dates_are_repaired_by_the_listing_window():
    # CAMS: listed in the 2025-11-28 bundle, record date 5 Dec 2025, stored as 12 May.
    acts = pd.DataFrame({
        "date": pd.to_datetime(["2025-11-28", "2025-11-28", "2026-03-02"]),
        "symbol": ["CAMS", "LATE", "EARLY"],
        "ex_date": pd.to_datetime(["2025-05-12", "2025-12-20", "2026-03-11"]),
        "record_date": pd.to_datetime(["2025-05-12", pd.NaT, "2026-03-11"]),
    })
    out = nb.repair_swapped_dates(acts).set_index("symbol")
    assert out.at["CAMS", "ex_date"] == pd.Timestamp("2025-12-05")
    assert out.at["CAMS", "record_date"] == pd.Timestamp("2025-12-05")
    assert out.at["LATE", "ex_date"] == pd.Timestamp("2025-12-20")   # day > 12: never swapped
    assert out.at["EARLY", "ex_date"] == pd.Timestamp("2026-03-11")  # already in its window


def test_a_bc_row_at_the_lists_date_swapped_is_dropped():
    # ALLCARGO's demerger, ex 12 Nov 2025, also stood in a Bc row on 11 Dec;
    # HCG's rights, record date 2 Mar 2026, also on 3 Feb (sweep, 7 Oct 2026).
    acts = pd.DataFrame({
        "symbol": ["ALLCARGO", "ALLCARGO", "HCG", "HCG", "KEEP", "KEEP", "OTHER"],
        "kind": ["demerger", "demerger", "rights", "rights", "dividend", "bonus", "split"],
        "ex_date": pd.to_datetime(["2025-11-12", "2025-12-11", "2026-03-02", "2026-02-03",
                                   "2026-05-04", "2026-04-05", "2026-04-05"]),
        "source": ["list", "bc", "list", "bc", "list", "bc", "bc"],
    })
    out = nb.drop_swapped_twins(acts)
    assert list(zip(out["symbol"], out["ex_date"].dt.strftime("%Y-%m-%d"))) == [
        ("ALLCARGO", "2025-11-12"), ("HCG", "2026-03-02"), ("KEEP", "2026-05-04"),
        ("KEEP", "2026-04-05"), ("OTHER", "2026-04-05")]   # another kind, or no list row: kept


def test_an_unquoted_comma_joins_back_into_the_last_column():
    bc = (BC + "EQ,JKL,Jkl Ltd,30-Sep-2026, , ,30-Sep-2026, , ,"
               "INTERIM DIVIDEND - RS 2, SPECIAL DIVIDEND - RS 1\n")
    a = nb.parse_corporate_actions(bc.encode(), DAY)
    assert len(a) == 4
    purpose = a.iloc[-1]["purpose"]
    assert purpose.startswith("INTERIM DIVIDEND - RS 2,") and purpose.endswith("SPECIAL DIVIDEND - RS 1")
    assert a.iloc[-1]["kind"] == "dividend"


def test_a_file_that_cannot_be_parsed_is_skipped_not_fatal(tmp_path, monkeypatch):
    days = [date(2026, 9, 25), date(2026, 9, 24)]
    monkeypatch.setattr(nb, "parse_bundle", lambda files, day: (_ for _ in ()).throw(ValueError("bad"))
                        if day == days[0] else {"prices": nb.parse_prices(PD.encode(), day)})
    stats = nc.collect(days, fetch=lambda d: BUNDLE, publish=lambda *a, **k: None,
                       workdir=tmp_path, sleep=lambda s: None, log=lambda *_: None)
    assert stats["failed"] == [days[0]] and stats["published"] == [days[1]]


# ── Backfill back to 2010 without the Yahoo calendar ─────────────────────────

def test_weekdays_is_the_calendar_when_none_is_given():
    assert nc.weekdays(date(2010, 1, 1), date(2010, 1, 6)) == [
        date(2010, 1, 1), date(2010, 1, 4), date(2010, 1, 5), date(2010, 1, 6)]


def test_an_old_day_without_a_bundle_is_remembered_as_closed(tmp_path):
    sent = []
    stats = nc.collect([date(2010, 1, 26), date(2026, 9, 30)], fetch=lambda d: None,
                       publish=lambda path, **k: sent.append(k["dataset"]), workdir=tmp_path,
                       sleep=lambda s: None, today=date(2026, 10, 1))
    assert stats["closed"] == [date(2010, 1, 26)]          # Republic Day; yesterday may be late
    assert sent == ["nse/closed_days"]


def test_the_run_stops_starting_days_when_its_time_is_spent(tmp_path):
    ticks = iter([0, 10, 101])
    stats = nc.collect([date(2010, 1, 4), date(2010, 1, 5), date(2010, 1, 6)],
                       fetch=lambda d: None, publish=lambda *a, **k: None, workdir=tmp_path,
                       sleep=lambda s: None, deadline=100, clock=lambda: next(ticks))
    assert stats["out_of_time"] and len(stats["absent"]) == 2


def test_known_closed_days_are_not_asked_again():
    cal = nc.weekdays(date(2010, 1, 25), date(2010, 1, 27))
    assert nc.backfill_dates(cal, {date(2010, 1, 26)}, 10, start=date(2010, 1, 1)) == [
        date(2010, 1, 27), date(2010, 1, 25)]


@pytest.mark.parametrize("text, new, held, premium", [
    ("Rights 3:4 @ Premium Rs 78/-", 3, 4, 78.0),
    ("Rights 3:10 @Prem Rs.91.5", 3, 10, 91.5),
    ("Rights 7:10 @ Prm Rs 102/-", 7, 10, 102.0),
    ("Rights 1:1 Prem@Rs.44/-", 1, 1, 44.0),
    (" Rights : 24:10 At Par", 24, 10, 0.0),
    ("Rights - 2:3@ Par Rs 10 Per Share", 2, 3, 0.0),
])
def test_a_rights_issue_keeps_its_ratio_and_premium(text, new, held, premium):
    info = nb.classify_purpose(text)
    assert info["kind"] == "rights"
    assert (info["ratio_new"], info["ratio_held"], info["amount"]) == (new, held, premium)
    assert np.isnan(info["price_factor"])


def test_a_rights_issue_with_no_price_has_no_premium():
    assert np.isnan(nb.classify_purpose("Rights 5:6")["amount"])


@pytest.mark.parametrize("text, new, held, premium", [
    ("Rhs 3:7@Prem Rs95/Div185%", 3, 7, 95.0),                 # HINDALCO 2008
    ("Rht 9:20@Prem Rs112 Pr Sh", 9, 20, 112.0),
    ("Agm/Rht 109:100 Prm@Rs.18purpose Revised", 109, 100, 18.0),
    ("Right Issue 1:15 @ Premium Of Rs 333 Per Share", 1, 15, 333.0),   # TATASTLBSL 2013
    ("Rht1:5@Prem-Rs100/Div-Rs2bc Dates And Purpose Revised", 1, 5, 100.0),
])
def test_nses_abbreviated_rights_wording_is_read(text, new, held, premium):
    info = nb.classify_purpose(text)
    assert info["kind"] == "rights"
    assert (info["ratio_new"], info["ratio_held"], info["amount"]) == (new, held, premium)


def test_a_word_containing_right_is_not_a_rights_issue():
    assert nb.classify_purpose("Copyright Assignment")["kind"] != "rights"


def test_recent_weekend_days_are_the_saturdays_and_sundays_only():
    # Monday 9 Nov 2026: the last three days hold Sunday 8 and Saturday 7.
    assert nc.recent_weekend_days(3, date(2026, 11, 9)) == [date(2026, 11, 8), date(2026, 11, 7)]
    assert nc.recent_weekend_days(3, date(2026, 11, 11)) == []
    assert nc.recent_weekend_days(0, date(2026, 11, 8)) == []


def test_every_run_asks_for_recent_weekend_days():
    # pyyaml is in requirements.txt, so a missing one fails here rather than skipping (S264 T02-014).
    import yaml

    spec = yaml.safe_load((Path(__file__).resolve().parents[1]
                           / ".github/workflows/nse_collect.yml").read_text())
    crons = [c["cron"] for c in spec.get("on", spec.get(True))["schedule"]]
    step = next(s for s in spec["jobs"]["collect"]["steps"] if s.get("name") == "Collect and check")
    assert "--weekends \"$WEEKENDS\"" in step["run"] and step["env"]["WEEKENDS"] == "10"
    assert "41 3 * * *" in crons
    assert all(c.endswith("1-5") for c in crons if c != "41 3 * * *")


def test_announced_sessions_in_the_window_are_asked_for():
    ann = [date(2026, 2, 1), date(2026, 11, 8), date(2027, 1, 1)]
    # Monday 9 Nov: the Diwali Sunday on NSE's list is due; February is outside the window,
    # a future date is not asked.
    assert nc.recent_announced_sessions(date(2026, 11, 9), announced=ann) == [date(2026, 11, 8)]
    assert nc.recent_announced_sessions(date(2026, 11, 30), announced=ann) == []


def test_nse_lists_the_2026_muhurat_and_budget_sunday():
    from src.loaders import nse_calendar

    got = set(nse_calendar.announced_sessions())
    assert {date(2026, 2, 1), date(2026, 11, 8)} <= got


def test_the_daily_run_asks_every_recent_day_except_those_on_r2_or_recorded_closed(monkeypatch):
    """No holiday list needed: a day with no bundle becomes 'absent', then closed."""
    import datetime as dt
    import sys
    import types

    today = date(2026, 11, 9)  # Monday
    on_r2 = {date(2026, 11, 6), date(2026, 11, 5), date(2026, 11, 4), date(2026, 11, 3),
             date(2026, 11, 2), date(2026, 10, 30)}
    recorded_closed = {date(2026, 11, 1)}  # a Sunday asked a week ago, no bundle

    class Archive:
        def list_keys(self, prefix):
            days = recorded_closed if "closed_days" in prefix else on_r2
            return [f"{prefix}{d.isoformat()}/current.json" for d in days]

    r2 = types.SimpleNamespace(R2Archive=lambda cfg: Archive(),
                               R2Config=types.SimpleNamespace(from_env=lambda: None))
    monkeypatch.setitem(sys.modules, "src.storage.r2", r2)
    monkeypatch.setitem(sys.modules, "scripts.r2_publish", types.SimpleNamespace(publish=None))
    monkeypatch.setattr(nc, "ist_now", lambda: dt.datetime(2026, 11, 9, 9, 0))
    monkeypatch.setattr(nc.nse_calendar, "announced_sessions", lambda: [])
    asked = []

    def fake_collect(days, **kw):
        asked.extend(days)
        return {"published": [], "absent": list(days), "failed": [], "blocked": False,
                "closed": [], "out_of_time": False}

    monkeypatch.setattr(nc, "collect", fake_collect)
    assert nc.main(["--recent", "7", "--weekends", "10", "--delay", "0"]) == 0
    # Seven weekdays back from Monday 9 Nov reach 30 Oct; only 9 Nov is not on R2.
    assert set(asked) == {today,                                  # weekday not on R2
                          date(2026, 11, 8), date(2026, 11, 7),   # the weekend just gone
                          date(2026, 10, 31)}                     # the Saturday before
    assert date(2026, 11, 1) not in asked                         # recorded closed: not asked


def test_the_update_adds_a_late_weekend_session_and_keeps_stored_closes(monkeypatch):
    """A Sunday session that reached R2 after Monday was appended is added later."""
    import scripts.sync_nse_prices as sync
    from src.loaders import nse_prices as npx

    idx = pd.DatetimeIndex(["2026-11-05", "2026-11-06", "2026-11-09"])  # Sunday 8 Nov missing
    closes = pd.DataFrame({"AAA": [100.0, 101.0, 103.0]}, index=idx)
    monkeypatch.setattr(npx, "load", lambda *a, **k: {"closes": closes, "actions": pd.DataFrame(),
                                                       "notes": {}})
    monkeypatch.setattr(sync.nh, "weekdays", lambda a, b: [date(2026, 11, 10)])
    seen = {}

    def read_r2(since, until):
        seen["since"] = since
        rows = [("2026-11-08", 102.0), ("2026-11-09", 999.0), ("2026-11-10", 104.0)]
        return pd.DataFrame({"date": [d for d, _ in rows], "symbol": "AAA", "series": "EQ",
                             "close": [c for _, c in rows]}), pd.DataFrame(), []

    monkeypatch.setattr(sync.nh, "read_r2", read_r2)
    monkeypatch.setattr(sync, "needed", lambda notes, nifty_1000=False: ["AAA"])
    monkeypatch.setattr(sync, "refresh", lambda *a, **k: 0)
    written = {}
    monkeypatch.setattr(sync, "write", lambda c, a, *x: written.update(closes=c))
    monkeypatch.setattr(sync.na, "wide", lambda p: {"close": p.pivot(index="date", columns="symbol",
                                                                      values="close")})
    assert sync.update(0.0, "r2") == 0
    assert seen["since"] == date(2026, 11, 9) - pd.Timedelta(days=sync.R2_LOOKBACK_DAYS)
    out = written["closes"]["AAA"]
    assert out.loc["2026-11-08"] == 102.0          # the late Sunday is added
    assert out.loc["2026-11-09"] == 103.0          # a stored close is never replaced
    assert out.loc["2026-11-10"] == 104.0


@pytest.mark.parametrize("text, amount", [
    ("INTDIV - RS 105 PER SH", 105.0),
    ("SPLDIV - RS 140 PER SH", 140.0),
    ("INTDIV-RS 974 PER SH", 974.0),
    ("FINDIV - RS 2.50 PER SH", 2.5),
    ("INT DIV - RS 5 PER SH", 5.0),
])
def test_nse_short_dividend_forms_read_as_dividends(text, amount):
    # S253: the Bc file's INTDIV / SPLDIV read as "other", so no dividend from them was priced.
    info = nb.classify_purpose(text)
    assert info["kind"] == "dividend"
    assert info["amount"] == amount


def test_a_word_that_only_contains_div_is_not_a_dividend():
    assert nb.classify_purpose("DIVESTMENT OF UNIT")["kind"] == "other"


def test_source_check_reads_reits_as_the_long_file_does():
    # 1 Dec 2026: BAGMANE, BIRET and EMBASSY (series RR, index members) were listed as
    # missing at NSE because the check read EQ and BE only.
    prices = pd.DataFrame({"mkt": ["N", "N", "N"], "series": ["RR", "EQ", "BE"],
                           "symbol": ["EMBASSY", "ABC", "ABC"], "close": [410.0, 100.0, 99.0],
                           "prev_close": [400.0, 98.0, 98.0]})
    closes = source_check.nse_closes(prices)
    assert closes.at["EMBASSY", "close"] == 410.0
    assert closes.at["ABC", "close"] == 100.0


def test_no_reader_hard_codes_the_equity_series():
    # S257/S258: the cross-check read EQ/BE while the long file read RR too, so REITs looked missing;
    # the daily price file kept EQ/BE/RR while the long file kept BZ as well. Every NSE series list
    # lives in nse_adjusted (SERIES_RANK, PRICE_SERIES). Named exception: extra_universe (EQ/BE on
    # purpose: the outside-the-index universe ranks companies, not REITs or SME).
    import pathlib
    import re
    root = pathlib.Path(__file__).resolve().parents[1]
    literal = re.compile(r'"EQ"\s*,\s*"BE"|"EQ"\s*:\s*0')
    allowed = {"src/loaders/nse_adjusted.py", "src/engine/extra_universe.py"}
    hits = []
    for d in ("src", "scripts"):
        for p in (root / d).rglob("*.py"):
            rel = p.relative_to(root).as_posix()
            if "research" in p.parts or rel in allowed:
                continue
            text = p.read_text(encoding="utf-8")
            if literal.search(text) or "isin(na.SERIES)" in text:
                hits.append(rel)
    assert hits == []


def test_the_reference_alert_sees_nse_short_forms():
    # S258: "FVSPLT FRM RS 10 TO RS 2" and the like were price-moving to the parser but not to the alert.
    import importlib.util
    import pathlib
    path = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "sync_nse_reference.py"
    spec = importlib.util.spec_from_file_location("sync_nse_reference", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.needs_a_look("corporate_actions", {"subject": "FVSPLT FRM RS 10 TO RS 2"})
    assert not mod.needs_a_look("corporate_actions", {"subject": "INTDIV - RS 5 PER SH"})


def test_the_hand_renames_are_one_list():
    # S258: index_symbol_map keeps three renames NSE's lists lack; they must be the same pairs as the
    # price ledger's (data/nse_prices/notes.json), so the index and the prices cannot follow different
    # renames.
    import importlib.util
    import json
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("index_symbol_map", root / "scripts" / "index_symbol_map.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    notes = json.loads((root / "data" / "nse_prices" / "notes.json").read_text())["renames"]
    for r in mod.EXTRA_RENAMES:
        assert notes.get(r["old_symbol"], {}).get("new_symbol") == r["new_symbol"], r["old_symbol"]


# ── S276: the full bhavcopy fills the rows Pd leaves out ─────────────────────

FULL_UDIFF = (
    "TradDt,BizDt,Sgmt,Src,FinInstrmTp,FinInstrmId,ISIN,TckrSymb,SctySrs,XpryDt,FininstrmActlXpryDt,StrkPric,"
    "OptnTp,FinInstrmNm,OpnPric,HghPric,LwPric,ClsPric,LastPric,PrvsClsgPric,UndrlygPric,SttlmPric,OpnIntrst,"
    "ChngInOpnIntrst,TtlTradgVol,TtlTrfVal,TtlNbOfTxsExctd,SsnId,NewBrdLotQty,Rmks,Rsvd1,Rsvd2,Rsvd3,Rsvd4\n"
    "2025-03-28,2025-03-28,CM,NSE,STK,1,INE1,RELIANCE,EQ,,,,,RELIANCE IND,1,1,1,1414,1,1400,,,,,1,1,1,F1,1,,,,,\n"
    "2025-03-28,2025-03-28,CM,NSE,STK,2,INE257A01026,BHEL,EQ,,,,,BHEL,214,218,212,216.43,216.5,213.1,,,,,"
    "9000000,1950000000,90000,F1,1,,,,,\n"
    "2025-03-28,2025-03-28,CM,NSE,STK,3,INE3,IDLE,EQ,,,,,IDLE LTD,0,0,0,50,0,50,,,,,0,0,0,F1,1,,,,,\n"
    "2025-03-28,2025-03-28,CM,NSE,STK,4,INE4,GSEC,GS,,,,,GOVT SEC,1,1,1,99,1,99,,,,,5,5,1,F1,1,,,,,\n"
)
FULL_CM = (
    "SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,LAST,PREVCLOSE,TOTTRDQTY,TOTTRDVAL,TIMESTAMP,TOTALTRADES,ISIN,\n"
    "RELIANCE,EQ,1,1,1,800,1,790,10,8000,15-MAR-2012,3,INE1,\n"
    "ABAN,BE,600,610,595,605.5,605,598,1200,726600,15-MAR-2012,40,INE421A01028,\n"
)
FULL_DAY = date(2025, 3, 28)


def test_full_bhavcopy_url_moves_to_udiff_on_8_july_2024():
    assert nb.full_bhavcopy_url(date(2024, 7, 5)).endswith("/2024/JUL/cm05JUL2024bhav.csv.zip")
    assert nb.full_bhavcopy_url(date(2024, 7, 8)).endswith("/BhavCopy_NSE_CM_0_0_0_20240708_F_0000.csv.zip")


def test_full_bhavcopy_parses_both_formats_as_pd_columns():
    u = nb.parse_full_bhavcopy(FULL_UDIFF.encode(), FULL_DAY)
    assert list(u.columns) == nb.PRICE_COLUMNS and set(u["mkt"]) == {nb.FULL_MKT}
    bhel = u[u["symbol"] == "BHEL"].iloc[0]
    assert bhel["close"] == 216.43 and bhel["volume"] == 9_000_000 and bhel["value"] == 1_950_000_000
    assert bhel["prev_close"] == 213.1 and bhel["series"] == "EQ"
    assert nb.parse_full_bhavcopy(FULL_UDIFF.encode(), date(2025, 3, 27)).empty   # another day's file: nothing
    c = nb.parse_full_bhavcopy(FULL_CM.encode(), date(2012, 3, 15))
    aban = c[c["symbol"] == "ABAN"].iloc[0]
    assert aban["close"] == 605.5 and aban["series"] == "BE" and aban["volume"] == 1200


def test_only_a_traded_stock_pd_left_out_altogether_is_added():
    pd_rows = nb.parse_prices(PD.encode(), FULL_DAY)
    full = nb.parse_full_bhavcopy(FULL_UDIFF.encode(), FULL_DAY)
    extra = nb.missing_from_pd(pd_rows, full)
    # RELIANCE: Pd has it (its close stands); IDLE: no trade; GSEC: not an equity series.
    assert list(extra["symbol"]) == ["BHEL"]


def test_a_stock_pd_lists_in_another_series_is_left_to_pd():
    pd_rows = nb.parse_prices(PD.encode(), FULL_DAY)
    full = nb.parse_full_bhavcopy(FULL_UDIFF.replace(",BHEL,EQ,", ",IRCTC,EQ,").encode(), FULL_DAY)
    only_be = pd_rows[(pd_rows["series"] != "EQ") | (pd_rows["symbol"] == "RELIANCE")]
    assert "IRCTC" not in set(nb.missing_from_pd(only_be, full)["symbol"])   # IRCTC is on Pd as BE


def test_collect_adds_the_full_files_rows_and_a_failure_never_fails_the_day(tmp_path):
    written = {}

    def publish(path, **kw):
        written.setdefault(kw["dataset"], []).append(pd.read_parquet(path))

    d1, d2 = date(2025, 3, 28), date(2025, 3, 27)

    def fetch_full(day):
        if day == d2:
            raise nb.NSEBlocked("HTTP 403")
        return FULL_UDIFF.encode()

    logs = []
    stats = nc.collect([d1, d2], fetch=lambda d: BUNDLE, publish=publish, workdir=tmp_path,
                       sleep=lambda s: None, log=logs.append, fetch_full=fetch_full)
    assert stats["published"] == [d1, d2] and not stats["blocked"]
    assert stats["full_added"] == 1 and stats["full_unread"] == [d2]
    first = written["nse/prices_daily"][0]
    bhel = first[first["symbol"] == "BHEL"]
    assert list(bhel["mkt"]) == ["F"] and float(bhel["close"].iloc[0]) == 216.43
    assert first[first["symbol"] == "RELIANCE"]["mkt"].tolist() == ["N"]      # Pd's row stands
    assert "BHEL" not in set(written["nse/prices_daily"][1]["symbol"])           # Pd alone on a refusal
    assert any("NSE_FULL" in m and "published from Pd alone" in m for m in logs)


def test_collect_without_fetch_full_publishes_pd_alone(tmp_path):
    rows = []
    nc.collect([FULL_DAY], fetch=lambda d: BUNDLE, workdir=tmp_path, sleep=lambda s: None, log=lambda *_: None,
               publish=lambda path, **kw: rows.append(pd.read_parquet(path)) if kw["dataset"] == "nse/prices_daily"
               else None)
    assert set(rows[0]["mkt"]) <= {"N", "Y", " ", ""}
