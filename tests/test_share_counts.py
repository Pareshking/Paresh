"""Dated share counts and market caps (S335): nse_index_rebuild/shares/."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

HERE = Path(__file__).resolve().parents[1] / "nse_index_rebuild" / "shares"


def _load(name: str):
    """By path: another folder has a build.py too, and the first one imported would answer to the name."""
    spec = importlib.util.spec_from_file_location(f"shares_{name}", HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


build, market_cap, readings = _load("build"), _load("market_cap"), _load("readings")


def _series(rows, acts=()):
    o = pd.DataFrame(rows, columns=["date", "shares", "source"]).assign(date=lambda x: pd.to_datetime(x.date))
    a = pd.DataFrame(acts, columns=["ex_date", "price_factor"]).assign(ex_date=lambda x: pd.to_datetime(x.ex_date))
    out, _ = build.series(o, a if len(a) else None)
    return [(str(r["from"])[:10], round(r["shares"]), r["source"]) for r in out]


def test_a_bonus_multiplies_the_count_on_its_ex_date():
    got = _series([("2010-01-31", 100, "nse_capital"), ("2010-03-31", 200, "nse_capital")], [("2010-02-15", .5)])
    assert got == [("2010-01-31", 100, "nse_capital"), ("2010-02-15", 200, "split_or_bonus")]


def test_an_old_count_shown_after_the_ex_date_is_late_listing_not_a_change():
    got = _series([("2010-01-31", 100, "nse_capital"), ("2010-02-28", 100, "nse_capital"),
                   ("2010-03-31", 200, "nse_capital")], [("2010-02-15", .5)])
    assert [g[1] for g in got] == [100, 200]


def test_a_part_of_the_capital_shown_for_the_whole_is_dropped():
    # India Cements, March 2013 and 2014: 1,441 shares between two full counts
    got = _series([("2012-03-31", 307178657, "yearly_table"), ("2013-03-31", 1441, "yearly_table"),
                   ("2014-03-31", 1317, "yearly_table"), ("2015-03-31", 307178657, "yearly_table")])
    assert got == [("2012-03-31", 307178657, "yearly_table")]


@pytest.mark.parametrize("label, factor", [
    ("Fv Spl-Rs10tors2/Bon-12:1", 1 / 65), ("Spl Rs10 To Rs2 /Div-125%", .2), ("Fv Split Rs.10/- To Re.1/", .1),
    ("Bonus-1:1", .5), ("Agm/Div-7%/Fv Sp Rs10to 4purpose Revised", .4),
    ("special dividend Rs 75", None), ("Agm/Div Fin-15% + Spl-15%", None), ("Div 18%", None), ("Bonus debentures 1:1", None),
])
def test_nse_short_labels(label, factor):
    got = readings.share_factor(label)
    assert got is None if factor is None else got == pytest.approx(factor)


def test_market_cap_is_empty_where_the_date_of_a_large_change_is_not_known():
    c = pd.DataFrame({"ticker": ["A", "A", "B", "B"], "from": pd.to_datetime(["2001-03-31", "2003-03-31", "2001-03-31", "2003-03-31"]),
                      "shares": [100, 300, 100, 110], "not_before": pd.to_datetime(["2001-03-31", "2002-03-31"] * 2)})
    days = pd.DatetimeIndex(["2001-06-30", "2002-06-30", "2003-06-30"])
    got = market_cap.shares_on(days, ["A", "B", "C"], counts=c)
    assert got.A.tolist()[::2] == [100, 300] and np.isnan(got.A.iloc[1])
    assert got.B.tolist() == [100, 100, 110]          # a tenth: the old count stands until the new one is seen
    assert got.C.isna().all()


def test_a_new_listing_takes_the_count_after_its_issue():
    # TCS: 3.6 crore shares in March 2004, listed 25 Aug 2004 with 48 crore, next read in March 2005
    c = pd.DataFrame({"ticker": ["T", "T"], "from": pd.to_datetime(["2004-03-31", "2005-03-31"]), "shares": [36e6, 480e6],
                      "not_before": pd.to_datetime(["2004-03-31", "2004-03-31"])})
    days = pd.DatetimeIndex(["2004-08-25", "2004-12-31", "2005-06-30"])
    got = market_cap.shares_on(days, ["T"], first_trade={"T": days[0]}, counts=c)
    assert got["T"].tolist() == [480e6] * 3


def test_the_committed_counts_are_sound():
    c = pd.read_csv(HERE / "counts.csv", parse_dates=["from", "not_before"])
    assert (c.shares > 0).all() and (c.not_before <= c["from"]).all()
    assert not c.duplicated(["ticker", "from"]).any()
    assert set(c.source) <= {*build.SOURCES, "split_or_bonus"}
    # figures read from each source by eye, independent of the build
    def at(t, day):
        return c[(c.ticker == t) & (c["from"] <= day)].shares.iloc[-1]
    assert at("CARRIERAIR", "2002-06-30") == 23423639          # letter of offer, June 2002
    assert at("OTIS", "2001-06-30") == 12542088
    assert at("PUNJABTRAC", "2000-12-31") == 60755700


def test_every_company_document_figure_names_its_source():
    d = pd.read_csv(HERE / "company_documents.csv")
    assert set(d.source) == {"offer_document", "dated_report", "annual_report"}
    assert d[d.source == "dated_report"].document.str.startswith("https://").all()
    assert d[d.source == "offer_document"].document.str.startswith("https://www.sebi.gov.in/").all()


def test_a_split_after_the_last_count_is_applied():
    assert _series([("2000-03-31", 8_625_112, "yearly_table")], [("2001-02-07", 0.5)])[-1] == (
        "2001-02-07", 17_250_224, "split_or_bonus")


def test_a_misprinted_or_partial_year_is_left_out():
    """Vijaya Bank, 2004: 4,333.52 crore for 433.52. Raasi Cement: 0.83 for good after 16.54."""
    day = lambda y: pd.Timestamp(y, 3, 31)  # noqa: E731
    assert readings.whole({day(2003): 333.52, day(2004): 4333.52, day(2005): 433.52}) == [day(2003), day(2005)]
    assert readings.whole({day(1998): 16.54, day(1999): .83, day(2000): .83}) == [day(1998)]
    assert readings.whole({day(2000): 5.0, day(2001): 98.57}) == [day(2001)]


def test_a_table_is_not_set_aside_for_a_count_that_doubled_between_readings():
    """Agro Dutch, 2006: a report's count of 30 January, then a rights issue doubled it before the year end."""
    t = lambda *r: pd.DataFrame(r, columns=["ticker", "date", "shares"]).assign(date=lambda x: pd.to_datetime(x.date))  # noqa: E731
    table = t(("A", "2005-03-31", 100), ("A", "2006-03-31", 200), ("B", "2005-03-31", 7)).assign(source="yearly_table")
    seen = t(("A", "2006-01-30", 100), ("B", "2005-06-30", 100))
    assert set(readings.agreeing(table, seen).ticker) == {"A"}


def test_every_old_ticker_leads_to_a_count():
    old = pd.read_csv(HERE / "old_tickers.csv")
    held = set(pd.read_csv(HERE / "counts.csv").ticker)
    assert old.old.is_unique and set(old.today) <= held and not set(old.old) & held


def test_a_table_is_not_set_aside_for_a_count_more_than_200_days_away():
    """JSW Ispat Special's table ends in March 2018 and NSE's first count is of January 2019: that is no test of it."""
    g = pd.DataFrame({"ticker": ["A"], "date": ["2018-03-31"], "shares": [200.0], "source": ["yearly_table"]})
    nse = pd.DataFrame({"ticker": ["A"], "date": ["2019-01-31"], "shares": [469.0]})
    assert len(readings.agreeing(g, nse)) == 1


def test_a_dated_change_replaces_the_year_end_one():
    """HFCL: 78.8 million by its table until 31 March 2003, 148.0 million by its announcement of 28 March."""
    c = pd.DataFrame({"ticker": "H", "from": ["2001-03-31", "2003-03-31", "2004-03-31"], "shares": [79., 148., 150.],
                      "not_before": ["2001-03-31", "2002-03-31", "2003-03-31"], "source": "yearly_table"})
    d = pd.DataFrame({"ticker": "H", "from": ["2003-03-28", "2003-03-31"], "shares": [148., 148.],
                      "not_before": ["2003-03-27", None], "source": ["bse_announcement", "drop"]})
    got = build.dated(c, d)
    assert got["from"].tolist() == ["2001-03-31", "2003-03-28", "2004-03-31"]
    assert got.source.tolist() == ["yearly_table", "bse_announcement", "yearly_table"]


def test_the_dated_changes_are_in_the_committed_counts():
    c = pd.read_csv(HERE / "counts.csv").set_index(["ticker", "from"]).shares
    d = pd.read_csv(HERE / "dated_changes.csv")
    assert not d.duplicated(["ticker", "from", "source"]).any()
    assert set(d.source) <= {*build.SOURCES, "split_or_bonus", "drop"}
    put = d[d.source != "drop"]
    assert put.document.notna().all()
    held = c.reindex(pd.MultiIndex.from_frame(put[["ticker", "from"]]))
    assert (held.isna() | (held.to_numpy() == put.shares.to_numpy())).all() and held.isna().sum() <= 5
    assert c["PEL", "2004-12-27"] == 190016005 and c["CHOLAFIN", "2003-05-14"] == 25299033
    assert c["DCHL", "2007-03-13"] == 236943665 and ("DCHL", "2006-03-31") not in c.index     # F96: the yearly table was wrong


def test_the_doubtful_counts_are_those_of_the_companies_own_reports():
    """S331: falls and doubles no document explained, each now read in the company's annual report."""
    c = pd.read_csv(HERE / "counts.csv", parse_dates=["from", "not_before"])

    def at(t, day):
        return c[(c.ticker == t) & (c["from"] <= day)].shares.iloc[-1]
    assert at("SKUMARSYNF", "2008-04-16") == 215348578 and at("SKUMARSYNF", "2008-09-30") == 223391438
    assert at("SKUMARSYNF", "2009-04-01") == at("SKUMARSYNF", "2010-01-05") == 236513838     # NSE's file of January counted the listed shares only
    assert at("UTTAMSTL", "2008-03-31") == at("UTTAMSTL", "2009-03-31") == 113973443         # a notice's total of listed shares had cut it to 109,337,360
    assert at("LGBBROSLTD", "2007-11-09") == 84139034 and at("LGBBROSLTD", "2007-11-12") == 78481034     # its own shares, cancelled by court order
    assert at("MROTEK", "2007-10-17") == 18985974 and at("MROTEK", "2010-02-24") == 18684602             # two rounds bought back
    assert at("SMARTLINK", "2001-04-11") * 5 == at("SMARTLINK", "2002-03-04") == 30004850                # the public issue was left out for a year
    assert at("JKLAKSHMI", "2006-03-31") == 49756162 and at("DCHL", "2010-01-05") == 242222784 and at("SAKHTISUG", "2009-12-31") == 34833635


def test_a_split_multiplies_the_shares_in_issue_that_day():
    """Counts the review of 27 December found wrong: lots allotted before the split left out, or cancelled shares left in."""
    c = pd.read_csv(HERE / "counts.csv").set_index(["ticker", "from"]).shares
    assert c["REIAGROLTD", "2009-02-05"] == 289030370       # not 481,717,300: the demerger had cut it to three fifths
    assert c["GVKPIL", "2008-02-08"] == 1405848900          # not 236,444,450: two issues of 2007 were missing
    assert c["ANANTRAJ", "2007-10-08"] == 239631225 and c["JPASSOCIAT", "2007-12-17"] == 1159415995
    assert c["RPOWER", "2008-02-01"] == 2260000000 and c["RPOWER", "2008-05-30"] == 2396800000   # not 80,000, from the count of 2005
    assert c["PHOENIXLTD", "2008-02-13"] == 135678780 and c["NDL", "2007-01-18"] == 303660376
    assert c["ALOKINDS", "2009-05-05"] == 441694899         # 164,003,131 rights shares were part paid until their last call


def test_a_share_already_trading_when_the_table_starts_is_not_a_new_listing():
    days = pd.date_range("2004-08-25", "2005-06-30", freq="B")
    closes = pd.DataFrame({"OLD": 10., "NEW": np.where(days >= "2004-11-01", 10., np.nan)}, index=days)
    c = pd.DataFrame([(t, a, n, b) for t in closes for a, n, b in [("2004-03-31", 1e7, "2004-03-31"), ("2005-03-31", 5e7, "2004-03-31")]],
                     columns=["ticker", "from", "shares", "not_before"])
    c["from"], c["not_before"] = pd.to_datetime(c["from"]), pd.to_datetime(c.not_before)
    got = market_cap.market_caps(closes, counts=c)
    assert got.OLD[:"2005-03-30"].isna().all() and (got.OLD["2005-03-31":] == 50).all()
    assert (got.NEW["2004-11-01":] == 50).all()


def test_a_change_read_after_a_split_is_not_dated_from_the_split():
    """Gammon India: shares issued in late 2004, split in March 2005, read again later."""
    o = pd.DataFrame([("2004-03-31", 100, "yearly_table"), ("2005-06-30", 600, "bse_announcement")],
                     columns=["date", "shares", "source"]).assign(date=lambda d: pd.to_datetime(d.date))
    acts = pd.DataFrame({"ex_date": [pd.Timestamp("2005-03-10")], "price_factor": [.2]})
    out, _ = build.series(o, acts)
    assert [(str(r["from"])[:10], r["shares"], str(r["not_before"])[:10]) for r in out][1:] == [
        ("2005-03-10", 500, "2005-03-10"), ("2005-06-30", 600, "2004-03-31")]
