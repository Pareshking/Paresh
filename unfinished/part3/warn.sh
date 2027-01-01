#!/bin/bash
# warn.sh DAY PORT PAGE...: what a page's own guard says when a picture is not drawn
S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/audit2; d=$1; p=$2; shift 2; export TMPDIR=$S/past/tmp/$d NODE_PATH=$(npm root -g); unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
for a in "$@"; do echo "-- $a"; nice node $S/past/look.js http://127.0.0.1:$p "/$a" w=1440 now="$(date -d "$d + 1 day" +%F)T08:00:00+05:30" js=$S/past/warn.js | grep -v "404\|^errors\|^]"; done
