"""Indices' weekly lines are dated by each week's last session, not by its Friday (3 Dec 2026, found by the S264
round 14 page check): on Wednesday 2 Dec's closes the P/E, P/B, dividend-yield and style charts read "Latest · 4 Dec
2026", a day still to come, and a week whose Friday was a holiday was dated by a day the market was shut. The rule is
S117's (`market_questions_view.bucket_by_last_session`): a bucket is dated by the last day the source carries."""
from __future__ import annotations

import pandas as pd

from src.engine import indices_page as ip


def _sessions(start: str, end: str, shut: tuple[str, ...] = ()) -> pd.DatetimeIndex:
    days = pd.bdate_range(start, end)
    return days[~days.isin(pd.to_datetime(list(shut)))]


def test_an_open_week_is_dated_by_its_last_session_not_the_coming_friday():
    idx = _sessions("2026-11-16", "2026-12-02")                   # ends Wednesday 2 Dec
    s = pd.Series(range(len(idx)), index=idx, dtype=float)
    w = ip.weekly(s)
    assert w.index[-1] == pd.Timestamp("2026-12-02") and w.iloc[-1] == s.iloc[-1]
    assert list(w.index[:-1]) == [pd.Timestamp("2026-11-20"), pd.Timestamp("2026-11-27")]
    assert (w.index <= idx[-1]).all()


def test_a_holiday_friday_dates_its_week_by_the_thursday():
    idx = _sessions("2026-03-30", "2026-04-10", shut=("2026-04-03",))   # Good Friday
    w = ip.weekly(pd.Series(1.0, index=idx))
    assert list(w.index) == [pd.Timestamp("2026-04-02"), pd.Timestamp("2026-04-10")]


def test_the_values_are_resamples_only_the_dates_move():
    idx = _sessions("2025-01-01", "2026-12-02", shut=("2025-08-15", "2026-04-03", "2026-05-01"))
    s = pd.Series(range(len(idx)), index=idx, dtype=float)
    s.iloc[::7] = float("nan")
    old = s.dropna().resample("W-FRI").last().dropna()
    new = ip.weekly(s)
    assert new.tolist() == old.tolist()
    assert (new.index <= old.index).all() and (new.index > old.index - pd.Timedelta(days=7)).all()


def test_the_indices_of_one_frame_share_their_dates():
    """A column blank on a week's last session keeps the frame's date for that week, so the expander's table,
    which reads P/B and yield at the P/E's date, keeps every cell."""
    idx = _sessions("2026-11-02", "2026-11-13")
    pe = pd.Series(20.0, index=idx)
    pb = pd.Series(3.0, index=idx)
    pe[pd.Timestamp("2026-11-13")] = float("nan")                 # P/E missing on the Friday only
    a, b = ip.weekly(pe), ip.weekly(pb)
    assert a.index.equals(b.index) and a.index[-1] == pd.Timestamp("2026-11-13")
    assert all(pd.notna(b.get(d)) for d in a.index)


def test_an_empty_series_stays_empty():
    assert ip.weekly(pd.Series(dtype=float, index=pd.DatetimeIndex([]))).empty
