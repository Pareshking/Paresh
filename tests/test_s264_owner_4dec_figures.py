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
import pytest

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
    # Measured 4 Dec 2026: November 4cc739e503d7 and December 5970eb248f0e as before; January on cafa9ea7e08c,
    # on 9d5a0063b7a4 once S211's window rule joined it (window_rule_from, from the 30 Dec signal), and on
    # 838b028c72a0 from 8 Dec with Nano's NSE-sector cap (S198 (e), nse_sector_cap_from, another book month), and
    # on d83c63400288 from 24 Dec with the returns across a hole (S309, gap_returns_from), before any was frozen.
    assert (fp(cfg, "2026-11"), fp(cfg, "2026-12")) == ("4cc739e503d7", "5970eb248f0e")
    assert fp(cfg, "2027-01") == fp(cfg, "2027-02") == "d83c63400288" != fp(bare, "2027-01")
    # Without the 24 Dec key January is what it was, so that key alone moved it.
    assert fp({k: v for k, v in cfg.items() if k != "gap_returns_from"}, "2027-01") == "838b028c72a0"


def test_after_tax_takes_the_callers_fill_rule_over_the_records(monkeypatch):
    """The research scripts pass the record's settings and a fill rule of their own: with the record's
    settings carrying one, both reached run_backtest ("got multiple values"). The scoring field (S309 D1) the same way."""
    import src.engine.backtester as bt
    from src.engine import after_tax

    class Stop(Exception):
        pass

    seen = {}

    def fake(_hash, _frame, **kwargs):
        seen.update(kwargs)
        raise Stop

    monkeypatch.setattr(bt, "run_backtest", fake)
    monkeypatch.setattr(after_tax.iu, "index_history", lambda key: {})
    monkeypatch.setattr(after_tax.iu, "ever_members", lambda membership: {"A"})
    close = pd.DataFrame({"A": [1.0, 2.0]}, index=pd.to_datetime(["2026-01-01", "2026-02-02"]))
    settings = {"cost_bps": 30.0, "fill_rule_from": "record", "members_only_scoring_from": "record"}

    def call(**own):
        seen.clear()
        with pytest.raises(Stop):
            after_tax.run(close, close["A"], "x", "2026-01-01", {}, settings=settings, sector_map=lambda c: {}, **own)
        return seen["fill_rule_from"], seen["members_only_scoring_from"]

    assert call() == ("record", "record")
    assert call(fill_rule_from="mine") == ("mine", "record")
    assert call(members_only_scoring_from="mine") == ("record", "mine")


# C10-037 (b) (owner, 4 Dec 2026: "move the factor to notes.json", the weekly-fill file byte-identical).

def test_the_shilctech_bonus_is_a_notes_correction_read_by_the_weekly_fill():
    import json
    from pathlib import Path

    from scripts import build_weekly_fill_extra as b
    root = Path(b.__file__).resolve().parents[1]
    notes = json.loads((root / "data/nse_prices/notes.json").read_text(encoding="utf-8"))
    (c,) = [c for c in notes["corrections"] if c["symbol"] == "SHILCTECH"]
    # 2/3 exactly, not a rounded 0.666667: the committed file was built on 2/3 (byte-identical rebuild, 4 Dec).
    assert c["before"] == "2025-06-06" and c["factor"] == 2 / 3 and "Business Standard" in c["evidence"]
    assert [(a["symbol"], a["ex_date"], a["factor"]) for a in b.ACTIONS] == [("SHILCTECH", "2025-06-06", 2 / 3)]
    # No factor is typed in the script any more.
    src = (root / "scripts/build_weekly_fill_extra.py").read_text(encoding="utf-8")
    assert '"factor": 2 / 3' not in src and "bse_actions()" in src


def test_a_correction_outside_the_stretch_or_for_another_stock_is_not_the_weekly_fills(tmp_path):
    import json

    from scripts import build_weekly_fill_extra as b
    notes = {"corrections": [
        {"symbol": "TIMEX", "before": "2026-05-01", "factor": 0.5, "evidence": "after the stretch: NSE's file's own"},
        {"symbol": "SHRIRAMFIN", "before": "2025-01-10", "factor": 0.2, "evidence": "not a BSE-only stock"},
        {"symbol": "SGMART", "before": "2025-03-03", "factor": 0.1, "evidence": "inside the stretch"},
    ]}
    path = tmp_path / "notes.json"
    path.write_text(json.dumps(notes), encoding="utf-8")
    assert [(a["symbol"], a["factor"]) for a in b.bse_actions(path)] == [("SGMART", 0.1)]


def test_the_build_applies_the_notes_factor_before_the_ex_date():
    import pandas as pd

    from scripts import build_weekly_fill_extra as b
    days = pd.bdate_range("2025-06-02", "2025-06-10")
    long_close = pd.DataFrame({s: 100.0 for s in b.FROM_LONG}, index=days)
    isin_of = {s: f"INE{i:09d}" for i, s in enumerate(b.FROM_BSE)}
    bse = pd.DataFrame([{"date": d, "code": 500000 + i, "isin": isin_of[s], "close": 90.0, "shares": 1}
                        for i, s in enumerate(b.FROM_BSE) for d in days])
    out, _ = b.build(long_close, bse, isin_of)
    shil = out["SHILCTECH"]
    assert (shil[shil.index < "2025-06-06"] == 90.0 * 2 / 3).all() and (shil[shil.index >= "2025-06-06"] == 90.0).all()
    assert (out["TIMEX"] == 90.0).all()


# C09-028 (owner, 4 Dec 2026: "One rule: strictly higher": "higher than X% of days" / "lower than X%", ties counted
# for neither side). Measured on the four systems' Market pages, 4 Dec: the two monthly records' cards (stocks ahead
# of the market, the median stock's gap) read 2 points lower, today's own reading no longer counting as a day it
# was at or above (1 of about 51 month-ends); the daily cards and Indices and the Dashboard read as before.

def test_one_percentile_and_its_other_side_with_ties_for_neither():
    from src.engine import metrics
    rec = pd.Series([1.0, 2.0, 2.0, 2.0, 3.0, 4.0, np.nan])
    assert metrics.percentile(rec, 2.0) == pytest.approx(100 / 6)
    assert metrics.share_above(rec, 2.0) == pytest.approx(200 / 6)
    assert np.isnan(metrics.percentile(pd.Series([], dtype=float), 1.0))
    # The same rule wherever a page ranks a reading.
    from src.engine import dashboard_insights as di
    from src.engine import indices_page as ip
    from src.engine import market_questions as mq
    idx = pd.bdate_range("2025-01-01", periods=260)
    s = pd.Series(np.round(np.sin(np.arange(260) / 9), 1), index=idx)
    now = float(s.iloc[-1])
    want = metrics.percentile(s, now)
    assert ip.percentile(s, now) == di.percentile_of(s, now)[0] == mq.history_stats(s, now)[4] == want


def test_the_market_page_words_a_reading_from_both_sides():
    from src.ui.views import market_questions_view as mqv
    assert mqv.where_in_record(62.0, 30.0, "days") == "higher than on 62% of days"
    assert mqv.where_in_record(30.0, 62.0, "sessions") == "lower than on 62% of sessions"
    hl = pd.DataFrame({"highs": [5, 9, 1, 3], "lows": [5, 1, 9, 3], "can": [100] * 4, "net": [0.0, 8.0, -8.0, 0.0]},
                      index=pd.bdate_range("2026-11-25", periods=4))
    # Today's net of 0 ties one past session: 1 of 4 below, 1 of 4 above; the tie and today count for neither side.
    assert "higher than on 25% of sessions since Nov 2026" in mqv.highs_today_html(hl)
    x = {"series": pd.Series([40.0, 50.0, 60.0, 70.0, 47.0]), "now": 47.0, "since": pd.Timestamp("2009-12-01")}
    assert mqv.long_breadth_head(x).endswith("a reading lower than on 60% of days")


def test_no_market_reading_ranks_itself_inline():
    import re
    src = inspect.getsource(__import__("src.ui.views.market_questions_view", fromlist=["x"]))
    assert not re.search(r"\((?:hl|x|s)\[[^]]+\] *<=? *[^)]+\)\.mean\(\) \* 100", src)
    assert src.count("where_in_record(") >= 4            # the helper and its three readings
    engine = inspect.getsource(__import__("src.engine.market_questions", fromlist=["x"]).history_stats)
    assert "metrics.percentile(" in engine and "<= now" not in engine


# X00-008 (owner, 4 Dec 2026: floor with a tolerance, "fills from the next rebalance on, no past fill restated").

def test_a_whole_quotient_just_under_reads_whole_from_the_january_book():
    from src.engine import book_accounting as ba
    q = pd.Series([1.1e6 / 1.1 / 200, 12.9999, np.nan])         # 4999.999999999999..., a true 5,000
    assert q.iloc[0] < 5000
    assert ba.whole_shares(q, "2027-01-01").tolist() == [5000, 12, 0]
    assert ba.whole_shares(q, "2027-02-02").tolist() == [5000, 12, 0]
    # The books filled before January 2027 keep the plain floor: no past fill is restated.
    assert ba.whole_shares(q, "2026-12-01").tolist() == [4999, 12, 0]
    assert ba.whole_shares(q, None).tolist() == [4999, 12, 0]


def test_size_shares_takes_the_tolerance_by_its_fill():
    """The finding's case: the account reads ₹11 lakh today after its 50/50 book rose 10% since the fill, so the
    account at the fill is 1.1e6 / 1.1 = 999,999.9999999999 and each half buys 4999.999999999999 shares at ₹100."""
    from src.engine import book_accounting as ba
    sym = pd.Index(["A", "B"])
    target = pd.Series([50.0, 50.0], index=sym)
    fill_px, now_px = pd.Series([100.0, 100.0], index=sym), pd.Series([110.0, 110.0], index=sym)
    def shares(fill):
        curve = pd.Series([1.1e6], index=[pd.Timestamp(fill) + pd.Timedelta(days=20)])     # today, after the fill
        return ba.size_shares(target, target, fill_px, now_px, pd.Series([1e6] * 2, index=sym), fill_px, curve, 1e6,
                              pd.Timestamp(fill))[0].tolist()
    assert shares("2026-12-01") == [4999, 4999]          # the book held today: as it reads
    assert shares("2027-01-01") == [5000, 5000]          # from the January 2027 book: the 5,000 bought
