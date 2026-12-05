"""Configuration widgets must take effect on the SAME rerun that changes them.

Reported as "changing the Momentum Lookback Multi-Window Weights doesn't show
the stocks correctly".

The sliders wrote to "slider_cfg_wN" and copied into the canonical "cfg_wN"
AFTER rendering. app.py reads cfg_w1..cfg_w5 at the top of the script, which has
already executed by the time the Configuration tab body runs, so the copy landed
one rerun too late: moving a weight re-ranked nothing until some later, unrelated
interaction happened to trigger another pass. The engine was never at fault --
it weights correctly; it was simply handed the previous values.

Driven through Streamlit's own AppTest on the real app.py (tests/_config_page.py, S264 T01-001),
so this asserts what the engine is handed on the run the slider moves, rather than the shape of
the source.
"""
import pytest

from tests._config_page import engine_weights, html_text, normalised, open_config


def _caps(at) -> str:
    """The "In effect" line's caps, drawn at the top of the page, before the cap sliders."""
    text = html_text(at)
    lead = "Backtest max per stock · per sector <b>"
    start = text.index(lead) + len(lead)
    return text[start:text.index("</b>", start)]


def test_weight_change_is_visible_to_the_top_of_the_script_immediately(offline_market_data):
    at = open_config()
    assert engine_weights() == normalised([0.1, 0.3, 0.3, 0.2, 0.1])

    next(s for s in at.slider if s.label == "1M").set_value(0.90).run()

    # Before the fix the engine was still handed 0.1 -- the change appeared only on the
    # NEXT rerun, which is what "doesn't show the stocks correctly" looked like.
    assert engine_weights() == normalised([0.9, 0.3, 0.3, 0.2, 0.1])


@pytest.mark.parametrize("label,index,value", [
    ("1M", 0, 0.85), ("3M", 1, 0.05), ("6M", 2, 0.75),
    ("9M", 3, 0.55), ("12M", 4, 0.95),
])
def test_every_weight_slider_applies_on_the_same_pass(offline_market_data, label, index, value):
    at = open_config()
    next(s for s in at.slider if s.label == label).set_value(value).run()
    raw = [0.1, 0.3, 0.3, 0.2, 0.1]
    raw[index] = value
    assert engine_weights() == normalised(raw)


def test_a_changed_weight_does_not_disturb_the_others(offline_market_data):
    at = open_config()
    next(s for s in at.slider if s.label == "6M").set_value(0.75).run()
    assert engine_weights() == normalised([0.10, 0.30, 0.75, 0.20, 0.10])


def test_sector_and_stock_caps_apply_on_the_same_pass(offline_market_data):
    at = open_config()
    assert _caps(at) == "5% · 40%"
    next(s for s in at.slider if "Most in one sector" in s.label).set_value(45).run()
    assert _caps(at) == "5% · 45%"

    next(s for s in at.slider if "Most in one stock" in s.label).set_value(12).run()
    assert _caps(at) == "12% · 45%"


def test_weights_survive_an_unrelated_rerun(offline_market_data):
    """The value must persist, not bounce back to the default."""
    at = open_config()
    next(s for s in at.slider if s.label == "1M").set_value(0.65).run()
    at.run()
    assert engine_weights() == normalised([0.65, 0.3, 0.3, 0.2, 0.1])
