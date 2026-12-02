"""A watched holding's EMA room is one number (F8, S203 cm.rule.5).

(The ARIA row checker that sat here, for the lists drawn with CSS grids, went with those lists: they are <table>s
drawn by the chart kit now, static/dash_charts.js. Its unused helpers went on 2 Dec 2026, S264 T01-012.)
"""
import pandas as pd

from src.engine.exit_watch import Rules, assess


def test_a_watched_holding_reads_one_number_for_its_ema_room():
    """F8: "2.9% above its 50-day EMA" sat beside "2.8% cushion" in one row."""
    rows = [{"Symbol": "S", "Rank": 1, "Above 50 EMA": True, "Near 52W High": True,
             "% 50 EMA": 100 * (1 / (1 - 0.028) - 1), "% High": 0.0, "Industry": "X"}]
    a = assess(pd.DataFrame(rows), ["S"], Rules())
    assert a.iloc[0]["why"] == "can fall 2.8% before it reaches its 50D EMA"   # S203 cm.rule.5


