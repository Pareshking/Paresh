"""S359: what the stock page says of a company's money, loans and owners. Each rule of docs/archive/S359_COMPANIES/rules.md with its opposite, on
companies that do not exist."""
from __future__ import annotations

from types import SimpleNamespace

import pandas as pd
import pytest

from src.loaders import screener_company as reader
from src.newlook.lib import company
from tests.test_s388_stock import said

DAY = pd.Timestamp("2026-12-31")
MARCH = ["2022-03-31", "2023-03-31", "2024-03-31", "2025-03-31", "2026-03-31"]


def year(end: str, came=100.0, spent=40.0, brought=-30.0, **k) -> dict:
    return {"symbol": "AAA", "part": "accounts", "period_end": end, "months": 12, "basis": "consolidated", "sales": 1000, "other_income": 5, "interest": 4, "pbt": 96, "tax_pct": 25, "net_profit": 72,
            "eps": 1.0, "equity": 10, "reserves": 700, "borrowings": 200, "cash_operating": came, "cash_free": None if spent is None else came - spent, "cash_financing": brought, "roce_pct": 17, "read": "2027-01-09"} | k


def half(borrowings=150, **k) -> dict:
    return {"symbol": "AAA", "part": "accounts", "period_end": "2026-09-30", "basis": "consolidated", "borrowings": borrowings, "investments": 50, "read": "2027-01-09"} | k


def twelve(interest=10.0, pbt=90.0, other=5.0) -> dict:
    return {"symbol": "AAA", "part": "twelve_months", "period_end": "2026-09-30", "months": 12, "basis": "consolidated", "interest": interest, "pbt": pbt, "other_income": other, "read": "2027-01-09"}


def holds(end: str, founders=50.0, foreign=10.0, funds=5.0, **k) -> dict:
    return {"symbol": "AAA", "part": "owners", "period_end": end, "founders": founders, "foreign": foreign, "funds": funds, "holders": 1000, "read": "2027-01-09"} | k


def of(*rows: dict) -> dict | None:
    t = reader.frame(rows)
    t["period_end"], t["read"] = pd.to_datetime(t["period_end"]), pd.to_datetime(t["read"])
    return company.of(t.sort_values(["symbol", "part", "period_end"]).set_index("symbol"), ["AAA"], DAY)


def words(*rows: dict, **k) -> dict:
    return said(company=of(*rows), stored=True, **k)[0]


def three(came=100.0, spent=40.0, brought=-30.0, **k) -> list[dict]:
    return [year(e, came, spent, brought, **k) for e in MARCH[-3:]]


# ── is the money there? ───────────────────────────────────────────────────────

@pytest.mark.parametrize(("rows", "answer", "line"), [
    (three(), "Buildings and machines take two fifths", "\u20b9300\xa0Cr came in over three years, 120 went into buildings and machines."),
    (three(spent=0), "Buildings and machines take nothing", "nothing went into buildings and machines."),
    (three(spent=5), "Buildings and machines take very little", "15 went into"),
    (three(spent=98), "Buildings and machines take all of it", "294 went into"),
    (three(spent=150), "It spent more than came in", "450 went into"),
    (three(spent=250), "More goes out than in", "750 went into"),
    (three(came=-50), "More goes out than in", "Its business used up \u20b9150\xa0Cr over three years; \u20b9120\xa0Cr more went into buildings and machines."),
    (three(spent=-10), "Buildings and machines take nothing", "it sold more buildings and machines than it bought."),
    (three(interest=50), "Buildings, machines and interest take nine tenths", "its interest was 150."),
    (three(interest=80), "Too little came in for its interest", "its interest was 240."),
    ([year(MARCH[-1])], "Buildings and machines take two fifths", "\u20b9100\xa0Cr came in over the year, 40 went into buildings and machines."),
    (three(spent=None), "\u20b9300\xa0Cr came in", "What went into buildings and machines: we do not have it."),
])
def test_the_answer_and_its_opposites(rows, answer, line):
    w = words(*rows)
    assert w["k4"] == answer and line in w["l4"]


@pytest.mark.parametrize(("rows", "is_"), [
    (three(), "Three years to March 2026. Of the rest, \u20b990\xa0Cr went to owners and lenders; \u20b990\xa0Cr it kept, or put into investments and other companies."),
    (three(brought=-60), "The rest went to owners and lenders."),
    (three(brought=-80), "All the rest, and \u20b960\xa0Cr more, went to owners and lenders."),
    (three(brought=-.1), "The rest it kept, or put into investments and other companies."),
    (three(brought=50), "The rest, and \u20b9150\xa0Cr from lenders and new shares, it kept, or put into investments and other companies."),
    (three(spent=150, brought=60), "Lenders and new shares brought \u20b9180\xa0Cr."),
    (three(spent=150, brought=-5), "The difference came out of what it had."),
    (three(came=-50, brought=100), "Lenders and new shares brought \u20b9300\xa0Cr."),
    ([*three()[:2], year(MARCH[-1], came=-20)], "In the last of these years the business itself used up \u20b920\xa0Cr."),
])
def test_what_became_of_the_rest(rows, is_):
    assert is_ in words(*rows)["s9"]


def test_a_period_of_another_length_stands_alone_and_ends_the_three_years():
    alone = words(*three()[:2], year("2026-03-31", months=18))
    assert "over 18 months" in alone["l4"] and alone["s9"].startswith("18 months to March 2026.") and alone["cashhead"] == "To March 2026; not every year has twelve months."
    after = of(year("2024-03-31"), year("2025-03-31", months=9), year("2026-03-31"))
    assert after["money"]["n"] == 1 and after["money"]["came"] == 100


def test_a_missing_year_and_years_of_another_basis_do_not_stand_beside_the_others():
    assert len(of(year("2022-03-31"), year("2023-03-31"), year("2025-03-31"), year("2026-03-31"))["money"]["each"]) == 2
    assert len(of(year("2024-03-31", basis="standalone"), year("2025-03-31"), year("2026-03-31"))["money"]["each"]) == 2


def test_accounts_that_ended_long_ago_say_nothing_of_today():
    c = of(year("2022-03-31"), year("2023-03-31"), holds("2023-03-31"))
    assert c["money"] is None and c["loans"] is None and c["took"] is None and c["earned"] is None and c["owners"] is None
    w = words(year("2022-03-31"), year("2023-03-31"))
    assert w["k4"] == "We do not have it" and w["h11"] == "We do not have who holds it."


def test_a_part_that_left_the_company_is_named():
    w = words(*three(), half(), parted=[pd.Timestamp("2026-05-04")])
    assert "The part that left in May 2026 is counted in until then." in w["s9"] and "A part of it left the company in between." in w["lend"]
    assert "left" not in words(*three(), half(), parted=[pd.Timestamp("2019-05-04")])["s9"]


@pytest.mark.parametrize(("trade", "answer"), [("a lender", "Not asked of a lender"), ("an insurer", "Not asked of an insurer"), ("a holding company", "Not asked of a holding company"), ("passes", "Not asked of it")])
def test_a_trade_in_other_peoples_money_is_not_asked(trade, answer):
    w = words(*three(), half(), twelve(), trade=trade)
    assert w["k4"] == answer and not w.get("lend") and not w.get("bank") and ("bad" in w["s9"]) == (trade == "a lender")
    assert company.trade(None, "Stockbroking & Allied") == "passes" and company.trade("a lender", "Private Sector Bank") == "a lender" and company.trade(None, "Pharmaceuticals") is None


# ── what its lenders took ─────────────────────────────────────────────────────

@pytest.mark.parametrize(("rows", "is_", "head"), [
    ([twelve()], "<b>Of each \u20b9100 it earned</b> before interest and tax, 10 went to its lenders.", "\u20b910 in the twelve months to September 2026."),
    ([twelve(.6, 200)], "less than 1 went to its lenders.", "Less than \u20b91 in the"),
    ([twelve(40, 60, 60)], "<b>Without its other income it did not earn its interest</b>", "Its business did not earn its interest."),       # all of it is no part any more
    ([twelve(30, 70, 60)], "<b>Of each \u20b9100 its business earned</b> before interest and tax, without other income, 75 went to its lenders.", "\u20b975 in the"),
    ([twelve(50, 10, 40)], "<b>Without its other income it did not earn its interest</b> of \u20b950\xa0Cr", "Its business did not earn its interest."),
    ([twelve(50, -20)], "<b>Its interest was more than it earned</b> in the twelve months to September 2026: \u20b950\xa0Cr, against \u20b930\xa0Cr", "Its interest was more than it earned."),
    ([twelve(50, -120)], "<b>It did not earn its interest:</b> in the twelve months to September 2026 it lost \u20b970\xa0Cr", "It did not earn its interest."),
    ([year(MARCH[-1])], "Of each \u20b9100 it earned</b> before interest and tax, 4 went to its lenders.", "\u20b94 in the year to March 2026."),
])
def test_what_lenders_took(rows, is_, head):
    w = words(*rows)
    assert is_ in w["lend"] and w["lendhead"].startswith(head)


def test_the_picture_of_the_lenders_part_goes_by_the_sentences_own_rule():
    row = lambda **k: pd.Series({"interest": 10.0, "pbt": 90.0, "other_income": 5.0} | k)  # noqa: E731
    assert company.lend(row()) == {"lend": 10} and company.lend(row(interest=30.0, pbt=70.0, other_income=60.0)) == {"lend": 75, "alone": True}
    assert company.lend(row(pbt=-90.0)) == {"lend": False} and company.lend(row(interest=None)) is None


@pytest.mark.parametrize(("before", "now", "is_"), [
    (200, 150, "Loans, with leases, fell from \u20b9200 to 150\xa0Cr in six months."), (200, 260, "rose from \u20b9200 to 260"), (200, 205, "\u20b9205\xa0Cr, about as much as six months before."),
    (0, 50, "\u20b950\xa0Cr; six months before it had none."), (50, 0, "It has no loans; six months before \u20b950\xa0Cr."), (None, 80, "Loans, with leases: \u20b980\xa0Cr."),
])
def test_how_its_loans_went(before, now, is_):
    assert is_ in words(*([] if before is None else [year(MARCH[-1], borrowings=before)]), half(now), twelve())["lend"]


def test_without_loans_and_the_lines_below():
    w = words(year(MARCH[-1], borrowings=0), half(0), twelve(.2, 90))
    assert w["lend"] == "<b>It has no loans,</b> and nothing is owed on leases." and w["bank"] == [["Loans and leases, 30 September", "none"], ["In the bank", "we do not have it"], ["In investments", "\u20b950\xa0Cr"]]


@pytest.mark.parametrize(("k", "is_"), [({}, "<b>\u20b917 in the year to March 2026,</b> before interest and tax."), ({"roce_pct": -3}, "<b>It lost \u20b93 on each \u20b9100 in the year to March 2026,</b>"),
                                        ({"roce_pct": .2}, "<b>Nothing in the year"), ({"cash_financing": 300}, "New money lowers it until it works.")])
def test_what_each_100_earned(k, is_):
    assert is_ in words(year(MARCH[-1], **k))["roc"]


@pytest.mark.parametrize(("k", "head", "is_"), [
    ({"roce_pct": 4, "pbt": -1558, "interest": 366}, "\u20b94 in the year to March 2026, one-off costs left out.", "before interest and tax, one-off costs left out; with them it lost \u20b91,192\xa0Cr."),
    ({"roce_pct": -2, "pbt": 34548, "interest": 21495}, "It lost \u20b92 in the year to March 2026, one-off gains left out.", "before interest and tax, one-off gains left out; with them it earned \u20b956,043\xa0Cr."),
    ({"roce_pct": 4, "pbt": None}, "\u20b94 in the year to March 2026.", "before interest and tax."),
])
def test_an_earning_beside_a_loss_of_the_same_year_says_why(k, head, is_):
    """Zetwerk, to March 2026: "4 on each 100" stood a few lines over "it lost 1,192 crore", both before interest and tax. Eighteen shares read so."""
    w = words(year(MARCH[-1], **k))
    assert w["rochead"] == head and w["roc"].endswith(is_)


# ── who holds it ──────────────────────────────────────────────────────────────

LAST, NOW = "2025-09-30", "2026-09-30"


@pytest.mark.parametrize(("was", "now", "head", "line"), [
    ({}, {}, "The main owners hold 50 of 100 shares, as a year ago.", "Foreign holders have 10 of 100 shares, Indian funds and insurers 5, much as a year ago."),
    ({}, {"founders": 44.0}, "The main owners hold 44 of 100 shares, a year ago 50.", "That alone is no sign of a sale: new shares make their part smaller too."),
    ({"founders": 44.0}, {}, "The main owners hold 50 of 100 shares, a year ago 44.", "Foreign holders"),
    ({"founders": 50.4}, {"founders": 49.6}, "The main owners hold 49.6 of 100 shares, a year ago 50.4.", "no sign of a sale"),
    ({"founders": 0.0}, {"founders": 0.0}, "Foreign holders and Indian funds each own as large a part as a year ago.", "No founder controls it."),
    ({"founders": None}, {"founders": None, "foreign": 14.0}, "Foreign holders own a larger part than a year ago, Indian funds as large a one.", "No founder controls it."),
    ({}, {"foreign": 6.0, "funds": 9.0}, "The main owners hold 50 of 100 shares, as a year ago.", "Of 100 shares, foreign holders went from 10 to 6, Indian funds and insurers from 5 to 9."),
    ({}, {"government": 11.0}, "The main owners hold 50", "The Government holds 11 of 100, counted here with all others."),
])
def test_the_owners_and_their_opposites(was, now, head, line):
    w = words(holds(LAST, **was), holds(NOW, **now))
    assert w["h11"].startswith(head) and line in w["s11"]


def test_a_new_listing_is_not_set_against_a_year_it_was_not_listed():
    assert "This is the first count we have, of 30 September." in words(holds(NOW))["s11"]
    assert words(holds("2026-06-30", founders=60.0), holds(NOW))["h11"] == "The main owners hold 50 of 100 shares, in June 2026 60."
    assert words(year(MARCH[-1]))["h11"] == "We do not have who holds it."


def test_with_the_number_of_shares_a_smaller_part_is_told_from_a_sale():
    rows = [holds(LAST), holds(NOW, founders=45.0)]
    assert words(*rows, many=[10.0, 10.0 * 50 / 45])["h11"] == "The main owners hold as many shares as a year ago, but a smaller part."
    assert words(*rows, many=[10.0, 10.0])["h11"] == "The main owners hold fewer shares than a year ago."
    assert words(*rows, many=[10.0, 20.0])["h11"] == "The main owners hold more shares than a year ago, but a smaller part."


def test_the_words_and_the_picture_round_one_number_alike():
    """Amrutanjan: 1.3447 crore shares stood as 1.34 in the words and, rounded twice, as 1.35 beside them."""
    rows = [holds(LAST, founders=46.5), holds(NOW, founders=46.5)]
    n = 1.34496 / .465
    assert "1.34 crore shares" in words(*rows, many=[n, n])["s11"] and f"{company.counts(of(*rows)['owners'], [n, n])[-1][2]:.2f}" == "1.34"      # each rounded once


def test_the_owners_add_up_to_a_hundred():
    x = of(holds(LAST), holds(NOW, funds=None))["owners"]
    assert x["now"]["of"] == [50, 10, None, 40] and x["year"]
    assert company.counts(x, None)[-1] == ["Sep 2026", 100, 50, 10, None, 40, 1000, 50, 10, None, 40]
    assert company.counts(x, [4.0, 8.0])[-1][:3] == ["Sep 2026", 8, 4]


# ── its own older years ───────────────────────────────────────────────────────

def test_its_own_years_stand_in_the_measure_of_todays_shares():
    rows = reader.frame([year(e) for e in MARCH] + [year("2027-03-31", months=9)])
    rows["period_end"] = pd.to_datetime(rows["period_end"])
    got = company.years(rows, False, 2.0, lambda q: q["net_profit"] - 2)
    assert [r["e"] for r in got] == [f"Mar {y}" for y in range(2022, 2027)] and got[-1]["eps"] == .5 and got[-1]["x"] == 70


def test_the_years_of_the_picture_begin_after_a_part_left_and_the_lenders_part_is_not_asked_of_every_trade(monkeypatch):
    from src.newlook.figures import stock
    left, ground = [], SimpleNamespace(inputs=None)           # no file of share counts here
    monkeypatch.setattr(stock, "_parted", lambda g, s: left)
    about = {"lender": False, "factor": 1.0, "own": None, "end": 3, "group": True}
    y = [{"e": "Mar 2026", "net": 72}, {"e": "TTM", "net": 80}]
    c = of(*[year(e) for e in MARCH], twelve())
    got = stock._own_years(ground, "AAA", y, about, c, None)
    assert [r["e"] for r in got] == ["Mar 2022", "Mar 2023", "Mar 2024", "Mar 2025", "Mar 2026", "TTM"] and [r["lend"] for r in got] == [4, 4, 4, 4, 4, 10]
    assert all(r.get("lend") is None for r in stock._own_years(ground, "AAA", y, about, c, "passes"))      # what a broker pays its customers' lenders is its trade
    left.append((pd.Timestamp("2025-06-01"), .5))
    assert [r["e"] for r in stock._own_years(ground, "AAA", y, about, c, None)] == ["Mar 2025", "Mar 2026", "TTM"]


def test_without_a_file_the_page_says_so(tmp_path):
    assert company.read(tmp_path / "none.csv") is None and company.of(None, ["AAA"], DAY) is None
    assert said()[0]["k4"] == "Not here yet" and said(stored=True)[0]["k4"] == "We do not have it"


def test_whose_part_it_is_is_said_in_a_word_that_is_true_of_all():
    """A parent, a fund and the State are "promoters" too, and no file says which (O1)."""
    rows = [holds(LAST), holds(NOW)]
    assert words(*rows)["owners"] == "Main owners" and words(*rows, state=True)["owners"] == "Government"
    assert words(*rows, state=True)["h11"] == "The Government holds 50 of 100 shares, as a year ago."
    assert words(*rows, state=True, many=[10.0, 10.0])["h11"] == "The Government holds as many shares as a year ago."
    assert words(holds(LAST, founders=4.0), holds(NOW, founders=4.0))["h11"] == "The owners it names in its filings hold 4 of 100 shares, as a year ago."


@pytest.mark.parametrize(("foreign", "funds", "is_"), [(0.0, 0.0, "Foreign holders and Indian funds have none, much as a year ago."), (0.0, 7.0, "Foreign holders have none, Indian funds and insurers 7 of 100 shares, much"),
                                                       (7.0, 0.0, "Foreign holders have 7 of 100 shares, Indian funds and insurers none, much"), (.2, 7.0, "Foreign holders have less than 1 of 100 shares")])
def test_none_is_a_word_and_no_nought(foreign, funds, is_):
    assert is_ in words(holds(LAST, foreign=foreign, funds=funds), holds(NOW, foreign=foreign, funds=funds))["s11"]


def test_a_small_part_filed_to_a_hundredth_is_not_taken_for_a_sale():
    rows = [holds(LAST, founders=.75), holds(NOW, founders=.74)]
    assert "as many shares as a year ago" in words(*rows, many=[10.0, 10.0])["h11"] and "fewer" in words(holds(LAST), holds(NOW, founders=49.0), many=[10.0, 10.0])["h11"]


@pytest.mark.parametrize(("counts", "is_"), [([1.0, 1.0], [1.0, 1.0]), ([1.0, 8.0], None), ([1.0, 1.2], None), ([1.0, 1.005], [1.0, 1.005]), ([100.0, 1.0], None)])
def test_a_leap_of_all_shares_with_everybodys_part_the_same_is_no_purchase(counts, is_):
    """Paushak: eight shares for one, no word of it in the actions; "the owners hold more shares" would be untrue."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import stock
    g = NS(inputs=NS(counts={"AAA": [(pd.Timestamp(d), n) for d, n in zip((LAST, NOW), counts, strict=True)]}, steps={}), all=NS(day=DAY))
    x = of(holds(LAST), holds(NOW))["owners"]
    assert stock._owners_of(g, "AAA", x) == is_
    # with other parts it is an issue, and that is said as it is
    assert stock._owners_of(g, "AAA", of(holds(LAST), holds(NOW, founders=45.0))["owners"]) == (counts if counts[1] < 8 and counts[0] < 100 else None)


def test_no_profit_a_share_of_a_company_that_had_no_owners_yet():
    from src.newlook.figures import stock
    y = [{"e": "Mar 2025", "net": 121.0, "eps": 121310.0, "ex": 1.0}, {"e": "Mar 2026", "net": 218.0, "eps": 44.0, "ex": 43.0}, {"e": "TTM", "net": 5.0, "eps": None, "ex": None}]
    assert stock._of_todays_shares([{"e": "Mar 2015", "net": -1.0, "eps": 3.42, "ex": 3.0}], 28.0)[0]["eps"] == 3.42      # Ashoka: the crore is rounded
    got = stock._of_todays_shares(y, 4.95)
    assert got[0]["eps"] is None and got[0]["ex"] is None and got[1] == y[1] and got[2] == y[2] and stock._of_todays_shares(y, None) == y


def test_a_bank_without_quarters_is_still_a_bank():
    """254 of 1,538 companies have yearly accounts and no quarters in the repository yet (Dhanlaxmi Bank): what they are is said by the exchange's list and the accounts."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import stock
    kinds = pd.DataFrame({"Sector": ["Financial Services", "Healthcare"], "Industry": ["Insurance", "Pharma"], "Basic_Industry": ["Life Insurance", "Pharmaceuticals"]}, index=["LIFE", "PILL"])
    g = NS(inputs=NS(sector=kinds), quarters=pd.DataFrame(columns=["symbol"]))
    assert [stock.own_business(g, *a) for a in (("LIFE", "Sales"), ("PILL", "Sales"), ("NEW", "Revenue"), ("NEW", "Sales"))] == ["an insurer", None, "a lender", None]
