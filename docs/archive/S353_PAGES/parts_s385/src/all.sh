#!/bin/bash
# every check of this piece, one browser at a time: bash all.sh (about eight minutes)
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g); P=$PWD/own_backtest.html
node build.js; node tmp/th/theme_check.js own
for w in 390 1280; do node check_settings.js - $w; node check_hands.js $w; done
for w in 390 1280; do node check_inside.js $w; done
for r in "0 45" "45 90" "90 130" "130 165" sets; do node check_figures.js - $r; done
for w in 320 360 390 768 1024 1280; do node check_look.js $w; done | grep -v "^  line"; for w in 390 1280; do node check_look.js $w dark; done | grep -v "^  line"
node spoil.js; cd ../../../jump && node jump_page.js $P 390,1280; cd .. && node anchor/press.js 390 $P; node anchor/press.js 1280 $P
