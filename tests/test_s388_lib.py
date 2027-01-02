"""S388: the counts that no page of today had (src/newlook/lib), each on a few numbers a reader can check by hand."""
from __future__ import annotations

import json
import threading
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import book_figures as bf
from src.newlook.lib import market_figures as mf
from src.newlook.lib import at_hand, names, past_prices, price_to_profit, profits, studies, systems
from src.newlook.lib.kept import Kept

T = pd.Timestamp


def days(start: str, n: int) -> pd.DatetimeIndex:
    return pd.bdate_range(start, periods=n)


# ── numbers and names ─────────────────────────────────────────────────────────

def test_a_number_is_rounded_once_and_missing_is_none():
    assert bf.number(2.25) == 2.3 and bf.number(-2.25) == -2.3 and bf.number(1234.4, 0) == 1234
    assert bf.number(None) is None and bf.number(float("nan")) is None and bf.number(float("inf")) is None
    assert str(bf.number(-0.04)) == "0.0"           # never "-0.0"


def test_a_company_has_one_name_everywhere(monkeypatch):
    monkeypatch.setattr(names, "listed", dict)           # the companies of NSE's own list, among them the real Kovai Medical Center
    assert names.full("X", "Divi's Laboratories Ltd.") == "Divi\u2019s Laboratories"
    assert names.full("X", "CRAFTSMAN AUTOMATION LIMITED") == "Craftsman Automation" and names.full("X", None) == "X"
    assert names.full("SIGMAADV", "anything") == "Sigma Advanced Systems"
    letters = {"A": "M. K. Jewels", "B": "P N Gadgil Jewellers", "C": "J.K. Cement", "D": "M & B Engineering", "E": "Mrs. Bectors Food Specialities", "F": "V.S.T Tillers Tractors", "G": "BLS International Services", "H": "W P I L", "I": "ITC"}
    assert list(names.shorts(letters).values()) == ["M. K. Jewels", "P N Gadgil", "J.K. Cement", "D", "Mrs. Bectors", "V.S.T Tillers", "G", "W P I L", "ITC"]          # D and G: too long for a picture, so the code
    short = names.shorts({"A": "Kovai Medical Center", "B": "Kovai Mills", "C": "India Cements", "D": "Glenmark Pharmaceuticals"})
    assert short == {"A": "Kovai Medical", "B": "Kovai Mills", "C": "India Cements", "D": "Glenmark"}
    assert names.sector("Fast Moving Consumer Goods") == "Everyday goods" and names.sector("A new one") == "A new one"
    assert names.sector(float("nan")) == "Not given"


# ── profits ───────────────────────────────────────────────────────────────────

def quarters(symbol: str, ends: list[str], net, *, other=0.0, tax=25.0, pbt=None, label="Sales", eps=None, basis="consolidated") -> pd.DataFrame:
    n = len(ends)
    every = lambda v: v if isinstance(v, list) else [v] * n  # noqa: E731
    net = every(net)
    return pd.DataFrame({"symbol": symbol, "quarter_end": pd.to_datetime(ends), "fetched": pd.to_datetime(ends) + pd.Timedelta(days=30), "basis": basis,
                         "sales_label": label, "net_profit": [float(v) for v in net], "other_income": [float(v) for v in every(other)],
                         "tax_pct": [float(v) for v in every(tax)], "eps": [float(v) for v in (every(eps) if eps is not None else [v / 10 for v in net])],
                         "pbt": [float(v) for v in (every(pbt) if pbt is not None else [v / .75 for v in net])]})


YEAR = ["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]


def test_other_income_leaves_the_profit_after_its_tax_and_a_bank_keeps_it():
    q = quarters("A", ["2026-09-30"], 100, other=40)
    assert profits.without_other_income(q).tolist() == [70.0]              # 100 less 40 after 25% tax
    assert profits.without_other_income(q.assign(sales_label="Revenue")).tolist() == [100.0]
    odd = quarters("A", ["2026-09-30"], 100, other=40, tax=-50, pbt=80)     # a tax credit: the business before tax, less the usual tax
    assert profits.without_other_income(odd).tolist() == [30.0]


def test_growth_is_the_same_quarter_a_year_before_and_none_from_a_loss():
    q = pd.concat([quarters("UP", ["2025-09-30", "2026-09-30"], [50, 80]), quarters("LOSS", ["2025-09-30", "2026-09-30"], [-5, 80]),
                   quarters("NEW", ["2026-09-30"], 10)], ignore_index=True)
    g = profits.growth(q, T("2026-09-30"))
    assert g.at["UP", "growth"] == pytest.approx(60) and pd.isna(g.at["LOSS", "growth"]) and "NEW" not in g.index


def test_the_quarter_is_the_newest_one_most_companies_had_to_file():
    q = pd.concat([quarters(s, ["2026-06-30", "2026-09-30"], 10) for s in "ABC"], ignore_index=True)
    assert profits.quarter_of(q, "2026-11-20") == T("2026-09-30")
    assert profits.quarter_of(q, "2026-11-10") == T("2026-06-30")           # not due before 14 November
    assert profits.quarter_of(q[~((q.symbol != "A") & (q.quarter_end == "2026-09-30"))], "2026-11-20") == T("2026-06-30")


def inputs(q: pd.DataFrame, price: dict, shares: dict, **more) -> price_to_profit.Inputs:
    kinds = pd.DataFrame({"Sector": "Capital Goods", "Industry": "x", "Basic_Industry": "x"}, index=list(price))
    return price_to_profit.Inputs(day=T("2026-12-24"), quarters=q, price=pd.Series(price, dtype=float), shares_now=pd.Series(shares, dtype=float), sector=kinds, **more)


def test_price_to_profit_is_the_price_over_four_quarters_of_one_share():
    """10 crore shares, four quarters of 100 crore: 40 rupees a share. Of each quarter 40 was other income, 30 after tax."""
    q = pd.concat([quarters("A", YEAR, 100, other=40), quarters("BANK", YEAR, 100, other=40, label="Revenue"), quarters("LOSS", YEAR, -20),
                   quarters("SHORT", YEAR[1:], 100), quarters("NOPRICE", YEAR, 100)], ignore_index=True)
    t = price_to_profit.table(["A", "BANK", "LOSS", "SHORT", "NOPRICE", "NONE"], inputs(q, dict(A=800, BANK=800, LOSS=50, SHORT=9, NOPRICE=np.nan),
                                                                                     dict(A=10, BANK=10, LOSS=10, SHORT=10, NOPRICE=10)))
    assert t.at["A", "filed"] == pytest.approx(20) and t.at["A", "without"] == pytest.approx(800 / 28)
    assert t.at["BANK", "without"] == t.at["BANK", "filed"] == pytest.approx(20)
    assert t["why_without"].drop(["A", "BANK"]).to_dict() == {"LOSS": "loss", "SHORT": "fewer than four quarters", "NOPRICE": "no price",
                                                             "NONE": "no results in our file"}
    assert price_to_profit.middle(t.loc[["A", "BANK", "LOSS"]]) == pytest.approx(800 / 28, abs=.5)


def test_a_loss_is_the_dearest_of_a_list():
    rows = pd.DataFrame({"why_without": [None, None, "loss"], "business_a_share": [1.0, 1.0, -1.0], "without": [10.0, 30.0, None], "price": [10.0, 30.0, 5.0]})
    assert price_to_profit.first_count(rows).tolist() == [10.0, 30.0, np.inf] and price_to_profit.middle(rows) == 30


# ── the list ──────────────────────────────────────────────────────────────────

def book(prices: pd.DataFrame, bought: dict[str, dict[str, float]], as_of: str, base: str, cost: float = 0.0, equity: pd.Series | None = None) -> NS:
    """A list as the counts read it: its purchases {the close: {share: part of 1}} and the month's first close."""
    rows = [{"Action": "BUY", "Period Start": T(d), "Symbol": s, "Weight %": w * 100} for d, g in bought.items() for s, w in g.items()]
    return NS(as_of=T(as_of), deep=prices, record={"tradebook": pd.DataFrame(rows), "live_meta": {"mtd_from": T(base), "fill_date": T(list(bought)[-1]), "mtd_cost": cost}},
              series=NS(marks=prices, equity=equity))


PX = pd.DataFrame({"OLD": [100, 100, 110, 110, 110.0], "KEPT": [100, 100, 110, 121, 121.0], "NEW": [50, 50, 50, 55, 60.5]},
                  index=pd.to_datetime(["2026-11-02", "2026-11-30", "2026-12-01", "2026-12-30", "2026-12-31"]))


def test_the_steps_of_a_month_add_up_to_its_result():
    """The old list rose 10% to the purchase of 1 December; a tenth of a point went on costs; the new one, half and half, rose 10% to the 30th."""
    y = book(PX[:"2026-12-30"], {"2026-11-02": {"OLD": .5, "KEPT": .5}, "2026-12-01": {"KEPT": .5, "NEW": .5}}, "2026-12-30", "2026-11-30", cost=.001)
    made = bf.steps(y)
    row = {r[0]: r[1] for r in made["rows"]}
    assert row == pytest.approx({"KEPT": 5 + 5.495, "NEW": 5.495, "SOLD": 5, "COSTS": -.1}, abs=.01)
    assert made["values"]["total"] == pytest.approx(((1.1 - .001) * 1.1 - 1) * 100, abs=.06) and made["sold"] == 1 and made["bought"] == "2026-12-01"
    ends = [r[3] for r in made["rows"]]
    assert [r[2] for r in made["rows"]] == [0.0, *ends[:-1]]                # each step starts where the last one stopped


def test_on_the_day_the_next_list_is_bought_the_steps_are_of_the_list_the_month_had():
    """31 December: the close buys January's list, which has not moved yet. December's steps stay December's (found by moving the date, S388)."""
    y = book(PX, {"2026-11-02": {"OLD": .5, "KEPT": .5}, "2026-12-01": {"KEPT": .5, "NEW": .5}, "2026-12-31": {"OLD": 1.0}}, "2026-12-31", "2026-11-30")
    made = bf.steps(y)
    assert made["bought"] == "2026-12-01" and {r[0] for r in made["rows"]} == {"NEW", "KEPT", "SOLD"}
    assert made["values"]["total"] == pytest.approx((1.1 * (1 + .5 * .1 + .5 * .21) - 1) * 100, abs=.06)


def test_a_new_month_starts_with_the_list_bought_at_the_close_before_it():
    y = book(PX, {"2026-12-01": {"OLD": 1.0}, "2026-12-30": {"NEW": .5, "KEPT": .5}}, "2026-12-31", "2026-12-30")
    made = bf.steps(y)
    assert {r[0]: r[1] for r in made["rows"]} == {"NEW": 5.0, "KEPT": 0.0} and made["sold"] == 0


def test_no_steps_while_a_share_that_left_the_list_has_no_close_of_the_day_yet(monkeypatch):
    """31 December, 23:41: NEW had left the companies the list chooses from; its closes come with the night's files, which ended on the 30th."""
    from src.loaders import former_members
    y = book(PX.drop(columns="NEW"), {"2026-11-02": {"OLD": .5, "KEPT": .5}, "2026-12-01": {"KEPT": .5, "NEW": .5}}, "2026-12-31", "2026-11-30")
    monkeypatch.setattr(former_members, "load", lambda: PX[["NEW"]][:"2026-12-30"])
    assert bf.steps(y) is None and bf.late(y) == ["NEW"]
    monkeypatch.setattr(former_members, "load", lambda: PX[["NEW"]])
    assert bf.late(y) == [] and bf.steps(y)["values"]["total"] == pytest.approx((1.1 * (1 + .5 * .1 + .5 * .21) - 1) * 100, abs=.06)
    rested = PX[["NEW"]].copy()
    rested.iloc[-1] = np.nan                                                # the file has the day, the share did not trade: its last close stands
    monkeypatch.setattr(former_members, "load", lambda: rested)
    assert bf.late(y) == [] and bf.steps(y)["values"]["total"] == pytest.approx((1.1 * (1 + .5 * .1 + .5 * .1) - 1) * 100, abs=.06)


def test_what_a_share_trades_on_a_usual_day_is_the_middle_of_twenty():
    d = days("2026-11-02", 20)
    close = pd.DataFrame({"A": 100.0, "B": 100.0}, index=d)
    volume = pd.DataFrame({"A": [1e6] * 19 + [5e8], "B": [np.nan] * 15 + [1e6] * 5}, index=d)
    assert bf.traded_a_day(["A", "B", "C"], close, volume) == {"A": 10.0, "B": None, "C": None}         # one wild day does not count; five days are too few
    assert bf.traded_a_day(["A"], close, volume * 1e-3)["A"] == .01                                     # a lakh a day is not nothing
    assert bf.traded_a_day(["A"], close, None) == {"A": None}


def test_the_last_days_of_a_share():
    d = days("2026-12-21", 3)
    got = bf.last_days("A", pd.DataFrame({"A": [100, 80, 64.0]}, index=d), pd.DataFrame({"A": [1e6, 1e6, 1e5]}, index=d), 2)
    assert got == [["2026-12-22", 80.0, -20.0, 8.0], ["2026-12-23", 64.0, -20.0, .64]]


def test_a_quarter_with_an_odd_tax_gives_no_growth_of_one_company():
    """S415, A056: Greaves Cotton paid 87 of 100 in tax: Stock and Screener said "not compared", the Dashboard drew it at −32%."""
    from src.newlook.lib import profits
    now, was = pd.Timestamp("2026-09-30"), pd.Timestamp("2025-09-30")
    q = pd.DataFrame([("ODD", now, 87, "Sales"), ("ODD", was, 25, "Sales"), ("WAS", now, 25, "Sales"), ("WAS", was, -11, "Sales"), ("EVEN", now, 60, "Sales"), ("EVEN", was, 0, "Sales"),
                      ("BANK", now, 87, "Revenue"), ("LONG", pd.Timestamp("2026-06-30"), 87, "Sales")], columns=["symbol", "quarter_end", "tax_pct", "sales_label"])
    assert set(profits.odd_tax(q, now)["symbol"]) == {"ODD", "WAS"} and profits.odd_tax(q, None).empty
    g = lambda a, b, odd: {"now": a, "was": b, "growth": 20.0, "odd": odd}  # noqa: E731
    assert [bf.drawn(v) for v in (g(12, 10, False), g(12, 10, True), g(12, -3, True), g(-1, -3, True))] == ["dot", "not compared", "not compared", "no figure"]


def test_how_a_shares_growth_is_drawn():
    g = lambda now, was: {"now": now, "was": was}  # noqa: E731
    assert [bf.drawn(v) for v in (g(12, 10), g(12, 1), g(12, -3), g(-1, -3), g(-2, 5), None)] == ["dot", "edge", "edge", "no figure", "dot", "no figure"]


def test_the_worst_fall_and_the_index_over_the_same_days():
    d = days("2026-12-01", 5)
    rows = [[f"{x:%Y-%m-%d}", v] for x, v in zip(d, [100, 110, 99, 88, 104.5])]
    got = bf.standing(rows, pd.Series([200, 200, 190, 180, 190.0], index=d))
    assert got == {"below_high_pct": -5.0, "high_on": "2026-12-02", "worst_fall_pct": -20.0, "worst_on": "2026-12-04", "fell_from": "2026-12-02",
                   "index_same_days_pct": -10.0}


def test_the_average_share_counts_the_members_of_the_first_day():
    d = days("2026-12-01", 3)
    px = pd.DataFrame({"A": [100, 110, 120.0], "B": [100, 90, np.nan], "JOINED": [np.nan, 10, 99]}, index=d)
    moved = bf.average_share(px, {"A", "B", "GONE"}, d[0], d[2])
    assert moved.round(6).to_dict() == {"A": 20.0, "B": -10.0}               # its last close stands in for a day without one
    long = days("2026-06-01", 40)                                             # one that left the exchange: the last price it had, as Sectors counts it
    gone = pd.DataFrame({"A": [100.0] * 39 + [110], "LEFT": [100.0] * 10 + [70] + [np.nan] * 29}, index=long)
    assert bf.average_share(gone, {"A", "LEFT"}, long[0], long[-1]).round(6).to_dict() == {"A": 10.0, "LEFT": -30.0}


def test_the_sizes_share_of_the_money_comes_out_of_the_index_levels():
    rng, d = np.random.default_rng(1), days("2026-10-01", 40)
    lv = pd.DataFrame({k: 1000 * np.exp(np.cumsum(rng.normal(0, .01, 40))) for _, k in bf.SIZES}, index=d)
    units = [5, 1, 2, 1, .5]
    lv[bf.MARKET] = lv.to_numpy() @ units
    part = bf.market_money(lv)
    worth = lv.iloc[-1, :5].to_numpy() * units
    assert list(part.values()) == pytest.approx(list(worth / worth.sum() * 100), abs=1e-6)
    whole = bf.whole_numbers(part)
    assert sum(whole.values()) == 100 and all(abs(whole[k] - part[k]) < 1 for k in part)
    assert bf.market_money(lv.assign(**{bf.MARKET: rng.normal(9000, 500, 40)})) is None      # levels that do not add up: no share of the money
    assert bf.market_money(lv.drop(columns=bf.MARKET)) is None


# ── the market ────────────────────────────────────────────────────────────────

def test_without_the_days_close_the_index_has_no_figure():
    d = days("2026-12-01", 8)
    s = pd.Series([100, 101, 102, 100, 100, 100, 95, 96.9], index=d)
    got = mf.index_today(s, d[-1])
    assert (got["one_day_pct"], got["four_sessions_pct"], got["below_record_pct"], got["record_date"]) == (2.0, -3.1, -5.0, "2026-12-03")
    assert mf.index_today(s[:-1], d[-1]) is None


def test_a_fall_that_goes_on_is_counted_once():
    d = days("2026-01-01", 12)
    assert mf.falls(pd.Series([100, 98, 96, 94, 92, 90, 90, 90, 90, 90, 90, 80.0], index=d), 4, 5) == [d[4], d[11]]


def test_how_bad_a_fall_is_says_its_limits():
    d = pd.bdate_range("2010-01-01", "2026-12-24")
    s = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(3).standard_t(3, len(d)) * .007)), index=d)
    got = mf.how_bad(s["2021-10-14":], s)
    assert [r["below_pct"] for r in got["four_days"]] == [3, 5, 7, None] and [r["from_pct"] for r in got["one_day"]] == [0, 1.5, 3, 5]
    assert "2% or more over four trading days" in got["four_days"][0]["sentence"] and "7% or more" in got["four_days"][3]["sentence"]


def test_below_highs_counts_shares_by_how_far_they_hang():
    d = days("2025-06-02", 260)
    px = pd.DataFrame({"TOP": np.linspace(50, 100, 260), "TEN": [100.0] * 259 + [88], "HALF": [100.0] * 259 + [45], "YOUNG": [np.nan] * 200 + [9.0] * 60}, index=d)
    member, index = pd.DataFrame(True, index=d[-20:], columns=px.columns), pd.Series(np.linspace(90, 100, 260), index=d)
    got = mf.below_highs(px, member, index)
    rows = dict(got["rows"])
    assert rows["at its high"] == 1 and rows["10 to 20%"] == 1 and rows["50 to 60%"] == 1 and sum(rows.values()) == 3
    assert got["values"]["measured"] == 3 and got["values"]["of"] == 4 and got["values"]["middle"] == 12.0 and got["values"]["down_20_or_more"] == 1
    assert got["values"]["gap_one_day_in"] == 20
    none = mf.below_highs(px, member, index[:-1])["values"]                 # the index's close is late: the shares are counted, the gap is not known
    assert none["measured"] == 3 and none["gap_points"] is None and none["gap_one_day_in"] is None


def test_a_reading_beside_its_own_past():
    got = mf.usual(pd.Series(range(1, 11), index=days("2026-12-01", 10), dtype=float))
    assert (got["now"], got["usual"], got["as_low_on_pct_of_days"], got["as_many_or_more"], got["days"]) == (10, pytest.approx(5.5, abs=.001), 100, 1, 10)
    assert mf.usual(pd.Series(dtype=float)) is None
    assert mf.by_weeks(pd.Series(range(8), index=days("2026-12-02", 8), dtype=float)) == [["2026-12-02", 0], ["2026-12-04", 2], ["2026-12-11", 7]]


def test_the_index_its_average_and_its_middle_share():
    d = days("2026-12-01", 3)
    px = pd.DataFrame({"A": [100, 1, 150.0], "B": [100, 1, 99], "C": [100, 1, 90], "OTHER": [1, 1, 9]}, index=d)
    index = pd.Series([100, 100, 110.0], index=d)
    got = mf.three_ways(px, {"A", "B", "C"}, index, d[0], d[2])
    assert (got["index_pct"], got["average_share_pct"], got["middle_share_pct"], got["beat_the_index"], got["of"]) == (10, 13, -1, 1, 3)
    late = mf.three_ways(px, {"A", "B", "C"}, index[:2], d[0], d[2])
    assert late["index_pct"] is None and late["beat_the_index"] is None and late["middle_share_pct"] == -1


def test_month_ends_of_a_year():
    got = mf.month_ends(pd.bdate_range("2025-01-01", "2026-12-24"))
    assert got[0] == T("2025-12-24") and got[1] == T("2025-12-31") and got[-2] == T("2026-11-30") and got[-1] == T("2026-12-24") and len(got) == 14


def test_foreign_money_goes_to_the_day_it_was_traded():
    """The depository reports a trade one session later: what it reports on 1 December was traded on 30 November."""
    s = days("2026-11-26", 6)               # 26, 27, 30 November, 1, 2, 3 December
    n = pd.DataFrame({"date": [f"{x:%Y-%m-%d}" for x in s[1:]], "equity_net": [1000, 500, -300, 70, 40.0], "primary_net": 10.0, "exchange_net": 0.0})
    got = mf.foreign_money(n, s)
    assert got["month"] == "2026-12" and got["to"] == "2026-12-02" and got["month_crore"] == 110
    assert got["last_month"]["crore"] == 200 and got["months_before"] == 1        # 500 and -300; what was traded before the first report is not known


def test_strong_shares_lately():
    m = pd.period_range("2024-01", "2026-12", freq="M").astype(str)
    top = [2.0] * 12 + [0.0] * 12 + [3.0] * 12
    got = mf.strong_lately(pd.DataFrame({"month": m, "top50": top, "nifty500": 1.0}))
    assert (got["years"], got["years_ahead"], got["from"]) == (3, 2, "2025-01") and got["longest"]["months"] == 18
    assert mf.strong_lately(pd.DataFrame({"month": m[:20], "top50": top[:20], "nifty500": 1.0})) is None


def test_the_day_you_invest():
    """An index that does nothing but fall and rise within each year and ends where it began."""
    d = pd.bdate_range("2010-01-01", "2020-12-31")
    s = pd.Series(100.0, index=d)
    for y in range(2010, 2021):
        s[s.index[s.index.year == y][50]], s[s.index[s.index.year == y][100]] = 50.0, 200.0
    s.iloc[-1] = 100.0
    got = mf.day_you_invest(s, 2010)
    assert got["years"] == 11 and got["lakh"]["best_day"] == 22.0 and got["lakh"]["worst_day"] == pytest.approx(5.5, abs=1e-5) and got["lakh"]["first_day"] == 11.0
    assert got["pct_a_year"]["first_day"] == 0.0 and got["pct_a_year"]["worst_day"] < 0 < got["pct_a_year"]["best_day"]
    assert mf.day_you_invest(s, 2010)["years"] == mf.day_you_invest(s[:"2020-12-31"], 2010)["years"]
    assert mf.day_you_invest(s[:"2020-12-28"], 2010)["years"] == 10          # a year that is not over is not counted


def test_a_year_after_a_fall():
    s = pd.Series(np.tile([100, 100, 100, 100, 90, 100, 100, 100, 100, 100.0], 200), index=days("2015-01-01", 2000))
    got = mf.after_a_fall(s, 5, 4, "2015-01-01")
    assert got["falls"] >= 150 and got["higher_pct"] == 0 and mf.after_a_fall(s[:100], 5, 4, "2015-01-01") is None      # 250 sessions later it is 90 again


# ── prices that reach back ────────────────────────────────────────────────────

def test_the_long_file_is_put_on_todays_splits():
    d = days("2026-12-01", 6)
    long = pd.DataFrame({"SPLIT": [100, 110, 120.0], "SAME": [5, 6, 7.0], "GONE": [1, 1, 1.0]}, index=d[:3])
    own = pd.DataFrame({"SPLIT": [11, 12, 13, 14.0], "SAME": [6, 7, 8, 9.0], "YOUNG": [np.nan, 1, 2, 3.0]}, index=d[1:5])
    got = past_prices.join(long, own)
    assert got["SPLIT"].tolist() == pytest.approx([10, 11, 12, 13, 14]) and got["SAME"].tolist() == [5, 6, 7, 8, 9]
    assert got["GONE"].isna().sum() == 2 and got["YOUNG"].tolist()[1:] == [pytest.approx(np.nan, nan_ok=True), 1, 2, 3]
    assert past_prices.join(None, own).equals(own) and past_prices.one_block(got).equals(got)


def test_the_rule_on_past_prices_is_read_or_said_to_be_missing(tmp_path):
    f = tmp_path / "r.json"
    assert past_prices.rule_on_past_prices(f) == {}
    run = {"rule": [.2, -.368], "total_market": [.1, -.19], "from": "2021-10-14", "to": "2026-11-30"}
    f.write_text(json.dumps({"total_market_universe": run}))
    assert past_prices.rule_on_past_prices(f) == {"fell_pct": 36.8, "index_fell_pct": 19.0, "since": "2021-10-14", "to": "2026-11-30", "a_year_pct": 20.0, "index_a_year_pct": 10.0}      # the way there: tests/test_s389_rule_past.py
    f.write_text("{}")
    assert past_prices.rule_on_past_prices(f) == {}


# ── the questions of past prices ──────────────────────────────────────────────

LONG = pd.bdate_range("2008-01-01", "2020-12-31")


def frame(**shares) -> tuple[pd.DataFrame, pd.DataFrame]:
    px = pd.DataFrame({k: np.broadcast_to(np.asarray(v, float), len(LONG)) for k, v in shares.items()}, index=LONG)
    return px, pd.DataFrame(True, index=LONG, columns=px.columns)


def path(*legs: tuple[int, float]) -> np.ndarray:
    """A price that stands at each value for so many sessions, the last one to the end."""
    out = np.concatenate([np.full(n, v, float) for n, v in legs])
    return np.concatenate([out, np.full(len(LONG) - len(out), legs[-1][1])])


def test_a_halved_share_is_counted_once_until_its_old_price_is_back():
    px, m = frame(BACK=path((800, 100), (100, 45), (1, 110)), NEVER=path((800, 100), (300, 50), (1, 20)), CALM=100)
    got = studies.halved(px, m)
    assert got["cases"] == 2 and got["back_1y"] == 50 and got["back_3y"] == 50 and got["again_3y"] == 50 and got["today"] == 0


def test_a_beaten_down_share_and_one_near_its_high():
    px, m = frame(DOWN=path((700, 100), (252, 55), (1, 30)), HIGH=100)
    got = studies.beaten_down(px, m)
    assert got["near_fell"] < 10 and 40 < got["far_fell"] < 60 and got["far_rose"] == 0        # at 55 it fell on, at 30 it did not


def test_the_jumpiest_fifth_beside_the_calmest():
    rng = np.random.default_rng(5)
    shares = {f"S{i}": 100 * np.exp(np.cumsum(rng.normal(0, .004 * (i + 1), len(LONG)))) for i in range(10)}
    px, m = frame(**shares)
    got = studies.jumpy(px, m)
    assert got["jumpy_lost"] > got["calm_lost"] and got["jumpy_doubled"] > got["calm_doubled"] and got["above_pct"] > 40
    assert studies.swings(px).iloc[-1].idxmax() == "S9"


def test_more_shares_spread_the_risk_of_one_company():
    rng = np.random.default_rng(6)
    px, m = frame(**{f"S{i}": 100 * np.exp(np.cumsum(rng.normal(0, .02, len(LONG)))) for i in range(60)})
    index = px.mean(axis=1)
    got = studies.how_many(px, m, index, draws=300)
    assert got["1"] > got["5"] > got["20"] >= got["50"] and got["years"] == 11
    assert got == studies.how_many(px, m, index, draws=300)                 # the same draws every time


def test_what_an_early_look_is_worth():
    d = days("2026-01-01", 200)
    px = pd.DataFrame({"HOLDS": 100.0, "FALLS": [100.0] * 185 + [70] * 15, "DIPS": [100.0] * 190 + [70] * 5 + [100] * 5}, index=d)
    snap = lambda day: pd.DataFrame({"date": day, "symbol": list(px), "rank": [1.0, 2.0, 3.0]})  # noqa: E731
    got = studies.early_look(px, pd.concat([snap(d[150]), snap(d[199])]), snap(d[192]), NS(high_pct=.8, exit_ema=200, buffer_n=90))
    assert got == {"failed_then_left_pct": 50, "passed_then_left_pct": 0, "failed": 2, "passed": 1}


def test_bad_months_and_the_best_two_of_a_year():
    ends = studies.month_ends(LONG)
    assert ends[pd.Period("2020-12", "M")] == LONG[-1]
    month = (LONG.year - 2008) * 12 + LONG.month - 1
    index = pd.Series(np.where(month % 2, 90.0, 100.0), index=LONG)         # every second month 10% down, then back
    px, m = frame(WITH=index.to_numpy(), AGAINST=190 - index.to_numpy(), FLAT=100)
    best = {d: ["WITH", "AGAINST", "FLAT"] for d in ends}
    got = studies.bad_months(px, m, index, best)
    assert got["months"] > 50 and got["half_at_least"] == 1 and got["quarter_at_most"] == 1 and got["any_20"] == 7
    year = LONG.year - 2008
    px, m = frame(STAR1=100 * 1.5 ** year, STAR2=100 * 1.4 ** year, REST=100)
    two = studies.best_two(px, pd.Series(100 * 1.1 ** year, index=LONG), {d: list(px) for d in ends})
    assert two["beat"] == two["years"] == 11 and two["without_best_two"] == 0


def test_whether_last_years_best_sector_led_again():
    year = np.array(LONG.year - 2008)
    closes = pd.DataFrame({"nifty_it": 100 * 1.2 ** year, "nifty_bank": 100 * 1.1 ** year, "nifty_auto": 100.0}, index=LONG)
    got = studies.led_again(closes, ("nifty_it", "nifty_bank", "nifty_auto", "not_there"))
    assert got["times"] == got["years"] == 11 and got["by_chance"] == pytest.approx(11 / 3, abs=1e-4) and got["from_year"] == 2009
    assert studies.led_again(closes[:"2020-11-30"], ("nifty_it", "nifty_bank", "nifty_auto"))["years"] == 10       # the running year has no best sector yet


def test_how_long_a_top_place_lasts():
    d = pd.date_range("2020-01-31", periods=30, freq="ME")
    rows = [(x, f"S{(i + k) % 40}", 100 - k) for i, x in enumerate(d) for k in range(40)]
    got = studies.top_places(pd.DataFrame(rows, columns=["date", "symbol", "score"]), top=20)
    assert got["after_1"] == 19 and got["after_3"] == 17 and got["after_12"] == 8 and got["months"] == 30


# ── the lists and what is kept ────────────────────────────────────────────────

def test_a_list_keeps_its_own_value_when_the_index_is_a_day_late():
    d = days("2026-12-28", 3)
    made = lambda bench: systems.System("750", pd.DataFrame(), pd.DataFrame({"A": [1.0, 2, 3]}, index=d), None, bench)  # noqa: E731
    whole, late = pd.Series([5.0, 6, 7], index=d, name="n"), pd.Series([5.0, 6], index=d[:2], name="n")
    y = made(whole)
    y.__dict__["as_of"] = d[-1]
    assert y._bench is whole                    # the same object, so that the site's own kept run is used
    y = made(late)
    y.__dict__["as_of"] = d[-1]
    assert y._bench.index[-1] == d[-1] and y._bench.iloc[-1] == 6 and len(late) == 2


def test_a_readers_own_settings_never_reach_anothers_page(monkeypatch):
    from src.core.config import DEFAULT_LOOKBACK_WEIGHTS as W
    monkeypatch.setattr(systems, "load", lambda system, bench: f"the site's {system}")
    site = NS(system="750", weights=[w / sum(W) for w in W], ranking=1, deep_prices=2, volume=3, benchmark=lambda: 4)
    assert isinstance(systems.all_of(site)["total_market"], systems.System) and systems.all_of(site)["nifty_1000"] == "the site's 1000"
    assert list(systems.all_of(site, "total_market")) == ["total_market"]
    site.weights = [1.0, *[0.0] * (len(W) - 1)]
    assert systems.all_of(site)["total_market"] == "the site's 750"

    def broken(system, bench):
        raise OSError
    monkeypatch.setattr(systems, "load", broken)
    at_hand.let_go()
    assert systems.all_of(site)["smaller_companies"] is None                # one list that cannot be read costs that list, not the page


@pytest.fixture
def shelf(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    now = {"v": "night 1"}

    def one() -> Kept:
        k = Kept("a_test", lambda: now["v"])
        k.made, k.parts = {}, {}
        return k
    return now, one


def test_figures_are_made_once_and_the_old_ones_stand_until_then(shelf):
    now, one = shelf
    k, made = one(), []
    make = lambda: made.append(now["v"]) or {"of": now["v"]}  # noqa: E731
    assert k.ready() is None and k.figures(make) == {"of": "night 1"} == k.figures(make) and made == ["night 1"]
    now["v"] = "night 2"
    assert k.ready() == ({"of": "night 1"}, False)
    k = one()                                                               # a restart: the disk has them
    assert k.ready() == ({"of": "night 1"}, False) and k.figures(make) == {"of": "night 2"} and k.ready() == ({"of": "night 2"}, True)
    k.form = "changed code"                                                 # figures in another form are never shown, and made anew once
    assert k.ready() is None and k.figures(lambda: {"of": "new form"}) == {"of": "new form"} and k.ready() == ({"of": "new form"}, True)
    k.made = {}                                                             # after a restart too
    assert k.ready() == ({"of": "new form"}, True) and k.figures(lambda: 1 / 0) == {"of": "new form"}


def test_a_reader_who_has_nothing_gets_the_first_part(shelf):
    now, one = shelf
    k, seen, shown = one(), [], threading.Event()
    show = lambda part: (seen.append(part), shown.set())  # noqa: E731
    assert k.figures(lambda: shown.wait(5) and {"all": 1}, lambda: {"part": 1}, show) == {"all": 1} and seen == [{"part": 1}]
    assert k.figures(lambda: 1 / 0, lambda: 1 / 0, seen.append) == {"all": 1} and len(seen) == 1 and not k.parts


def test_a_reader_who_leaves_does_not_take_the_count_with_him(shelf):
    """Streamlit ends his script at its next call. The count goes on and the next reader has it, made once (the Guide, 1 January 2027)."""
    now, one = shelf
    k, made, go = one(), [], threading.Event()

    def leaves(part):
        raise SystemExit("the reader has left")
    with pytest.raises(SystemExit):
        k.figures(lambda: made.append(1) or go.wait(5) and {"all": 1}, lambda: {"part": 1}, leaves)
    threading.Timer(.3, go.set).start()
    assert k.figures(lambda: 1 / 0) == {"all": 1} and made == [1] and not k.parts and not k.lock.locked()
    now["v"] = "night 2"
    with pytest.raises(ZeroDivisionError):              # a count that fails says so to the reader who waits, and the next one may try
        k.figures(lambda: 1 / 0)
    assert not k.lock.locked() and k.figures(lambda: {"all": 2}) == {"all": 2}
