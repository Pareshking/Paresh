#!/bin/bash
cd /tmp/claude-0/s/023438141657/scratchpad/p6b
exec env -u NEW_LOOK PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore UMIYA_DATA_DIR=/tmp/claude-0/s/023438141657/scratchpad/oldp/cB UMIYA_SCREENER_URL=http://127.0.0.1:8803/screener_prices.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8803 /tmp/claude-0/s/023438141657/scratchpad/venv/bin/python -m streamlit run app.py --server.port 8612 --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false > /tmp/claude-0/s/023438141657/scratchpad/oldp/appB.log 2>&1
