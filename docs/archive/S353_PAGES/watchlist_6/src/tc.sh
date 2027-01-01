#!/bin/sh
# the theme's own check on each page with what the three share: sh tc.sh
D=$(mktemp -d); cd "$(dirname "$0")"; cp theme.css theme_check.js $D; for p in watchlist data guide; do [ -f $p.js ] || continue; cat family.css $p.css > $D/$p.css; cp $p.body.html $D; cat family.js $p.js > $D/$p.js; node $D/theme_check.js $p; done; rm -rf $D
