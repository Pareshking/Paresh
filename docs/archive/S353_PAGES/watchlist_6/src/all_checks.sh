#!/bin/sh
# sh all_checks.sh [a|b] : every check on the three finished pages, one after another (about fifteen minutes; a and b are the halves, for two at once); needs the venv python for the figures
cd "$(dirname "$0")"; P=$(cd ..; pwd); X=/tmp/claude-0/s/737984279691/scratchpad
if [ "$1" != b ]; then
echo "== theme"; sh tc.sh
echo "== figures"; python check_figures.py | tail -4; python check_figures.py --series | tail -4; python check_figures.py --young | tail -4; python check_figures.py --spoil | tail -16 | cut -c1-120
echo "== dividends of every share"; timeout 110 python check_paid.py
echo "== width and words"; for p in watchlist data guide; do for w in 320,360 390,430 768,1024 1200,1280,1440; do timeout 110 node check_layout.js $p $w | tail -3 | sed "s/^/$w /"; done; done
fi
if [ "$1" != a ]; then
echo "== putting in a list, and every share opened"; for w in 320 390 1280; do timeout 90 node check_list.js $w | tail -4; done; for w in 390 1280; do timeout 110 node check_every.js $w | tail -4; timeout 118 node check_every.js $w others | tail -4; done
echo "== lists as brokers give them; a share without a place, the same words on two pages"; timeout 110 node check_paste.js | tail -16; for w in 390 1280; do timeout 110 node check_groups.js $w | tail -4; done; echo "four faults left: $(grep -il "four faults" ../watchlist/watchlist.html ../data/data.html ../guide/guide.html | wc -l)"
echo "== opened and shut, said once"; timeout 110 node check_open.js | tail -8
echo "== the eleven searches, and more"; timeout 90 node check_search.js | tail -4
echo "== every share looked up on Data and Guide"; for w in 390 1280; do timeout 110 node check_any_share.js data '#c-cliff' $w | cut -c1-300; timeout 110 node check_any_share.js guide '#c-sum' $w | cut -c1-300; done
echo "== changed data"; node check_changed.js | tail -12
echo "== links"; for w in 390 1280; do timeout 110 node check_links.js $w; done
echo "== touch and keys"; for p in watchlist data guide; do for w in 390 1280; do timeout 90 node check_touch.js $p $w | tail -4; done; done
echo "== jump and press"; for p in watchlist data guide; do (cd $X/jump; timeout 110 node jump_page.js $P/$p/$p.html 320,390,1280 | tail -1; for w in 390 1280; do timeout 60 node ../anchor/press.js $w $P/$p/$p.html | tail -1; done); done
echo "== beside the Dashboard"; for p in watchlist data guide; do (cd $X/drift; timeout 90 node one.js $P/$p/$p.html | sed "s/^this page/$p/" ); done | sort -u
fi
echo done
