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
    pd.DataFrame(actions, columns=["symbol", "series", "kind", "ex_date", "price_factor"]).to_parquet(root / "data" / "nse_prices" / "actions.parquet")
    (root / "data" / "corporate_actions_log.json").write_text(json.dumps({"announced": {"rows": list(announced)}}), encoding="utf-8")


def test_a_split_that_two_lists_date_a_day_apart_is_one(tmp_path):
    """Ajmera Realty: ten rupees to two, on 14 January 2026 in one list and on 15 January in the other; the page had 98.40 crore shares for 19.68."""
    files(tmp_path, [("AAA", "EQ", "split", "2026-01-14", .2), ("AAA", "BE", "split", "2026-01-14", .2), ("AAA", "BE", "split", "2026-01-15", .2),
                     ("TWO", "EQ", "split", "2026-02-02", .5), ("TWO", "EQ", "bonus", "2026-02-03", .5), ("FAR", "EQ", "bonus", "2025-03-03", .5), ("FAR", "EQ", "bonus", "2026-03-03", .5)])
    steps = price_to_profit.split_steps(DAY, tmp_path)
    assert steps["AAA"] == [(T("2026-01-14"), 5.0)]
    assert len(steps["TWO"]) == 2 and len(steps["FAR"]) == 2        # a split and free shares, and free shares of two years, are two
