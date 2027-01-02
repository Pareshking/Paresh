#!/bin/bash
# all.sh: every page at both widths, three at a time
cd /tmp/claude-0/s/023438141657/scratchpad/press; export no_proxy=127.0.0.1
printf '%s\n' "backtest 390" "backtest 1440" "screener 390" "dashboard 390" "screener 1440" "dashboard 1440" "stock?stock=ITC 390" "market 390" "stock?stock=ITC 1440" "market 1440" "portfolio 390" "watchlist 390" "portfolio 1440" "watchlist 1440" "actions 390" "sectors 390" "actions 1440" "sectors 1440" "indices 390" "data 390" "indices 1440" "data 1440" "guide 1440" | xargs -P 3 -L 1 timeout 1500 node press.js
echo ALL DONE
