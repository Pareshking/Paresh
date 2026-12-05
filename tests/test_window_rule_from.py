"""S211's window rule is forward-dated for the live record (TRACK_RECORD_CONFIG["window_rule_from"]).

A replay of a month signalled before the go-live keeps the rule the month was struck under (a return
window opens on the first session on or after the date back), so frozen months replay unchanged and the
parity gate keeps guarding them. Everything else opens on the last session on or before. The 52-week
high's own dated rule (high_rule_from) is tested in tests/test_calendar_52w_high.py.
"""
import numpy as np
import pandas as pd

from src.engine import rebalance_calendar
from src.engine.calendar_momentum import period_sharpe_at
from src.engine.track_record import TRACK_RECORD_CONFIG, config_for_month


def _frame():
    # Sessions skip 20 Oct 2026 (a holiday), so a one-month window from 20 Nov opens on it.
    idx = pd.bdate_range("2025-01-01", "2026-11-20")
    idx = idx[idx != pd.Timestamp("2026-10-20")]
    rng = np.random.default_rng(0)
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (len(idx), 3)), axis=0)),
                      index=idx, columns=["A", "B", "C"])
    return px, np.log(px).diff()


def test_legacy_start_opens_on_or_after_and_default_on_or_before():
    px, lr = _frame()
    end = len(px) - 1
    _, new = period_sharpe_at(px, lr, end, 1)
    _, old = period_sharpe_at(px, lr, end, 1, legacy_start=True)
    assert px.index[new] == pd.Timestamp("2026-10-19")
    assert px.index[old] == pd.Timestamp("2026-10-21")


def test_the_rule_starts_with_the_january_2027_book():
    """Owner, 23 Nov 2026: "from Jan onwards records are straight". Under S245 the January book is ranked at
    the 30 Dec close, so the rule must start on or before that signal and after December's (30 Nov)."""
    start = pd.Timestamp(TRACK_RECORD_CONFIG["window_rule_from"])
    held = pd.bdate_range("2026-11-02", "2026-11-30")
    jan_signal = rebalance_calendar.signal_day("2026-12", held)
    dec_signal = rebalance_calendar.signal_day("2026-11", held)
    assert jan_signal == pd.Timestamp("2026-12-30") and dec_signal == pd.Timestamp("2026-11-30")
    assert dec_signal < start <= jan_signal


def test_record_months_before_go_live_do_not_carry_the_rule():
    rule = TRACK_RECORD_CONFIG["window_rule_from"]
    assert "window_rule_from" not in config_for_month(TRACK_RECORD_CONFIG, "2026-12")
    assert config_for_month(TRACK_RECORD_CONFIG, "2027-01")["window_rule_from"] == rule
