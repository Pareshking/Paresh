#!/bin/bash
# figs.sh <copy> <out folder> <page>...: the figures the copy's code makes of tonight's data
S=/tmp/claude-0/s/023438141657/scratchpad; B=$S/audit2; C=$1; O=$2; shift 2; mkdir -p $O; N=site_$(basename $C); [ -d $B/$N ] || cp -r $B/site $B/$N
rm -rf $B/$N/src $B/$N/static $B/$N/scripts; cp -r $C/src $C/static $C/scripts $B/$N/; [ -d $B/cache_$N ] || cp -r $B/cache1 $B/cache_$N; cd $B/$N
exec env NEW_LOOK=on UMIYA_DATA_DIR=$B/cache_$N UMIYA_SCREENER_URL=http://127.0.0.1:8820/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:8820/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8820 PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python $S/join/figs.py . $O "$@"
