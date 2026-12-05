"""Research scripts after the S264 group 1 audit (round 30).

Each test pins the rule a finding asked for: exit_universes' halves chain to the whole at a middle date
that is not a session (C14-005), momentum_abc_overlays' book is bought at the session after its signal, as
the engine's (C14-022), and qualified_dispersion's gate is the engine's, 52-week high included (C14-024).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from tests.test_s264_r13_research import _load


# ── C14-005: exit_universes' halves chain to the whole across a middle date that is not a session ──

def test_exit_universes_halves_keep_the_move_across_the_middle_date():
    eu = _load("exit_universes")
    idx = pd.bdate_range("2016-01-01", "2019-12-31")
    mid = idx[0] + (idx[-1] - idx[0]) / 2
    assert mid == pd.Timestamp("2017-12-31") and mid not in idx    # a Sunday: the split is between sessions
    eq = pd.Series(1.0, index=idx)
    eq[idx > mid] = 2.0                                            # the whole gain is the first session after it
    s = eu.summary({"equity_curve": eq.to_dict(), "stats": {"avg_turnover": 0.0}})
    assert s["first half %"] == pytest.approx(0.0)
    assert s["second half %"] > 30        # doubled in two years; split at `<= mid` / `>= mid` it read 0

    rs = _load("rs_supertrend")
    h1, h2 = rs.halves(eq, at=mid)
    assert h2.index[0] == idx[idx < mid][-1]
    assert (h1.iloc[-1] / h1.iloc[0]) * (h2.iloc[-1] / h2.iloc[0]) == pytest.approx(eq.iloc[-1] / eq.iloc[0])


# ── C14-022: the overlay book is bought at the next session's close, as the engine's ─────────────

def test_the_overlay_book_fills_the_session_after_its_signal():
    """backtester.py ranks at T and fills at T+1 (`fwd_start = start_idx + 1`), selling at the next
    rebalance's T+1. So a jump on the session after a signal is not the new book's, and a move on the
    session after the next signal is still the old book's."""
    ov = _load("momentum_abc_overlays")
    idx = pd.bdate_range("2020-01-01", "2020-03-31")
    d0, d1, d2 = (idx[idx.month == m][-1] for m in (1, 2, 3))
    i0, i1 = idx.get_loc(d0), idx.get_loc(d1)
    close = pd.DataFrame({"A": 100.0, "B": 50.0}, index=idx)
    close.iloc[i0 + 1:, 0] = 200.0          # A doubles on the session after the first signal
    close.iloc[i1 + 1:, 0] = 300.0          # and gains half again on the session after the second
    dates = [d0, d1, d2]
    score = {d: pd.Series({"A": 2.0, "B": 1.0}) for d in dates}
    elig = {d: ["A", "B"] for d in dates}
    gated = {d0: {"A"}, d1: {"B"}, d2: {"B"}}  # A is bought at the first signal, sold for B at the second
    eq, _ = ov.run(close, dates, score, elig, gated, {}, 0.0)

    w, cost = 1 / ov.TOPN, ov.COST
    after_buy = 1 - cost * w
    assert eq[d1] == pytest.approx(after_buy)                  # the jump at i0 + 1 was before the fill
    assert eq.index[0] == idx[i0 + 2]       # bought at the close of i0 + 1: its first day is i0 + 2
    held = after_buy * (w * 1.5 + 1 - w)                       # A is sold at the close of i1 + 1
    assert eq[idx[i1 + 1]] == pytest.approx(held)
    w_a = w * 1.5 / (w * 1.5 + 1 - w)
    assert eq.iloc[-1] == pytest.approx(held * (1 - cost * (w_a + w)))


# ── C14-024: qualified_dispersion's gate is the engine's, its 52-week high the last 365 days ───────

def test_qualified_dispersion_gates_as_the_engine_across_a_year_end():
    """The script's qualified names against rank_history.snapshots' (the engine's gate, read through
    backtester._rolling_high_at) at each 2027 month end, on dates after the record's high_rule_from
    (30 Nov 2026), so the engine reads the 365-day high and its EMA warm-up applies.

    PEAK spiked 255 sessions before 30 Jul 2027: inside a year, outside 252 rows. LATE lists in
    July 2027: no 52-week high yet, so the warm-up the script does not apply cannot differ."""
    from src.engine.rank_history import snapshots

    qd = _load("qualified_dispersion")
    idx = pd.bdate_range("2026-01-01", "2027-12-31")
    rng = np.random.default_rng(7)
    walk = 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (len(idx), 6)), axis=0))
    close = pd.DataFrame(walk, index=idx, columns=[f"S{k}" for k in range(6)])
    t = pd.Timestamp("2027-07-30")
    pos = idx.get_loc(t)
    close["PEAK"] = np.linspace(90.0, 105.0, len(idx))
    close.iloc[pos - 255, close.columns.get_loc("PEAK")] = 140.0
    close["LATE"] = np.nan
    close.loc["2027-07-15":, "LATE"] = np.linspace(50.0, 80.0, len(close.loc["2027-07-15":]))
    ema = close.ewm(span=qd.TRACK_RECORD_CONFIG["ema_period"]).mean()
    ends = [s.index[-1] for _, s in close.loc["2027"].groupby(close.loc["2027"].index.to_period("M"))]
    snap = snapshots(close, ends)
    for d in ends:
        _, q = qd.gate(close, ema, idx.get_loc(d), list(close.columns))
        engine = set(snap.loc[(snap["date"] == d) & snap["qualifies"], "symbol"])
        assert set(q[q].index) == engine, d

    _, q = qd.gate(close, ema, pos, list(close.columns))
    assert not q["PEAK"]                                       # 140 is the year's high: 101 is under 80% of it
    p = close["PEAK"].iloc[pos]
    assert p > ema["PEAK"].iloc[pos] and p >= 0.8 * close["PEAK"].iloc[pos - 251: pos + 1].max()   # 252 rows: qualified
    assert "LATE" not in q.index                               # 12 closes on 30 Jul: no 52-week high
