"""S264 C14-012 with C05-024 (owner, 11 Dec 2026: "Fix").

The momentum record ranked each month only among the names with a close at the NEXT month-end. A name suspended,
merged or delisted during the month left the ranking, the next name moved up into its fifth on the month ahead's
prices (look-ahead), and the name's own month was lost. Now the slice is fixed at the start: each name priced and
scored at the month-end is ranked, and one with no close at the end counts at its last close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.engine import momentum_health as mh
from src.engine import system_momentum as sm
from src.engine.rank_history import snapshots


def _prices(end: str) -> pd.DataFrame:
    rng = np.random.default_rng(11)
    idx = pd.bdate_range("2025-06-02", end)
    drift = np.linspace(-0.001, 0.002, 150)
    return pd.DataFrame(100 * np.exp(np.cumsum(drift + rng.normal(0, 0.004, (len(idx), 150)), axis=0)),
                        index=idx, columns=[f"S{i:03d}" for i in range(150)])


def _top_at(px: pd.DataFrame, t0: pd.Timestamp) -> tuple[list[str], int]:
    snap = snapshots(px.loc[:t0], [t0])
    day = snap[snap["score"].notna()]
    order = pd.Series(day["score"].to_numpy(), index=day["symbol"].to_numpy()).sort_values(ascending=False)
    k = max(int(len(order) * mh.TOP_FRACTION), 1)
    return list(order.index[:k]), len(order)


def test_a_name_suspended_mid_month_stays_in_its_fifth_at_its_last_close():
    px = _prices("2026-10-30")
    t0, t1 = pd.Timestamp("2026-09-30"), pd.Timestamp("2026-10-30")
    top, n = _top_at(px, t0)
    gone = top[0]
    susp = px.copy()
    susp.loc[pd.Timestamp("2026-10-15"):, gone] = np.nan        # no close after 14 Oct, none at the month-end
    last = px.loc[pd.Timestamp("2026-10-14"), gone]

    row = mh.monthly_spreads(susp).set_index("month").loc["2026-10"]
    assert row["n"] == n == 150                                  # the old rule counted 149: the name was dropped

    r = susp.loc[t1, top] / px.loc[t0, top] - 1.0
    r[gone] = last / px.loc[t0, gone] - 1.0                      # held at its 14 Oct close
    assert np.isclose(row["top"], r.mean() * 100)                # the same fifth as at the start: no name moved up
    ew = (susp.ffill().loc[t1] / px.loc[t0] - 1.0).mean() * 100
    assert np.isclose(row["ew"], ew)


def test_a_month_with_every_close_in_is_unchanged():
    px = _prices("2026-10-30")
    t0, t1 = pd.Timestamp("2026-09-30"), pd.Timestamp("2026-10-30")
    top, _ = _top_at(px, t0)
    row = mh.monthly_spreads(px).set_index("month").loc["2026-10"]
    assert np.isclose(row["top"], (px.loc[t1, top] / px.loc[t0, top] - 1.0).mean() * 100)


def test_a_name_with_no_close_at_the_start_is_not_ranked():
    px = _prices("2026-10-30")
    t0 = pd.Timestamp("2026-09-30")
    late = px.copy()
    late.loc[pd.Timestamp("2026-09-25"):t0, "S000"] = np.nan    # not priced at the month-end the slice is fixed on
    assert mh.monthly_spreads(late).set_index("month").loc["2026-10", "n"] == 149


def test_month_so_far_holds_a_suspended_name_at_its_last_close():
    px = _prices("2026-11-20")
    t0, as_of = pd.Timestamp("2026-10-30"), pd.Timestamp("2026-11-20")
    top, _ = _top_at(px, t0)
    gone = top[0]
    susp = px.copy()
    susp.loc[pd.Timestamp("2026-11-10"):, gone] = np.nan
    v = sm.month_so_far(susp, list(susp.columns), as_of)

    end = susp.ffill().loc[as_of]
    r = end / px.loc[t0] - 1.0
    assert np.isclose(v, (r[top].mean() - r.mean()) * 100)       # 150 names, the same top fifth as at 30 Oct
