"""The publisher and the app must agree, built exactly the way each builds it.

Every existing contract test constructs BOTH sides from one fixture, so the two
call sites can drift apart and the suite stays green. They pass their terms
separately:

    scripts/sync_data.py   contract(..., price_as_of=as_of, price_source=src.source, ...)
    app.py                 ranking_store.contract(..., price_source=..., price_as_of=..., ...)

and any field the publisher fills and the reader leaves at its default must not
be compared in `matches`, or the precompute misses on every page load and the
app rebuilds the engine every cold start -- a silent ~60s regression that no
log line would call an error. (app.py once left price_as_of out; it passes it
now.)

This pins the round trip itself: publisher terms in, reader terms in, accepted
out. Both call sites build their terms with ranking_store.ranking_terms, every
term required (S264 T01-020); `test_both_call_sites_build_their_terms_one_way`
pins that, so the two sides below are the real function, not copies of it.
"""
from __future__ import annotations

import ast
import inspect
from pathlib import Path

import pandas as pd

from src.engine import pipeline
from src.loaders.ranking_store import matches, ranking_terms

ROOT = Path(__file__).resolve().parents[1]

WEIGHTS = (0.10, 0.30, 0.30, 0.20, 0.10)
UNIVERSE = ["RELIANCE", "TCS", "HEG"]
ACTIONS = [{"date": "2026-09-07", "symbol": "HEG", "ratio": 0.373773}]


def _frame() -> pd.DataFrame:
    idx = pd.date_range("2026-09-14", periods=3, freq="D")
    return pd.DataFrame({s: [100.0, 101.0, 102.0] for s in UNIVERSE}, index=idx)


def _publisher_terms(frame: pd.DataFrame, *, as_of: str, source: str) -> dict:
    """scripts/sync_data.py::_precompute_rankings -- note price_as_of."""
    return ranking_terms(
        price_fingerprint=pipeline.price_fingerprint(frame),
        symbols_fingerprint=pipeline.symbols_fingerprint(UNIVERSE),
        weights=WEIGHTS,
        universe=UNIVERSE,
        price_as_of=as_of,
        price_source=source,
        applied_actions=ACTIONS,
    )


def _reader_terms(frame: pd.DataFrame, *, as_of: str, source: str) -> dict:
    """app.py::_precomputed_ranking -- it supplies its OWN as-of."""
    return ranking_terms(
        price_fingerprint=pipeline.price_fingerprint(frame),
        price_source=source,
        symbols_fingerprint=pipeline.symbols_fingerprint(UNIVERSE),
        weights=WEIGHTS,
        universe=UNIVERSE,
        price_as_of=as_of,
        applied_actions=ACTIONS,
    )


def _calls_in(path: Path, function: str) -> set[str]:
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == function)
    return {ast.unparse(c.func).rsplit(".", 1)[-1] for c in ast.walk(fn) if isinstance(c, ast.Call)}


def test_both_call_sites_build_their_terms_one_way():
    """S264 T01-020: the publisher and the reader call ranking_terms, not contract() with a keyword list
    each, and ranking_terms leaves no term to a default."""
    for path, function in (("scripts/sync_data.py", "_precompute_rankings"), ("app.py", "_precomputed_ranking")):
        calls = _calls_in(Path(path), function)
        assert "ranking_terms" in calls and "contract" not in calls, (path, sorted(calls))
    params = inspect.signature(ranking_terms).parameters.values()
    assert all(p.kind is p.KEYWORD_ONLY and p.default is p.empty for p in params)


def test_the_app_accepts_what_the_publisher_wrote():
    """The fast path, end to end. If this fails, every cold start rebuilds."""
    frame = _frame()
    ok, why = matches(
        _publisher_terms(frame, as_of="2026-09-18", source="screener"),
        _reader_terms(frame, as_of="2026-09-18", source="screener"),
    )
    assert ok, (
        f"the published ranking would be REJECTED on every load: {why}. "
        "A field the publisher fills and app.py leaves at its default must not "
        "be a compared term."
    )


def test_this_holds_for_either_price_source():
    """The producer may rank NSE's closes alone ("nse") on a night Screener
    cannot serve; the reader must still accept it. (Until Yahoo was retired on
    2 Oct 2026 the other source was "yahoo".)"""
    frame = _frame()
    for source in ("screener", "nse"):
        ok, why = matches(
            _publisher_terms(frame, as_of="2026-09-16", source=source),
            _reader_terms(frame, as_of="2026-09-16", source=source),
        )
        assert ok, f"{source}: {why}"


def test_no_compared_term_is_one_only_the_publisher_supplies():
    """The rule behind the two tests above, stated where a reader will find it.

    A term compared in `matches` must be one BOTH call sites supply. Anything
    the publisher passes and app.py omits defaults to empty on one side only,
    so the comparison can never succeed.
    """
    frame = _frame()
    publisher = _publisher_terms(frame, as_of="2026-09-18", source="screener")
    reader = _reader_terms(frame, as_of="2026-09-18", source="screener")
    disagree = {k for k in publisher if str(publisher[k]) != str(reader.get(k))}
    assert not disagree, (
        f"terms only one side supplies: {sorted(disagree)}. Each of these "
        "defaults to empty on the other side, so comparing it would reject "
        "every valid table and each cold start would rebuild the engine."
    )


def test_a_table_ranked_on_a_different_session_is_rejected():
    """Why price_as_of is compared at all, and why both sides must supply it.

    price_fingerprint hashes the last row, the shape and the last date. The
    ranked session is then chosen by walking BACK from there over coverage, so
    two frames can fingerprint identically while an earlier session is thin in
    one and healed in the other -- and rank a different day. Nothing else in
    the contract can see that.
    """
    frame = _frame()
    publisher = _publisher_terms(frame, as_of="2026-09-16", source="screener")
    reader = _reader_terms(frame, as_of="2026-09-17", source="screener")
    ok, why = matches(publisher, reader)
    assert not ok and "price_as_of" in why


def test_healing_an_older_session_is_caught_by_the_fingerprint_and_the_date():
    """Two copies, one healed a session back: the whole-history fingerprint
    (decision 3B) now tells them apart, and price_as_of still does too."""
    import numpy as np

    idx = pd.date_range("2026-08-01", periods=30, freq="B")
    cols = [f"S{i}" for i in range(100)]

    def build(*, healed: bool) -> pd.DataFrame:
        df = pd.DataFrame(1.0, index=idx, columns=cols)
        if not healed:
            df.iloc[-2, 57:] = np.nan     # thin in the publisher's copy only
        df.iloc[-1, 57:] = np.nan         # identically thin in both
        return df

    published, live = build(healed=False), build(healed=True)
    assert pipeline.price_fingerprint(published) != pipeline.price_fingerprint(live)
    assert pipeline.ranking_as_of(published) != pipeline.ranking_as_of(live)


def test_a_restatement_of_older_history_changes_the_fingerprint():
    """Decision 3B: a vendor fixing a missed split rewrites the past and leaves
    today's price alone. The last-row fingerprint matched and the stale table
    was served."""
    frame = _frame()
    restated = frame.copy()
    restated.iloc[0] = restated.iloc[0] / 2
    assert pipeline.price_fingerprint(restated) != pipeline.price_fingerprint(frame)
    # A memo-only key may stay last-row, but never the contract.
    assert pipeline.frame_memo_key(restated) == pipeline.frame_memo_key(frame)


def test_the_fingerprint_ignores_storage_precision():
    frame = _frame()
    assert pipeline.price_fingerprint(frame.astype("float32")) == (
        pipeline.price_fingerprint(frame.astype("float64"))
    )
