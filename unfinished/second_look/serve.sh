#!/bin/bash
# serve.sh <number>: one test server of the frozen copy on port 8600+number
S=/tmp/claude-0/s/023438141657/scratchpad; A=$S/audit2; N=$1; mkdir -p $A/cache$N; cd $A/site
pgrep -f "http.server 8820" >/dev/null || (setsid $S/venv/bin/python -I -m http.server 8820 --bind 127.0.0.1 --directory $A/files >/dev/null 2>&1 &)
sleep 1
exec env NEW_LOOK=on UMIYA_DATA_DIR=$A/cache$N UMIYA_SCREENER_URL=http://127.0.0.1:8820/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:8820/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8820 PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python -m streamlit run app.py --server.port $((8620+N)) --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false > $A/out/app$N.log 2>&1
