#!/bin/bash
# appup.sh NAME DATAPORT "UTC clock": the app of a day on 8657 with the code of s401-days; its process id in x/app.pid
B=/tmp/claude-0/s/737984279691/scratchpad/b19
for P in $(pgrep -f "server.port 8657"); do case $(readlink /proc/$P/cwd) in $B/x/*) kill $P; for i in $(seq 20); do kill -0 $P 2>/dev/null || break; sleep .5; done;; *) echo "8657 is not mine"; exit 1;; esac; done
for f in src static scripts; do cp -a $B/days/$f/. $B/x/$1/$f/; done; cp -a $B/days/app.py $B/x/$1/app.py
export NEW_LOOK=on
setsid nohup $B/rin.sh $1 $2 "$3" streamlit run app.py --server.port 8657 --server.headless true --server.fileWatcherType none --browser.gatherUsageStats false > $B/x/app_$1.log 2>&1 &
echo $! > $B/x/app.pid
for i in $(seq 40); do sleep 1; [ "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8657/_stcore/health)" = 200 ] && break; done; echo "up $(cat $B/x/app.pid)"
