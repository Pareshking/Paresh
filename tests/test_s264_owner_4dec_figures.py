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


# D2-002 (owner, 4 Dec 2026: "fill_rule_from 2027-01 in TRACK_RECORD_CONFIG", no frozen month changes).

def test_the_record_carries_its_fill_rule_and_passes_it_to_the_engine():
    import inspect as _inspect

    from src.engine import rebalance_calendar
    from src.engine.backtester import run_backtest
    from src.engine.track_record import TRACK_RECORD_CONFIG, run_backtest_kwargs
    assert TRACK_RECORD_CONFIG["fill_rule_from"] == rebalance_calendar.LAST_SESSION_FILL_FROM == "2027-01"
    assert run_backtest_kwargs(TRACK_RECORD_CONFIG)["fill_rule_from"] == "2027-01"
    # The engine's own default is the same rule, so nothing the record runs moves today.
    fn = run_backtest
    while hasattr(fn, "__wrapped__"):
        fn = fn.__wrapped__
    assert _inspect.signature(fn).parameters["fill_rule_from"].default == "2027-01"
    # A config typed without it runs on that default.
    bare = {k: v for k, v in TRACK_RECORD_CONFIG.items() if k != "fill_rule_from"}
    assert run_backtest_kwargs(bare)["fill_rule_from"] == "2027-01"


def test_january_2027_has_a_fingerprint_of_its_own_and_no_earlier_month_moves():
    import pandas as pd

    from src.engine.track_record import TRACK_RECORD_CONFIG as cfg, config_fingerprint_for_month as fp
    bare = {k: v for k, v in cfg.items() if k != "fill_rule_from"}
    for month in pd.period_range("2024-01", "2026-12", freq="M"):
        assert fp(cfg, month) == fp(bare, month), month
    # Measured 4 Dec 2026: November 4cc739e503d7 and December 5970eb248f0e as before; January on cafa9ea7e08c.
    assert (fp(cfg, "2026-11"), fp(cfg, "2026-12")) == ("4cc739e503d7", "5970eb248f0e")
    assert fp(cfg, "2027-01") == fp(cfg, "2027-02") == "cafa9ea7e08c" != fp(bare, "2027-01")


def test_after_tax_takes_the_callers_fill_rule_over_the_records():
    """The research scripts pass the record's settings and a fill rule of their own: with the record's
    settings carrying one, both reached run_backtest ("got multiple values")."""
    src = inspect.getsource(__import__("src.engine.after_tax", fromlist=["run"]).run)
    assert '**({} if fill_rule_from is None else {"fill_rule_from": fill_rule_from})}' in src
    call = src.split("res = fn(", 1)[1].split(")\n", 1)[0]
    assert "fill_rule_from" not in call
