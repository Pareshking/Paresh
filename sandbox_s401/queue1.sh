cd /tmp/claude-0/s/737984279691/scratchpad/b19
until grep -q DONE x/check_j1s.txt; do sleep 5; done
P=8659 ./dumpall.sh bts 2027-01-02T13:00:00Z backtest
. ./denv.sh; (cd x/bt && timeout 300 node scripts/newlook_check.mjs http://127.0.0.1:8659 backtest 2>&1 | tail -6) > x/check_bt.txt; echo DONE >> x/check_bt.txt
for p in $(pgrep -f "server.port 8659"); do case $(readlink /proc/$p/cwd) in $X/*) kill $p;; esac; done
# late prices: Friday's prices on Monday night, Tuesday 08:30 and Tuesday 10:00
./dumpall.sh j1m 2027-01-04T18:29:00Z sectors watchlist data guide
./dumpall.sh j1t 2027-01-05T04:30:00Z dashboard actions portfolio market screener indices sectors data watchlist
./appup.sh j28 8773 "2027-01-28 15:30:00"
./dumpall.sh j28 2027-01-28T15:30:00Z dashboard actions portfolio market screener indices sectors watchlist data guide "stock?stock=SAILIFE" "stock?stock=ITC" "dashboard?list=nifty1000" "actions?list=small" "portfolio?list=small"
./dumpall.sh j28b 2027-01-29T05:30:00Z dashboard actions portfolio watchlist data "stock?stock=SAILIFE"
