"""Configuration's Buy and sell rules (owner, 29 Nov 2026): "Like in back test we have extra fields, but not in
configuration tabs ... use default as per entry and exit rules, new will be empty unless values added."

The section starts the Backtest's form; nothing else reads it. These check that it opens on the live rules, that
the new fields open blank, that a value survives leaving the section (the eviction fault widget_state.py
documents), that a blank stays blank, that the one-click sets match the shadow books, and that the ranks and the
model book cannot read it.
"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.engine.track_record import SHADOWS, TRACK_RECORD_CONFIG
from src.ui import rule_settings as rs

ROOT = Path(__file__).resolve().parents[1]


def _probe():
    import streamlit as st

    from src.ui import rule_settings
    from src.ui.views.config_view import _section_rules

    if st.session_state.get("probe_nav", "rules") == "rules":
        _section_rules()
    st.text(f"RULES={rule_settings.rules()!r}")


def _rules(at: AppTest) -> dict:
    line = next(t.value for t in at.text if t.value.startswith("RULES="))
    return eval(line[len("RULES="):])  # noqa: S307 - our own repr of a dict of plain values


def _app() -> AppTest:
    return AppTest.from_function(_probe, default_timeout=30).run()


def test_opens_on_the_live_rules_with_the_new_fields_blank():
    live = rs.live()
    assert live["cfg_r_top_n"] == TRACK_RECORD_CONFIG["top_n"]
    assert live["cfg_r_keep"] == TRACK_RECORD_CONFIG["buffer_n"]
    assert live["cfg_r_ema"] == TRACK_RECORD_CONFIG["ema_period"]
    assert abs(live["cfg_r_52w"] - (1 - TRACK_RECORD_CONFIG["high_pct"]) * 100) < 1e-9
    assert live["cfg_r_score"] == "sharpe" and live["cfg_r_skip"] == 0
    for k in rs.BLANK:
        assert live[k] is None, k
    at = _app()
    assert not at.exception
    assert _rules(at) == live
    assert at.number_input(key="cfg_r_exit_ema").value is None


def test_a_value_survives_leaving_the_section_and_a_blank_stays_blank():
    at = _app()
    at.number_input(key="cfg_r_exit_ema").set_value(200).run()
    at.number_input(key="cfg_r_skip").set_value(5).run()
    at.session_state["probe_nav"] = "elsewhere"
    at.run()
    at.run()
    got = _rules(at)
    assert got["cfg_r_exit_ema"] == 200 and got["cfg_r_skip"] == 5
    at.session_state["probe_nav"] = "rules"
    at.run()
    assert at.number_input(key="cfg_r_exit_ema").value == 200


def test_a_cleared_box_reads_blank_not_the_old_value(monkeypatch):
    # AppTest cannot clear a number box (set_value(None) is ignored), so the reader is checked on the state a
    # cleared box leaves: the widget's own None while it exists, the mirror's None after.
    import streamlit as st

    monkeypatch.setattr(st, "session_state", {"cfg_r_exit_ema": None, "cfg_r_exit_ema__v": 200})
    assert rs.rule("cfg_r_exit_ema") is None
    monkeypatch.setattr(st, "session_state", {"cfg_r_exit_ema__v": None})
    assert rs.rule("cfg_r_exit_ema") is None
    monkeypatch.setattr(st, "session_state", {"cfg_r_exit_ema__v": 200.0, "cfg_r_exit_52w__v": 999.0,
                                              "cfg_r_ath__v": True, "cfg_r_score__v": "momentum"})
    assert rs.rule("cfg_r_exit_ema") == 200 and isinstance(rs.rule("cfg_r_exit_ema"), int)
    assert rs.rule("cfg_r_exit_52w") is None  # out of range reads as no value
    assert rs.rule("cfg_r_ath") is None
    assert rs.rule("cfg_r_score") == "sharpe"


def test_the_one_click_sets_are_the_shadow_books():
    assert rs.PRESETS["Loose exits"] == {"cfg_r_exit_ema": 200, "cfg_r_keep": 90}
    assert rs.PRESETS["Loose exits + skip 5 days"] == {"cfg_r_exit_ema": 200, "cfg_r_keep": 90, "cfg_r_skip": 5}
    # A shadow the rules cannot express (the breadth overlay, other weights) is not offered as a set.
    assert "Breadth + long lookback" not in rs.PRESETS
    names = {s.name.replace(" (shadow)", "") for s in SHADOWS.values()}
    assert set(rs.PRESETS) - {"Live rules"} <= names
    at = _app()
    at.pills(key="cfg_r_preset").set_value("Loose exits + skip 5 days").run()
    assert not at.exception
    assert _rules(at) == {**rs.live(), **rs.PRESETS["Loose exits + skip 5 days"]}
    assert at.number_input(key="cfg_r_exit_ema").value == 200
    assert at.pills(key="cfg_r_preset").value is None  # cleared, so the same set can be picked again
    assert any("Now: Loose exits + skip 5 days." in str(h.proto) for h in at.get("html"))
    at.pills(key="cfg_r_preset").set_value("Live rules").run()
    assert _rules(at) == rs.live()


def test_only_configuration_and_the_backtest_read_the_rules():
    readers = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "src").rglob("*.py")
                     if "rule_settings" in p.read_text(encoding="utf-8") or "cfg_r_" in p.read_text(encoding="utf-8"))
    assert readers == ["src/ui/rule_settings.py", "src/ui/views/backtest_view.py", "src/ui/views/config_view.py"]
    assert "rule_settings" not in (ROOT / "app.py").read_text(encoding="utf-8")


def test_the_research_notes_name_every_rule_the_owner_asked_about():
    from src.ui.views.config_view import _RESEARCH_NOTES

    rules = " ".join(r[0] for r in _RESEARCH_NOTES)
    for asked in ("Loose exits", "skip 5", "Bollinger", "1-month", "3-month", "Daily stop", "Relative strength",
                  "market state", "30 holdings"):
        assert asked.lower() in rules.lower(), asked
