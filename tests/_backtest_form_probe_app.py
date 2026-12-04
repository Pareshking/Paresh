"""AppTest probe: the Backtest page's own settings form, rendered alone (S264 T01-014).

tests/test_backtest_research_options.py reads each widget's value and form from this run, and the
settings the form returns from `_probe_settings`, so the checks read the rendered form, not slices
of the source.
"""
import pandas as pd
import streamlit as st

from src.ui.views import backtest_view as bv

MONTHS = list(pd.period_range("2010-01", "2026-10", freq="M"))
settings = bv._settings_form((0.2, 0.2, 0.2, 0.2, 0.2), 0.0, {"months": MONTHS})
st.session_state["_probe_settings"] = settings
st.text(f"PROBE_TOP_N={settings['top_n']}")
