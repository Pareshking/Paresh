#!/bin/bash
# night_ab.sh WORKTREE OUT CACHE [pages...]: every new page by a worktree's code, as the night makes it, nothing to R2 (own file server on 8835)
S=/tmp/claude-0/s/023438141657/scratchpad; W=$1; O=$2; C=$S/n500/$3; shift 3; mkdir -p $O; [ -n "$KEEP" ] || { rm -rf $C; cp -a $S/audit2/cache_site_wm0 $C; }
$S/venv/bin/python -I -m http.server 8835 --bind 127.0.0.1 --directory $S/audit2/files_new >/dev/null 2>&1 & F=$!; trap 'kill $F' EXIT; sleep 1
unset $(env | grep -o '^\(AWS_\|R2_\|GITHUB_TOKEN\|GH_TOKEN\)[A-Z0-9_]*') 2>/dev/null; cd $W
env PATH=$S/venv/bin:$PATH no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost NEW_LOOK=on UMIYA_DATA_DIR=$C APP_DISK_MEMO_DIR=$C/memo UMIYA_SCREENER_URL=http://127.0.0.1:8835/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:8835/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:8835 PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python scripts/newlook_night.py --out $O --jobs 3 ${1:+--pages "$@"}
