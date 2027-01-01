#!/bin/bash
# day.sh DAY PORT [part...]: the site as it stood on the evening of DAY (S423). Parts, in order, all when none is named:
#   cut    the code and the data, cut at DAY (cutday.py), and the two builders that count from the exchange's rows
#   night  the night's writers with the clock at 02:00 of the next day
#   figs   the figures of the eleven pages and three stock pages -> out_DAY/*.json
#   check  later days in the figures (later.py), the second count (count2.py) beside the Market page (check3.py), the store beside the long file
#          (storecheck.py), shares on the basis of a later split (lastclose.py), how many pages say 'a large move' (large.py)
#   site   the site on PORT with that clock     stop: both off     drop: also deletes the copy and its cache (the figures stay)
# The day's published files are served on FILES (8669 when not given). On 1 January 2027 the ports 8661 to 8667 were held by another helper's servers:
# the script stops when the server that answers is not its own (serve/day.txt), because the night would then read another day's prices. Nothing is asked of any outside host: every proxy is a closed port. Logs in out_DAY/.
set -u
S=/tmp/claude-0/s/023438141657/scratchpad; P=$S/past; PY=$S/venv/bin/python
DAY=$1; PORT=$2; shift 2; PARTS=${*:-cut night figs check site}; C=$P/$DAY; O=$P/out_$DAY; K=$P/cache_$DAY; mkdir -p $O $P/tmp/$DAY
NEXT=$(date -d "$DAY + 1 day" +%F); CLOCK="$NEXT ${HOUR:-02:00:00}"
unset $(env | grep -o '^\(AWS_\|R2_\|GITHUB_TOKEN\|GH_TOKEN\)[A-Z0-9_]*') 2>/dev/null
export TZ=Asia/Kolkata TMPDIR=$P/tmp/$DAY PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 NO_FAKE_STAT=1 INDICES_LOCAL_MAX_AGE_S=100000000 APP_PACK_OFF=1
export https_proxy=http://127.0.0.1:9 http_proxy=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost
FILES=${FILES:-8669}; U=http://127.0.0.1:$FILES; export NEW_LOOK=on PYTHONPATH=. UMIYA_DATA_DIR=$K APP_DISK_MEMO_DIR=$K/memo UMIYA_SCREENER_URL=$U/screener_prices.parquet UMIYA_RANKINGS_URL=$U/rankings.parquet UMIYA_NSE_LONG_URL=$U
fake() { nice -n 5 faketime "$CLOCK" "$@"; }
took() { echo "== $1: $((SECONDS-T)) s, rc $2" | tee -a $O/times.log; T=$SECONDS; }
# only what this script started: the pid it wrote down, and that process's own children (faketime stays as the parent of the server it starts)
off() { [ -f $O/$1.pid ] || return 0; local p=$(cat $O/$1.pid) c; c=$(ps -o pid= --ppid $p 2>/dev/null); kill $c $p 2>/dev/null; rm -f $O/$1.pid
  for i in $(seq 20); do ps -p $(echo $p $c | tr ' ' ,) > /dev/null 2>&1 || return 0; sleep .5; done; }
files_on() {
  [ "$(curl -s --noproxy '*' $U/day.txt)" = "$DAY" ] && return
  curl -s -o /dev/null --noproxy '*' $U/ && { echo "STOP: port $FILES is held by another server"; exit 1; }
  echo "$DAY" > $C/serve/day.txt; setsid $PY -I -m http.server $FILES --bind 127.0.0.1 --directory $C/serve > /dev/null 2>&1 & echo $! > $O/files.pid
  for i in $(seq 20); do sleep .5; [ "$(curl -s --noproxy '*' $U/day.txt)" = "$DAY" ] && return; done; echo "STOP: the files of $DAY are not served on $FILES"; exit 1; }
# what the pages have worked out is kept in a folder of this day alone (src/core/disk_memo.py), never in /tmp/app_disk_memo, which other servers share
case "$APP_DISK_MEMO_DIR" in $P/cache_$DAY/*) ;; *) echo "STOP: the memo folder is not this day's own"; exit 1;; esac
T=$SECONDS
for part in $PARTS; do case $part in
cut) off site; off files; rm -rf $K; : > $O/times.log
  nice -n 5 $PY $P/cutday.py $DAY $C > $O/cut.log 2>&1; rc=$?; took cut $rc; [ $rc = 0 ] || { tail -5 $O/cut.log; exit 1; }
  cd $C; fake $PY -c "import sys; sys.path.insert(0, '.'); import scripts.build_closes_beside as b; b.LEAST['lately'] = 200; sys.exit(b.main(['--pack', 'pack.parquet', '--long', 'serve/nse_long_close.parquet', '--early', 'serve/nse_early_close.parquet']))" > $O/builders.log 2>&1; took "closes beside" $?
  fake $PY scripts/build_price_limits.py --pack pack.parquet --long serve/nse_long_close.parquet --no-fetch >> $O/builders.log 2>&1; took "price limits" $?
  rm -f $C/pack.parquet;;
night) files_on; cd $C; rm -rf $K $O/stocks.txt; mkdir -p $K
  fake $PY - > $O/night.log 2>&1 <<PYEND
import sys; sys.path.insert(0, '.')
from pathlib import Path
import scripts.rehearse_january as r
steps = r.night_steps; r.night_steps = lambda m, ref=None: steps(m, None)      # the Backtest's file is left as it is
sys.exit(r.night(Path('$C'), Path('$K'), '$U'))
PYEND
  took night $?; find $C/data $C/serve $K -type f -exec touch -h -d "$DAY 23:30" {} +        # the Data page shows when a file was written
  cp $K/night_*.log $O/ 2>/dev/null; grep FAILED $O/night.log;;
figs) files_on; cd $C; rm -f $O/*.json; [ -f $O/stocks.txt ] || fake $PY $P/three.py $C $K $DAY > $O/stocks.txt; cat $O/stocks.txt
  fake $PY $S/join/figs.py . $O screener guide market dashboard data sectors portfolio actions watchlist indices $(awk '{print "stock:"$1}' $O/stocks.txt) > $O/figs.log 2>&1; took figures $?; cut -c1-300 $O/figs.log;;
check) cd $C; for x in later count2 check3 storecheck lastclose large; do [ -f $P/$x.py ] && { nice $PY $P/$x.py $DAY > $O/$x.txt 2>&1; echo "$x: $(tail -1 $O/$x.txt | cut -c1-300)"; }; done; took checks 0;;
site) files_on; off site; curl -s -o /dev/null --noproxy '*' http://127.0.0.1:$PORT/ && { echo "STOP: port $PORT is held by another server"; exit 1; }; cd $C; TZ=Asia/Kolkata setsid faketime "$CLOCK" $PY -m streamlit run app.py --server.port $PORT --server.address 127.0.0.1 --server.headless true --server.fileWatcherType none --browser.gatherUsageStats false > $O/site.log 2>&1 & echo $! > $O/site.pid
  for i in $(seq 90); do [ "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:$PORT/_stcore/health)" = 200 ] && break; sleep 1; done; took "site up" 0;;
stop) off site; off files;;
drop) off site; off files; rm -rf $C $K $P/tmp/$DAY;;
esac; done
du -sh $C $K $O 2>/dev/null | tee -a $O/times.log
