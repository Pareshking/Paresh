"""S264's owner-approved items that move a figure (owner, 4 Dec 2026, applied once the 1-5 Dec freeze was lifted).

Each was measured before and after on committed data; the PR lists the measurements.

- C04-016: Actions' standing weights are the record's own drift (`backtester._drift_holdings`), not a copy of it.
  The copy kept an `inf` growth from a 0 fill price, so one bad close made every weight NaN or 0. On
  data/former_member_prices.parquet (4,180 weights, float32 and float64) the largest change was 1.05e-8.
"""
from __future__ import annotations

import ast
import inspect

import numpy as np
import pandas as pd

from src.engine import actions
from src.engine.backtester import _drift_holdings


def _panel(n=120, cols=8, seed=3):
    idx = pd.bdate_range(end="2026-11-30", periods=n)
    rng = np.random.default_rng(seed)
    return pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.02, (n, cols)), axis=0)),
                        index=idx, columns=[f"S{i}" for i in range(cols)])


def _book(symbols, weights, fill):
    book = pd.DataFrame({"Symbol": symbols, "Weight %": weights})
    book.attrs["fill_date"] = str(pd.Timestamp(fill).date())
    return book


def test_a_zero_fill_price_leaves_every_weight_finite():
    px = _panel()
    syms = list(px.columns[:5])
    fill = px.index[60]
    px.loc[fill, syms[0]] = 0.0
    w = actions.standing_weights(_book(syms, [20.0] * 5, fill), px)
    assert w is not None and np.isfinite(w.to_numpy(float)).all()
    assert abs(float(w.sum()) - 1.0) < 1e-12
    # The unpriceable leg drifts by 1.0, as the record carries it: it neither vanishes nor takes the book.
    assert 0.0 < float(w[syms[0]]) < 0.5


def test_the_standing_weights_are_the_records_drift():
    px = _panel(seed=9)
    syms = list(px.columns)
    weights = [15.0, 12.5, 12.5, 10.0, 10.0, 10.0, 10.0, 5.0]        # 85% invested, 15% cash
    for at in (0, 40, 119):
        fill = px.index[at]
        got = actions.standing_weights(_book(syms, weights, fill), px)
        want = _drift_holdings(pd.Series(np.array(weights) / 100.0, index=syms), px, at, len(px) - 1)
        pd.testing.assert_series_equal(got, want, check_names=False)
        # Cash earns 0% and stays in the book.
        assert float(got.sum()) < 1.0


def test_a_fill_before_the_prices_reads_no_weights():
    px = _panel()
    assert actions.standing_weights(_book(["S0"], [100.0], px.index[0] - pd.Timedelta(days=3)), px) is None


def test_standing_weights_calls_the_record_and_takes_no_growth_of_its_own():
    tree = ast.parse(inspect.getsource(actions.standing_weights))
    called = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr
              for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))}
    assert "_drift_holdings" in called
    divisions = [n for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)]
    assert len(divisions) == 1, "only the Weight % to fraction division; the growth is _drift_holdings' own"
