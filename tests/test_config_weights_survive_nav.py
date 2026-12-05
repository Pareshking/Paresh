"""The momentum weight sliders must survive navigating away and back.

Reported from the live app on a phone: all five Lookback Window sliders read
**0.00** while the pill directly above them read "Weight vector: 10% · 30% ·
30% · 20% · 10%". Two numbers on one screen, disagreeing about the same thing.

The mechanism is Streamlit's widget-state garbage collection: it discards the
state of any widget the previous run did not draw. The Configuration tab then drew
its sections on demand from a left-nav, so opening another section evicted all
five `cfg_w*` keys, and a slider declared with a `key` but no `value` falls back
to its `min_value`: 0.00. The page draws all five sections every run now; what
evicts them today is a run of another page (st.navigation draws one page per run).
So these run the real app.py and go to the Guide and back (tests/_config_page.py,
S264 T01-001), and check that Streamlit did evict the keys on the way.

The consequence is worse than a cosmetic mismatch. Touching any one slider
submits the displayed zeros for the other four, and a weight vector summing to
zero used to fall through to `[0.2] * 5` — the whole universe silently re-ranked
on EQUAL weights while the Configuration tab still described 10/30/30/20/10.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
from tests._config_page import (
    WEIGHT_KEYS,
    away_and_back,
    engine_weights,
    html_text,
    normalised,
    open_config,
    sliders,
    weights_shown,
)


def test_navigating_away_and_back_leaves_the_weights_intact(offline_market_data):
    """The exact sequence from the bug report."""
    at = open_config()
    assert weights_shown(at) == pytest.approx(list(DEFAULT_LOOKBACK_WEIGHTS))

    away_and_back(at)   # the Guide's run draws no weight slider: Streamlit evicts all five

    assert weights_shown(at) == pytest.approx(list(DEFAULT_LOOKBACK_WEIGHTS)), (
        "sliders reset after navigation — the panel would show 0.00 beside a "
        "pill claiming the configured weights"
    )


def test_the_sliders_and_the_weight_vector_pill_never_disagree(offline_market_data):
    """Whatever the sliders show is what the pill says and what the engine is handed."""
    at = open_config()
    at.slider(key="cfg_w2").set_value(0.65).run()
    for _ in range(3):
        away_and_back(at)

        shown = weights_shown(at)
        assert shown == pytest.approx([0.10, 0.65, 0.30, 0.20, 0.10])
        assert engine_weights() == normalised(shown), (
            f"sliders show {shown} while the engine is handed {engine_weights()}"
        )
        pill = "Weight vector: " + " · ".join(f"{w / sum(shown):.0%}" for w in shown)
        assert pill in html_text(at), f"the pill does not read {pill!r}"


def test_a_zero_weight_vector_is_repaired_and_reported_never_silently_equal_weighted(offline_market_data):
    """`sum(w) == 0` used to fall through to [0.2]*5 with nothing said.

    Equal weighting is a different strategy from 10/30/30/20/10. Presenting it
    under the configured one's name is the silent-methodology-swap the README
    forbids elsewhere in this codebase.
    """
    src = Path(__file__).resolve().parents[1].joinpath("app.py").read_text()
    assert "else [0.2] * 5" not in src, (
        "the silent equal-weight fallback is back"
    )
    # The behaviour, through the real app.py on its Configuration page.
    at = open_config(dict.fromkeys(WEIGHT_KEYS, 0.0))
    assert engine_weights() == normalised(DEFAULT_LOOKBACK_WEIGHTS), (
        f"a zeroed vector must rank on the documented defaults, not {engine_weights()}"
    )
    assert any("were zero" in w.value for w in at.warning), (
        "a zeroed weight vector must be reported to the user"
    )


def test_the_defaults_have_one_source():
    """app.py and the Configuration sliders must not carry separate literals."""
    root = Path(__file__).resolve().parents[1]
    app_src = root.joinpath("app.py").read_text()
    assert "DEFAULT_LOOKBACK_WEIGHTS" in app_src
    assert '"cfg_w1": 0.10' not in app_src, "hardcoded default reintroduced"


def test_the_window_guide_does_not_claim_a_skip_month_convention():
    """The engine applies no skip-month; the caption said it did.

    An earlier repair replaced only part of an implicitly-concatenated string
    literal and left a self-contradicting run-on: "…excludes the most recent
    month The engine does NOT apply a skip-month…".
    """
    src = Path(__file__).resolve().parents[1].joinpath(
        "src/ui/views/config_view.py"
    ).read_text()
    assert "excludes the most recent month" not in src
    assert "skip-month convention" not in src
    # Each slider's tooltip says its window runs to the latest close.
    from src.ui.views.config_view import _WINDOW_HELP, _WINDOWS

    assert set(_WINDOW_HELP) == {label for label, _k, _d in _WINDOWS}
    assert all("to the latest close" in text for text in _WINDOW_HELP.values())


def test_the_portfolio_risk_widgets_survive_navigation_too(offline_market_data):
    """Sector cap and stock cap have the same eviction exposure.

    Worse, in fact: a zeroed weight vector is at least detectable, but an
    evicted slider here comes back as a plausible number -- a 30% sector cap
    returns as 15% and a 5% stock cap as 2%, the minimum of each range. Both now
    genuinely bind the backtest and the Portfolio tab.
    """
    at = open_config()

    def caps(a):
        shown = sliders(a)
        return shown["Most in one sector (%)"], shown["Most in one stock (%)"]

    assert caps(at) == (40, 5)
    away_and_back(at, keys=["cfg_sc", "cfg_stc"])
    assert caps(at) == (40, 5), "risk caps reset to the minimum of their range"

    at.slider(key="cfg_sc").set_value(45).run()
    at.slider(key="cfg_stc").set_value(12).run()
    away_and_back(at, keys=["cfg_sc", "cfg_stc"])
    assert caps(at) == (45, 12), "the reader's own caps were lost by navigating away"
