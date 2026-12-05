"""Research scripts after the S264 group 1 audit (round 30).

Each test pins the rule a finding asked for: exit_universes' halves chain to the whole at a middle date
that is not a session (C14-005), and momentum_abc_overlays' book is bought at the session after its signal,
as the engine's (C14-022).
"""
from __future__ import annotations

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
