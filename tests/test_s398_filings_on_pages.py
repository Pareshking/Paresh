"""S398, S363, S364: what the new pages say with the parts of each quarter's profit as filed (src/newlook/lib/profits.py, price_to_profit.py, shares.py)."""
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.loaders import result_parts as rp
from src.newlook.figures import stock
from src.newlook.lib import book_figures, price_to_profit, profits, shares, stock_words

T = pd.Timestamp
ENDS = [T("2026-09-30") - pd.offsets.QuarterEnd(k) for k in range(12)][::-1]
END, WAS = ENDS[-1], ENDS[-5]


def quarters(symbol="AAA", net=100., told=4, other=40., basis="consolidated", label="Sales", **lines):
    """Twelve quarters of our file: profit `net`, other income `other`, a tax of a quarter. The last `told` have a filing, in which other income proper is
    half of ours and the rest the part of companies held in part; `lines` are more of its lines, a figure or one for each of those quarters."""
    q = pd.DataFrame({"symbol": symbol, "quarter_end": ENDS, "fetched": END + pd.Timedelta(days=20), "basis": basis, "sales_label": label, "sales": 1000., "operating_profit": 150.,
                      "other_income": other, "pbt": round(net / .75), "tax_pct": 25., "net_profit": net, "eps": net / 10})
    f = pd.DataFrame(np.nan, index=q.index, columns=[f"f_{c}" for c in rp.FIGURES])
    here = q.index[len(q) - told:]
    plain = dict(sales=1000., other=other / 2, once=0., assoc=other / 2, regul=0., gone=0., pbt=(net - other / 2) / .75, tax=(net - other / 2) / 3, net=net, owners=net)
    for k, v in {**plain, **lines}.items():
        f.loc[here, f"f_{k}"] = v
    return q.join(f)


def inputs(q, kinds=("Capital Goods", "x", "x"), day="2026-12-24", **more):
    who = list(q["symbol"].unique())
    return price_to_profit.Inputs(day=T(day), quarters=q, price=pd.Series(800., index=who), shares_now=pd.Series(10., index=who),
                                  sector=pd.DataFrame([kinds] * len(who), index=who, columns=["Sector", "Industry", "Basic_Industry"]), **more)


def count(q, **more):
    return price_to_profit.table(["AAA"], inputs(q, **more)).loc["AAA"]


# ---- growth: one way of counting, and only from a profit that bears it ----
def test_two_quarters_are_set_side_by_side_by_one_way_of_counting():
    q = quarters(told=4)                                # the filings begin after the quarter a year ago
    c = profits.counted(q)
    assert c["core"].round(1).tolist() == [70.] * 8 + [85.] * 4 and c["ours"].round(1).tolist() == [70.] * 12
    assert profits.growth(q, END).loc["AAA", ["now", "was", "growth"]].round(1).tolist() == [70, 70, 0]           # not 85 on 70
    assert profits.growth(quarters(told=8), END).loc["AAA", ["now", "was", "growth"]].round(1).tolist() == [85, 85, 0]
    wide = profits.wide(pd.concat([q, quarters("BBB", told=12)], ignore_index=True))
    a, b = wide.alike(END, WAS)
    assert a.round(1).to_dict() == b.round(1).to_dict() == {"AAA": 70, "BBB": 85}
    a, b = wide.four().alike(END, WAS)
    assert a.round(1).to_dict() == b.round(1).to_dict() == {"AAA": 280, "BBB": 340}


def test_no_per_cent_from_a_small_profit_in_whole_crores():
    """S364: from 20 crore a growth counted in whole crores can be five points off."""
    small = profits.growth(quarters(net=20., other=0., told=0), END).loc["AAA"]
    assert small["small"] and small["growth"] != small["growth"] and book_figures.drawn(small) == "no figure"
    assert round(small["about"]) == 0                                                                          # for the middle of many it counts (`about`)
    assert profits.growth(quarters(net=30., other=0., told=0), END).at["AAA", "growth"] == 0
    assert profits.growth(quarters(net=20., other=0., told=8), END).at["AAA", "growth"] == 0                   # both from filings: exact
    assert profits.growth(quarters(net=20.25, other=0., told=0), END).at["AAA", "growth"] == 0                 # our file has it finer than crores
    row = lambda q: shares.earned(["AAA"], q, END, inputs(q), set())["AAA"]  # noqa: E731
    q = quarters(net=20., other=0., told=0)
    assert (row(q)["profit"], row(q)["profit_why"]) == (None, "too small") and row(quarters(net=20., other=0., told=8))["profit"] == 0
    q.loc[11, "eps"] = 1.6                              # 12.5 crore shares where a year ago there were 10: told all the same
    b = shares.earned(["AAA"], q, END, inputs(q, counts={"AAA": [(WAS, 10.), (END, 12.5)]}), set())["AAA"]
    assert (b["share"], round(b["more"])) == (None, 25) and "25% more shares in a year" in shares.flags(b)


def test_nothing_a_year_ago_is_too_small_and_no_loss():
    """S399: Sigma Advanced Systems, of the 4 crore it filed for July to September 2025 nothing is left without other income; the Screener
    called that a loss."""
    def told(other):
        q = quarters(net=40., other=0., told=0)
        q.loc[7, ["net_profit", "other_income", "pbt", "eps"]] = [3., other, other + 1, .3]
        return shares.earned(["AAA"], q, END, inputs(q), set())["AAA"] | {"was": profits.counted(q)["core"].iloc[7]}
    nought, loss = told(4.), told(12.)
    assert nought["was"] == 0 and (nought["profit"], nought["profit_why"], nought["share"], nought["np0"]) == (None, "too small", None, None)
    assert shares._a_share(None, 30., 3., 3., 0., 30., 0., None, None, None, "AAA", T("2025-09-30"), END, True)["share_why"] is None       # 0.00 a share is no loss
    assert loss["was"] < 0 and (loss["profit_why"], loss["np1"], loss["np0"]) == ("loss a year ago", 40, 3)


# ---- price in times of profit ----
def test_the_price_is_counted_on_the_filings_lines():
    assert count(quarters(told=0))["without"] == pytest.approx(800 / 28) and count(quarters())["without"] == pytest.approx(800 / 34)       # 40 is taken out of 100, or 20
    q = quarters(once=[0., -40., 0., 0.])               # a loss of 40 that saved 10 of tax: as filed 70 of 100
    q.loc[9, ["net_profit", "pbt", "eps", "f_net", "f_owners", "f_pbt", "f_tax"]] = [70., 93., 7., 70., 70., 80 / .75 - 40, 20 / .75 - 10]
    assert count(q)["without"] == pytest.approx(800 / 34) and count(q)["filed"] == pytest.approx(800 / 37)


def test_who_bore_a_large_one_off_is_read_from_the_outside_owners():
    """Of 100 a quarter the outside owners have 20. A loss of 50 was the group's own where they still have 20 (Grasim's mill), theirs as well where they lost."""
    def rows(outside):
        net = [100.] * 7 + [50.]
        return [NS(quarter_end=e, f_net=n, f_owners=n - o, eps=(n - o) / 10, net_profit=n, w_before=100., w_once=w)
                for e, n, o, w in zip(ENDS[-8:], net, [20.] * 7 + [outside], [0.] * 7 + [-50.])]
    own, _, _ = price_to_profit._borne(rows(20.)[-4:], rows(20.), .8)
    shared, _, _ = price_to_profit._borne(rows(-5.)[-4:], rows(-5.), .8)
    assert own == [0, 0, 0, -50] and shared == [0, 0, 0, -25]
    assert price_to_profit.of_one_share(rows(20.), [100.] * 8) == pytest.approx([8.] * 8)                      # the year's own business: 80 on 10 crore shares


def test_a_year_of_loss_does_not_invent_outside_owners():
    """Symphony, January to March 2026: a one-off of 157 crore, a loss of 218. All of it is its owners', and a share's business earned 4.25 rupees; its picture showed a loss of 4.74,
    for its filed quarters came to a loss together and a quarter of everything went to owners there are not."""
    rows = [NS(quarter_end=e, f_net=n, f_owners=n, eps=n / 6.867, net_profit=n, w_before=50., w_once=w) for e, n, w in zip(ENDS[-4:], (42., -218., 40., 24.), (0., -156.75, 0., 0.))]
    assert price_to_profit.of_one_share(rows, [18., 29.25, 30., 18.]) == pytest.approx([v / 6.867 for v in (18., 29.25, 30., 18.)])


def test_a_wrong_owners_line_is_found_by_the_profit_a_share():
    """10 crore shares. Kirloskar Brothers' filing of June 2025 has the outside owners' part in the owners' line; PI Industries' another profit in it."""
    part = lambda owners, eps=9., net=100.: price_to_profit.owners_part(quarters(told=1, net=net, owners=owners).assign(eps=eps), inputs(quarters())).iloc[-1]  # noqa: E731
    assert part(90.) == 90 and part(91.5) == 91.5               # the line holds
    assert part(10.) != part(10.) and part(-90.) != part(-90.)  # neither it nor the whole profit fits what a share earned: not known
    assert part(3., eps=10.) == 100 and part(0., eps=9.95) == 100 and part(130., eps=10.) == 100 and part(2., eps=9.6) == pytest.approx(96)
    assert part(100., eps=16.) == 100                           # listed in the quarter: the shares of the day say little
    q = quarters(told=4, owners=[90., 10., 90., 90.]).assign(eps=9.)
    assert [round(r["ex"], 1) for r in stock.quarters_of(NS(quarters=q, inputs=inputs(q)), "AAA")[0][-4:]] == [7.7] * 4


def test_a_company_that_lives_on_its_customers_is_no_holding_company():
    """S398, 6: the exchange calls Choice, a broker, a holding company."""
    kinds = ("Financial Services", "Finance", "Holding Company")
    def lender(**v):
        return count(quarters(**v), kinds=kinds)["lender"]
    assert lender(told=0) == "a holding company"                                                               # no filing says another thing
    assert lender(lent=50., dividend=0., held=0.) is None and lender(lent=700., dividend=100., held=0., assoc=0.) == "a holding company"
    assert lender(lent=550., assoc=0.) == "a lender"                                                           # 45 of 100 from customers, 55 interest: Bajaj Finserv
    g = NS(quarters=quarters(lent=50.), inputs=inputs(quarters(lent=50.), kinds))
    assert stock.own_business(g, "AAA", "Sales") is None
    from src.newlook.lib import company
    assert company.trade(None, "Holding Company", handles=True) == "passes" and company.trade(None, "Holding Company") is None and company.trade("a holding company", "Holding Company") == "a holding company"
    assert company.handles("AAA", quarters(lent=150.)) and not company.handles("AAA", quarters(lent=50.)) and not company.handles("AAA", quarters(told=0)) and company.handles("CHOICEIN", quarters())


# ---- what other income was (S363) ----
@pytest.mark.parametrize(("lines", "said"), [
    (dict(once=[0., 0., 300., 0.]), "mostly a one-time gain"),
    (dict(gone=[0., 300., 0., 0.]), "mostly from a business sold or split off"),
    (dict(interest=[np.nan, 20., np.nan, 30.], dividend=[np.nan, 5., np.nan, 5.], paper=[np.nan, 2., np.nan, 0.]), "mostly interest and investments"),
    (dict(interest=[np.nan, 5., np.nan, 2.], paper=[np.nan, 33., np.nan, 30.]), "mostly a gain on paper: what it holds rose in price"),
    (dict(interest=[np.nan, 2., np.nan, 2.]), None),                            # most of it is not told
    (dict(interest=[np.nan, 400., np.nan, 400.]), None),                        # a lender's own interest: more than the whole line
    ({}, None)])
def test_what_the_other_income_was(lines, said):
    g = quarters(told=8, **{k: [np.nan] * 4 + list(v) for k, v in lines.items()}).join(pd.Series(True, index=range(12), name="told")).set_index("quarter_end")
    g["told"] = g["f_net"].notna()
    assert shares.KIND.get(shares.what_it_was(g, ENDS[-4:])) == said


def test_the_sentence_says_it_from_a_quarter_up():
    assert stock_words.other_part({"other": 31, "other_was": "mostly a one-time gain"}) == "; 31% of that profit is other income, mostly a one-time gain"
    assert stock_words.other_part({"other": 31, "other_was": None}) == "; 31% of that profit is other income" and stock_words.other_part({"other": 24, "other_was": None}) == ""
    q = quarters(told=4, other=60., interest=[np.nan, 50., np.nan, 50.])
    assert shares.earned(["AAA"], q, END, inputs(q), set())["AAA"]["other_was"] is None                        # 22%: under a quarter
    q = quarters(told=8, other=60., assoc=0., interest=[np.nan, 180., np.nan, 90.] * 2)
    q.loc[q["f_net"].notna(), ["f_other", "f_pbt", "f_tax"]] = [60., 400 / 3, 100 / 3]
    b = shares.earned(["AAA"], q, END, inputs(q), set())["AAA"]
    assert (b["other"], b["other_was"]) == (45, "mostly interest and investments")


# ---- the stock page ----
def test_the_stock_page_sends_both_ways_of_a_filed_quarter_where_one_beside_it_has_none():
    q = quarters(told=5)
    g = NS(quarters=q, inputs=inputs(q))
    sent, years, about = stock.quarters_of(g, "AAA")
    assert about["lender"] is False and [bool(r.get("told")) for r in sent] == [False] * 7 + [True] * 5
    assert (sent[0]["x"], sent[-1]["x"], sent[-1]["alt"]["x"]) == (70, 85, 70) and sent[-1]["ex"] == pytest.approx(8.5)
    assert years[-1]["e"] == "TTM" and years[-1]["told"] and (years[-1]["x"], years[-1]["alt"]["x"]) == (340, 280)
    drawn = stock.as_filed(sent)
    assert ["alt" in r for r in drawn] == [False] * 7 + [True] * 4 + [False]                                   # the newest stands beside two that have a filing
    assert stock.by_ours(sent[-1])["x"] == 70 and "told" not in stock.by_ours(sent[-1]) and stock.by_ours(sent[0]) is sent[0]


def test_the_pages_say_how_many_filings_are_counted_until_it_is_all_of_them(tmp_path):
    told = [{"e": "2024-12-31"}, {"e": "2025-03-31", "told": 1}, {"e": "2025-06-30"}]
    assert stock_words.line_by_line(told, False) == " Line by line from its own filings: 1 of its 2 quarters since January 2025; in the others, one-off gains and costs and the profit of part-owned companies count as other income and are left out with it."
    assert stock_words.line_by_line(told[:2], False) == "" == stock_words.line_by_line(told, True) and ": none of its 1 quarter" in stock_words.line_by_line(told[2:], False)
    (tmp_path / "p.csv").write_text("symbol,quarter_end\nAAA,2026-09-30\nLIFE,2026-09-30\nBBB,2026-06-30\n")
    assert rp.known({"AAA", "LIFE", "BBB", "MCX"}, END, tmp_path / "p.csv") == (2, 3)          # MCX files with BSE alone
    assert rp.known({"AAA"}, END, tmp_path / "none.csv") == (0, 1)
