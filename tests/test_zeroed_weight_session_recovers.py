"""A session holding five zeroed weights must still rank, and must say so.

Every repair before this one was guarded on the key being ABSENT. That cannot
fix a key which is PRESENT and wrong -- and a phone left open on this app for a
week is exactly a session with present, wrong keys. This runs the real
`app.py`, not a probe, on the committed data/ like the other AppTest runs of
it: a failure can come from that data, so read `at.exception` first.

These assert BEHAVIOUR, not storage. An earlier version of this file asserted
that `st.session_state["cfg_w1"]` equalled the default, which pinned the
implementation rather than the promise: the fix that followed stopped writing
that key on purpose -- writing it is what evicts, warns, and in one branch
crashed the tab -- and three correct tests went red for it.

The promise is: whatever the Configuration panel displays, the weight vector
handed to the scoring engine is never all zeros, and a repair is never silent.
"""
from __future__ import annotations

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.core import startup_metrics
from src.core.config import DEFAULT_LOOKBACK_WEIGHTS

APP = str(Path(__file__).resolve().parents[1] / "app.py")
KEYS = [f"cfg_w{i}" for i in range(1, 6)]


def _run_with(state: dict) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    for k, v in state.items():
        at.session_state[k] = v
    return at.run()


def _warnings(at) -> str:
    return " ".join(w.value for w in at.warning)


def _engine_weights() -> list[float]:
    """The normalised vector app.py handed the engine on the last run.

    Read from the module app.py imported on that run, not the one this file
    imported: when resident memory passes the guard (src/core/memory.GUARD_MB,
    1,800 MB, easily passed late in a full pytest run), app.py drops every src.*
    module and imports startup_metrics afresh, so the copy imported here held a
    previous test's vector (seen 23 Nov 2026: the defaults, in a full run only).
    """
    live = sys.modules.get("src.core.startup_metrics", startup_metrics)
    return live.snapshot()["facts"]["ranking_weights"]


def _normalised(ws) -> list[float]:
    return [round(w / sum(ws), 6) for w in ws]


def test_a_session_holding_five_zeros_ranks_on_the_documented_defaults():
    at = _run_with(dict.fromkeys(KEYS, 0.0))
    assert not at.exception, [e.value for e in at.exception]
    said = _warnings(at)
    assert "were zero" in said and "using the defaults" in said, (
        f"the engine was handed a vector that cannot rank anything, or was "
        f"repaired silently; warnings were {said!r}"
    )
    for w in DEFAULT_LOOKBACK_WEIGHTS:
        assert f"{w:.0%}" in said, "the warning does not name what it ranked on"
    assert _engine_weights() == _normalised(DEFAULT_LOOKBACK_WEIGHTS)


def test_a_healthy_session_is_left_alone_and_not_warned_at():
    at = _run_with(dict(zip(KEYS, DEFAULT_LOOKBACK_WEIGHTS)))
    assert not at.exception, [e.value for e in at.exception]
    assert "were zero" not in _warnings(at), (
        "a correctly configured session was warned at"
    )


def test_the_app_boots_with_no_weight_keys_at_all():
    """A brand-new visitor. Nothing is stored, so the defaults must carry it."""
    at = _run_with({})
    assert not at.exception, [e.value for e in at.exception]
    assert "were zero" not in _warnings(at), (
        "a first visit was told its weights were broken"
    )


def test_a_mirrored_weight_outlives_an_evicted_widget_key():
    """The eviction fix, at the level the engine actually reads.

    Streamlit discards widget state for any key whose widget did not render on
    the previous run, and the Configuration tab renders one section at a time.
    Before the mirror, an evicted key fell through app.py's absence guard and
    the reader's own weights were replaced by the defaults -- silently, while
    the panel still described their configuration.
    """
    mine = [0.5, 0.2, 0.1, 0.1, 0.1]
    at = _run_with({f"cfg_w{i}__v": v for i, v in zip(range(1, 6), mine)})
    assert not at.exception, [e.value for e in at.exception]
    assert "were zero" not in _warnings(at)
    # No warning is also what the silent fall-back to defaults looked like;
    # only the vector itself tells the two apart.
    assert _engine_weights() == _normalised(mine), (
        "the reader's weights were replaced by the defaults"
    )


def test_an_out_of_range_stored_weight_does_not_reach_the_engine():
    """A present-but-impossible value is treated as no value at all."""
    at = _run_with(dict.fromkeys(KEYS, 4.0))
    assert not at.exception, [e.value for e in at.exception]
    assert _engine_weights() == _normalised(DEFAULT_LOOKBACK_WEIGHTS)
