"""S388, the second count of the new pages' figures: what of it was wrong on Market, the Guide and Data. One test per figure, each on figures made
for it."""
from __future__ import annotations


import numpy as np
import pandas as pd
import pytest

from src.loaders import index_weights
from src.newlook.figures import dashboard, market, portfolio
from src.newlook.lib import book_figures as bf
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
    line = cut("market", "put('weights'", "\n")
    w = {"Nifty 50": 54, "250 micro": 4, "on": "2026-12-31"}
    out = said("let out;const put=(k,v)=>{out=v},R$='₹';" + line, [dict(D={"weights": w | x}, END=e, day0=d) for x, e, d in
               (({}, "2026-12-31", "31 December"), ({}, "2027-01-26", "26 January"), ({"on": None}, "2027-01-26", "26 January"))])
    said_ = "Of ₹100 in the 750, as the index weighs them, ₹54 is the Nifty 50, ₹4 the 250 micro companies "
    assert [v.replace("\u00a0", " ") for v in out] == [said_ + "(31 December).", said_ + "(weights of 31 December, carried on with the indices to 26 January).", said_ + "(26 January)."]
    assert all("reference/nse/index_weights.csv" in page.FILES for page in (market, dashboard, portfolio))
