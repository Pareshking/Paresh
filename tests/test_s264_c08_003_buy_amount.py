"""S264 C08-003 (owner, 11 Dec 2026: "Shares × Price"): a buy's Amount is what its order costs, whole shares at
today's price, and the header's "to buy", the h1's "in" and the cash after the trades add that one figure.

Before, Amount was the target (the book's value times the weight) beside a whole-share count, so Amount was not
Shares × Price: Nano Cap showed ₹4,43,745 beside 830 shares at ₹534 (₹4,43,220), and the tile added the targets
while the cash line added the orders.
"""
import pandas as pd
import pytest

from src.ui.views import actions_page as ap
from tests.test_s203_actions import _clean, _plan, _row, _sec

VALUE = 2.44e7
W = 443_745 / VALUE            # a target of ₹4,43,745, the Nano Cap row of 11 Dec


def _nano(**kw) -> ap.Plan:
    rd = pd.DataFrame([_row("H1", 1), _row("H2", 2), _row("B1", 3, cmp=534.0), _row("B2", 4, cmp=100.0),
                       _row("S5", 50, ema=-3.0, above=False, cmp=341.0)])
    base = dict(rank_df=rd, weights=pd.Series({"B1": W, "B2": 0.25}), value=VALUE)
    base.update(kw)
    return _plan(**base)


def test_amount_is_shares_times_price():
    rows = {r["s"]: r for r in ap.buy_rows(_nano())}
    b1 = rows["B1"]
    assert b1["qty"] == 830 and b1["target"] == pytest.approx(443_745)
    assert b1["amount"] == pytest.approx(830 * 534.0) == pytest.approx(443_220)
    for r in rows.values():
        assert r["amount"] == pytest.approx(r["qty"] * float(r["price"]))
        assert r["amount"] <= r["target"]                       # never more than the target weight buys


def test_the_buy_table_shows_shares_times_price():
    t = _sec(ap.section_buy(_nano()))
    assert "₹4,43,220" in t and "₹4,43,745" not in t
    assert "830" in t


def test_tile_title_and_cash_line_add_one_total():
    p = _nano(uninvested=0.0)
    total = sum(r["amount"] for r in ap.buy_rows(p))
    assert total == pytest.approx(443_220 + 61_000 * 100.0)
    head = _clean("".join(ap.header(p)))
    assert f"{ap._lakh(total)} to buy" in _sec(ap.header(p)) and f"{ap._lakh(total)} in." in head
    # The cash after the trades: the sells' amounts in, the same buy total out.
    sells = sum(r["amount"] for r in ap.sell_rows(p))
    after = max(0.0, sells - total) / VALUE * 100
    assert f"{ap._fmt.fixed(after, 1)}%" in _sec(ap.section_after(p))


def test_a_buy_with_no_price_has_no_amount():
    rd = pd.DataFrame([_row("H1", 1), _row("H2", 2), _row("B1", 3, cmp=float("nan")), _row("B2", 4),
                       _row("S5", 50, ema=-3.0, above=False, cmp=341.0)])
    rows = {r["s"]: r for r in ap.buy_rows(_plan(rank_df=rd))}
    assert rows["B1"]["qty"] is None and rows["B1"]["amount"] is None     # no order, so no amount ("–")
    assert rows["B2"]["amount"] == pytest.approx(rows["B2"]["qty"] * 100.0)
