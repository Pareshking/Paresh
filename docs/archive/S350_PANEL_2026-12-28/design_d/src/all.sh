#!/bin/bash
# every check on the page as built; the widths side by side
cd "$(dirname "$0")"; sha256sum ../dashboard.html
node check.js | grep -v "^ \|^\]"; node days.js; node gap.js
node cover.js & node narrow.js & node /tmp/claude-0/s/737984279691/scratchpad/jump/jump.js "$PWD/../dashboard.html" 320,360,390,412,430 | tail -3 & wait
for w in 320 360 390 412; do node full.js $w & done; wait
for w in 430 768 1440; do node full.js $w & done; wait
timeout 500 node interact.js | grep -v "^ok\|^  "
node spoil.js | grep -v "^caught"; sha256sum ../dashboard.html
