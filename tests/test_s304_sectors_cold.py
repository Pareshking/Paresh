"""S304 (12 Dec 2026): a cold Sectors page computed its figures in ~3.5 s, rebuilding the same industry levels for
each of the map's eight settings and copying each series at every one of ~7,000 window reads. The faster paths
must give the same numbers as the reads they replace."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.engine import peer_index as pi
from src.engine import sector_breadth as sb
from src.engine import sectors_page as sp


def _series(n: int = 300, seed: int = 1) -> pd.Series:
    idx = pd.bdate_range(end="2026-12-11", periods=n)
    rng = np.random.default_rng(seed)
    return pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.02, n))), index=idx)


def _old_window_return(close, start, end):
    """window_return as it read before S304: a clean copy per read."""
    if close is None:
        return None
    s = close.dropna().sort_index()
    pa = int(s.index.searchsorted(pd.Timestamp(start), side="right")) - 1
    pb = int(s.index.searchsorted(pd.Timestamp(end), side="right")) - 1
    a = float(s.iloc[pa]) if pa >= 0 else None
    b = float(s.iloc[pb]) if pb >= 0 else None
    if a is None or b is None or a == 0:
        return None
    return b / a - 1


def _windows(s: pd.Series) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    first, last = s.index.min(), s.index.max()
    return [(first - pd.Timedelta(days=5), last), (first, last), (last - pd.DateOffset(months=1), last),
            (last - pd.DateOffset(months=6), last - pd.DateOffset(months=1)), (last, last),
            (first + pd.Timedelta(days=3), first + pd.Timedelta(days=40)), (last + pd.Timedelta(days=9), last)]


@pytest.mark.parametrize("shape", ["clean", "holes", "unsorted", "holes_unsorted", "leading_nan", "zero_start"])
def test_window_returns_reads_as_the_old_single_read(shape):
    s = _series()
    if shape in ("holes", "holes_unsorted"):
        s.iloc[[0, 5, 17, 120, -1]] = np.nan
    if shape == "leading_nan":
        s.iloc[:30] = np.nan
    if shape == "zero_start":
        s.iloc[0] = 0.0
    if shape in ("unsorted", "holes_unsorted"):
        s = s.sample(frac=1.0, random_state=3)
    wins = _windows(s.dropna() if len(s.dropna()) else s)
    got = pi.window_returns(s, wins)
    assert got == [_old_window_return(s, a, b) for a, b in wins]
    assert [pi.window_return(s, a, b) for a, b in wins] == got
    assert [pi.window_return(s, a, b, as_percent=True) for a, b in wins] == [None if r is None else r * 100 for r in got]


def test_window_returns_edge_inputs():
    assert pi.window_returns(None, [(1, 2), (3, 4)]) == [None, None]
    assert pi.window_returns(pd.Series(dtype=float), [(pd.Timestamp("2026-01-01"), pd.Timestamp("2026-02-01"))]) == [None]
    text = pd.Series([1.0, 2.0], index=["2026-01-01", "2026-01-02"])   # a truncated benchmarks.csv: a string index
    assert pi.window_returns(text, [(pd.Timestamp("2026-01-01"), pd.Timestamp("2026-01-02"))]) == [None]


def test_without_holes_hands_back_a_clean_series_itself():
    s = _series()
    assert pi.without_holes(s) is s
    h = s.copy()
    h.iloc[[3, 9]] = np.nan
    pd.testing.assert_series_equal(pi.without_holes(h), h.dropna().sort_index())
    u = s.sample(frac=1.0, random_state=2)
    pd.testing.assert_series_equal(pi.without_holes(u), u.dropna().sort_index())


def test_relative_points_many_is_relative_points():
    level, market = _series(seed=4), _series(seed=5)
    level.iloc[:12] = np.nan
    wins = _windows(market)
    assert pi.relative_points_many(level, market, wins) == [pi.relative_points(level, market, a, b) for a, b in wins]


def _market(days: int = 400, stocks: int = 24) -> tuple[pd.DataFrame, pd.Series]:
    idx = pd.bdate_range(end="2026-12-11", periods=days)
    rng = np.random.default_rng(7)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0004, 0.02, (days, stocks)), axis=0)), index=idx,
                      columns=[f"S{i:02d}" for i in range(stocks)])
    px.iloc[rng.integers(0, days, 60), rng.integers(0, stocks, 60)] = np.nan    # missing prints
    px.iloc[:90, 3] = np.nan                                                    # a late listing
    names = ["Banks", "Cement", "Chemicals", "Pharma", "Power", "Tiny"]
    groups = pd.Series([names[i % 5] for i in range(stocks)], index=px.columns)
    groups.iloc[-1] = "Tiny"                                                    # a group of one
    return px, groups


def test_shared_maps_equal_single_calls():
    px, groups = _market()
    bench = px.mean(axis=1)
    shared: dict = {}
    for span in sp.EMA_SPANS:
        for months in sp.MAP_PERIODS:
            alone = sb.sector_leadership(px, groups, bench, span, min_stocks=sp.MIN_STOCKS, months=months)
            together = sb.sector_leadership(px, groups, bench, span, min_stocks=sp.MIN_STOCKS, months=months,
                                            shared=shared)
            assert not alone.empty
            pd.testing.assert_frame_equal(alone, together, check_exact=True)


def test_the_eight_maps_build_the_levels_once(monkeypatch):
    px, groups = _market()
    calls = []
    real = pi.industry_levels
    monkeypatch.setattr(pi, "industry_levels", lambda *a, **k: calls.append(1) or real(*a, **k))
    views = sp.leadership_views(px, groups, px.mean(axis=1))
    assert len(views) == len(sp.EMA_SPANS) * len(sp.MAP_PERIODS)
    assert len(calls) == 1


def test_counts_match_lookups_by_symbol():
    """The per-group counts summed once equal the per-symbol lookups they replace."""
    px, groups = _market()
    out = sb.sector_leadership(px, groups, px.mean(axis=1), 50, min_stocks=2, months=1)
    ema = px.ewm(span=50, min_periods=sb.ema_warmup(50)).mean()
    for row in out.itertuples():
        members = list(groups[groups == row.Sector].index)
        for d, above, obs in ((row.Then, row.above_then, row.obs_then), (row.Now, row.above_now, row.obs_now)):
            p, e = px.loc[d, members], ema.loc[d, members]
            seen = p.notna() & e.notna()
            assert (int(((p > e) & seen).sum()), int(seen.sum())) == (above, obs)


# ── (b) the app's last cache drop, for Production QA (S304) ──────────────────────────────────────────────────────

def test_cache_drop_is_kept_with_its_reason_time_and_count():
    from types import SimpleNamespace

    from src.core import memory

    box = SimpleNamespace()
    assert memory.last_cache_drop(box) is None
    memory.record_cache_drop(memory.DROP_REVISION, holder=box, now=1_765_526_400.0)   # 2025-12-12 08:00:00 UTC
    second = memory.record_cache_drop(memory.DROP_PACK, holder=box, now=1_765_527_300.0)
    assert second == {"reason": "new app pack", "utc": "2025-12-12T08:15:00Z", "epoch": 1_765_527_300.0, "count": 2}
    assert memory.last_cache_drop(box) == second
    second["reason"] = "changed by a reader"
    assert memory.last_cache_drop(box)["reason"] == "new app pack"   # a copy, not the kept record


def test_telemetry_carries_the_last_cache_drop(monkeypatch):
    from src.core import memory
    from src.core import startup_metrics as m

    monkeypatch.setattr(memory, "last_cache_drop", lambda holder=None: {"reason": "memory guard", "count": 1})
    assert m.snapshot()["last_cache_drop"] == {"reason": "memory guard", "count": 1}
    assert m.public_snapshot()["last_cache_drop"] == {"reason": "memory guard", "count": 1}

    def boom(holder=None):
        raise RuntimeError("no")
    monkeypatch.setattr(memory, "last_cache_drop", boom)
    assert m.snapshot()["last_cache_drop"] is None


def test_app_records_each_of_its_three_drops():
    from pathlib import Path

    text = (Path(__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
    assert "_record_drop(_drop_due, _why_all)" in text                            # DROP_REVISION or DROP_GUARD
    assert 'setattr(sys, _DROP_DUE, "DROP_REVISION" if _revision_pulled else "DROP_GUARD")' in text
    assert '_record_drop("DROP_PACK")' in text
    assert text.count("st.cache_data.clear, st.cache_resource.clear]") == 2      # no drop without a record


def test_qa_prints_the_drop_beside_the_page_times():
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import production_qa as q

    line = q.cache_drop_line({"reason": "new app pack", "utc": "2026-12-12T07:30:12Z", "epoch": 1000.0, "count": 3},
                             1000.0 + 25 * 60)
    assert line.startswith("last cache drop: new app pack at 2026-12-12T07:30:12Z, 25 min before these readings")
    assert "3 in this process" in line
    why = q.cache_drop_line({"reason": "new revision", "utc": "x", "epoch": 1.0, "count": 3, "why_all": "a reason"}, 1.0)
    assert "new revision (small files only, but everything dropped: a reason) at x" in why
    assert q.cache_drop_line(None, 0).startswith("last cache drop: none since the app's process started")
