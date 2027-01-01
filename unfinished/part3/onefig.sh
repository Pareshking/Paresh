#!/bin/bash
# onefig.sh DAY PAGE: one page's figures again with the whole traceback (into tmp/)
S=/tmp/claude-0/s/023438141657/scratchpad; P=$S/past; DAY=$1; K=$P/cache_$DAY; cd $P/$DAY; NEXT=$(date -d "$DAY + 1 day" +%F)
export TZ=Asia/Kolkata TMPDIR=$P/tmp/$DAY PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NO_FAKE_STAT=1 INDICES_LOCAL_MAX_AGE_S=100000000 APP_PACK_OFF=1 https_proxy=http://127.0.0.1:9 http_proxy=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost
U=http://127.0.0.1:${FILES:-8669}; export NEW_LOOK=on PYTHONPATH=. UMIYA_DATA_DIR=$K APP_DISK_MEMO_DIR=$K/memo UMIYA_SCREENER_URL=$U/screener_prices.parquet UMIYA_RANKINGS_URL=$U/rankings.parquet UMIYA_NSE_LONG_URL=$U
mkdir -p $P/tmp/one_$DAY; nice faketime "$NEXT 02:00:00" $S/venv/bin/python $P/figs_long.py . $P/tmp/one_$DAY $2
