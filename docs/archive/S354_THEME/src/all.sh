#!/bin/bash
# every check on the page as built; three at a time, one file of results each
cd "$(dirname "$0")"; o=$(mktemp -d); sha256sum ../dashboard.html
run(){ n=$1; shift; "$@" > "$o/$n" 2>&1; echo "exit $?" >> "$o/$n"; }; export -f run; export o
J=$PWD/jump.js; [ -f "$J" ] || J=/tmp/claude-0/s/737984279691/scratchpad/jump/jump.js; T=$(dirname "$J"); P=$PWD/../dashboard.html
{ echo "check node check.js"; echo "days node days.js"; echo "gap node gap.js"; echo "cover node cover.js"; echo "narrow node narrow.js"
  echo "jump node $J $P 320,360,390,412,430"; echo "tone node $T/tone.js $P $o/pictures"; echo "bar node $T/bar.js $P"
  for w in 320 360 390 412 430 768 1440; do echo "full$w node full.js $w"; done; echo "interact timeout 500 node interact.js"; echo "spoil node spoil.js"; } |
  xargs -P 3 -I{} bash -c 'run {}'
for f in check days gap cover narrow jump tone bar full320 full360 full390 full412 full430 full768 full1440 interact spoil; do echo "== $f"; grep -v "^ok\|^  \|^caught\|^\]" "$o/$f" | tail -14 | cut -c1-260; done
sha256sum ../dashboard.html
