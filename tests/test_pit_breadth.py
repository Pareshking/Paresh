"""Breadth on the members of each date (S150)."""

import numpy as np
import pandas as pd

from src.engine import market_questions as mq
from src.engine.pit_breadth import member_mask, splice


def _history():
    return {"baseline": {"date": "2024-01-01", "symbols": ["A", "B"]},
            "changes": [{"date": "2024-07-01", "added": ["C"], "removed": ["B"]}]}


def test_member_mask_follows_the_changes():
    idx = pd.bdate_range("2023-12-01", "2024-12-31")
    m = member_mask(_history(), idx, ["A", "B", "C", "D"])
    assert not m.loc["2023-12-15"].any()                      # before the record: unknown, not today's list
    assert m.loc["2024-03-01"].tolist() == [True, True, False, False]
    assert m.loc["2024-08-01"].tolist() == [True, False, True, False]


def test_a_leaver_counts_while_it_was_a_member():
    """B falls and leaves on 1 Jul: counting today's members (A, C) hides its fall."""
    idx = pd.bdate_range("2023-01-02", "2024-12-31")
    up = pd.Series(np.linspace(100, 200, len(idx)), index=idx)
    down = pd.Series(np.linspace(200, 50, len(idx)), index=idx)
    px = pd.DataFrame({"A": up, "B": down, "C": up})
    mask = member_mask(_history(), idx, px.columns)
    pit = mq._share_above_ema(px, 50, mask)
    today = mq._share_above_ema(px[["A", "C"]], 50)
    with_leaver = pit.loc["2024-03-01"]
    assert round(with_leaver) == 50                           # A up, B down
    assert round(today.loc["2024-03-01"]) == 100              # survivors only: looks broader than it was


def test_beat_counts_members_on_that_date():
    idx = pd.bdate_range("2023-01-02", "2024-12-31")
    px = pd.DataFrame({"A": np.linspace(100, 200, len(idx)), "B": np.linspace(200, 50, len(idx)),
                       "C": np.linspace(100, 300, len(idx))}, index=idx)
    bench = pd.Series(np.linspace(100, 120, len(idx)), index=idx)
    mask = member_mask(_history(), idx, px.columns)
    share, _ = mq._beat_index_12m(px, bench, pd.Timestamp("2024-03-01"), mask)
    assert share == 50.0                                      # A beat, B did not; C was not yet a member


def test_splice_uses_the_file_up_to_its_end_and_live_after():
    live = pd.Series([1.0, 2.0, 3.0, 4.0], index=pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"]))
    past = pd.DataFrame({"x": [10.0, 20.0]}, index=pd.to_datetime(["2024-01-01", "2024-01-02"]))
    out = splice(live, past, "x")
    assert out.tolist() == [10.0, 20.0, 3.0, 4.0]
    assert splice(live, None, "x").equals(live)
    assert splice(pd.Series(dtype=float), past, "x").tolist() == [10.0, 20.0]


def test_the_chart_measures_count_a_stock_only_on_its_member_days():
    # S263 C-F6: a leaver counts while it was in the index, and its average still reads its whole history.
    import numpy as np
    import pandas as pd
    from src.engine.breadth import compute_hl_timeseries, compute_ma_breadth
    idx = pd.bdate_range("2025-01-01", periods=300)
    px = pd.DataFrame({"UP": np.linspace(10, 40, 300), "DOWN": np.linspace(40, 10, 300)}, index=idx)
    members = pd.DataFrame({"UP": True, "DOWN": [True] * 150 + [False] * 150}, index=idx)
    b = compute_ma_breadth("t-mask", px, ("20D",), lookback=300, ma_type="EMA", _members=members)
    assert b["20D"].iloc[100] == 50.0 and b["20D"].iloc[-1] == 100.0     # DOWN (below) counted only while a member
    from src.engine.breadth import OBSERVED_SUFFIX
    assert b[f"20D{OBSERVED_SUFFIX}"].iloc[-1] == 1                     # the denominator follows the mask too
    h = compute_hl_timeseries("t-mask", px, window=52, lookback=300, _members=members)
    assert h["Total Stocks"].iloc[100] == 2 and h["Total Stocks"].iloc[-1] == 1
    assert h["New Lows"].iloc[100] == 1 and h["New Lows"].iloc[-1] == 0


def test_both_parts_of_market_count_the_years_highs_and_lows_alike():
    """S351 row 23 (S382): 20 highs and 103 lows in one part, 21 and 107 in the other, which counted shares listed
    under a year. The shorter windows keep their own count."""
    import numpy as np
    import pandas as pd

    from src.engine import market_questions as mq
    from src.engine import pit_breadth
    from src.engine.breadth import compute_hl_timeseries
    idx = pd.bdate_range("2025-01-01", "2026-12-31")
    px = pd.DataFrame({"OLD": np.linspace(100.0, 200.0, len(idx)), "NEW": np.linspace(100.0, 200.0, len(idx))}, index=idx)
    px.loc[px.index < "2026-03-01", "NEW"] = np.nan                      # listed ten months ago
    year = compute_hl_timeseries("t-year", px, window=252, lookback=5)
    asked = mq.highs_lows(px)
    assert int(year["New Highs"].iloc[-1]) == 1 and int(year["Total Stocks"].iloc[-1]) == 1
    assert int(asked["highs"].iloc[-1]) == 1 if len(asked) else True
    assert int(compute_hl_timeseries("t-short", px, window=52, lookback=5)["New Highs"].iloc[-1]) == 2
    # The latest session is the live count; the file's older ones stand.
    file = pd.DataFrame({"hl252_highs": [9, 9], "hl252_lows": [0, 0], "hl252_total": [9, 9]}, index=year.index[-2:])
    got = pit_breadth.splice_highs_lows(year, file, 252)
    assert got["New Highs"].iloc[-2:].tolist() == [9, 1]
