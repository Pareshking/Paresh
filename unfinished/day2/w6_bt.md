- S447 (owner, 10:05 IST), for NEW sentences only: "the paper portfolio" first, then "the portfolio"; all shares in order of strength "the ranking"; the reader's shares "your watchlist". Old words stay, another account changes them.

## Step 1, S434 items 1 to 4 (done 05:06 UTC)
- Commits d926cc04 (server, sheet), 79350433 (tests, record). To join: **79350433** (base 622bc18c).
- Server: src/engine/owntest/measures.py, own_test.py run_one: yours{st,sure,ix.st}, live{st,sure}, beside{all,before,since,spans,cash}. Sheet: one sentence, small picture with zero, table, 7 folds. Page: Sharpe ratio named with "no interest taken off" in #t-meas.
- Changed from state.md: today's rule is run with every test on the same prices and day, not taken from the page's file (two programs, two price days gave a gap that was none). Word "reshuffled pasts" instead of "replays" (that word is another thing on Portfolio).
- Tests: tests/test_s434_measures.py 15, tests/test_s434_page.py 21; 644 pass with all backtest/own-test files. tests/test_s415_backtest.py: only anchors of code changed, no sentence.
- Second method: press/w6_bt/second.py, 4 real tests, 1,208/1,210/548/1,208 figures, none differs.
- Pictures: press/w6_bt/final_{390,1440}_{light,dark}.png, folds open: final_open_*. 320/360: nothing runs out (wide.js).
- Seconds and kB: docs/archive/S434_OWN_TEST_STATISTICS.md.
