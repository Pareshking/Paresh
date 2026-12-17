"""S208: each page reads the price fingerprint app.py computed once, never a stale one.

app.py hashes each price frame's whole history (owner decision 3B) once, in the cached
loader that builds it, and records the result against the rerun's copy with
pipeline.remember_fingerprint. The pages call pipeline.known_fingerprint, which returns
the recorded value only for that very object; any other frame is hashed in full.
"""
from __future__ import annotations

import gc
import re
from pathlib import Path

import numpy as np
import pandas as pd

from src.engine import pipeline
from src.engine.pipeline import known_fingerprint, price_fingerprint, remember_fingerprint

ROOT = Path(__file__).resolve().parents[1]


def _frame(seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2024-01-01", periods=60)
    return pd.DataFrame(rng.random((60, 5)), index=idx, columns=list("ABCDE"))


def test_a_recorded_frame_is_not_hashed_again(monkeypatch):
    df = _frame()
    remember_fingerprint(df, price_fingerprint(df))
    calls = []
    monkeypatch.setattr(pipeline, "price_fingerprint", lambda f: calls.append(1) or "x")
    for _ in range(5):
        known_fingerprint(df)
    assert calls == []


def test_any_other_frame_is_hashed_in_full():
    df = _frame()
    remember_fingerprint(df, "recorded")
    assert known_fingerprint(df) == "recorded"
    # A slice, a column subset and a copy are new objects: hashed as before.
    for other in (df.iloc[:-1], df[["A", "B"]], df.copy(deep=False), df * 2):
        assert known_fingerprint(other) == price_fingerprint(other)


def test_a_dead_frame_is_forgotten_so_a_recycled_id_never_matches():
    df = _frame()
    key = id(df)
    remember_fingerprint(df, "recorded")
    del df
    gc.collect()
    assert key not in pipeline._KNOWN_FINGERPRINTS


def test_the_shallow_copy_app_records_fingerprints_like_the_shared_frame():
    # app.py records the fingerprint of the cached frame against the rerun's shallow copy.
    df = _frame(1)
    assert price_fingerprint(df.copy(deep=False)) == price_fingerprint(df)


def test_market_questions_key_names_the_columns_taken():
    from src.ui.views.market_questions_view import _columns_key

    df = _frame(2)
    remember_fingerprint(df, price_fingerprint(df))
    assert _columns_key(df, ["A", "B"]) == _columns_key(df, ["A", "B"])
    assert _columns_key(df, ["A", "B"]) != _columns_key(df, ["A", "C"])
    assert _columns_key(df, ["A", "B"]) != _columns_key(df, ["B", "A"])
    other = df.copy()
    other.iloc[0, 0] = 99.0
    assert _columns_key(other, ["A", "B"]) != _columns_key(df, ["A", "B"])


def _called(path) -> set[str]:
    """The names a module calls (f(...) or x.f(...)), read from its syntax tree: an import alone is not a call."""
    import ast
    out = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            f = node.func
            out.add(f.id if isinstance(f, ast.Name) else getattr(f, "attr", ""))
    return out


def test_the_five_pages_read_the_recorded_fingerprint():
    """Wiring checks on the source (S264 T02-004): what the recorded fingerprint does is tested above
    (test_market_questions_key_names_the_columns_taken and the remember/known tests); these say only
    that each page calls known_fingerprint and none calls price_fingerprint. A call in a dead branch
    would still pass."""
    views = ["dashboard_home_view", "market_view", "sector_view", "ranking_view", "market_questions_view"]
    for name in views:
        path = ROOT / "src" / "ui" / "views" / f"{name}.py"
        calls = _called(path)
        assert "price_fingerprint" not in calls, f"{name} hashes a price frame itself"
        assert "known_fingerprint" in calls, name
        assert not re.search(r"\bprice_fingerprint\(", path.read_text(encoding="utf-8")), name


def test_app_records_both_frames_it_hashes_once():
    """A wiring check on app.py's text (S264 T02-004): the behaviour of remember_fingerprint is tested above."""
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "pipeline.remember_fingerprint(adj_close, _adj_close_hash)" in src
    assert "pipeline.remember_fingerprint(deep_view, deep_fingerprint)" in src
    # The deep fingerprint is computed inside the cached builder, once per data state: app.py's shared cache
    # calls shared_prices.resolved, whose build hashes the deep history (S304 A moved the build there).
    body = src[src.index("def _resolved_prices_shared("):src.index("def _resolve_price_source(")]
    assert "shared_prices.resolved(" in body
    build = (ROOT / "src" / "loaders" / "shared_prices.py").read_text(encoding="utf-8")
    build = build[build.index("def build("):build.index("def watched_files(")]
    assert "pipeline.price_fingerprint(deep)" in build
