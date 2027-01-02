"""S404: what stood wrong on some of the 2,688 stock pages when each was opened once (1 January 2027). Made-up shares; the real one is named beside each."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook.figures import stock
from src.newlook.lib import price_to_profit, profits

T = pd.Timestamp
DAY = T("2026-12-31")
ENDS = pd.date_range("2024-12-31", "2026-09-30", freq="QE")


def results(rows: list[tuple], symbol: str = "AAA") -> pd.DataFrame:
    """(net profit, other income, profit before tax, rupees a share) of the last quarters, oldest first; the tax is a quarter."""
    return pd.DataFrame([{"symbol": symbol, "quarter_end": e, "fetched": DAY, "basis": "consolidated", "sales_label": "Sales", "sales": 1000.0, "operating_profit": 100.0, "pbt": pbt,
                          "other_income": other, "tax_pct": 25.0, "net_profit": net, "eps": eps} for e, (net, other, pbt, eps) in zip(ENDS[-len(rows):], rows, strict=True)])


def inputs(q: pd.DataFrame, shares: float | None = 160.0, **more) -> price_to_profit.Inputs:
    s = pd.Series({"AAA": shares} if shares else {}, dtype=float)
    return price_to_profit.Inputs(day=DAY, quarters=q, price=pd.Series({"AAA": 100.0}), shares_now=s, sector=pd.DataFrame(columns=["Sector", "Industry", "Basic_Industry"]), **more)


def quarters(rows: list[tuple], **k) -> list[dict]:
    q = results(rows)
    return stock.quarters_of(NS(quarters=q, inputs=inputs(q, **k)), "AAA")[0]


# ── the profit of the business for one share ──────────────────────────────────

USUAL = (400.0, 0.0, 533.0, 2.5)        # 160 crore shares


def test_a_profit_near_nought_does_not_turn_the_sign_of_the_business():
    """Adani Green, October to December 2025: -0.25 rupees a share, 5 crore in all, the business lost 257; the page said +12.86."""
    last = quarters([USUAL] * 7 + [(5.0, 350.0, 7.0, -0.25)])[-1]
    assert last["x"] == pytest.approx(-257.5, abs=.01) and last["eps"] == -0.25
    assert last["ex"] == pytest.approx(-0.25 - 262.5 / 160, abs=.001)


def test_a_profit_of_a_few_crores_does_not_blow_the_business_up():
    """Ipca, January to March 2024: 1 crore in all, 2.35 rupees a share, the business 146 crore; the page said 343.69 rupees."""
    last = quarters([USUAL] * 7 + [(1.0, -190.0, 1.0, 0.5)])[-1]
    assert last["x"] == pytest.approx(143.5, abs=.01) and last["ex"] == pytest.approx(0.5 + 142.5 / 160, abs=.001)


def test_the_usual_quarter_keeps_its_part_and_a_filed_sign_stays():
    same, owners = quarters([USUAL] * 6 + [(400.0, 160.0, 533.0, 2.0), (-14.0, 0.0, -18.0, 0.14)])[-2:]
    assert same["ex"] == pytest.approx(2.0 * 280 / 400)         # the same part of both, as before: outside owners hold a fifth
    assert owners["ex"] == owners["eps"] == 0.14                # no other income: as filed, though the group lost (Greaves)


def test_without_any_number_of_shares_there_is_no_figure():
    assert quarters([(5.0, 350.0, 7.0, -0.25)], shares=None)[-1]["ex"] is None
    assert quarters([(5.0, 2.0, 7.0, 0.25)], shares=None)[-1]["ex"] == pytest.approx(0.25 * 3.5 / 5)
    assert price_to_profit.business_a_share(None, 5, 4, 10) is None


def test_outside_owners_who_bore_the_losses_do_not_make_the_shares_fewer():
    """Greaves Cotton: a share earned more than its part of the group's profit, so profit over profit a share is under the 23 crore shares there are."""
    rows = [(100.0, 0.0, 133.0, 10.0)] * 7 + [(-30.0, -46.0, -40.0, 0.21)]
    last = quarters(rows, shares=23.0, counts={"AAA": [(T("2020-03-31"), 23.0)]})[-1]
    assert last["ex"] == pytest.approx(0.21 + (last["x"] + 30) / 23, abs=.001)


def test_the_years_of_the_accounts_are_counted_so_too():
    """Ashoka Buildcon, the year to March 2015: -1 crore in all, 3.42 rupees a share, the business 37 crore; the page said -125.69."""
    from functools import partial

    from src.newlook.lib import company
    at = pd.date_range("2021-03-31", periods=6, freq="YE-MAR")
    rows = pd.DataFrame({"period_end": at, "months": 12.0, "sales": 2000.0, "pbt": [133.0] * 5 + [-1.0], "other_income": [0.0] * 5 + [-50.0], "tax_pct": 25.0, "net_profit": [100.0] * 5 + [-1.0],
                         "eps": [3.57] * 5 + [3.42], "operating_profit": 300.0, "symbol": "AAA"}).set_index("symbol")
    y = company.years(rows, False, 1.0, profits.without_other_income, partial(price_to_profit.spread_over, "AAA", inputs(results([USUAL]), 28.0)))
    assert y[-1]["x"] > 30 and y[-1]["ex"] == pytest.approx(3.42 + (y[-1]["x"] + 1) / 28.0, abs=.02) and y[0]["ex"] == 3.57


# ── a split told twice ────────────────────────────────────────────────────────

def files(root, actions: list[tuple], announced: list[dict] = ()) -> None:
    import json
    (root / "data" / "nse_prices").mkdir(parents=True)
    pd.DataFrame(actions, columns=["symbol", "series", "kind", "ex_date", "price_factor"]).astype({"ex_date": "datetime64[ns]"}).to_parquet(root / "data" / "nse_prices" / "actions.parquet")
    (root / "data" / "corporate_actions_log.json").write_text(json.dumps({"announced": {"rows": list(announced)}}), encoding="utf-8")


def site(root) -> None:
    """The files of site_inputs, with two companies in them: AAA, and NEWCO, listed on 18 December 2026."""
    files(root, [("AAA", "EQ", "split", "2026-01-14", .2)])
    (root / "data" / "reference" / "nse").mkdir(parents=True)
    (root / "nse_index_rebuild" / "shares").mkdir(parents=True)
    put = lambda path, text: (root / path).write_text(text, encoding="utf-8")  # noqa: E731
    put("data/nse_market_caps.csv", "Symbol,MarketCap\nAAA,160000000000\nNEWCO,27000000000\n")
    put("data/reference/nse_classification.csv", "Symbol,Sector,Industry,Basic_Industry\nAAA,Power,Power,Power\n")
    put("data/reference/nse/equity_l.csv", "SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING\nAAA,Aaa Limited,EQ,03-JAN-2005\nNEWCO,Newco Limited,EQ,18-DEC-2026\n")
    put("nse_index_rebuild/shares/counts.csv", "ticker,from,shares,not_before,source\nNEWCO,2026-03-31,60000,2026-03-31,yearly_table\n")
    put("data/share_changes.csv", "date,symbol,shares,before\n2026-12-30,NEWCO,540000000,\n")
    results([USUAL] * 8).to_csv(root / "data" / "reference" / "screener_quarters.csv", index=False)


def test_a_split_that_two_lists_date_a_day_apart_is_one(tmp_path):
    """Ajmera Realty: ten rupees to two, on 14 January 2026 in one list and on 15 January in the other; the page had 98.40 crore shares for 19.68."""
    files(tmp_path, [("AAA", "EQ", "split", "2026-01-14", .2), ("AAA", "BE", "split", "2026-01-14", .2), ("AAA", "BE", "split", "2026-01-15", .2),
                     ("TWO", "EQ", "split", "2026-02-02", .5), ("TWO", "EQ", "bonus", "2026-02-03", .5), ("FAR", "EQ", "bonus", "2025-03-03", .5), ("FAR", "EQ", "bonus", "2026-03-03", .5)])
    steps = price_to_profit.split_steps(DAY, tmp_path)
    assert steps["AAA"] == [(T("2026-01-14"), 5.0)]
    assert len(steps["TWO"]) == 2 and len(steps["FAR"]) == 2        # a split and free shares, and free shares of two years, are two


# ── the number of shares from before a listing ────────────────────────────────

def owners(on: str, **more) -> dict:
    row = {"on": T(on), "of": [25.93, 34.44, 29.97, 9.66], "holders": 98868, "government": None}
    return {"each": [row], "now": row, "was": None, "year": False} | more


def test_the_shares_a_company_came_to_the_exchange_with_count_from_its_first_day(tmp_path):
    """Atomberg, listed on 18 December 2026: 59,957 shares to March, 54.87 crore seen on the 30th; its owners of the 18th each held "0.00 crore"."""
    from src.loaders import share_counts
    held = [(T("2026-03-31"), 59957 / 1e7), (T("2026-12-30"), 54.8723634)]
    g = NS(all=NS(day=DAY), inputs=inputs(results([USUAL]), shares=54.9, counts={"AAA": share_counts.from_listing(held, T("2026-12-18")), "LATE": held}))
    assert stock._owners_of(g, "AAA", owners("2026-12-18")) == [54.8723634]
    assert stock._owners_of(g, "LATE", owners("2026-12-18")) is None        # no day of a listing: the owners are said of each 100
    assert share_counts.from_listing(held, None) == held and share_counts.from_listing(held, pd.NaT) == held
    usual = [(T("2020-03-31"), 10.0), (T("2026-12-30"), 40.0)]
    assert share_counts.from_listing(usual, T("2026-12-18")) == usual       # four times as many is a large issue, and has its own day
    assert [n for _, n in share_counts.by_quarter(held, DAY)] == [54.8723634]


def test_the_sites_inputs_know_the_listing(tmp_path, monkeypatch):
    from src.core import config
    site(tmp_path)
    monkeypatch.setattr(config, "REPO_MCAP_FILE", str(tmp_path / "data" / "nse_market_caps.csv"))
    x = price_to_profit.site_inputs(DAY, pd.Series({"AAA": 100.0, "NEWCO": 50.0}), None, tmp_path)
    assert x.counts["NEWCO"] == [(T("2026-03-31"), .006), (T("2026-12-18"), 54.0)] and x.listed["NEWCO"] == T("2026-12-18")


def test_a_company_that_moved_to_the_main_board_is_no_new_one():
    """Swaraj Suiting came from NSE's small platform on 13 August 2026, traded there since 2022: 18.1 times its filed profit was 15.8. The quarters before a
    first listing are spread over today's shares, because what a company earned before it is bought on those; before a move nothing of the kind happened."""
    closes = pd.DataFrame({"AAA": 100.0, "NEWCO": 50.0, "OLD": 20.0}, index=pd.bdate_range("2024-09-30", DAY))
    closes.loc[:"2026-08-12", "NEWCO"] = float("nan")
    listed = {"AAA": T("2026-08-13"), "NEWCO": T("2026-08-13"), "OLD": T("2001-01-01"), "GONE": T("2026-03-02"), "NODAY": pd.NaT}
    days = price_to_profit.first_days(listed, DAY, closes)
    assert days == {"AAA": T("2024-09-30"), "NEWCO": T("2026-08-13"), "OLD": T("2001-01-01"), "GONE": T("2026-03-02")}
    assert price_to_profit.first_days(listed, DAY, None) == {k: v for k, v in listed.items() if k != "NODAY"}
    q = results([(120.0, 0.0, 160.0, 1.0)] * 3 + [(160.0, 0.0, 213.3, 1.0)])           # 120 crore shares, then 160
    of = lambda first: price_to_profit.table(["AAA"], inputs(q, listed={"AAA": first}))["filed"]["AAA"]  # noqa: E731
    assert of(days["AAA"]) == pytest.approx(25.0)
    assert of(days["NEWCO"]) == pytest.approx(100 / 3.25)


# ── words that were not true of a share on a list ─────────────────────────────

def said(**k) -> dict:
    from src.newlook.lib import stock_words
    from tests.test_s388_stock import share
    return stock_words.words(share(**k))[0]


def test_a_share_on_a_list_without_quarters_is_not_told_that_we_read_those_of_our_lists():
    """3B Blackbio, one of 253: on a list, its years are here and its quarters are not."""
    w = said(d__q=[], d__y=[{"e": "Mar 2025"}, {"e": "Mar 2026"}], earn=None, hundred=None)
    assert (w["k2"], w["l2"], w["h6"]) == ("No quarters here", "We have its yearly accounts, not its quarters.", "We have its years, not its quarters.")
    assert w["res"] == "Years to Mar 2026; we do not have its quarters" and w["l3"] == "We do not have its quarters." and w["agesum"].endswith(", no quarters.")
    assert "our four groups" not in str(w) and "We have no results" not in str(w)
    none = said(d__q=[], earn=None, hundred=None)
    assert none["l2"] == "We have none of it yet." and "our four groups" not in none["l2"]
    assert said(d__q=[], earn=None, hundred=None, lists=[])["l2"] == "We read the results of our four groups of companies."


def test_a_usual_day_of_trading_says_what_it_needs():
    """Ujin Pharma, listed a week ago, and Elcid Investments, which hardly trades: both on a list of ours."""
    young = said(d__use=[None, None], lists=[], young=["small", 5, "2027-03-24"], traded=5)
    assert young["s12"] == "What is traded on a usual day needs ten trading days with a trade; it has had five trading days."
    assert said(d__use=[None, None], traded=2)["l5"].startswith("What is traded on a usual day needs ten trading days with a trade; it has had two trading days in the last twenty.")
    assert said(d__use=[None, None], lists=[], traded=None)["s12"].endswith("for our four groups of companies.")
    assert said(d__use=[None, None], traded=None)["s12"] == "What is traded on a day: we do not have it."


def test_a_sector_nobody_gave_is_no_sector():
    """458 shares: "All of not given, on the Screener"."""
    from src.newlook.lib import names, stock_words
    assert names.sector_or_none(None) is None and names.sector_or_none(float("nan")) is None and names.sector_or_none("Realty") == "Property"
    w = said(sector=None, d__sec=[None] * 4)
    assert w["sec1"] is None and w["sector"] == "the middle share of its sector" and "None" not in str({k: v for k, v in w.items() if k != "sec1" and v is not None})
    assert "not given" not in str(w).lower() and stock_words.middle_of("Power", "company") == "the middle power company"


def test_a_hole_in_our_file_is_not_laid_on_the_company():
    """FACT: our last quarter is December 2025, and it has reported three since; "was due by 30 May; we do not have it"."""
    w = said(later=["2026-09-30", "2026-11-13"], reported="2026-01-28", due=T("2027-02-14"))
    assert w["when"] == [["Reported", "13 November, the quarter to September 2026; we do not have its figures"], ["Next result", "by 14 February; not announced"]]
    assert said(who={"kind": "gone"}, lists=[], on=False, due=T("2026-05-30"), reported="2025-11-13")["when"] == [["Reported", "13 November 2025, 412 days ago"]]
    assert said(due=None)["when"][1] == ["Next result", "we do not have its day"]


def test_the_newest_report_is_found_by_its_hour():
    told = pd.DataFrame({"symbol": ["AAA"] * 3 + ["BBB"], "quarter": [T("2025-12-31"), T("2026-06-30"), T("2026-09-30"), T("2026-09-30")],
                         "told": [T("2026-01-28 14:42"), T("2026-08-14 15:07"), T("2026-11-13 13:30"), T("2026-10-29 16:21")]})
    g = NS(told=told)
    assert stock.told_since(g, {"AAA"}, T("2025-12-31")) == ["2026-09-30", "2026-11-13"]
    assert stock.told_since(g, {"BBB"}, T("2026-09-30")) is None and stock.told_since(g, {"AAA"}, None) is None


# ── a file the night did not bring ────────────────────────────────────────────

LOST = {"nse_market_caps.csv": "data/nse_market_caps.csv", "equity_l.csv": "data/reference/nse/equity_l.csv", "corporate_actions_log.json": "data/corporate_actions_log.json",
        "nse_prices/actions.parquet": "data/nse_prices/actions.parquet"}


@pytest.mark.parametrize("name", LOST)
@pytest.mark.parametrize("broken", [False, True])
def test_a_missing_file_costs_its_own_part_and_says_so(tmp_path, monkeypatch, name, broken):
    """Each stopped Dashboard and Screener as a whole."""
    from src.core import config
    site(tmp_path)
    monkeypatch.setattr(config, "REPO_MCAP_FILE", str(tmp_path / "data" / "nse_market_caps.csv"))
    whole = price_to_profit.site_inputs(DAY, prices := pd.Series({"AAA": 100.0, "NEWCO": 50.0}), None, tmp_path)
    (tmp_path / LOST[name]).unlink()
    if broken:
        (tmp_path / LOST[name]).write_text("<html>503</html>", encoding="utf-8")
    told: list[str] = []
    monkeypatch.setattr(price_to_profit.logger, "warning", lambda text, *a: told.append(text % a))
    x = price_to_profit.site_inputs(DAY, prices, None, tmp_path)
    told = [m for m in told if m.startswith("New look:")]        # a machine without R2 also says how old its closes are
    assert len(told) == 1 and name in told[0]
    t = price_to_profit.table(["AAA"], x).loc["AAA"]
    if name.endswith("actions.parquet"):        # which profit a share is of another number of shares is not known: no times at all, rather than some wrong ones
        assert t["filed"] is None and t["why_filed"] == t["why_without"] == "not clear: the list of splits is not here"
        assert price_to_profit.middle(price_to_profit.table(["AAA"], x)) is None
    else:
        assert t["filed"] == price_to_profit.table(["AAA"], whole).loc["AAA", "filed"] == pytest.approx(10.0)
    assert (x.listed == {}) is (name == "equity_l.csv") and (x.steps == whole.steps) is not name.endswith("actions.parquet")
    assert x.shares_now.isna().all() == (name == "nse_market_caps.csv")


def test_small_words():
    """"1 times", "0 times", "412 days ago" without its year, and names that name nobody."""
    from src.newlook.lib import names, stock_words
    assert [stock_words.times(v) for v in (.02, .44, 1.04, 1.5, 2.4, 131.2)] == ["less than 0.1 times", "0.4 times", "1.0 times", "2 times", "2 times", "131 times"]
    assert said(reported="2026-11-05")["when"][0] == ["Reported", "5 November, 55 days ago"] and said(reported="2025-11-13")["when"][0] == ["Reported", "13 November 2025, 412 days ago"]
    short = names.shorts({"21STCENMGM": "21st Century Management Services", "FACT": "Fertilisers and Chemicals Travancore", "FIBE": "Social Worth Technologies", "63MOONS": "63 Moons Technologies"})
    assert short == {"21STCENMGM": "21st Century", "FACT": "FACT", "FIBE": "Fibe", "63MOONS": "63 Moons"}


def test_two_quarters_in_a_row_with_one_number_of_shares_have_it():
    """BPL Pharma: 2.4 crore shares in its last two years, a fifth of that in those before."""
    rows = [(10.0, 0.0, 13.0, 20.0)] * 5 + [(-44.0, 10.0, -59.0, -18.33), (-27.0, 9.0, -36.0, -11.88)]
    over = price_to_profit.spread_over("AAA", None, list(ENDS[-7:]), [r[0] for r in rows], [r[3] for r in rows])
    assert over[-2:] == pytest.approx([44 / 18.33, 27 / 11.88])
    assert price_to_profit.business_a_share(0.0, 44.0, 38.4, 30.7) == pytest.approx(38.4 / 30.7)        # 0.00 beside 44 crore is a gap in the file
    assert price_to_profit.business_a_share(0.0, 1.0, -33.75, 288.0) == pytest.approx(-34.75 / 288)


def test_without_the_list_of_splits_no_page_says_there_was_none():
    assert said(taken=None)["checks"].endswith("; the list of splits is not here") and said(taken="")["checks"].endswith("; no split or new shares to adjust for")


def test_without_the_exchanges_list_of_shares_the_screener_can_count_it(tmp_path, monkeypatch):
    """Its index had no letters, and the Screener stopped at the count of the listed."""
    from src.newlook.lib import listed
    monkeypatch.setattr(listed, "NSE", tmp_path)
    nse = listed.Listed.nse.func(NS())
    assert len(nse) == 0 and nse.index.str.contains("-RE").sum() == 0


def _year(net, x, eps, ex):
    days = ("2025-06-30", "2025-09-30", "2025-12-31", "2026-03-31")
    return stock.years_of([{"e": e, "sales": 100.0, "net": a, "x": b, "eps": c, "ex": d, "asfiled": False} for e, a, b, c, d in zip(days, net, x, eps, ex, strict=True)], False)[-1]


def test_a_year_of_quarters_over_different_numbers_of_shares_keeps_the_sign_of_its_crores():
    # a loss of 7.5 crore over the many shares after an issue, a profit of 6.25 over the few before it: added up, the year "earned" 31 paise a share
    got = _year([0.0, 0.0, 4.0, -114.0], [0.0, 0.0, 6.25, -7.5], [0.08, 0.02, 1.6, -30.25], [0.08, 0.02, 2.2, -1.99])
    assert got["x"] == pytest.approx(-1.25, abs=.001) and got["ex"] == pytest.approx(-28.55 * 1.25 / 110, abs=.0001)
    usual = _year([10.0, 10.0, 10.0, 10.0], [8.0, 8.0, 8.0, 8.0], [1.0, 1.0, 1.0, 1.0], [.8, .8, .8, .8])
    assert usual["ex"] == pytest.approx(3.2)                                            # nothing to mend: the four added up
    owners = _year([2.0, 0.0, 0.0, 0.0], [136.0, 0.0, 0.0, 0.0], [-41.7, 0.0, 0.0, 0.0], [-3.98, 0.0, 0.0, 0.0])
    assert owners["ex"] == pytest.approx(-3.98)                                         # the group earned, its owners lost: two signs as filed


def test_a_quarter_of_one_whole_crore_whose_signs_cannot_both_be_true_stands_as_filed():
    """Sundrop, January to March 2024: 1 crore and 0.61 rupees a share as filed, the business lost 1.01 crore; over today's shares that was +0.07 rupees."""
    lost, clear, fine = (quarters([USUAL] * 7 + [r])[-1] for r in ((1.0, 2.68, 2.0, 0.61), (7.0, 20.0, 9.0, 0.61), (1.25, 2.68, 2.0, 0.61)))
    assert lost["x"] == pytest.approx(-1.01, abs=.01) and lost["asfiled"] and lost["eps"] == 0.61
    assert not clear["asfiled"] and not fine["asfiled"]                                 # a larger profit, or one told to a hundredth of a crore, gives the number of shares


@pytest.mark.parametrize(("today", "is_"), [(30.49, None), (1.2, [1.013]), (1.0, [1.013]), (.6, None), (None, [1.013])])
def test_a_number_of_shares_far_from_todays_is_not_written(today, is_):
    """Encube, listed on 10 December 2026: 1.013 crore shares by its balance sheet of March, 30.49 by NSE's market value; the page drew "0.72 crore" for its
    main owners. Twelve pages, eleven of them just listed. Without a market value the count stands."""
    g = NS(all=NS(day=DAY), inputs=inputs(results([USUAL]), shares=today, counts={"AAA": [(T("2026-03-31"), 1.013)]}))
    assert stock._owners_of(g, "AAA", owners("2026-12-10")) == is_
