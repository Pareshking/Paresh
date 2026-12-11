"""The ISIN-lineage check judges symbol changes after isin_history.csv ends (S264 C10-015).

isin_history.csv covers 22 Jun 2011 - 4 Jun 2021, so a change after it read "no ISIN
history", which no limit read: RAW_ISIN_CHANGED (a different company) could not fail for
it. After 2021 a change is judged by BSE's ISIN on both sides of it (BSE's file has ISINs
from July 2024; the scrip confirmed by NSE's closes), else by the new symbol's ISIN today
(equity_l.csv) or that of the symbol NSE's list later renames it to; an old symbol with no
NSE price is a listing's placeholder. What none of them judges is counted against a
ratchet, RAW_NOT_JUDGED_AFTER, as the "no ISIN history" count up to 2021 is.
"""
from __future__ import annotations

import pandas as pd

from scripts import audit_limits as al
from scripts import audit_raw_bars as arb

HISTORY = """symbol,isin,first,last
INSPAN,INE111A01011,2011-06-22,2015-03-01
INSPANNEW,INE111A01011,2015-03-05,2021-06-04
GONEOLD,INE555E01015,2011-06-22,2014-01-10
OTHERCO,INE222B01012,2011-06-22,2021-06-04
SPLITCO,INE333C01013,2011-06-22,2021-06-04
PURE,INE444D01014,2011-06-22,2021-06-04
DELISTED,INE666F01016,2011-06-22,2021-06-04
CHAIN1,INE888H01018,2011-06-22,2021-06-04
"""
CHANGES = """NAME OF THE COMPANY,OLD SYMBOL,NEW SYMBOL,EFFECTIVE DATE
 In span,INSPAN,INSPANNEW,05-MAR-2015
 In span with no row after,GONEOLD,GONENEW,15-JAN-2014
 Another company after 2021,OTHERCO,OTHERNEW,10-MAY-2023
 A face-value change since,SPLITCO,SPLITNEW,01-FEB-2024
 A pure rename after 2021,PURE,PURENEW,01-AUG-2022
 Not listed today,DELISTED,DELISTNEW,01-SEP-2022
 Before 2011,OLD2009,NEW2009,01-JUL-2009
 Renamed twice,CHAIN1,CHAIN2,10-JAN-2022
 Renamed twice,CHAIN2,CHAIN3,03-MAR-2025
 Listed since 2021 and renamed,BSEOLD,BSENEW,10-MAR-2025
 Another issuer at the rename,SWAPOLD,SWAPNEW,05-MAY-2025
 Prices far apart,FAROLD,FARNEW,10-MAR-2025
 A listing's placeholder,LIST000999,PLACED,02-JUN-2025
"""
EQUITY = """SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT, ISIN NUMBER, FACE VALUE
INSPANNEW,In span,EQ,01-JAN-2000,10,1,INE111A01011,10
GONENEW,In span with no row after,EQ,01-JAN-2000,10,1,INE555E01023,10
OTHERNEW,Another company after 2021,EQ,10-MAY-2023,10,1,INE999Z01019,10
SPLITNEW,A face-value change since,EQ,01-JAN-2000,2,1,INE333C01021,2
PURENEW,A pure rename after 2021,EQ,01-JAN-2000,10,1,INE444D01014,10
NEW2009,Before 2011,EQ,01-JAN-2000,10,1,INE777G01017,10
CHAIN3,Renamed twice,EQ,01-JAN-2000,10,1,INE888H01018,10
BSENEW,Listed since 2021 and renamed,EQ,01-SEP-2022,10,1,INE0AA101012,10
SWAPNEW,Another issuer at the rename,EQ,01-SEP-2022,10,1,INE0CC101014,10
FARNEW,Prices far apart,EQ,01-SEP-2022,10,1,INE0DD101015,10
PLACED,A listing's placeholder,EQ,05-JUN-2025,10,1,INE0EE101016,10
"""
SYMBOLS = {"INSPANNEW", "GONENEW", "OTHERNEW", "SPLITNEW", "PURENEW", "DELISTNEW", "NEW2009", "CHAIN2",
           "CHAIN3", "BSENEW", "SWAPNEW", "FARNEW", "PLACED"}


def _rows(symbol, closes):
    return [{"date": pd.Timestamp(d), "series": "EQ", "symbol": symbol, "close": c} for d, c in closes]


# NSE's raw rows (the pack): every old symbol traded but the placeholder LIST000999.
PACK = pd.DataFrame(
    _rows("DELISTED", [("2022-08-31", 40.0)]) + _rows("CHAIN2", [("2025-02-28", 10.0)])
    + _rows("BSEOLD", [("2025-03-05", 100.0), ("2025-03-06", 101.0), ("2025-03-07", 102.0)])
    + _rows("BSENEW", [("2025-03-10", 103.0), ("2025-03-11", 104.0)])
    + _rows("SWAPOLD", [("2025-05-02", 50.0)]) + _rows("SWAPNEW", [("2025-05-05", 80.0)])
    + _rows("FAROLD", [("2025-03-07", 60.0)]) + _rows("FARNEW", [("2025-03-10", 61.0)])
    + _rows("PLACED", [("2025-06-05", 300.0)])
    + [{"date": pd.Timestamp("2025-03-07"), "series": "T0", "symbol": "BSEOLD", "close": 999.0}])


def _bse(code, rows):
    return [{"date": pd.Timestamp(d), "code": code, "close": c, "shares": 100, "isin": i} for d, c, i in rows]


# BSE's table: one scrip per company, its ISIN on each row (BSE's file carries one from July 2024).
BSE = pd.DataFrame(
    # A row with no trade is not read: this one would name another issuer on BSEOLD's last day.
    [{"date": pd.Timestamp("2025-03-07"), "code": 500001, "close": 102.2, "shares": 0, "isin": "INE0ZZ101019"}]
    + _bse(500001, [("2025-03-05", 100.4, "INE0AA101012"), ("2025-03-06", 101.3, "INE0AA101012"),
                  ("2025-03-07", 102.2, "INE0AA101012"), ("2025-03-10", 103.1, "INE0AA101012"),
                  ("2025-03-11", 104.2, "INE0AA101012")])
    # Another issuer's ISIN from the rename on, though the prices run on: a scheme, not a rename.
    + _bse(500002, [("2025-05-02", 50.2, "INE0BB101013"), ("2025-05-05", 80.3, "INE0CC101014")])
    # The scrip with FARNEW's ISIN, at a price 40% from FAROLD's: not shown to be the same stock.
    + _bse(500003, [("2025-03-07", 84.0, "INE0DD101015"), ("2025-03-10", 85.0, "INE0DD101015")])
    + _bse(500004, [("2025-06-05", 300.5, "INE0EE101016")])
    # The old format (to July 2024) carries no ISIN.
    + [{"date": pd.Timestamp("2024-07-04"), "code": 500001, "close": 90.0, "shares": 10, "isin": None}])


def _lineage(tmp_path, **kw):
    for name, text in (("isin_history.csv", HISTORY), ("symbolchange.csv", CHANGES), ("equity_l.csv", EQUITY)):
        (tmp_path / name).write_text(text, encoding="utf-8")
    out = arb.isin_lineage(SYMBOLS, changes=tmp_path / "symbolchange.csv", isins=tmp_path / "isin_history.csv",
                           equity=tmp_path / "equity_l.csv", **kw)
    return out.set_index(["old", "new"])


def _counts(lin) -> dict:
    return {"bar_exceptions": {}, "calendar": {}, "symbol_changes": lin["verdict"].value_counts().to_dict()}


RAW_LIMITS = [lim for lim in al.LONG_LIMITS if lim.file == "raw_summary.json"]


def test_every_change_after_the_isin_history_is_judged_from_bse_today_or_nse_s_own_rows(tmp_path):
    lin = _lineage(tmp_path, pack=PACK, bse=BSE)
    assert lin["verdict"].to_dict() == {
        ("INSPAN", "INSPANNEW"): "same ISIN",
        ("GONEOLD", "GONENEW"): "no ISIN history",            # inside the span: today's ISIN is not used
        ("OTHERCO", "OTHERNEW"): "ISIN changed",               # another issuer today: a different company
        ("SPLITCO", "SPLITNEW"): "same issuer, another ISIN today",
        ("PURE", "PURENEW"): "same ISIN",
        ("DELISTED", "DELISTNEW"): arb.NOT_JUDGED_AFTER,       # not listed today, no later rename, no BSE ISIN
        ("OLD2009", "NEW2009"): "no ISIN history",             # before isin_history begins
        ("CHAIN1", "CHAIN2"): "same ISIN",                     # CHAIN2 is CHAIN3 today, with CHAIN1's ISIN
        ("CHAIN2", "CHAIN3"): arb.NOT_JUDGED_AFTER,            # no ISIN before the change on any source
        ("BSEOLD", "BSENEW"): "same ISIN",                     # BSE's ISIN either side, the prices agreeing
        ("SWAPOLD", "SWAPNEW"): "ISIN changed",                # BSE: another issuer from the rename on
        ("FAROLD", "FARNEW"): arb.NOT_JUDGED_AFTER,            # BSE's scrip is 40% from NSE's price
        ("LIST000999", "PLACED"): arb.NEVER_TRADED,            # no NSE price before the change: nothing to join
    }
    assert lin.loc[("OTHERCO", "OTHERNEW"), "isin_after"] == "INE999Z01019"
    assert lin.loc[("OTHERCO", "OTHERNEW"), "isin_after_from"] == "equity_l (today)"
    assert lin.loc[("INSPAN", "INSPANNEW"), "isin_after_from"] == "isin_history"
    chain = lin.loc[("CHAIN1", "CHAIN2")]
    assert (chain["isin_before_from"], chain["isin_after"], chain["isin_after_from"]) == (
        "isin_history", "INE888H01018", "equity_l (today, as CHAIN3)")
    bse = lin.loc[("BSEOLD", "BSENEW")]
    assert (bse["isin_before"], bse["isin_before_from"], bse["isin_after_from"], bse["bse_code"]) == (
        "INE0AA101012", "bse", "bse", 500001)
    swap = lin.loc[("SWAPOLD", "SWAPNEW")]
    assert (swap["isin_before"], swap["isin_after"]) == ("INE0BB101013", "INE0CC101014")
    assert lin.loc[("FAROLD", "FARNEW"), "bse_code"] == 500003       # tried, and named for the hand check


def test_without_bse_s_table_more_changes_stay_unjudged_and_the_ratchet_says_so(tmp_path):
    """A build whose BSE download failed must not pass the ratchet as if every change were judged."""
    lin = _lineage(tmp_path, pack=PACK)
    assert lin.loc[("BSEOLD", "BSENEW"), "verdict"] == arb.NOT_JUDGED_AFTER
    assert lin.loc[("SWAPOLD", "SWAPNEW"), "verdict"] == arb.NOT_JUDGED_AFTER
    assert lin.loc[("LIST000999", "PLACED"), "verdict"] == arb.NEVER_TRADED
    # Without the pack, nothing is called a placeholder either.
    assert _lineage(tmp_path).loc[("LIST000999", "PLACED"), "verdict"] == arb.NOT_JUDGED_AFTER


def test_bse_needs_nse_s_close_on_the_side_it_judges(tmp_path):
    """No NSE close on a session BSE printed before the rename (BSEOLD last traded in 2024 here): BSE's scrip
    is not shown to be the old symbol's, so nothing is taken."""
    pack = PACK.copy()
    pack.loc[pack["symbol"] == "BSEOLD", "date"] -= pd.Timedelta(days=300)
    lin = _lineage(tmp_path, pack=pack, bse=BSE)
    row = lin.loc[("BSEOLD", "BSENEW")]
    assert row["verdict"] == arb.NOT_JUDGED_AFTER and pd.isna(row["isin_before"])


def test_a_bse_session_too_far_from_the_rename_does_not_judge_it(tmp_path):
    late = BSE.copy()
    late.loc[late["code"] == 500002, "date"] += pd.Timedelta(days=arb.MAX_GAP_DAYS + 30)
    pack = PACK.copy()
    pack.loc[pack["symbol"].isin(["SWAPOLD", "SWAPNEW"]), "date"] += pd.Timedelta(days=arb.MAX_GAP_DAYS + 30)
    assert _lineage(tmp_path, pack=pack, bse=late).loc[("SWAPOLD", "SWAPNEW"), "verdict"] == arb.NOT_JUDGED_AFTER


def test_another_company_after_2021_breaks_the_isin_limit(tmp_path):
    lin = _lineage(tmp_path, pack=PACK, bse=BSE)
    assert al.check({"raw_summary.json": _counts(lin)}, RAW_LIMITS) == [
        "raw_summary.json: symbol_changes / ISIN changed: 2 > 0 allowed"]


def test_one_more_unjudged_change_after_2021_than_the_ratchet_fails(tmp_path):
    lin = _lineage(tmp_path, pack=PACK, bse=BSE)
    counts = _counts(lin)
    counts["symbol_changes"].pop("ISIN changed")
    counts["symbol_changes"][arb.NOT_JUDGED_AFTER] = al.RAW_NOT_JUDGED_AFTER
    assert al.check({"raw_summary.json": counts}, RAW_LIMITS) == []
    counts["symbol_changes"][arb.NOT_JUDGED_AFTER] = al.RAW_NOT_JUDGED_AFTER + 1
    assert al.check({"raw_summary.json": counts}, RAW_LIMITS) == [
        f"raw_summary.json: symbol_changes / {arb.NOT_JUDGED_AFTER}: "
        f"{al.RAW_NOT_JUDGED_AFTER + 1} > {al.RAW_NOT_JUDGED_AFTER} allowed"]
    # A placeholder holds nothing back: it has no price to join.
    counts["symbol_changes"][arb.NOT_JUDGED_AFTER] = al.RAW_NOT_JUDGED_AFTER
    counts["symbol_changes"][arb.NEVER_TRADED] = 500
    assert al.check({"raw_summary.json": counts}, RAW_LIMITS) == []


def test_the_limit_reads_the_audit_s_own_verdict_and_the_workflow_hands_it_bse_s_table():
    from pathlib import Path

    assert any(lim.path == ("symbol_changes", arb.NOT_JUDGED_AFTER) and lim.bound == al.RAW_NOT_JUDGED_AFTER
               for lim in RAW_LIMITS)
    wf = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "nse_long_prices.yml").read_text()
    call = wf[wf.index("python scripts/audit_raw_bars.py"):].split("\n          #")[0]
    assert "--bse bse/bse_daily.parquet" in call
    assert "--bse bse/bse_daily.parquet" in wf[:wf.index("python scripts/audit_raw_bars.py")]   # the build's


def test_the_cli_reads_bse_s_table_and_warns_when_it_is_missing(tmp_path, monkeypatch, capsys):
    seen = {}

    def lineage(symbols, **kw):
        seen.update(kw)
        return pd.DataFrame({"verdict": ["same ISIN"]})

    monkeypatch.setattr(arb, "isin_lineage", lineage)
    pack = PACK.assign(prev_close=PACK["close"], high=PACK["close"], low=PACK["close"], volume=10.0,
                       value=PACK["close"] * 10)
    pack.to_parquet(tmp_path / "pack.parquet")
    pd.DataFrame({"BSENEW": [1.0]}, index=pd.DatetimeIndex(["2025-03-10"])).to_parquet(tmp_path / "ours.parquet")
    pd.DataFrame({"symbol": ["BSENEW"], "ex_date": ["2025-01-01"], "purpose": ["AGM"]}).to_csv(
        tmp_path / "actions.csv", index=False)
    BSE.to_parquet(tmp_path / "bse.parquet")
    argv = ["--pack", str(tmp_path / "pack.parquet"), "--ours", str(tmp_path / "ours.parquet"),
            "--actions", str(tmp_path / "actions.csv"), "--out", str(tmp_path / "audit")]
    assert arb.main([*argv, "--bse", str(tmp_path / "bse.parquet")]) == 0
    # Only BSE's rows with an ISIN are read (its file from July 2024).
    assert len(seen["bse"]) == BSE["isin"].notna().sum() == len(BSE) - 1 and len(seen["pack"]) == len(pack)
    assert arb.main([*argv, "--bse", str(tmp_path / "nowhere.parquet")]) == 0
    assert seen["bse"] is None and "::warning::no BSE table" in capsys.readouterr().out
