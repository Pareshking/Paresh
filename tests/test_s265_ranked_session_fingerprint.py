"""S265: the nightly ranking still serves when the app's frame has only grown a session it does not rank.

2 Dec 2026: the 14:31 UTC daily sync ranked a frame ending 1 Dec and stamped it
`2026-12-01 00:00:00_2068x751_9c73b877e186`. At 15:25 the monthly freeze published NSE's two-year
closes with 2 Dec, Screener did not have 2 Dec yet, and NSE filled it for 745 of the 751 stocks
(the other six are the ones NSE does not fill). The app's frame grew a 2 Dec row it does not rank (it
still ranks 1 Dec), its whole-frame fingerprint stopped matching, and production ranked live until the
next sync. Rebuilt from the release's files on 3 Dec: the app's frame cut to 1 Dec fingerprints to the
published stamp exactly.

The failure to prevent is still a hit that should have been a miss: the published table was ranked from
`ranked_close` of ITS frame, so a match on the cut frame is the same answer only when that frame is its
own ranked frame (nothing carried, nothing cut).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import pipeline
from src.loaders.ranking_store import contract, matches

ROOT = Path(__file__).resolve().parents[1]
SYMBOLS = [f"S{i:02d}" for i in range(12)]
WEIGHTS = (0.10, 0.30, 0.30, 0.20, 0.10)


def _complete(rows: int = 30) -> pd.DataFrame:
    rng = np.random.default_rng(265)
    idx = pd.bdate_range("2026-10-20", periods=rows)
    moves = rng.normal(0.0, 0.01, size=(rows, len(SYMBOLS)))
    return pd.DataFrame(100.0 * np.exp(np.cumsum(moves, axis=0)), index=idx, columns=SYMBOLS)


def _with_unranked_session(frame: pd.DataFrame, missing: int = 6) -> pd.DataFrame:
    """The frame plus one newer session that only some stocks have (NSE filling ahead of Screener)."""
    day = frame.index[-1] + pd.offsets.BDay(1)
    row = frame.iloc[-1] * 1.01
    row.iloc[:missing] = np.nan
    return pd.concat([frame, row.to_frame(day).T])


def _terms(fingerprint: str, as_of: str) -> dict:
    return contract(
        price_fingerprint=fingerprint,
        symbols_fingerprint=pipeline.symbols_fingerprint(SYMBOLS),
        weights=WEIGHTS,
        pipeline_version=pipeline.PIPELINE_VERSION,
        universe=SYMBOLS,
        price_as_of=as_of,
        price_source="screener",
    )


def _engine_close(frame: pd.DataFrame) -> pd.DataFrame:
    """The adjusted closes build_engine hands the engine."""
    (adj, *_), _ = pipeline._prepared_frames(frame, frame, frame, frame, frame)
    return adj


def test_ranked_close_is_what_build_engine_ranks():
    """One definition: ranked_close takes the same two steps as _prepared_frames."""
    whole = _complete()
    tail = _with_unranked_session(whole)
    straggler = whole.copy()
    straggler.iloc[-1, :2] = np.nan  # two stocks late: carried on their last print
    for frame in (whole, tail, straggler):
        pd.testing.assert_frame_equal(pipeline.ranked_close(frame), _engine_close(frame))
    assert pipeline.carried_symbols(straggler) == ["S00", "S01"]
    assert pipeline.ranked_close(whole) is whole


def test_a_session_the_app_does_not_rank_still_matches_the_table():
    published_frame = _complete()
    app_frame = _with_unranked_session(published_frame)
    as_of = pipeline.ranking_as_of(published_frame)
    assert pipeline.ranking_as_of(app_frame) == as_of  # the new session is not ranked

    published = _terms(pipeline.price_fingerprint(published_frame), as_of)
    # The whole frame misses, as production did on 2 Dec ...
    ok, reason = matches(published, _terms(pipeline.price_fingerprint(app_frame), as_of))
    assert (ok, reason) == (False, "price_fingerprint differs")
    # ... the frame the engine ranks matches, and it is the very same engine input.
    ranked = pipeline.ranked_session_fingerprint(app_frame)
    assert ranked == pipeline.price_fingerprint(published_frame)
    assert matches(published, _terms(ranked, as_of)) == (True, "ok")
    pd.testing.assert_frame_equal(_engine_close(app_frame), _engine_close(published_frame), check_freq=False)


def test_a_restated_history_still_misses():
    published_frame = _complete()
    app_frame = _with_unranked_session(published_frame)
    app_frame.iloc[5, 3] *= 1.02  # an older price that changed after the table was ranked
    as_of = pipeline.ranking_as_of(published_frame)
    ranked = pipeline.ranked_session_fingerprint(app_frame)
    assert ranked is not None
    assert matches(_terms(pipeline.price_fingerprint(published_frame), as_of),
                   _terms(ranked, as_of)) == (False, "price_fingerprint differs")


def test_no_cut_and_no_carry_leaves_the_whole_frame_comparison():
    assert pipeline.ranked_session_fingerprint(_complete()) is None
    assert pipeline.ranked_session_fingerprint(None) is None
    assert pipeline.ranked_session_fingerprint(pd.DataFrame()) is None


def test_no_match_when_the_cut_frame_would_rank_differently_on_its_own():
    """A publisher holding exactly the cut frame would have carried its straggler; the app does not.

    S00 is late on the cut frame's last session while a new listing (S11) keeps that session's count
    at the month's best, so the session ranks; the newer session after it lacks seven stocks, more than
    the carry rule takes, so nothing is carried there and it is cut. Ranked alone, the cut frame
    carries S00: a different engine input, so no fingerprint may be offered.
    """
    frame = _complete()
    frame.iloc[:-1, 11] = np.nan  # S11 lists on the last session
    frame.iloc[-1, 0] = np.nan  # S00 late on it
    app_frame = _with_unranked_session(frame, missing=7)
    cut = pipeline.ranked_close(app_frame)
    assert cut.index[-1] == frame.index[-1] and cut.iloc[-1].isna().sum() == 1
    assert pipeline.carried_symbols(cut) == ["S00"]
    assert not _engine_close(cut).equals(_engine_close(app_frame))
    assert pipeline.ranked_session_fingerprint(app_frame) is None


def test_the_app_compares_again_on_the_ranked_session_and_says_so():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    body = app[app.index("def _precomputed_ranking("):]
    body = body[:body.index("\ndef ", 10)]
    assert 'reason == "price_fingerprint differs" and callable(ranked_price_hash)' in body
    assert 'ok, basis = True, "ranked_session"' in body
    assert 'metrics.note("ranking_precompute_basis", basis)' in body
    # The diagnostic fingerprints are whole: cut to 12 characters they were only the date.
    assert 'get("price_fingerprint", ""))[:12]' not in body
    assert "ranked_price_hash=lambda: _ranked_session_hash(adj_close, p_hash)" in app
    qa = (ROOT / "scripts" / "production_qa.py").read_text(encoding="utf-8")
    assert '"ranked_fp", "basis"' in qa and "cut to its ranked session" in qa
