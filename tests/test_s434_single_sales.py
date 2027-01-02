"""S434 (the user, 2 January 2027: "Should have all the analytics"; 15:31: "is it really ready"): a reader's own result tells what single sales made."""
from pathlib import Path
from types import SimpleNamespace as N

import numpy as np
import pandas as pd
import pytest

from src.engine.owntest import results
from src.newlook import own_test

PAGE = (Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "backtest" / "page.js").read_text(encoding="utf-8")
DAYS = pd.bdate_range("2020-01-01", periods=400)
P = N(cols=["A", "B", "C", "D", "E"], dates=DAYS)


def sale(share, made, size, a, b):
    return N(share=share, result=made, size=size, bought=a, sold=b)


def test_gains_and_losses_by_a_second_way():
    rng = np.random.default_rng(4)
    sold = [sale(int(rng.integers(5)), float(rng.normal(.1, .4)), float(rng.uniform(.03, .08)), int(a), int(a + rng.integers(5, 180))) for a in rng.integers(0, 200, 300)]
    got = results.single_sales(P, sold)
    t = pd.DataFrame([(100 * s.result, s.size, (DAYS[s.sold] - DAYS[s.bought]).days) for s in sold], columns=["made", "part", "days"])
    g, b = t[t["made"] > 0], t[t["made"] < 0]
    assert (got["n"], got["ups"], got["downs"]) == (300, len(g), len(b))
    assert got["up"] == pytest.approx(g["made"].mean(), abs=1e-3) and got["down"] == pytest.approx(b["made"].mean(), abs=1e-3)
    assert got["up_less"] == pytest.approx(g["made"].sort_values()[:-1].mean(), abs=1e-3)
    assert (got["up_days"], got["down_days"]) == (g["days"].median(), b["days"].median())
    assert got["per_lost"] == pytest.approx((g["made"] * g["part"]).sum() / -(b["made"] * b["part"]).sum(), abs=.006)
    assert [r[1] for r in got["best"]] == pytest.approx(sorted(t["made"])[::-1][:3], abs=1e-3) and [r[1] for r in got["worst"]] == pytest.approx(sorted(t["made"])[:3], abs=1e-3)


def test_what_is_not_there_is_not_made_up():
    assert results.single_sales(P, []) is None
    got = results.single_sales(P, [sale(0, .5, .05, 0, 10), sale(1, 0.0, .05, 0, 20)])      # one gain, one at the price of its purchase
    assert (got["ups"], got["downs"], got["down"], got["down_days"], got["per_lost"], got["worst"]) == (1, 0, None, None, None, [])
    assert got["best"] == [["A", 50.0, "2020-01-01", "2020-01-15"]]


def test_the_sales_bear_the_companies_names(monkeypatch):
    from src.newlook.lib import names
    monkeypatch.setattr(names, "listed", lambda: {"TCS": "Tata Consultancy Services"})
    monkeypatch.setattr(names, "full", lambda s, n: n)
    got = own_test.named({"best": [["TCS", 9.0, "a", "b"]], "worst": [["NOSUCHCODE", -9.0, "a", "b"]], "n": 2})
    assert got == {"best": [["Tata Consultancy Services", 9.0, "a", "b"]], "worst": [["NOSUCHCODE", -9.0, "a", "b"]], "n": 2}
    assert own_test.named(None) is None


def test_the_result_has_its_part():
    assert "fold('single','What did single sales make?'" in PAGE and "if(O)F.push(fold('single'" in PAGE      # an answer of before has none of it
    for said in ("Average gain of those", "Average loss of the others", "before costs and tax", "Single cases: nobody could know them beforehand."):
        assert said in PAGE


def test_half_a_day_is_no_figure_of_a_day():
    """The middle of an even number of sales can lie between two days: "157.500001" stood in the table of today's rule."""
    assert "dy=v=>v==null?NA:Math.round(v)" in PAGE and "s=>dy(s.up_days)" in PAGE and "s=>dy(s.down_days)" in PAGE and "_days??NA" not in PAGE
