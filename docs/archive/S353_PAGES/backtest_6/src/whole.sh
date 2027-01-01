#!/bin/bash
# the page with both approved parts in it: ../backtest.html, then "What to expect" (parts_s386), then "Your own test" (parts_s385) -> ../backtest_whole.html
cd "$(dirname "$0")" && node build.js && node ../../parts_s386/build.js && node ../../parts_s385/build.js "$PWD/../../parts_s386/page.html" "$PWD/../backtest_whole.html" && node -e "const fs=require('fs'),f='../backtest_whole.html';fs.writeFileSync(f,require('./links.js').real(fs.readFileSync(f,'utf8')))"
