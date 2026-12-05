"""Research scripts after the S264 group 1 audit (round 30).

Each test pins the rule a finding asked for: exit_universes' halves chain to the whole at a middle date
that is not a session (C14-005).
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
