"""S388, step 19: promises of the to-do list held by a test: each list beside its own index (S372), one way of saying how near a rule is
(S369, 3), the six shares whose profit was read before a split (S369, 1), a sector spelled two ways (S369, 9)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.newlook.figures import actions, dashboard
from src.newlook.lib import book_figures as bf
from src.newlook.lib import names, past_prices, price_to_profit, shares, stock_words, yardstick
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp


def _plain(v: str) -> str:
    return v.replace("\u00a0", " ").replace("\u2212", "-")


# ── S372: each list against its own index ─────────────────────────────────────

def test_the_smaller_companies_stand_beside_the_microcap_250():
    assert yardstick.INDEX["smaller_companies"] == (bf.MICRO, "Nifty Microcap 250") == ("nifty_microcap_250", "Nifty Microcap 250")
    assert yardstick.INDEX["total_market"][0] == dashboard.MARKET == "nifty_total_market"


def test_the_line_after_a_change_of_shares_names_the_lists_own_index():
    piece = (cut("actions", "const OWNIX=", "\n") + "const T_={},put=(k,t)=>{T_[k]=t};" + cut("actions", "function since(){", "/* ---------- 9.")
             + ";since();const out=T_.since2;")
    days = [["2026-12-01", 0, 0, 0]] * 12 + [["2026-12-31", -15.42, -14.53, -3.84]]
    lists = [dict(L=dict(ix=ix, last=None, since=dict(days=days, left=[0] * 7, came=[0] * 7))) for ix in ("Nifty Microcap 250", "Nifty Total Market")]
    small, market = map(_plain, said(piece, lists))
    assert "the seven that came in fell 14.5%, the Nifty Microcap 250 3.8%" in small and "the nearest there is" in small
    assert "the Nifty Total Market 3.8%" in market and "nearest" not in market


def test_since_a_change_counts_the_index_it_is_given():
    days = pd.bdate_range("2026-12-01", periods=3)
    px = pd.DataFrame({"A": [100, 110, 120.0], "B": [50, 50, 45.0]}, index=days)
    got = actions.since({"day": "2026-12-01", "left": [["A"]], "came": [["B"]]}, px, pd.Series([200, 190, 180.0], index=days), days[-1])
    assert [d[3] for d in got["days"]] == [0, -5, -10]


def test_four_days_of_the_smaller_companies_stand_beside_their_index_and_next_to_nothing_is_not_doubled():
    piece = ("const MKT='Nifty Total Market',LISTS={x:{ix:IX}},host={innerHTML:''},r1=v=>+v.toFixed(1),f1=(k,t)=>t;"
             + cut("dashboard", "function ruler(v,k,fw){", "function liveChart").replace("$('#four')", "host")
             + "ruler({listFour:A,four_:B,idxFour:C,asOf:'2026-12-31'},'x',{rank:0,say:'An ordinary few days.'});const out=host.innerHTML.split('<p class=\"say\">')[1].replace('</p>','');")
    own, market = dict(n="Nifty Microcap 250", own=1), dict(n="Nifty Total Market")
    small, level, far, twice = map(_plain, said(piece, [dict(IX=own, A=-8.2, B=-.14, C=-1.49), dict(IX=own, A=1.0, B=-.14, C=.02), dict(IX=market, A=-5.8, B=-.14, C=-.14),
                                                        dict(IX=market, A=-8.0, B=-3.1, C=-3.1)]))
    """S436: what the portfolio lost stands as large as the market's fall, with its own mark on the one scale; the words say where."""
    assert small == "Ordinary for the market. On the same scale the portfolio\u2019s fall is extreme; how often it falls this much is not counted. Its index, the Nifty Microcap 250, fell 1.5%."
    assert level == "Ordinary for the market. Its index, the Nifty Microcap 250, did not move."
    assert "the portfolio\u2019s fall is rare; how often it falls this much is not counted" in far and "the portfolio\u2019s fall is extreme" in twice


def test_a_list_wholly_in_cash_is_held_against_its_own_index_too():
    e = dict(day="2027-01-29", since="2026-10-01", sold=20, a=-44.2, b=-43.8)
    micro, market = map(_plain, said("const out=INCASH(e);", [dict(e=e | dict(ix="Nifty Microcap 250")), dict(e=e)]))
    assert micro.endswith("it lost 44.2%; the Nifty Microcap 250 lost 43.8%.") and market.endswith("the market lost 43.8%.")


# ── S369, 1: a profit read before a split or free shares ──────────────────────

# The company's last four quarters as our file had them on 25 November 2026 (profit in crore, profit a share, other income, tax, before tax); NSE's own close
# of 31 December; its market value of that day in crore; the day it was split or gave free shares and how many one became. By hand: price over the four
# profits a share, each divided by that number.
SIX = {
    "BOSCHLTD": ([533, 570, 814, 840], [180.58, 193.26, 275.83, 284.95], [200, 156, 234, 227], [25, 30, 25, 25], [709, 808, 1086, 1122], 2855.0, 168422.7, "2026-12-23", 20, 61.1),
    "TECHM": ([1119, 1356, 1486, 1610], [11.45, 13.82, 14.95, 16.18], [-293, -205, -106, -7], [26, 24, 27, 30], [1505, 1791, 2042, 2296], 918.0, 180048.3, "2026-11-30", 2, 32.6),
    "CHOICEIN": ([66, 68, 61, 69], [2.56, 2.71, 2.48, 3.01], [5, 7, 9, 6], [29, 22, 24, 26], [92, 87, 80, 94], 363.85, 16248.4, "2026-12-18", 2, 67.6),
    "INTERARCH": ([37, 37, 28, 31], [22.22, 21.82, 16.84, 18.25], [4, 5, 3, 4], [26, 32, 25, 25], [50, 54, 38, 41], 260.05, 2338.3, "2026-11-30", 5, 16.4),
    "SPAL": ([27, 19, 25, 37], [10.74, 7.35, 9.91, 14.76], [6, 4, 4, 4], [27, 30, 31, 25], [37, 26, 36, 49], 225.45, 2833.8, "2026-12-10", 5, 26.4),
    "SBCL": ([22, 26, 33, 35], [3.85, 4.52, 5.75, 6.03], [2, 4, 6, 4], [25, 25, 25, 26], [30, 35, 44, 47], 378.6, 6542.7, "2026-12-24", 3, 56.4),
}


@pytest.mark.parametrize("symbol", SIX)
def test_a_split_after_the_profit_was_read_is_counted_in(symbol):
    net, eps, other, tax, before, close, value, ex, became, times = SIX[symbol]
    q = pd.DataFrame({"symbol": symbol, "quarter_end": pd.to_datetime(["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"]), "fetched": T("2026-11-25"), "basis": "consolidated",
                      "sales_label": "Sales", "net_profit": net, "eps": eps, "other_income": other, "tax_pct": tax, "pbt": before}).astype(
        {c: float for c in ("net_profit", "eps", "other_income", "tax_pct", "pbt")})
    kinds = pd.DataFrame({"Sector": "x", "Industry": "x", "Basic_Industry": "x"}, index=[symbol])
    got = price_to_profit.table([symbol], price_to_profit.Inputs(day=T("2026-12-31"), quarters=q, price=pd.Series({symbol: close}), shares_now=pd.Series({symbol: value / close}),
                                                                 sector=kinds, steps={symbol: [(T(ex), float(became))]}))
    assert got.at[symbol, "filed"] == pytest.approx(close / (sum(eps) / became), rel=.01) == pytest.approx(times, abs=.4)


# ── S369, 2: a low tax bill that lifts the profit ─────────────────────────────

def test_itcs_quarter_of_the_split_off_hotels_is_marked_and_nothing_is_compared_with_it():
    """January to March 2025: 8% tax and ₹15,391 crore of other income, as the company filed it (crore rupees). The quarter is marked; the
    quarters round it are not; the profit before tax goes to the page beside the profit after it."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import stock
    rows = [("2024-03-31", 17038, 6302, 868, 6774, 23, 5191, 4.10), ("2024-06-30", 17778, 6545, 771, 6903, 25, 5177, 4.08), ("2024-09-30", 19990, 6552, 690, 6811, 26, 5054, 3.99),
            ("2024-12-31", 18790, 6362, 803, 6740, 26, 5013, 3.94), ("2025-03-31", 18765, 6519, 15391, 21489, 8, 19808, 15.76), ("2025-06-30", 21495, 6816, 751, 7128, 25, 5343, 4.19),
            ("2025-09-30", 19502, 6695, 739, 6979, 26, 5187, 4.09), ("2025-12-31", 20047, 6883, 322, 6754, 26, 5018, 3.94), ("2026-03-31", 17825, 6924, 700, 7173, 24, 5470, 4.30),
            ("2026-06-30", 19114, 5181, 1148, 5861, 23, 4509, 3.51), ("2026-09-30", 20269, 5645, 579, 5695, 26, 4229, 3.33)]
    q = pd.DataFrame(rows, columns=["quarter_end", "sales", "operating_profit", "other_income", "pbt", "tax_pct", "net_profit", "eps"])
    q = q.assign(quarter_end=pd.to_datetime(q["quarter_end"]), symbol="ITC", basis="consolidated", sales_label="Sales", fetched=T("2026-11-25")).astype(dict.fromkeys(q.columns[1:], float))
    kinds = pd.DataFrame({"Sector": "x", "Industry": "x", "Basic_Industry": "x"}, index=["ITC"])
    g = NS(quarters=q, inputs=price_to_profit.Inputs(day=T("2026-12-31"), quarters=q, price=pd.Series({"ITC": 300.0}), shares_now=pd.Series({"ITC": 1250.0}), sector=kinds, steps={}))
    sent, years, _ = stock.quarters_of(g, "ITC")
    assert [r["e"] for r in sent if r.get("odd")] == ["2025-03-31"]
    assert [r["pbt"] for r in sent] == list(q["pbt"])
    assert "looks as if a one-off is in it" in cut("stock", "if(o1.length)out.push(", "\n")


# ── S373: one average of 200 days ─────────────────────────────────────────────

def _year_of(closes: pd.Series):
    from types import SimpleNamespace as NS
    ranking = pd.DataFrame({"Symbol": ["ITC"], "Market Cap (Cr)": [1.0], "Horizons Scored": [5], "CMP": [float(closes.iloc[-1])], "52W High": [float(closes.max())],
                            "% 50 EMA": [1.0], "% 200 EMA": [-.3], "% High": [-2.0]})
    return NS(ranking=ranking, deep=closes.to_frame("ITC"), as_of=closes.index[-1], system="750")


def test_the_guides_line_of_200_days_ends_where_the_rules_own_average_stands(monkeypatch):
    """ITC, 31 December 2026: the picture's line stood at 297.70, the sentence under it said 0.3% under (297.25)."""
    from src.engine import exit_watch, model_record
    from src.newlook.figures import guide
    days = pd.bdate_range("2021-01-01", "2026-12-31")
    closes = pd.Series(300 + 60 * np.sin(np.arange(len(days)) / 90), index=days)
    record = closes["2024-09-30":] * np.where(np.arange(len(closes["2024-09-30":])) % 5, 1.0, 1.004)         # the record's file differs a little from the long one
    monkeypatch.setattr(past_prices, "daily", lambda own, wanted, since: (closes.to_frame("ITC"), None))
    monkeypatch.setattr(model_record, "average_closes", lambda deep, system: record.to_frame("ITC"))
    got = guide.averages(_year_of(closes))
    rule = exit_watch.with_exit_average(pd.DataFrame({"Symbol": ["ITC"], "CMP": [float(closes.iloc[-1])]}), record.to_frame("ITC"))["% 200 EMA"].iloc[0]
    assert (got["close"] / got["a200"][-1] - 1) * 100 == pytest.approx(rule, abs=.01) and None not in got["a200"]


# ── S363: how much of a profit is other income ───────────────────────────────

def test_other_income_is_named_from_a_quarter_up_on_the_stock_page_as_on_the_screener():
    from tests.test_s388_stock import said as stock
    says = lambda n: stock(earn__other=n)[0]["small"]  # noqa: E731
    assert "its price to profit on the Screener; 39% of that profit is other income." in says(39) and "; 25% of that profit" in says(25)
    assert all("of that profit" not in says(n) and "its price to profit on the Screener." in says(n) for n in (24, 5, None))
    assert stock_words.other_part({"other": -12}) == ""
    assert "r.other>=25?`as filed. ${r.other}% of this profit is other income${r.other_was?', '+r.other_was:''}`" in cut("screener", "D('Price to profit", ")].join('')")


def test_the_part_that_is_other_income_is_rounded_as_every_figure_is():
    """Hindustan Unilever, four quarters to September 2026: 4,187 of 15,073 crore, 27.8 in 100."""
    row = pd.Series({"why_filed": None, "why_without": None, "lender": None, "profit_a_share": 100.0, "business_a_share": 72.22, "filed": 33.1, "without": 45.9})
    assert shares._in_times(row)["other"] == 28


# ── S369, 9 and 3 ─────────────────────────────────────────────────────────────

def test_the_two_shares_of_tata_motors_are_told_apart_on_every_page_and_in_every_picture():
    """S374. The Sectors page printed "Tata Motors" for the trucks and "Tata Motors Passenger Vehicles" for the cars; a picture's short
    name was "Tmpv". The names now stand in the one table of names, which every page reads."""
    named = {"TMPV": "Tata Motors Passenger Vehicles Limited", "TMCV": "Tata Motors Limited", "TATASTEEL": "Tata Steel Limited"}
    full = {s: names.full(s, n) for s, n in named.items()}
    assert full == {"TMPV": "Tata Motors (cars)", "TMCV": "Tata Motors (trucks)", "TATASTEEL": "Tata Steel"}
    assert names.shorts(full) == {"TMPV": "Tata (cars)", "TMCV": "Tata (trucks)", "TATASTEEL": "Tata Steel"}


def test_a_sector_spelled_two_ways_is_one_sector():
    for a, b in (("Oil Gas & Consumable Fuels", "Oil, Gas & Consumable Fuels"), ("Media Entertainment & Publication", "Media, Entertainment & Publication")):
        assert names.sector(a) == names.sector(b) != a


def test_how_near_a_rule_is_comes_from_one_function_on_dashboard_actions_and_portfolio():
    import inspect

    from src.newlook.figures import portfolio
    assert all("nearest(" in inspect.getsource(m) for m in (actions, portfolio, bf.holdings))
