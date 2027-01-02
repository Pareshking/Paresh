"""S463, F118: quarters a company counted anew since (src/loaders/results_restated.py), and what the pages make of them."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.loaders import result_parts, results_restated as rr
from src.newlook.lib import price_to_profit as pp, profits, stock_words

ENDS = pd.to_datetime(["2025-09-30", "2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"])
TOLD = pd.Timestamp("2026-11-06")


def _ours(**net):
    """Five quarters of a company that earns 100 crore in each, \u20b910 a share; `net`: another profit in the quarter of that place, as q1=90."""
    q = pd.DataFrame({"symbol": "AAA", "quarter_end": ENDS, "basis": "consolidated", "sales_label": "Sales", "sales": 1000., "operating_profit": 150., "pbt": 125., "net_profit": 100., "other_income": 0.,
                      "tax_pct": 20., "eps": 10., "fetched": pd.Timestamp("2026-11-25")})
    for k, v in net.items():
        q.loc[int(k[1]), "net_profit"] = v
    for c in rr.PARTS:
        q[f"f_{c}"] = {"sales": 1000., "pbt": 125., "tax": 25., "net": 100., "owners": 100.}.get(c, 0.)
    return q


def _row(quarters=1, end="2025-09-30", was=100, **lines):
    r = dict.fromkeys(rr.PARTS, 0.) | dict(sales=900., pbt=90., tax=18., net=72., owners=72., eps=7.2, operating=110., quarters=quarters, was=was, told=TOLD, symbol="AAA", quarter_end=pd.Timestamp(end)) | lines
    return pd.DataFrame([r])


def test_a_quarter_the_company_prints_again_takes_the_place_of_ours():
    q = rr.put_in(_ours(), _row(other=8., once=-20., gone=-3., net=69.))
    a = q.iloc[0]
    assert (a["sales"], a["pbt"], a["net_profit"], a["other_income"], a["eps"], a["operating_profit"]) == (900, 87, 69, -15, 7.2, 110)
    assert (a["f_pbt"], a["f_once"], a["f_net"]) == (90, -20, 69) and a["tax_pct"] == pytest.approx(18 / 87 * 100)
    assert q["anew"].isna().all() and q["net_profit"].tolist()[1:] == [100] * 4


def test_a_row_is_silent_once_our_source_has_the_new_figures():
    for r in (_row(was=130), _row(quarters=2, end="2026-03-31", was=230)):
        pd.testing.assert_frame_equal(rr.put_in(_ours(), r).drop(columns="anew"), _ours())
    assert rr.put_in(_ours(), _row(end="2024-09-30"))["anew"].isna().all()           # a quarter we do not hold
    assert rr.put_in(_ours(), rr.read("nowhere.csv"))["net_profit"].tolist() == [100] * 5


def test_two_quarters_together_count_in_the_year_and_are_shown_as_filed_first():
    two = _row(quarters=2, end="2026-03-31", was=200, sales=2600., pbt=320., tax=64., net=256., owners=256., eps=25.6)
    q = rr.put_in(_ours(), two)
    assert q["net_profit"].tolist() == [100] * 5 and q["anew"].notna().tolist() == [False, True, True, False, False]
    now = rr.of_the_year(q, pd.Timestamp("2027-01-01"))
    assert now["net_profit"].tolist() == [100, 128, 128, 100, 100] and now["f_net"].tolist() == [100, 128, 128, 100, 100] and now["eps"].sum() == pytest.approx(55.6)
    assert rr.of_the_year(q, TOLD - pd.Timedelta(days=1))["net_profit"].tolist() == [100] * 5           # nobody knew it then


def _price_to_profit(q, day="2027-01-01"):
    x = pp.Inputs(day=pd.Timestamp(day), quarters=q.assign(whole=False), price=pd.Series({"AAA": 1000.}), shares_now=pd.Series({"AAA": 10.}), sector=pd.DataFrame(columns=["Sector", "Industry", "Basic_Industry"]))
    return pp.table(["AAA"], x).loc["AAA"]


def test_the_price_in_years_of_profit_goes_by_the_new_sum():
    q = rr.put_in(_ours(), _row(quarters=2, end="2026-03-31", was=200, sales=2600., pbt=320., tax=64., net=256., owners=256., eps=25.6))
    assert _price_to_profit(_ours())["filed"] == pytest.approx(25) and _price_to_profit(q)["filed"] == pytest.approx(1000 / 45.6)
    later = pd.concat([q, q.tail(1).assign(quarter_end=pd.Timestamp("2026-12-31"), fetched=pd.Timestamp("2027-02-01"))], ignore_index=True)
    t = _price_to_profit(later, "2027-02-20")           # of the two only the later is left in the year: nobody knows its own part
    assert t["filed"] is None and t["why_filed"] == t["why_without"] == f"not clear: {pp.ANEW}"


def test_the_stock_page_says_it_once():
    f = SimpleNamespace(anew="2026-03-31")
    assert stock_words.counted_anew(f) == " It has since counted the half year to March 2026 anew: the price to profit goes by the new figures, the charts by the ones filed first."
    assert stock_words.counted_anew(f, True).startswith(" The price to profit") and stock_words.counted_anew(SimpleNamespace(anew=None)) == stock_words.counted_anew(SimpleNamespace()) == ""


def test_the_file_adds_up_and_each_row_has_its_proof():
    """What a filing says above and below its profit before tax is its profit, to the crore of those that print whole crores."""
    r = rr.read()
    assert len(r) > 20 and r["source"].str.startswith("https://nsearchives.nseindia.in/").all() and r["why"].str.len().gt(20).all() and r["told"].notna().all()
    assert not r.duplicated(["symbol", "quarter_end"]).any() and r["quarters"].isin([1, 2]).all()
    full = r.dropna(subset=["sales"])
    left = full["pbt"] + full[rr.BELOW].sum(axis=1) - full["tax"] - full["net"]
    assert (left.abs() < np.where(full["net"] % 1 == 0, 1.2, .03)).all(), left[left.abs() > .03].to_dict()
    assert r["sales"].isna().sum() == 3                                  # the insurers, whose forms have none of these lines


@pytest.mark.skipif(not profits.QUARTERS.exists(), reason="the results file is not here")
def test_no_row_of_the_file_speaks_of_a_quarter_we_do_not_hold():
    r, q = rr.read(), pd.read_csv(profits.QUARTERS, parse_dates=["quarter_end"])
    held = set(zip(q["symbol"], q["quarter_end"]))
    assert all((s, e) in held for s, e in zip(r["symbol"], r["quarter_end"])) and set(rr.PARTS) == set(result_parts.LINES)
