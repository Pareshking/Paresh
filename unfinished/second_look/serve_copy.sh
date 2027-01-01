#!/bin/bash
# serve_copy.sh <copy> <port>: the copy's pages on tonight's data (takes the copy's code as it is now; start again after a change of Python code)
S=/tmp/claude-0/s/023438141657/scratchpad; B=$S/audit2; C=$1; N=site_$(basename $C); [ -d $B/$N ] || cp -r $B/site $B/$N
rm -rf $B/$N/src $B/$N/static $B/$N/scripts; cp -r $C/src $C/static $C/scripts $B/$N/; [ -d $B/cache_$N ] || cp -r $B/cache1 $B/cache_$N; cd $B/$N; mkdir -p $B/out
exec env NEW_LOOK=on UMIYA_DATA_DIR=$B/cache_$N UMIYA_SCREENER_URL=http://127.0.0.1:8820/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:8820/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8820 PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python -m streamlit run app.py --server.port $2 --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false > $B/out/app_$2.log 2>&1
