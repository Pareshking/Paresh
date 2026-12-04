"""Screener CSV exports every column. (The footer's freshness ribbon and its tests went with #764, S264 group 5:
docs/PENDING_DELETIONS.md.)

The CSV previously exported only DISPLAY_COLS -- a screen-layout list -- so the
file silently omitted Score, the raw composite the entire ranking is sorted by,
along with Composite Rank, Rank (-1M)/(-3M), 52W High, Persistence and Exp
Rank (and ATR and ATR %, removed with the stops, S264 T04-013). A spreadsheet without the score behind the rank cannot be audited.
"""
import numpy as np
import pandas as pd
import pytest

from src.engine.momentum import MomentumEngine
from src.ui.views.ranking_view import DISPLAY_COLS, export_columns


@pytest.fixture
def ranked():
    n, cols = 400, 8
    idx = pd.bdate_range(end="2026-08-18", periods=n)
    rng = np.random.default_rng(4)
    px = pd.DataFrame(
        100 + np.cumsum(rng.normal(0, 1, (n, cols)), axis=0),
        index=idx, columns=[f"S{i}" for i in range(cols)],
    )
    info = pd.DataFrame({
        "Symbol": [f"S{i}" for i in range(cols)],
        "Industry": ["IT", "Bank"] * (cols // 2),
        "Indices": ["NIFTY"] * cols,
    })
    calc = MomentumEngine(
        px, high_df=px * 1.01, low_df=px * 0.99, close_df=px,
        volume_df=pd.DataFrame(1e5, index=idx, columns=px.columns),
    )
    return calc.get_rankings(
        info, pd.Series(1e4, index=px.columns),
        close_prices_df=px, high_prices_df=px * 1.01,
    )


# The function render_ranking_view exports with -- called, not mirrored: a
# copy here would stay green if the view's selection changed.
_export_cols = export_columns


def test_the_view_exports_through_export_columns():
    """The frame the real Screener hands its Export button (tests/_screener_probe_app.py records what goes to the
    CSV): every ranking column, the screen's columns first, each once. S264 T04-005: this read the view's source
    for `export_cols = export_columns(view)`, which stays true if another frame goes into the file."""
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(Path(__file__).parent / "_screener_probe_app.py"), default_timeout=120).run()
    assert not at.exception, [e.value[:300] for e in at.exception]
    exported, ranking = at.session_state["probe_export_columns"], at.session_state["probe_rank_columns"]
    assert set(ranking) <= set(exported), sorted(set(ranking) - set(exported))
    assert {"Score", "Composite Rank", "Persistence"} <= set(exported)
    assert len(exported) == len(set(exported))
    shown = [c for c in DISPLAY_COLS if c in exported]
    assert exported[: len(shown)] == shown
    assert sorted(at.session_state["probe_export_symbols"]) == [f"S{i}" for i in range(8)]   # the 8 shown


def test_export_includes_every_ranking_column(ranked):
    assert set(_export_cols(ranked)) == set(ranked.columns)


def test_export_is_strictly_wider_than_the_display_list(ranked):
    active = [c for c in DISPLAY_COLS if c in ranked.columns]
    assert len(_export_cols(ranked)) > len(active)


@pytest.mark.parametrize("col", [
    "Score", "Composite Rank", "Rank (-1M)", "Rank (-3M)",
    "52W High", "Persistence",
])
def test_previously_dropped_columns_are_exported(ranked, col):
    # A column the engine stops producing fails here (S264 T04-005: it was skipped).
    assert col in ranked.columns, f"{col}: the ranking no longer produces it"
    assert col in _export_cols(ranked)


def test_export_has_no_duplicate_columns(ranked):
    cols = _export_cols(ranked)
    assert len(cols) == len(set(cols))


def test_display_columns_still_lead_the_export(ranked):
    """Familiar columns first so the file opens looking like the screen."""
    active = [c for c in DISPLAY_COLS if c in ranked.columns]
    assert _export_cols(ranked)[: len(active)] == active


def test_export_round_trips_through_csv(ranked):
    import io
    csv = ranked[_export_cols(ranked)].to_csv(index=False)
    back = pd.read_csv(io.StringIO(csv))
    assert list(back.columns) == _export_cols(ranked)
    assert len(back) == len(ranked)
