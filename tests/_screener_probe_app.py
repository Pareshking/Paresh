"""Drive the real Screener (render_ranking_view) through Streamlit's AppTest.

Eight names carry index tags in the short forms indices_loader writes, chosen so
"NN50" contains "N50" (S264 T01-005: the filter tests re-implemented the view's
label map and match on a hand-made frame). The CSV the export button is handed is
recorded as text, so a test can read the columns that really go into the file
(S264 T04-005).
"""
import numpy as np
import pandas as pd
import streamlit as st

from src.engine.momentum import MomentumEngine
from src.ui.views import ranking_view

n, cols = 400, 8
idx = pd.bdate_range(end="2026-08-18", periods=n)
rng = np.random.default_rng(4)
px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0004, 0.012, (n, cols)), axis=0)),
                  index=idx, columns=[f"S{i}" for i in range(cols)])
info = pd.DataFrame({"Symbol": [f"S{i}" for i in range(cols)],
                     "Industry": ["IT", "Bank"] * (cols // 2), "Indices": [""] * cols})
calc = MomentumEngine(px, high_df=px * 1.01, low_df=px * 0.99, close_df=px,
                      volume_df=pd.DataFrame(1e5, index=idx, columns=px.columns))
rank_df = calc.get_rankings(info, pd.Series(1e4, index=px.columns),
                            close_prices_df=px)
TAGS = {"S0": "N50", "S1": "NN50", "S2": "MID150", "S3": "N50, MID150",
        "S4": "N50, NN50", "S5": "SMALL250", "S6": "NN50", "S7": "MICRO250, NANO250"}   # NANO250: a system's own list, not an NSE index (S311)
rank_df["Indices"] = rank_df["Symbol"].map(TAGS)
rank_df["TV_Sector"] = "Tech"
st.session_state["probe_rank_columns"] = list(rank_df.columns)

_csv = ranking_view._rankings_csv


def _recorded(key, frame):
    st.session_state["probe_export_columns"] = list(frame.columns)
    st.session_state["probe_export_symbols"] = list(frame["Symbol"])
    return _csv(key, frame)


ranking_view._rankings_csv = _recorded
try:
    ranking_view.render_ranking_view(rank_df, px, high_prices=px * 1.01, low_prices=px * 0.99,
                                     volume_data=pd.DataFrame(1e5, index=idx, columns=px.columns))
finally:
    ranking_view._rankings_csv = _csv
