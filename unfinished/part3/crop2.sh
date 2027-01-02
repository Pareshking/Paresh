# crop2.sh page day el width name
S=/tmp/claude-0/s/023438141657/scratchpad; cd $S/past; MADE=$S/past/$2/static EL="$3" timeout 50 node render.js $1 out_$2/$1.json tm $4 - $5 2>&1 | grep -v "^faults\|^Q" | head -3
