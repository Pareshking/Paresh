cd /tmp/claude-0/s/737984279691/scratchpad/b19
until grep -q DONE x/dump_j28b.txt 2>/dev/null; do sleep 4; done
./appup.sh j29 8774 "2027-01-29 15:30:00"
./dumpall.sh j29 2027-01-29T15:30:00Z dashboard actions portfolio market screener indices sectors watchlist data guide "stock?stock=SAILIFE" "dashboard?list=nifty1000" "actions?list=small" "portfolio?list=small"
./dumpall.sh j29s 2027-01-30T10:00:00Z dashboard actions portfolio
bash checkday.sh j29 dashboard actions portfolio market screener indices sectors watchlist data guide "stock?stock=SAILIFE"
