#!/bin/bash
S=/tmp/claude-0/s/023438141657/scratchpad; B=$S/audit2; cd $B/site2
exec env NEW_LOOK=on UMIYA_DATA_DIR=$B/cache8 UMIYA_SCREENER_URL=http://127.0.0.1:8820/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:8820/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8820 PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python -m streamlit run app.py --server.port 8629 --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false > $B/out/app9.log 2>&1
