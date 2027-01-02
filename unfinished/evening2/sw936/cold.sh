#!/bin/bash
# cold.sh PORT SCRIPT ARGS...: a site just started, its switch in its own secrets file only, as on the host; starts and stops its own two servers
S=/tmp/claude-0/s/023438141657/scratchpad; P=$1; J=$2; shift 2; W=$S/x_936; export SEC=$S/press/sw936/$P; mkdir -p $SEC/.streamlit
B=$SEC/site; rm -rf $B; mkdir -p $B/cache; [ -z "$EMPTY" ] && cp -a $S/audit2/cache_site_wm0/. $B/cache/ 2>/dev/null
printf 'NEW_LOOK = "off"\nOWNER_KEY = "made-up-for-a-trial"\n' > $SEC/secrets.toml
F=$((P+1000)); $S/venv/bin/python -I -m http.server $F --bind 127.0.0.1 --directory $S/audit2/files_new >/dev/null 2>&1 & FP=$!
export no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost
cd $W; env -u NEW_LOOK UMIYA_DATA_DIR=$B/cache APP_DISK_MEMO_DIR=$B/cache/memo UMIYA_SCREENER_URL=http://127.0.0.1:$F/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:$F/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:$F PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python -m streamlit run app.py --secrets.files $SEC/secrets.toml --server.port $P --server.address 127.0.0.1 --server.headless true --server.fileWatcherType none --browser.gatherUsageStats false > $SEC/site.log 2>&1 & SP=$!
trap 'kill $SP $FP 2>/dev/null' EXIT
for i in $(seq 90); do curl -s -o /dev/null http://127.0.0.1:$P/_stcore/health && break; sleep 1; done
PORT=$P timeout ${MOST:-300} node $S/press/sw936/$J "$@" 2>&1 | cut -c1-230
grep -iE "the new look|error|exception|traceback" $SEC/site.log | sort | uniq -c | cut -c1-200 | tail -8
