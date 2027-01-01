# bash check_all.sh : every check of this page, one browser at a time; logs in ../tmp/k_*.log, the end in ../tmp/k_done
cd "$(dirname "$0")"; export NODE_PATH=${NODE_PATH:-$(npm root -g)}; P=$(cd .. && pwd)/actions.html; T=../tmp; J=../../../..; PY=$J/venv/bin/python; rm -f $T/k_*
$PY check_experts.py spoil > $T/k_experts.log 2>&1
node check_figures.js > $T/k_figures.log 2>&1
node spoil.js > $T/k_spoil.log 2>&1
node what_if.js > $T/k_whatif.log 2>&1
for w in 320,360 390,430 768,1024 1200,1280,1440; do node check_width.js "$P" $w; done > $T/k_width.log 2>&1
node check_touch.js > $T/k_touch.log 2>&1
node theme_check.js actions > $T/k_theme.log 2>&1
(cd $J/jump; for q in "" "?day=one&z=1" "?day=check&z=1" "?day=after&z=1" "?day=own&z=1" "?list=n1000&z=1" "?list=small&z=1"; do echo "$q"; node jump_page.js "$P$q" 320,390,1280; done) > $T/k_jump.log 2>&1
(cd $J/anchor; for q in "" "?day=one" "?day=check" "?list=n1000" "?list=small"; do node press.js 390 "$P$q"; done) > $T/k_press.log 2>&1
(cd $J/studio/s371/round; node theme_back.js "$P"; node theme_touch.js "$P") > $T/k_themes.log 2>&1
echo done > $T/k_done
