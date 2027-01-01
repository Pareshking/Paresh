"""S415, the stock page: what the audit of 1 January 2027 found, each mended for all shares. The share it was seen on is named beside each."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits
from src.newlook.figures import stock
from src.newlook.lib import stock_words
from tests.test_s388_stock import said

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
