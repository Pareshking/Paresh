cd /tmp/claude-0/s/023438141657/scratchpad/oldp; x=$1
ST="?stock=BOSCHLTD ?stock=CHOICEIN ?stock=SBCL ?stock=VGL ?stock=BNAGROCHEM ?stock=ASMS ?stock=BONLON ?stock=CAMLINFINE ?stock=PRAXIS ?stock=STYLAMIND ?stock=GUJENERGY ?stock=HEGAM ?stock=HEGRAPHITE ?stock=TMPV ?stock=CCAVENUE ?stock=ACUTAAS ?stock=RELIANCE ?stock=ITC ?stock=ZETWERK ?stock=TRIVENIPT ?stock=JAIBALAJI ?stock=TECHM ?stock=KAPSTON ?stock=NOSUCH"
node cap.mjs $x 1400 light $ST > st$x.txt 2>&1
node cap.mjs $x 390 light dashboard actions screener portfolio market indices sectors watchlist configuration data guide "?stock=BOSCHLTD" > ph$x.txt 2>&1
node cap.mjs $x 1400 dark dashboard portfolio market indices sectors "?stock=ITC" > dk$x.txt 2>&1
