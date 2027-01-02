#!/bin/bash
# site.sh WORKTREE PORT [NEWLOOK_TODAY etc. as env]: a site of its own with a worktree's Python and pages. Run it in the background; stop it by its task or process id
S=/tmp/claude-0/s/023438141657/scratchpad; W=$1; P=$2; B=$S/press/sites/$P; mkdir -p $B/cache
[ -d $B/cache/memo ] || cp -a $S/audit2/cache_site_wm0/. $B/cache/ 2>/dev/null
cd $W; unset $(env | grep -o '^\(AWS_\|R2_\|GITHUB_TOKEN\|GH_TOKEN\)[A-Z0-9_]*') 2>/dev/null; export no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost
exec env NEW_LOOK=on UMIYA_DATA_DIR=$B/cache APP_DISK_MEMO_DIR=$B/cache/memo UMIYA_SCREENER_URL=http://127.0.0.1:${FILES:-8821}/screener_prices.parquet UMIYA_RANKINGS_URL=http://127.0.0.1:${FILES:-8821}/rankings.parquet UMIYA_NSE_LONG_URL=http://127.0.0.1:${FILES:-8821} PYTHONDONTWRITEBYTECODE=1 $S/venv/bin/python -m streamlit run app.py --server.port $P --server.address 127.0.0.1 --server.headless true --server.fileWatcherType none --browser.gatherUsageStats false
