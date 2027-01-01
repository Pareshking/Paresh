S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/s402_work
export UMIYA_SCREENER_URL=http://127.0.0.1:8813/screener_prices.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8813 NO_PROXY='*' PYTHONWARNINGS=ignore APP_PACK_OFF=1 PYTHONDONTWRITEBYTECODE=1
PY="nice -n 5 $S/venv/bin/python"
$PY prep.py $S/s402old old || exit 1; $PY prep.py $S/s402 new || exit 1
$S/venv/bin/python -m http.server 8813 --bind 127.0.0.1 -d srv >/dev/null 2>&1 & H=$!
one(){ mkdir -p cache_$1; cp --update=none ../p7_work/cache_new31/mcap_nse.parquet cache_$1/; UMIYA_DATA_DIR=$S/s402_work/cache_$1 $PY rank.py $2 $1 > $1.log 2>&1; echo "$1 ended $?"; tail -3 $1.log; }
(one old $S/s402old) & A=$!; (one new $S/s402) & B=$!; wait $A $B; kill $H
