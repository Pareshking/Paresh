# bash check_all.sh : every check of this page, one browser at a time; logs in ../tmp/k_*.log, the end in ../tmp/k_done
cd "$(dirname "$0")"; export NODE_PATH=${NODE_PATH:-$(npm root -g)}; P=$(cd .. && pwd)/portfolio.html; T=../tmp; J=../../../..; PY=$J/venv/bin/python; rm -f $T/k_*
$PY check_experts.py spoil > $T/k_experts.log 2>&1
node check_figures.js > $T/k_figures.log 2>&1
node spoil.js > $T/k_spoil.log 2>&1
node check_days.js > $T/k_days.log 2>&1
node spoil_days.js > $T/k_spoildays.log 2>&1
for w in 320,360 390,430 768,1024 1280,1440; do node check_pages.js $w; done > $T/k_pages.log 2>&1
node check_touch.js > $T/k_touch.log 2>&1
node check_far.js > $T/k_far.log 2>&1
node other_data.js > $T/k_other.log 2>&1
node theme_check.js portfolio > $T/k_theme.log 2>&1
(cd $J/jump; for q in "" "?list=small&z=1" "?list=n1000&z=1" "?day=past&z=1"; do echo "$q"; node jump_page.js "$P$q" 320,390,1280; done) > $T/k_jump.log 2>&1
(cd $J/anchor; for q in "" "?list=small" "?list=n1000"; do node press.js 390 "$P$q"; done) > $T/k_press.log 2>&1
(cd $J/studio/s371/round; node theme_back.js "$P"; node theme_touch.js "$P") > $T/k_themes.log 2>&1
echo done > $T/k_done
