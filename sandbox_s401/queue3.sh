cd /tmp/claude-0/s/737984279691/scratchpad/b19
until grep -q DONE x/dump_j29s.txt 2>/dev/null; do sleep 4; done
until grep -q DONE x/check_j29.txt 2>/dev/null; do sleep 4; done
mkdir -p x/memo_j4x; ./appup.sh j4x 8772 "2027-01-04 15:40:00"
W=1280 ./dumpall.sh j4x 2027-01-04T15:40:00Z dashboard actions portfolio market indices screener sectors guide
./appup.sh c26 8777 "2027-02-26 15:30:00"
./dumpall.sh c26 2027-02-26T15:30:00Z dashboard actions portfolio market screener sectors guide watchlist data indices "stock?stock=SAILIFE"
