"""S415, the stock page: what the audit of 1 January 2027 found, each mended for all shares. The share it was seen on is named beside each."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits
from src.newlook.figures import stock
from src.newlook.lib import stock_words
from tests.test_s388_stock import said
from tests.test_s404_stock_page import ENDS, page, quarter, share

ROOT = Path(__file__).resolve().parents[1]
T = pd.Timestamp
DAY = T("2027-01-01")
DAYS = pd.DatetimeIndex([d for d in pd.bdate_range("2026-12-01", "2027-01-01") if d != T("2026-12-25")])


# ── a close at a price limit (B34, A064, A081) ────────────────────────────────

@pytest.mark.parametrize(("before", "close", "band", "side"), [
    (216.80, 205.96, 5, "L"), (49.48, 50.46, 2, "H"), (403.05, 322.45, 20, "L"), (1028.4, 1079.8, 5, "H"),      # Ratnaveer, Reliance Infrastructure, Aonesteels, ESDS
    (216.80, 206.50, 5, ""), (216.80, 205.96, None, ""), (.5, .53, 5, "")])
def test_a_close_at_its_limit_is_known_from_the_limit_named_the_evening_before(before, close, band, side):
    assert price_limits.by_close(before, close, band) == side


def limits(events: list[tuple], as_of: str, known: bool = False, band: int | None = 5) -> NS:
    e = pd.DataFrame(events, columns=["date", "side", "all_day"]).assign(date=lambda x: pd.to_datetime(x["date"]))
    on = lambda code, d: next(((r.side, bool(r.all_day)) for r in e.itertuples() if r.date == d), None)  # noqa: E731
    return NS(known=known, as_of=T(as_of), shares={"AAA": {"band": band}}, of=lambda code: e, on=on)


def at(events, close: float, **k) -> dict:
    p = pd.Series(100.0, index=DAYS)
    p.iloc[-1] = close
    return stock._at_limit(NS(limits=limits(events, k.pop("as_of", "2026-12-31"), **k), all=NS(day=DAY, sessions=DAYS)), "AAA", p)


FALL = [("2026-12-01", "L", 1), *((d, "L", int(d > "2026-12-22")) for d in ("2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"))]


def test_the_days_at_a_limit_of_the_last_ten_sessions():
    x = at(FALL, 95.0)
    assert [d for d, _ in x["L"]] == ["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01"] and x["now"] == "L" and x["run"]["L"] and x["of"] == 10
    assert at(FALL, 97.0)["now"] == "" and len(at(FALL, 97.0)["L"]) == 7
    assert at(FALL, 95.0, as_of="2026-12-29")["now"] is None                     # the limits of another evening say nothing of the day
    assert at([("2027-01-01", "H", 1)], 105.0, known=True, as_of="2027-01-01") == {"L": [], "H": [["2027-01-01", 1]], "of": 10, "run": {"L": False, "H": False}, "now": "H"}


def test_a_share_at_its_lowest_allowed_price_is_not_told_as_one_that_can_be_sold():
    """Ratnaveer: "It can be sold: 52 Cr is traded on a usual day", after eight days at its lowest allowed price."""
    w, _ = said(d__use=[52.0, 28.0], day="2027-01-01", price__last="2027-01-01", price__move=-5.0, at_limit=at(FALL, 95.0), no_limits=True)
    assert w["h1"].endswith("<span>\u22125.0%, the most it may fall in a day.</span>")
    assert w["h12"] == "Not on every day: \u20b952\u00a0Cr is traded on a usual day, a year ago 28." and "On 8 of its last 10 trading days it closed at its lowest allowed price." in w["l5"]
    assert "<b>On each of its 8 trading days from 22 December to 1 January it closed at its lowest allowed price, on six of them at one price all day.</b> Who wanted to sell may have found no buyer." in w["s12"]
    assert "Not here yet" not in w["s12"]


def test_nothing_is_promised_while_the_limits_of_the_day_are_not_known():
    w, _ = said(d__use=[52.0, 28.0], at_limit=at([], 100.0, as_of="2026-12-24"), no_limits=True)
    assert w["h12"] == "\u20b952\u00a0Cr is traded on a usual day, a year ago 28." and "Not here yet" in w["s12"]
    w, _ = said(d__use=[52.0, 28.0], at_limit=at([], 100.0), no_limits=True)
    assert w["h12"].startswith("It can be sold: ") and "Not here yet" not in w["s12"]


def test_at_the_highest_allowed_price_the_buyer_is_warned():
    w, _ = said(at_limit=at([("2026-12-18", "H", 0), ("2026-12-30", "H", 0)], 105.0), price__move=5.0)
    assert "the most it may rise in a day" in w["h1"] and "<b>On 18 and 30 December and 1 January it closed at its highest allowed price.</b> Who wanted to buy may have found no seller." in w["s12"]
    assert stock_words._at_limit({"H": [["2026-12-17", 1], ["2026-12-18", 1], ["2026-12-21", 1]], "run": {"H": True}}, "H").startswith(" <b>On each of its 3 trading days from 17 to 21 December it closed at its highest allowed price, at one price all day.</b>")


# ── the day a result became known (B24) ───────────────────────────────────────

def test_a_notice_of_a_call_on_results_is_not_the_day_of_the_results():
    """ICICI Bank: "Reported 12 October 2026" was the notice of a call; the results came on Saturday the 17th."""
    from src.loaders import results_told
    q, d = T("2026-09-30"), lambda *a: pd.DatetimeIndex(a)
    t = pd.DataFrame({"symbol": ["BANK", "HEG", "FAIR", "LATE", "BARE"], "quarter": q, "told": [T("2026-10-12 18:08"), T("2026-10-30 18:47"), T("2026-10-20 16:00"), T("2026-10-20 16:00"), T("2026-10-20 16:00")]})
    met = {"BANK": d("2026-10-17"), "HEG": d("2026-11-03"), "FAIR": d("2026-10-20"), "LATE": d("2026-12-20"), "BARE": d("2026-11-10"), "ELSE": d("2026-01-02")}
    filed = pd.DataFrame({"symbol": ["BANK", "HEG", "FAIR", "LATE"], "quarter_end": q, "filed": ["2026-10-17 17:28", "2027-01-01 19:39", "2026-11-09 10:00", "2027-01-01 10:00"]})
    x = results_told.by_meeting(t, met, filed).set_index("symbol")
    assert x.at["BANK", "told"] == T("2026-10-17 17:28") and x.at["BANK", "hour"]
    assert x.at["HEG", "told"] == T("2026-11-03") and not x.at["HEG", "hour"]           # its day is known, its hour is not: no bar for it
    assert (x.loc[["FAIR", "LATE", "BARE"], "told"] == T("2026-10-20 16:00")).all()     # a meeting of that day; none within the lawful time; no data file
    assert results_told.by_meeting(t, {}, filed)["hour"].all()
    said_ = pd.DataFrame({"symbol": ["BANK", "BANK"], "at": [T("2026-10-12 18:08"), T("2026-10-17 15:21")], "type": ["Updates", "Updates"], "text": ["Call with media on financial results", "has submitted the unaudited financial results for the quarter ended September 30, 2026"]})
    assert results_told.told(said_)["at"].tolist() == [T("2026-10-17 15:21")]


# ── the year with a large dividend (B21) ──────────────────────────────────────

@pytest.mark.parametrize(("taken", "then"), [(False, 959.15), (True, 959.15 * .8795)])
def test_the_year_of_a_share_that_paid_a_large_dividend_is_told_with_it(taken, then):
    """Expleo Solutions, 110 rupees on 959.15: "Down 20% in a year" and not a word of the dividend, for it stands in the list of what is taken out of our prices, and was not."""
    from src.newlook.lib import paid
    p = pd.Series([then, 762.95], index=[T("2026-01-01"), DAY])
    c = pd.DataFrame({"date": [T("2026-07-31")], "kind": "dividend", "factor": .8795, "status": "ok"})
    y = paid.year("EXPLEOSOL", pd.DataFrame({"date": [T("2026-07-31")], "rupees": 110.0, "odd": False}), p, c, pd.Series({T("2026-01-01"): 959.15}), DAY, False)
    assert y[0] == 110 and y[1] == pytest.approx(-9.0, abs=.05) and y[2] == pytest.approx(-20.5, abs=.05) and y[3] == ""
    w, _ = said(pay={"year": [110.0, -9.0, -20.5, "", 0]}, d__per=[[12, "2026-01-01", -20.5, -.9]])
    assert w["s1"].endswith("With \u20b9110 of dividends the year is about \u22129.0%.") and w["l1"].endswith("With its dividends the year is about \u22129.0%.")


# ── one growth of a share (B33, A034) ─────────────────────────────────────────

def test_the_screener_and_the_stock_page_count_one_growth_of_a_share():
    """Info Edge, September 2026: 5% less on its page, 16.6% more on the Screener, which took the outside owners' larger part for new shares."""
    from src.newlook.lib import price_to_profit, profits, shares
    from tests.test_s404_stock_figures import inputs
    ends, n = pd.date_range("2025-03-31", "2026-09-30", freq="QE"), 7
    net, own = [347.5] * 6 + [649.8], [316.4] * 6 + [479.7]
    q = pd.DataFrame({"symbol": "AAA", "quarter_end": ends, "fetched": DAY, "basis": "consolidated", "sales_label": "Sales", "sales": 1000.0, "operating_profit": 300.0, "pbt": [460.0] * 6 + [860.0], "other_income": [200.0] * 6 + [500.0],
                      "tax_pct": 25.0, "net_profit": net, "eps": [v / 64.8 for v in own]})
    for c, v in {"sales": 1000.0, "other": q["other_income"], "once": 0.0, "assoc": 0.0, "regul": 0.0, "gone": 0.0, "pbt": q["pbt"], "tax": q["pbt"] * .25, "net": net, "owners": own}.items():
        q[f"f_{c}"] = v
    for c in ("lent", "held", "interest", "dividend", "paper"):
        q[f"f_{c}"] = float("nan")
    x = inputs(q, 64.8, counts={"AAA": [(T("2020-03-31"), 64.8)]})
    page = stock.quarters_of(NS(quarters=q, inputs=x), "AAA")[0]
    b = shares.earned(["AAA"], q, ends[-1], x, set())["AAA"]
    assert len(page) == n and b["share"] == pytest.approx((page[-1]["ex"] / page[2]["ex"] - 1) * 100, abs=.06)
    assert b["share"] < 0 < (profits.without_other_income(q).iloc[-1] / profits.without_other_income(q).iloc[2] * (347.5 / 316.4) / (649.8 / 479.7) - 1) * 100      # the old way
    assert price_to_profit.growth_of({1: (1.0, None), 2: (3.0, 2.0)}, 2, 1) == (1.0, 3.0) and price_to_profit.growth_of({1: (1.0, 4.0), 2: (3.0, 2.0)}, 2, 1) == (4.0, 2.0)


def test_the_twin_a_year_before_is_found_where_a_quarter_between_is_missing():
    """Usha Martin: its quarter of a year before has no filing, and one between them is missing: 11% more on its page, 18% on the Screener."""
    rows = [{"e": e, "odd": False, "x": 1, **({"told": 1, "alt": {"x": 2}} if e >= "2025-12" else {})} for e in ("2025-06-30", "2025-09-30", "2026-03-31", "2026-06-30", "2026-09-30")]
    assert ["alt" in r for r in stock.as_filed(rows)] == [False, False, True, True, True]


# ── what the company filed since our last quarter of it (B25, A002, A028, A065, B101) ─────────────

def parts(*rows) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["symbol", "quarter_end", "group", "filed", "sales", "net"]).assign(quarter_end=lambda t: pd.to_datetime(t["quarter_end"]))


JAI = parts(("AAA", "2025-09-30", True, "2025-11-14 18:27", 1353.35, 26.48), ("AAA", "2026-06-30", False, "2026-08-14 16:03", 1682.59, 85.23), ("AAA", "2026-09-30", False, "2026-11-05 15:46", 1652.12, 77.22),
            ("BBB", "2025-09-30", True, "2025-11-04 12:00", 310.0, 24.0), ("BBB", "2026-09-30", True, "2026-11-05 12:00", 338.0, -23.0))


def test_the_newest_quarter_the_company_filed_is_found_where_ours_end_before_it():
    g = NS(filed=JAI)
    x = stock.newest_filed(g, {"AAA"}, T("2025-09-30"))
    assert (x["e"], x["at"], x["net"], x["net0"], x["then"], x["group"]) == ("2026-09-30", "2026-11-05", 77.22, 26.48, "the whole group", False)
    assert stock.newest_filed(g, {"AAA"}, T("2026-09-30")) is None and stock.newest_filed(g, {"CCC"}, T("2026-06-30")) is None and stock.newest_filed(NS(filed=None), {"AAA"}, T("2025-09-30")) is None
    assert stock.newest_filed(g, {"BBB"}, T("2026-06-30"))["then"] is None


def test_an_older_quarter_is_told_with_its_year_and_the_newer_one_as_filed():
    """Jai Balaji: "Profit a share, July to September: 87% less", of 2025, while July to September 2026 was filed on 5 November."""
    x = stock.newest_filed(NS(filed=JAI), {"AAA"}, T("2025-09-30"))
    w, _ = said(later=["2026-09-30", "2026-11-05"], filed=x)
    assert w["older"] and w["s6x"].startswith("<b>Newer results are filed.</b> July to September 2026: a profit of \u20b977\u00a0Cr after \u20b926\u00a0Cr a year before, of the whole group then. As filed, for the company alone, on sales of")
    assert w["l2x"].startswith("Newer results are filed. July to September 2026: a profit of") and w["when"][0][1].endswith("; of its figures we have profit and sales alone")
    assert "older" in said()[0] and not said()[0]["older"] and "l2x" not in said()[0]
    w, _ = said(later=["2026-12-31", "2027-01-13"])
    assert "We do not have them: all here counts to September 2026." in w["s6x"] and w["when"][0][1].endswith("; we do not have its figures")
    w, _ = said(later=["2026-12-31", "2027-01-13"], earn__lender=True)
    assert w["h6"].startswith("July to September 2026: profit for each share") and "Newer results are filed" in w["l2"] and "l2x" not in w


def test_a_company_without_quarters_here_is_told_by_its_newest_filing():
    """TCI Express: "No quarters here", while its filing of July to September 2026 is at hand; Eimco Elecon: no word of the day named for its next one."""
    x = stock.newest_filed(NS(filed=JAI), {"BBB"}, T("2026-06-22"))
    w, _ = said(d__q=[], d__y=[{"e": "Mar 2026"}], later=["2026-09-30", "2026-11-05"], filed=x, next_result="2027-01-12", earn=None, hundred=None)
    assert w["k2"] == "A loss of \u20b923\u00a0Cr in the last quarter" and w["h6"] == "July to September 2026: a loss of \u20b923\u00a0Cr after a profit of \u20b924\u00a0Cr a year before."
    assert w["when"] == [["Reported", "5 November, the quarter to September 2026; of its figures we have profit and sales alone"], ["Next result", "12 January, announced"]]
    assert said(d__q=[], d__y=[{"e": "Mar 2026"}], earn=None, hundred=None)[0]["k2"] == "No quarters here"


# ── a quarter with an odd tax (B22), a profit that is not from the sales (A031) ───────────────────

def test_the_page_says_that_it_counts_the_usual_tax_for_an_odd_one():
    """Patanjali keeps 2 of each 100 by our count and 4 as filed: in two quarters the tax came back, and 25 of 100 was counted without a word."""
    q = [{"e": e, "eps": 2.0, "ex": 1.0, "asfiled": odd} for e, odd in (("2025-12-31", True), ("2026-03-31", True), ("2026-06-30", False), ("2026-09-30", False))]
    w, _ = said(d__q=q, hundred=[[92.0, 4.0, 1.7, 2.3], 1.9, 44300])
    assert w["taxed"] == "In two of these four quarters its tax was under 0 or over 60 of 100; we count 25 of 100 there. As filed, with other income, it keeps \u20b94 of each \u20b9100." and w["k2"] == "Keeps \u20b92 of each \u20b9100 it sells"
    assert "taxed" not in said()[0]


def test_an_odd_tax_is_not_called_interest_and_investments():
    from src.newlook.lib import shares
    ends = list(pd.to_datetime(["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]))
    z = pd.DataFrame({"tax_pct": [25.0, 25.0, 25.0, 70.0], "w_rate": [-.8, .25, .3, float("nan")], "told": [True, True, True, False]}, index=ends)
    assert shares.odd_taxes(z, ends) == 2 and shares.odd_taxes(z.drop(columns=["w_rate", "told"]), ends) == 1 and shares.odd_taxes(z.iloc[1:3], ends) == 0


def test_what_is_kept_is_not_said_to_come_from_the_sales_where_they_lost():
    """Reliance Infrastructure: "Keeps 11 of each 100 it sells" above "Its business did not earn its interest"."""
    w, _ = said(hundred=[[102.061, -14.312, 1.675, 10.577], 4.663, 21596])
    assert w["k2"] == "A profit, but not from its sales" and w["h2"].endswith("but not from what it sells: its running costs alone took \u20b9102.")
    assert said()[0]["k2"] == "Keeps \u20b915 of each \u20b9100 it sells"


# ── the price: the first close we have, a part split off, the day of listing (B23, B26, B28, B29) ─

def test_a_high_since_our_prices_begin_lately_is_called_that():
    """Automobile Corporation of Goa: 27% below its highest close, of prices from November 2025 on; in August 2024 it stood twice as high."""
    far = {"price__top": [3000.0, "2026-07-15"], "price__hi": [3000.0, "2026-07-15"], "price__first": "2026-07-01", "whole_life": False}
    w, _ = said(price__ever="2025-11", **far)
    assert w["l1"].endswith("It stands 26% below its highest close since November 2025.") and w["h1a"] == "26% below its highest close since November 2025."
    assert said(price__ever="2008-01", **far)[0]["l1"].endswith("below its highest close.")


@pytest.mark.parametrize(("left", "says"), [
    ("2026-08-01", "neither the change of the year nor the distance from that high is exact."), ("2026-03-02", "the change of the year is not exact."), ("2025-04-07", None), ("2024-01-01", None)])
def test_a_part_split_off_is_said_beside_the_figures_it_bends(left, says):
    w, _ = said(price__top=[3000.0, "2026-07-15"], price__hi=[3000.0, "2026-07-15"], price__first="2026-07-01", parted=[T(left)])
    assert (f"Older prices are lowered for that by our own measure, so {says}" in w["s1"]) if says else "company of its own" not in w["s1"]
    w, _ = said(price__top=[3000.0, "2025-02-14"], price__first="2025-01-15", parted=[T("2025-04-07")])
    assert "in April 2025. Older prices are lowered for that by our own measure, so the distance from that high is not exact." in w["s1"]          # Siemens


def test_a_listed_share_on_none_of_our_lists_is_counted_at_its_own_price():
    from dataclasses import MISSING, fields

    from src.newlook.lib.price_to_profit import Inputs
    made = lambda c, **k: c(**{f.name: None for f in fields(c) if f.default is MISSING and f.default_factory is MISSING and f.name not in k}, **k)  # noqa: E731
    g = made(stock.Ground, all=NS(day=DAY), inputs=made(Inputs, day=DAY, price=pd.Series({"AAA": 100.0}), sector=pd.DataFrame()))
    p = pd.Series([210.0, 214.61], index=DAYS[-2:])
    assert stock.priced(g, "GLY", p).inputs.price.to_dict() == {"AAA": 100.0, "GLY": 214.61} and "GLY" not in g.inputs.price
    assert stock.priced(g, "AAA", p) is g and stock.priced(g, "GLY", p.iloc[:1]) is g


def test_the_day_of_listing_is_the_exchanges_where_our_closes_begin_later(monkeypatch):
    monkeypatch.setattr(stock, "changed", lambda g, s: [])
    p = pd.Series(9.22, index=pd.bdate_range("2025-09-05", "2026-12-31"))
    ask = lambda first: stock.notes_of(None, "AHCL", {"was": None}, p, True, T(first))[0]  # noqa: E731
    assert ask("2025-09-03") == ["2025-09-05", "3 September 2025", "Listed. The first close we have is of 5 September, \u20b99.22 in today\u2019s shares."]
    assert ask("2025-09-05") == ["2025-09-05", "5 September 2025", "Listed, first close \u20b99.22 in today\u2019s shares."]


# ── the rule (A001, A014), the owners (A016, B32), a young share (B31) ────────────────────────────

def test_a_purchase_of_before_the_record_is_not_told_as_one_made_then():
    """Laurus: "has held it since 1 June 2026, from 1,388: +95%", of a record that is live since October 2026."""
    w, _ = said(list__since="2026-06-01", list__afterwards=True)
    assert "</b>, from \u20b91,542: +45%, bought in a month that was worked out afterwards. " in w["rule"] and "afterwards" not in said()[0]["rule"]


def test_the_room_to_the_line_is_not_told_as_the_most_that_can_be_lost():
    js = (ROOT / "static" / "newlook" / "pages" / "stock" / "page.js").read_text(encoding="utf-8")
    assert "looked at monthly" not in js and "it can fall much further before it is sold; there is no stop-loss." in js


def owned(part: float, was: float, many: list[float], kind: str, name: str) -> dict:
    each = [{"on": T("2025-12-31"), "of": [was, 10.0, 10.0, 80 - was], "government": None, "holders": 9}, {"on": T("2026-12-31"), "of": [part, 10.0, 10.0, 80 - part], "government": None, "holders": 9}]
    return said(company={"owners": {"now": each[1], "was": each[0], "year": True, "each": each}, "loans": None, "money": None, "earned": None, "years": [], "lend_now": None, "holding": False, "took": None}, many=many, whose={"kind": kind, "name": name, "part": part, "all": part})[0]


def test_the_change_of_a_year_is_told_of_the_main_owners_and_not_of_the_one_of_today():
    """JSW Paints bought JSW Dulux in December 2025: the shares of a year ago were Akzo Nobel's, and it does not hold "fewer than a year ago"."""
    w = owned(61.2, 70.0, [45.0, 45.0], "parent", "JSW Paints")
    assert w["h11"] == "Its main owners hold fewer shares than a year ago." and w["s11"].startswith("Today that is its parent company, JSW Paints. 27.54 crore shares, a year ago 31.50")
    assert owned(75.0, 71.0, [45.0, 45.0], "parent", "Waverise")["h11"] == "Its main owners hold more shares than a year ago."
    assert owned(71.0, 75.0, [45.0, 45.0], "government", "India")["h11"] == "The Government of India holds fewer shares than a year ago."


def test_the_count_of_a_listing_has_its_own_day():
    from src.newlook.lib import company
    rows = company.counts({"each": [{"on": T("2026-09-30"), "of": [50.0, 10.0, 10.0, 30.0], "holders": 9}, {"on": T("2026-12-14"), "of": [50.0, 10.0, 10.0, 30.0], "holders": 9}]}, None)
    assert len(rows[0]) == 11 and rows[1][11] == "2026-12-14"
    q = [quarter(e, 2.0) for e in ENDS]
    assert page(share(q, own=rows, counted=True), "owners();return [0,1].map(i=>PIC['c-own'].tip(i).h)") == ["End of Sep 2026, crore shares", "14\u00a0Dec\u00a02026, crore shares"]


def test_a_share_with_fewer_than_twenty_sessions_is_not_told_of_twenty():
    """Gujarat Victory, with 14 closes: "The middle of the last 20 sessions."."""
    assert said(price__sessions=14, new=True, d__use=[10.0, None])[0]["s12"].startswith("The middle of its 14 sessions so far.")
    assert said(d__use=[10.0, None])[0]["s12"].startswith("The middle of the last 20 sessions.")
    px = [[i, 100.0, None, None, None, 5.0] for i in range(14)]
    figures = share([quarter(e, 2.0) for e in ENDS], px=px, d0="2026-12-10", tr=[["2026-12", 5.0]])
    figures["W"]["AAA"]["fresh"] = True
    assert "the last bar is its 14 sessions to" in page(figures, "traded();return PIC['c-tr'].how")


# ── pictures and sentences made on the page (B30, A010, B98) ──────────────────────────────────────

def test_a_loss_of_the_group_beside_a_profit_of_its_owners_is_told_as_both():
    """Greaves Cotton: the group lost 16 crore in four quarters, its owners earned 3.39 a share, and the page said "made a loss" under four bars above nought."""
    q = [quarter(e, 2.0) for e in ENDS[:-1]] + [quarter(ENDS[-1], .5, net=-90.0)]
    assert page(share(q), "return oiWords()").endswith("Together the last four quarters made a loss for the whole group, and for its owners a profit of \u20b96.50 a share, as filed: others own a part of its companies.")
    assert page(share([quarter(e, -2.0) for e in ENDS]), "return oiWords()").endswith("Together the last four quarters made a loss.")


def test_the_count_of_the_screener_is_told_where_the_pages_do_not_fit():
    """Eternal: none of eight on the Screener, "One of the two quarters that can be compared beat the year before" here."""
    def told(q8, bad=0):
        f = share([quarter(e, 1.0 + i / 10, asfiled=i >= len(ENDS) - bad) for i, e in enumerate(ENDS)])
        f["W"]["AAA"]["q8"] = q8
        return page(f, "return beatElse()")
    assert told(3).startswith("The Screener says 3 of the last eight") and told(0).startswith("The Screener says none of the last eight") and told(6, 4) and not told(7) and not told(None)


def test_a_young_share_has_the_marks_and_the_line_of_the_ninetieth_place():
    week = [[f"2026-12-{d:02d}", v, 200, ""] for d, v in ((4, 30), (11, 50), (18, 84))]
    got = page(share([quarter(e, 2.0) for e in ENDS], week=week), "place();return seen('c-place',1200)")
    words = {t["t"]: t["y"] for t in got["texts"] if t.get("class") != "bg"}
    assert {"1st", "10th", "20th", "50th", "90th", "keeps down to here"} <= set(words) and words["50th"] < next(t["y"] for t in got["texts"] if t["t"] == "84th") < words["90th"] + 1
