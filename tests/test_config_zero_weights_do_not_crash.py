"""Dragging every weight to zero must not take the Configuration tab down.

Introduced by the repair in 2170ed7 and confirmed before this fix: that commit
restored the defaults by writing `st.session_state[key]` AFTER the slider with
that key had been instantiated in the same run, which raises

    StreamlitWidgetAlreadyInstantiatedError: `st.session_state.cfg_w1` cannot be
    modified after the widget with key `cfg_w1` is instantiated

and the whole tab rendered as an error box. A user who set all five to zero --
precisely the state that was being reported -- would have hit it.

The panel now says what ranking is using and leaves the controls alone;
`app.py` warns separately and ranks on the documented defaults.

These run the real app.py on its Configuration page (tests/_config_page.py, S264 T01-001). A test
that leaves goes to the Guide and back, and asserts the weight keys were evicted on the way: by
Streamlit itself for a weight the reader dragged, by the test for one seeded before the first run.
"""
from __future__ import annotations

from src.core.config import DEFAULT_LOOKBACK_WEIGHTS
from tests._config_page import WEIGHT_KEYS, WINDOWS, away_and_back, go, open_config, said, sliders, weights_shown


def test_all_five_weights_at_zero_renders_instead_of_raising(offline_market_data):
    at = open_config(dict.fromkeys(WEIGHT_KEYS, 0.0))
    assert not at.exception, [e.value[:200] for e in at.exception]
    assert set(WINDOWS) <= set(sliders(at)), "the Configuration page did not draw its weight sliders"


def test_all_five_at_zero_says_what_the_ranking_is_actually_using(offline_market_data):
    at = open_config(dict.fromkeys(WEIGHT_KEYS, 0.0))
    text = said(at)
    assert "cannot rank anything" in text
    assert "documented defaults" in text, (
        "the panel left five dead controls on screen without saying what the "
        "engine is ranking on"
    )


def test_the_sliders_still_show_the_zeros_the_reader_set(offline_market_data):
    """Do not lie about the control's own position while warning about it."""
    at = open_config(dict.fromkeys(WEIGHT_KEYS, 0.0))
    assert weights_shown(at) == [0.0] * 5


def test_a_custom_weight_survives_navigating_away_and_back(offline_market_data):
    """The eviction fix. This is what a reader actually loses."""
    at = open_config({"cfg_w1": 0.55})
    assert sliders(at)["1M"] == 0.55

    go(at, "guide")
    # Streamlit evicts a key its widget owned (the dragged weight below); a key written into session
    # state before its widget existed, as here, AppTest keeps on the Guide's run. So the eviction is
    # made explicit, and asserted: an earlier version guarded the delete behind a `hasattr` that is
    # False on AppTest's session state, so it evicted nothing and passed vacuously.
    for k in WEIGHT_KEYS:
        if k in at.session_state:
            del at.session_state[k]
    assert all(k not in at.session_state for k in WEIGHT_KEYS), "eviction not simulated"
    go(at, "configuration")

    shown = sliders(at)
    assert shown["1M"] == 0.55, (
        f"a custom weight was replaced by the default after navigation: {shown}"
    )


def test_the_reset_button_restores_the_documented_defaults(offline_market_data):
    at = open_config(dict.fromkeys(WEIGHT_KEYS, 0.0))
    at.button(key="cfg_w_reset").click().run()
    assert weights_shown(at) == list(DEFAULT_LOOKBACK_WEIGHTS), f"reset left the panel at {sliders(at)}"
    # The browser keeps a slider where it was unless the message says to move it (widget_state.put).
    assert all(at.slider(key=k).proto.set_value for k in WEIGHT_KEYS)
    assert not at.exception, [e.value[:200] for e in at.exception]


# ── Actually moving the controls ─────────────────────────────────────────────
# The crash was only ever reachable by CHANGING values, so reasoning about the
# code is not enough: these drag the widgets the way a reader does.

def test_dragging_one_weight_does_not_raise_and_takes_effect(offline_market_data):
    at = open_config()
    at.slider(key="cfg_w1").set_value(0.45).run()
    assert not at.exception, [e.value[:200] for e in at.exception]
    assert sliders(at)["1M"] == 0.45


def test_dragging_every_weight_down_to_zero_does_not_raise(offline_market_data):
    """The exact motion that raised StreamlitWidgetAlreadyInstantiatedError."""
    at = open_config()
    for key in WEIGHT_KEYS:
        at.slider(key=key).set_value(0.0).run()
        assert not at.exception, (
            f"setting {key} to 0.0 raised: "
            f"{[e.value[:200] for e in at.exception]}"
        )
    assert weights_shown(at) == [0.0] * 5
    assert "cannot rank anything" in said(at)


def test_a_dragged_value_then_reset_then_dragged_again_never_raises(offline_market_data):
    at = open_config()
    at.slider(key="cfg_w3").set_value(0.55).run()
    at.button(key="cfg_w_reset").click().run()
    at.slider(key="cfg_w3").set_value(0.15).run()
    assert not at.exception, [e.value[:200] for e in at.exception]
    assert sliders(at)["6M"] == 0.15


def test_dragging_the_risk_caps_does_not_raise(offline_market_data):
    """These bind the backtest, so a crash here is worse than a cosmetic one."""
    at = open_config()
    at.slider(key="cfg_sc").set_value(45).run()
    at.slider(key="cfg_stc").set_value(12).run()
    at.toggle(key="cfg_lf").set_value(True).run()
    assert not at.exception, [e.value[:200] for e in at.exception]
    shown = sliders(at)
    assert shown["Most in one sector (%)"] == 45
    assert shown["Most in one stock (%)"] == 12
    assert "Target yearly volatility (%)" not in shown  # removed, owner 12 Oct 2026


def test_a_dragged_weight_survives_navigation_and_eviction(offline_market_data):
    """Change it, leave, have Streamlit evict it, come back. Still yours."""
    at = open_config()
    at.slider(key="cfg_w2").set_value(0.65).run()

    away_and_back(at)

    assert not at.exception, [e.value[:200] for e in at.exception]
    assert sliders(at)["3M"] == 0.65, (
        "a weight the reader set was lost by navigating away"
    )
