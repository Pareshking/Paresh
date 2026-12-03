"""AppTest probe: the Backtest page's own settings form, rendered alone (S264 T01-014).

tests/test_backtest_research_options.py reads each widget's form id from this run, so "every
setting sits inside the Apply form" is checked on the rendered widgets, not on slices of the source.
"""
import pandas as pd
import streamlit as st

from src.ui.views import backtest_view as bv

MONTHS = list(pd.period_range("2010-01", "2026-10", freq="M"))
settings = bv._settings_form((0.2, 0.2, 0.2, 0.2, 0.2), 0.0, {"months": MONTHS})
st.text(f"PROBE_TOP_N={settings['top_n']}")
