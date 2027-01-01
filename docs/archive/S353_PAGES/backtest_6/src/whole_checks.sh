#!/bin/bash
# every check of the page and of both parts on ../backtest_whole.html, one browser at a time (about a quarter of an hour): bash whole_checks.sh > ../tmp/whole.log
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g) PYTHONDONTWRITEBYTECODE=1; . ../../../../venv/bin/activate; W=$PWD/../backtest_whole.html; SP=$PWD/../../../..
echo EXPECT; node ../../parts_s386/check.js "$W"; PAGE=$W node ../../parts_s386/contrast.js | tail -5
echo LOOK; for w in 320 390 768 1280; do PAGE=backtest_whole.html node look.js $w; PAGE=backtest_whole.html node look.js $w old; done
echo LOOKS; for w in 390 1280; do PAGE=backtest_whole.html node looks.js $w | tail -3; done
echo STILL; node still.js "$W" 390,1280 | tail -3; echo HOLES; node holes.js "$W" 390,1280 | tail -3; echo HOLD; PAGE=backtest_whole.html node hold.js | tail -4
echo THEME; node theme_check.js backtest | tail -2
echo JUMP; (cd $SP/jump && node jump_page.js $W 390,1280); echo PRESS; (cd $SP && node anchor/press.js 390 $W; node anchor/press.js 1280 $W)
echo CONTRAST; bash ../../mend_c/ct.sh "$W" "390 1280" "light dark" jan; bash ../../mend_c/ct.sh "$W" "390" "light" old
echo OWN; bash ../../parts_s385/all.sh ../parts_s386/page.html
echo DONE
