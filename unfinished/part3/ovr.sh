# ovr.sh page [days...]: overlaps of a page with the code of wm0 on the past days' figures, 1440 and 390
S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/past; pg=$1; shift; export Q="$(cat ov.txt)"
for d in ${*:-2024-06-04 2025-04-07 2026-02-01 2026-03-23 2026-04-08 2026-11-08}; do export MADE=$S/past/$d/static; for w in 1440 390; do timeout 60 node render.js $pg out_$d/$pg.json tm $w 2>&1 | grep "^Q:\|FAULT" | cut -c1-900 | sed "s/^/$d $w /" & done; wait; done
