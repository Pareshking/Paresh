#!/bin/bash
S=/tmp/claude-0/s/023438141657/scratchpad; B=$S/audit2; T=${T:-site2}; O=${O:-o2}; mkdir -p $B/$O; [ -d $B/cache8 ] || cp -r $B/cache1 $B/cache8; cd $B/$T
exec env NEW_LOOK=on UMIYA_DATA_DIR=$B/cache8 UMIYA_SCREENER_URL=http://127.0.0.1:8820/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:8820/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8820 PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python $S/join/figs.py . $B/$O "$@"
