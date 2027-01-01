#!/bin/bash
# rin.sh NAME PORT "UTC clock" cmd... : a command in a day's sandbox, with its clock, its data and no keys
. /tmp/claude-0/s/737984279691/scratchpad/b19/denv.sh
N=$1; P=$2; C=$3; shift 3; cd $X/$N; mkdir -p $X/tmp; export TMPDIR=$X/tmp PYTHONPATH=. UMIYA_DATA_DIR=$X/cache_$N APP_DISK_MEMO_DIR=$X/memo_$N APP_PACK_OFF=1
export UMIYA_SCREENER_URL=http://127.0.0.1:$P/screener_prices.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:$P UMIYA_RANKINGS_URL=http://127.0.0.1:$P/rankings.parquet
exec faketime "$C" "$@"
