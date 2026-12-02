"""The ISIN-lineage check judges symbol changes after isin_history.csv ends (S264 C10-015).

isin_history.csv covers 22 Jun 2011 - 4 Jun 2021, so a change after it read "no ISIN
history", which no limit read: RAW_ISIN_CHANGED (a different company) could not fail for
it. The new symbol's ISIN after 2021 is today's, from equity_l.csv, as bse_fill.nse_isins
takes it. The "no ISIN history" count up to 2021 is a limit of its own; a change after it
that neither list judges is reported under its own verdict and holds nothing back.
"""
from __future__ import annotations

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
"""
CHANGES = """NAME OF THE COMPANY,OLD SYMBOL,NEW SYMBOL,EFFECTIVE DATE
 In span,INSPAN,INSPANNEW,05-MAR-2015
 In span with no row after,GONEOLD,GONENEW,15-JAN-2014
 Another company after 2021,OTHERCO,OTHERNEW,10-MAY-2023
 A face-value change since,SPLITCO,SPLITNEW,01-FEB-2024
 A pure rename after 2021,PURE,PURENEW,01-AUG-2022
 Not listed today,DELISTED,DELISTNEW,01-SEP-2022
 Before 2011,OLD2009,NEW2009,01-JUL-2009
"""
EQUITY = """SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT, ISIN NUMBER, FACE VALUE
INSPANNEW,In span,EQ,01-JAN-2000,10,1,INE111A01011,10
GONENEW,In span with no row after,EQ,01-JAN-2000,10,1,INE555E01023,10
OTHERNEW,Another company after 2021,EQ,10-MAY-2023,10,1,INE999Z01019,10
SPLITNEW,A face-value change since,EQ,01-JAN-2000,2,1,INE333C01021,2
PURENEW,A pure rename after 2021,EQ,01-JAN-2000,10,1,INE444D01014,10
NEW2009,Before 2011,EQ,01-JAN-2000,10,1,INE777G01017,10
"""
SYMBOLS = {"INSPANNEW", "GONENEW", "OTHERNEW", "SPLITNEW", "PURENEW", "DELISTNEW", "NEW2009"}


def _lineage(tmp_path):
    for name, text in (("isin_history.csv", HISTORY), ("symbolchange.csv", CHANGES), ("equity_l.csv", EQUITY)):
        (tmp_path / name).write_text(text, encoding="utf-8")
    out = arb.isin_lineage(SYMBOLS, changes=tmp_path / "symbolchange.csv", isins=tmp_path / "isin_history.csv",
                           equity=tmp_path / "equity_l.csv")
    return out.set_index("new")


def test_a_change_after_the_isin_history_is_judged_on_todays_isin(tmp_path):
    lin = _lineage(tmp_path)
    verdict = lin["verdict"].to_dict()
    assert verdict == {
        "INSPANNEW": "same ISIN",
        "GONENEW": "no ISIN history",           # inside the span: today's ISIN is not used
        "OTHERNEW": "ISIN changed",             # another issuer: a different company
        "SPLITNEW": "same issuer, another ISIN today",
        "PURENEW": "same ISIN",
        "DELISTNEW": arb.NOT_JUDGED_AFTER,      # the new symbol is not listed today
        "NEW2009": "no ISIN history",           # before isin_history begins
    }
    assert lin.loc["OTHERNEW", "isin_after"] == "INE999Z01019"
    assert lin.loc["OTHERNEW", "isin_after_from"] == "equity_l (today)"
    assert lin.loc["INSPANNEW", "isin_after_from"] == "isin_history"


def test_another_company_after_2021_now_breaks_the_isin_limit(tmp_path):
    lin = _lineage(tmp_path)
    raw = {"bar_exceptions": {}, "calendar": {}, "symbol_changes": lin["verdict"].value_counts().to_dict()}
    limits = [lim for lim in al.LONG_LIMITS if lim.file == "raw_summary.json"]
    assert al.check({"raw_summary.json": raw}, limits) == [
        "raw_summary.json: symbol_changes / ISIN changed: 1 > 0 allowed"]


def test_an_unjudged_change_after_2021_is_reported_but_holds_nothing_back(tmp_path):
    lin = _lineage(tmp_path)
    counts = lin["verdict"].value_counts().to_dict()
    counts.pop("ISIN changed")
    counts[arb.NOT_JUDGED_AFTER] = 500
    raw = {"bar_exceptions": {}, "calendar": {}, "symbol_changes": counts}
    limits = [lim for lim in al.LONG_LIMITS if lim.file == "raw_summary.json"]
    assert al.check({"raw_summary.json": raw}, limits) == []
