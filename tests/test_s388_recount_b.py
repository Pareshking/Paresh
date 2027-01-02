"""S388, the second count of the new pages' figures: what of it was wrong on Market, the Guide and Data. One test per figure, each on figures made
for it."""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd
import pytest

from src.loaders import index_weights
from src.newlook.figures import dashboard, data, guide, market, portfolio
from src.newlook.lib import book_figures as bf
from src.newlook.lib import market_figures as mf
from src.newlook.lib import past_prices
from src.newlook.lib import share_past as sp
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp


# ── how much of the market is the Nifty 50 ────────────────────────────────────

TEN = {"HDFC Bank Ltd.": (11.10, 6.28, 6.03), "ICICI Bank Ltd.": (9.94, 5.63, 5.40), "Reliance Industries Ltd.": (7.02, 3.97, 3.81), "Bharti Airtel Ltd.": (5.09, 2.88, 2.77),
       "Larsen & Toubro Ltd.": (4.19, 2.37, 2.28), "State Bank of India": (3.82, 2.16, 2.08), "Axis Bank Ltd.": (3.44, 1.95, 1.87), "Kotak Mahindra Bank Ltd.": (3.28, 1.86, 1.78),
       "Infosys Ltd.": (3.27, 1.85, 1.78), "Bajaj Finance Ltd.": (2.70, 1.53, 1.47)}           # of ₹100 in the Nifty 50, the 500 and the 750 on 31 December 2026


def sheet(path, ten=TEN, on="2026-12-31"):
    rows = [f'{on},{k},{kind},"{n}",{w}' for i, k in enumerate(("nifty_50", "nifty_500", "nifty_total_market"))
            for kind, n, w in (("sector", "Financial Services", 100), *(("company", n, w[i]) for n, w in ten.items()))]
    path.write_text("\n".join(["date,index,kind,name,weight", *rows]) + "\n", encoding="utf-8")


def levels(to):
    """Index levels of which the Nifty 50 makes 54.7 in 100 at the last close of 2026, and 54.3 by the weights that hold after it."""
    d = pd.bdate_range("2026-10-01", to)
    rng, keys = np.random.default_rng(3), [k for _, k in bf.SIZES]
    lv = pd.DataFrame({k: 1000 * np.exp(np.cumsum(rng.normal(0, .01, len(d)))) for k in keys}, index=d)
    lv /= lv[:"2026-12-31"].iloc[-1] / 1000
    old, new = np.array([54.74, 11.73, 19.29, 10.37, 3.87]), np.array([54.35, 11.80, 19.40, 10.48, 3.97])
    lv[bf.MARKET] = [(row @ (old if day <= T("2026-12-31") else new)) for day, row in zip(d, lv[keys].to_numpy())]
    return lv


def test_the_parts_of_the_market_are_the_index_companys_own_where_its_sheet_has_them(tmp_path, monkeypatch):
    """31 December 2026: HDFC Bank is 6.03 of ₹100 in the market and 11.10 of ₹100 in the Nifty 50, so the Nifty 50 is ₹54 of them; the levels of the
    quarter, whose weights ended with that day's close, said ₹55."""
    monkeypatch.setattr(index_weights, "FILE", tmp_path / "w.csv")
    day = levels("2026-12-31")
    by_levels = bf.market_money(day)                                        # no sheet: as the levels say
    assert bf.whole_numbers(by_levels)["Nifty 50"] == 55

    sheet(index_weights.FILE)
    got = bf.market_money(day)
    assert bf.whole_numbers(got)["Nifty 50"] == 54 and 54.27 < got["Nifty 50"] < 54.39 and 3.91 < got["250 micro"] < 4.14
    assert sum(got.values()) == pytest.approx(100) and sum(bf.whole_numbers(got).values()) == 100
    between = [n for n, _ in bf.SIZES][1:-1]                                # the sheet does not part these three: they share the rest as the levels say
    assert [got[n] / got[between[0]] for n in between] == pytest.approx([by_levels[n] / by_levels[between[0]] for n in between])

    # three weeks later the sheet is carried on with each part's move, and says what the new quarter's own levels say
    later, moved = levels("2027-01-26"), bf.market_money(levels("2027-01-26"))
    on, fifty, micro = bf.weighed(later.index[-1])
    now = later.iloc[-1] / later.loc["2026-12-31"]
    assert on == T("2026-12-31") and moved["Nifty 50"] == pytest.approx(fifty * now["nifty_50"] / now[bf.MARKET]) and abs(moved["Nifty 50"] - fifty) > .2
    index_weights.FILE.unlink()
    assert moved == pytest.approx(bf.market_money(later), abs=.05)

    # no sheet, one from before the last change of the weights, one without a row, one whose companies do not agree: the levels say it
    assert bf.weighed(T("2026-12-31")) is None
    sheet(index_weights.FILE, on="2026-11-30")
    assert bf.weighed(T("2026-12-31")) is not None and bf.weighed(T("2027-01-04")) is None
    index_weights.FILE.write_text("date,index,kind,name,weight\n")
    assert bf.market_money(day) == by_levels
    sheet(index_weights.FILE, TEN | {"Infosys Ltd.": (3.27, 1.85, 1.95)})
    assert bf.market_money(day) == by_levels

    # the page names the day the weights are of; the pages that show a part are made again when a sheet comes
    line = cut("market", "put('weights'", "\n  if(M)")
    w = {"Nifty 50": 54, "Microcap 250": 4, "on": "2026-12-31"}
    out = said("let said_;const put=(k,v)=>{said_=v},R$='₹';" + line + ";const out=said_+weighed;", [dict(D={"weights": w | x}, END=e, day0=d, ixTo=e) for x, e, d in
               (({}, "2026-12-31", "31 December"), ({}, "2027-01-26", "26 January"), ({"on": None}, "2027-01-26", "26 January"))])
    said_ = "Of ₹100 in the index ₹54 is the Nifty 50, ₹4 the Microcap 250: it follows its largest. The weights in the index: of "
    assert [v.replace("\u00a0", " ") for v in out] == [said_ + "31 December.", said_ + "31 December, carried on with the indices to 26 January.", said_ + "26 January."]
    assert all("reference/nse/index_weights.csv" in page.FILES for page in (market, dashboard, portfolio))


# ── of 100 shares, how many are above their average ───────────────────────────

def test_a_share_cut_to_two_decimals_is_not_rounded_a_second_time():
    """30 November 2026: 345 of 742 members stood above their 200-day average, 46.496 in 100. The nightly file has 46.50, and the page said 47."""
    d = pd.bdate_range("2026-03-02", periods=200)
    px = pd.DataFrame(100.0, index=d, columns=[f"S{i}" for i in range(760)])
    px.iloc[:60, 742:750] = np.nan                                          # eight members too young for the average; ten shares are no members
    members = pd.DataFrame(True, index=d[100:], columns=px.columns[:750])
    file = pd.DataFrame({"above_200": 46.50, "above_50": round(375 / 750 * 100, 2), "other": 1.0}, index=d[150:])
    got = sp.unrounded(file, px, members)
    assert got["above_200"][-30:].tolist() == pytest.approx([345 / 742 * 100] * 30) and (got["above_50"] == 50).all() and (got["other"] == 1).all()

    line = cut("market", "put('changedLine'", "\n")
    page = lambda f: said("let out;const w0=v=>nf(Math.abs(v)),is1=()=>'are',put=(k,v)=>{out=v};" + line, [dict(a200=mf.usual(f["above_200"]), cLate=False, day0="", B={}, then={  # noqa: E731
        "month": market.at(f["above_200"], d[-1]), "year": market.at(f["above_200"], d[-1])})], "const nf=v=>String(Math.round(v));")[0]
    assert page(file) == "Of 100 shares 47 are above their 200-day average; a month ago it was 47, a year ago 47."
    assert page(got) == "Of 100 shares 46 are above their 200-day average; a month ago it was 46, a year ago 46."

    # the file counted other shares than the closes here, or no close is here at all: its own figure stays
    other = file.assign(above_200=46.57)
    assert sp.unrounded(other, px, members)["above_200"].tolist() == other["above_200"].tolist()
    assert sp.unrounded(file, px.iloc[:0], members.iloc[:0]).equals(file) and sp.unrounded(file.iloc[:0], px, members).empty
    assert "sp.to_day(sp.unrounded(f, px, masks[k]), px, masks[k], day) for f, k in ((b_tm, MARKET), (b_500, BROAD))" in inspect.getsource(market.make)


# ── shares with less than a year of prices ────────────────────────────────────

def test_the_guide_and_data_count_the_same_young_shares(monkeypatch):
    """TIMEX came to the NSE on 20 April 2026; the ranking has its older closes of the other exchange, so the Guide, which counted the shares without a
    rise over twelve months, said 19 where Data said 20."""
    from src.loaders import nse_long
    d = pd.bdate_range("2024-06-03", "2026-12-31")
    own = pd.DataFrame(100.0, index=d, columns=["ITC", "TIMEX", "YOUNG", "OLDER"])
    own.loc[:"2026-06-30", "YOUNG"] = np.nan
    own.loc[:"2025-12-30", "OLDER"] = np.nan                                # a year to the day
    long = own[["ITC", "TIMEX", "OLDER"]].copy()
    long.loc[:"2026-04-17", "TIMEX"] = np.nan
    monkeypatch.setattr(nse_long, "load_columns", lambda codes, start=None: long)
    assert past_prices.under_a_year(past_prices.daily(own, [], "2019-01-01")[0], d[-1]) == 2
    assert all("past_prices.under_a_year(" in inspect.getsource(of) for of in (guide.young, data.make))

    fold = cut("guide", "['new','Why is my new share", "\n").rstrip(",")
    new = said("const say=(...p)=>p.join(' '),inr=v=>String(v);const out=" + fold, [dict(D={"young": 20}, N=750, RU={"minrank": 63, "minhigh": 126}, C=[], short=19)])[0][3]
    assert "20 of the 750 have less than a year of prices on the NSE; they are judged by what they have." in new
