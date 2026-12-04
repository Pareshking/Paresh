"""S237 Market, "Today's charts" down (owner approved 29 Nov 2026, "Approved"): MARKET_REQUIREMENTS row 23.

An answer sentence under Chart settings, the 200D EMA share's usual range shaded on Participation, the period's
extremes under the highs-and-lows bars, and a stock count above the new-highs list.
"""
from __future__ import annotations

import inspect

import numpy as np
import pandas as pd

from src.ui.views import market_view as mv


def _dates(n):
    return pd.bdate_range("2025-01-01", periods=n)


def test_today_sentence_first_two_averages_and_counts():
    d = _dates(3)
    br = pd.DataFrame({"200D": [50.0, 55.0, 61.4], "20D": [40.0, 45.0, 48.6], "50D": [1.0, 2.0, 52.2]}, index=d)
    hl = pd.DataFrame({"New Highs": [1, 2, 12], "New Lows": [3, 4, 7]}, index=d)
    s = mv.today_sentence(br, hl, 252, "EMA")
    assert s.startswith(f"On {d[-1]:%-d %b}, 49% of the stocks are above their 20D EMA and 52% above their 50D")
    assert "200D" not in s                                   # only the first two averages chosen
    assert '<b class="dh-up">12</b> made a new 52W high' in s and '<b class="dh-down">7</b> a new low' in s
    assert s.count("<b") == 2                                # colour on the two counts only (G2)
    assert mv.today_sentence(pd.DataFrame(), hl) == ""


def test_today_sentence_window_word():
    d = _dates(1)
    br = pd.DataFrame({"50D": [30.0]}, index=d)
    hl = pd.DataFrame({"New Highs": [1], "New Lows": [2]}, index=d)
    assert "new 52-day high" in mv.today_sentence(br, hl, 52)
    # The approved S237 preview (30 Nov) says "52W" here; GLOSSARY entry 14 asks "52-week" in sentences. Owner to decide (S264 C09-025).
    assert "52-week" not in mv.today_sentence(br, hl, 252)


def test_usual_200_middle_half_and_short_record():
    d = _dates(400)
    past = pd.DataFrame({"above_200": np.linspace(0, 100, 400)}, index=d)
    lo, hi, start = mv._usual_200(past)
    assert round(lo) == 25 and round(hi) == 75 and start == d[0]
    assert mv._usual_200(past.iloc[:100]) is None            # under a year: no band
    # S264 C09-025: the last 365 days, not 250 rows. 250 sessions with gaps can cover more than a year; 260 rows
    # packed into ten months cannot.
    sparse = pd.DataFrame({"above_200": np.linspace(0, 100, 200)}, index=pd.date_range("2024-01-01", periods=200, freq="2B"))
    assert mv._usual_200(sparse) is not None                  # 200 rows over ~19 months: a band
    dense = pd.DataFrame({"above_200": np.linspace(0, 100, 260)},
                         index=pd.date_range("2024-01-01", "2024-10-31", periods=260))
    assert mv._usual_200(dense) is None                       # 260 rows inside ten months: no band
    assert mv._usual_200(None) is None


def test_band_and_caption_for_ema_only():
    src = inspect.getsource(mv._participation_chart)
    assert 'usual and ma_type == "EMA" and "200D" in pct.columns' in src
    assert "Shaded: the usual range of the 200D EMA share" in src


def test_highs_lows_note_names_extremes():
    d = pd.to_datetime(["2026-05-07", "2026-03-23", "2026-06-01"])
    hl = pd.DataFrame({"New Highs": [79, 2, 10], "New Lows": [5, 229, 8]}, index=d)
    assert mv.highs_lows_note(hl) == ("Most new 52W highs in the period: 79 on 7 May 2026; most new lows: 229 on "
                                      "23 Mar 2026.")
    assert mv.highs_lows_note(pd.DataFrame()) == ""


def test_events_sentence_counts_stocks_then_times():
    ev = pd.DataFrame({"Symbol": ["A", "A", "B", "C", "C", "C"],
                       "Event": ["New High", "New High", "New High", "New Low", "New Low", "New High"]})
    s = mv.events_sentence(ev)
    assert '<b class="dh-up">3</b> stocks made a new 52W high' in s
    assert '<b class="dh-down">1</b> a new low (4 and 2 times; a stock can make several)' in s
