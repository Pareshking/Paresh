"""S310, audit F1 (U01-01): the precomputed ranking's contract must move when the engine's output moves.

The published table is accepted when, among other terms, its `pipeline_version` equals the running code's. That
version is a hand tag plus a digest of chosen constants, so an engine CODE change that moves ranks (S211, #812:
every window's opening session) left it unchanged and production served last night's table, ranked by the old
engine, as though it were the new one's. Two guards:

1. A golden output: a small fixed frame ranked through the entry the nightly precompute and the app both call
   (pipeline.build_engine, then pipeline.rank_with_weights), its outputs rounded and hashed. The pair (that hash,
   PIPELINE_VERSION) must equal the stored pair, so a change that moves the output fails here until the version
   tag is bumped with it.
2. The gate constants the table carries are in the version's digest (pipeline._settings_digest), read from where
   they are defined.
"""
from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd
import pytest

from src.engine import pipeline

# (output hash, PIPELINE_VERSION). Updated only together with the version: see _what_to_do below.
GOLDEN = ("8fec6178123cd2e1", "v4_calendar_periods_def316cb")
# The same with config.RANKING_AS_BACKTEST off (S402): the version of every table published before it, so that switching back is a whole way back.
WITHOUT_S402 = ("8fec6178123cd2e1", "v4_calendar_periods_3f2c1726")

WEIGHTS = (0.1, 0.3, 0.3, 0.2, 0.1)   # typed, not DEFAULT_LOOKBACK_WEIGHTS: the weights are a contract term of their own
FLOATS = ("Score", "1M Return", "3M Return", "6M Return", "9M Return", "12M Return")
INTS = ("Rank", "Rank (-1M)", "Rank (-3M)", "Rank (-6M)")
FLAGS = ("Above 50 EMA", "Near 52W High", "At ATH")
LABELS = ("Data Gap", "Volume")      # Data Gap holds the ⏸ mark of a stock ranked on its last print


def _draws(seed: int):
    """Integers from a 64-bit LCG: the same on every platform, numpy and pandas version."""
    state = seed
    while True:
        state = (state * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        yield state >> 33


def _frame() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fourteen stocks over twenty months of weekdays, with what the engine has rules for: exchange holidays, month
    ends (and the dates 3, 6 and 12 months before the last session) on a weekend, a new listing, a long hole and
    a short one, and a straggler with no print on the last session. Prices are built with Python's float
    arithmetic and rounded to the paisa, so the input is bit-identical everywhere."""
    days = pd.bdate_range("2025-06-02", "2027-02-01").drop(pd.to_datetime(["2026-08-14", "2026-10-21", "2027-01-26"]))
    close, volume = {}, {}
    for i in range(14):
        draw = _draws(1000 + i)
        price, prices, volumes = 100.0 + 10 * i, [], []
        for _ in days:
            price = round(price * (1 + ((i - 6) * 3 + next(draw) % 401 - 200) / 10000.0), 2)
            prices.append(price)
            volumes.append(float(10000 + next(draw) % 50000))
        close[f"S{i:02d}"], volume[f"S{i:02d}"] = prices, volumes
    close, volume = pd.DataFrame(close, index=days), pd.DataFrame(volume, index=days)
    close.loc[:days[-100], "S12"] = np.nan              # listed 100 sessions ago
    volume.loc[:days[-100], "S12"] = np.nan
    close.loc[days[200]:days[260], "S07"] = np.nan      # a long hole: the data-gap flag
    close.loc[days[-40]:days[-38], "S05"] = np.nan      # a short hole, inside the gap-returns rule's reach
    close.iloc[-1, close.columns.get_loc("S03")] = np.nan  # a straggler, ranked on its last print (⏸)
    return close, volume


def _number(value) -> str:
    if pd.isna(value):
        return "nan"
    rounded = round(float(value), 6)
    return f"{rounded if rounded != 0 else 0.0:.6f}"   # -0.000000 and 0.000000 are one value


def _ranked(monkeypatch) -> tuple[pd.DataFrame, str]:
    # The all-time high reads a snapshot under data/ that the nightly sync rewrites: none here.
    from src.loaders import ath_loader
    monkeypatch.setattr(ath_loader, "ath_series", lambda path=None: pd.Series(dtype=float))
    monkeypatch.setattr(ath_loader, "ath_date_series", lambda path=None: pd.Series(dtype=object))
    close, volume = _frame()
    idx = pd.DataFrame({"Symbol": close.columns, "Company Name": close.columns,
                        "Industry": ["A", "B"] * 7, "Indices": "X"})
    caps = pd.Series(1e10, index=close.columns)
    # As scripts/sync_data._precompute_rankings and app.py call it: Screener has no intraday high or low.
    calc = pipeline.build_engine(close, None, None, close, volume, idx, caps)
    _, rank_df = pipeline.rank_with_weights(calc, WEIGHTS, idx, caps, close)
    return rank_df, pipeline.ranking_as_of(close)


def output_hash(rank_df: pd.DataFrame, as_of: str) -> str:
    rows = [f"as_of {as_of}", "|".join(("Symbol",) + FLOATS + INTS + FLAGS + LABELS)]
    for _, row in rank_df.sort_values("Symbol").iterrows():
        rows.append("|".join(
            [str(row["Symbol"])] + [_number(row[c]) for c in FLOATS]
            + ["nan" if pd.isna(row[c]) else str(int(row[c])) for c in INTS]
            + [str(int(bool(row[c]))) for c in FLAGS] + [str(row[c]).strip() for c in LABELS]))
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:16]


def _what_to_do(now: tuple[str, str]) -> str:
    hash_moved, version_moved = now[0] != GOLDEN[0], now[1] != GOLDEN[1]
    head = (f"\nThe ranking engine's output on the fixed frame, or PIPELINE_VERSION, changed (S310, audit F1).\n"
            f"  stored GOLDEN = {GOLDEN!r}\n  now           = {now!r}\n")
    if hash_moved and not version_moved:
        return head + (
            "The OUTPUT moved and the version did not, so tonight's app would accept the published ranking that\n"
            "the old engine computed. If the change is meant to move ranks, scores, the gates or the ⏸ mark:\n"
            "  1. bump _PIPELINE_TAG in src/engine/pipeline.py (for example 'v4_calendar_periods' -> 'v5_<what>');\n"
            "  2. run this test again and set GOLDEN in tests/test_s310_pipeline_golden.py to the pair it prints.\n"
            "The published rankings are then refused until the next nightly precompute and the app ranks live\n"
            "meanwhile, which is the point. If the change should NOT move the output, the engine has a regression.\n"
            "If you changed only this test's frame or columns, store the new hash with the same version.")
    return head + (
        "The version moved (a digested constant or _PIPELINE_TAG changed)"
        + (" and so did the output" if hash_moved else " and the output did not")
        + ": set GOLDEN in tests/test_s310_pipeline_golden.py to the pair above.")


def test_the_fixed_frame_ranks_to_the_stored_output_under_the_stored_version(monkeypatch):
    from src.core import config

    rank_df, as_of = _ranked(monkeypatch)
    # The version as production computes it: the weekly NSE fill on, its default, whatever this shell's
    # UMIYA_SCREENER_WEEKLY_FILL says (the setting is in the digest).
    monkeypatch.setattr(config, "SCREENER_WEEKLY_NSE_FILL", True)
    monkeypatch.setattr(config, "RANKING_AS_BACKTEST", True)
    now = (output_hash(rank_df, as_of), pipeline.pipeline_version())
    assert now == GOLDEN, _what_to_do(now)
    monkeypatch.setattr(config, "RANKING_AS_BACKTEST", False)
    assert (now[0], pipeline.pipeline_version()) == WITHOUT_S402


def test_the_frame_exercises_the_rules_the_hash_is_meant_to_see(monkeypatch):
    """A fixture that stopped reaching these cases would pass with the engine changed under it."""
    from src.engine.momentum import CARRIED_MARK

    rank_df, as_of = _ranked(monkeypatch)
    by = rank_df.set_index("Symbol")
    assert as_of == "2027-02-01"
    assert CARRIED_MARK in by.loc["S03", "Data Gap"]                                          # carried
    assert "🔴" in by.loc["S07", "Data Gap"]                                                  # the long hole
    assert by.loc["S12", "Short History"] == "Yes" and by.loc["S12", "Horizons Scored"] < 5   # the new listing
    for column in FLAGS:
        assert by[column].any() and not by[column].all(), column
    assert set(by["Volume"]) == {"High", "Low", "Normal"}
    # The 3-, 6- and 12-month windows reach back to a weekend, where S211's on-or-before rule decides the session.
    for months in (3, 6, 12):
        assert (pd.Timestamp(as_of) - pd.DateOffset(months=months)).day_of_week >= 5, months


def test_s211_window_rule_moves_the_hash(monkeypatch):
    """The change that shipped without a version bump (#812): the old first-session-on-or-after rule."""
    from src.engine import calendar_momentum as cm

    rank_df, as_of = _ranked(monkeypatch)
    before = output_hash(rank_df, as_of)

    def first_on_or_after(index, months, *, latest_as_of=None):
        idx = pd.DatetimeIndex(index)
        as_of_s = idx.normalize().to_series(index=np.arange(len(idx)))
        as_of_s.iloc[-1] = (pd.Timestamp(latest_as_of).normalize() if latest_as_of is not None
                            else cm.latest_as_of_date(idx))
        targets = pd.DatetimeIndex(as_of_s.to_numpy()) - pd.DateOffset(months=months)
        return np.minimum(np.searchsorted(idx.values, targets.values, side="left"), len(idx) - 1)

    monkeypatch.setattr(cm, "calendar_start_positions", first_on_or_after)
    rank_df, as_of = _ranked(monkeypatch)
    assert output_hash(rank_df, as_of) != before


@pytest.mark.parametrize("module, name, value", [
    ("src.engine.momentum", "NEAR_HIGH_GAP_PCT", 10.0),     # the record's high_pct, as the Screener's gate reads it
    ("src.engine.backtester", "EMA_MIN_PRINTS", 45),
    ("src.engine.momentum", "ATH_NEAR_PCT", 1.0),
    ("src.engine.momentum", "GAP_FLAG_PCT", 1.0),
    ("src.engine.momentum", "VOLUME_SPIKE", 2.0),
    ("src.engine.momentum", "VOLUME_WINDOW", 10),
    ("src.engine.momentum", "VOLUME_LOW", 0.5),
    ("src.engine.pipeline", "MAX_CARRIED_SYMBOLS", 3),
    ("src.engine.pipeline", "CARRY_MAX_AGE", 2),
    ("src.engine.pipeline", "MAX_UNRANKED_TAIL", 3),
])
def test_each_gate_constant_moves_the_pipeline_version(monkeypatch, module, name, value):
    import importlib

    before = pipeline.pipeline_version()
    assert before == pipeline.PIPELINE_VERSION
    monkeypatch.setattr(importlib.import_module(module), name, value)
    assert pipeline.pipeline_version() != before, f"{module}.{name} is not in pipeline._settings_digest"


def test_the_ema_warm_up_is_digested_as_the_engine_reads_it(monkeypatch):
    """momentum.py asks breadth.ema_warmup(50), which answers EMA_MIN_PRINTS only while the record's EMA is the
    50-day one; a change of either moves the warm-up and so the version."""
    from src.engine.track_record import TRACK_RECORD_CONFIG

    before = pipeline.pipeline_version()
    monkeypatch.setitem(TRACK_RECORD_CONFIG, "ema_period", 40)
    assert pipeline.pipeline_version() != before
