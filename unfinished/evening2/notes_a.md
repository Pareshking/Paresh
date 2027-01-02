# Notes, helper A: figures of Dashboard, Actions, Portfolio for the Nifty 500 (branch b6/n5a, worktree w6_n5a; not pushed)

## Done
- bf.record_from(y): first month of this site's record of a list ("2026-10" Total Market, "2027-02" the 500). Hangs on ONE word: extra_universe.RECORDED_FROM["500"]. "2027-01" there makes January recorded everywhere (ledger, start, line).
- bf.live_start: while that month is ahead, the list is measured over its whole curve from its first purchase (1 Jan 2026: +24.6%, Nifty 500 -1.2%). From the first evening of February it measures from the close of 29 January, as the Total Market does from 30 September. TO DECIDE before 1 Feb: is that jump wanted? (one line in live_start)
- Portfolio: F.record_from, F.young.nifty_500.record_from, .years (2026: 25.2 / -1.1 / 26.4); side: its start is not moved by the 500 (still 2 Nov), its row counts 12 finished months (those its own result covers).
- Dashboard: no "odd month" for months never recorded; `was` empty for the 500 (its own index is the recorded one).
- Actions: nothing but the start was needed (at_limit counts 192 trades, 4 at a limit).
- Compared as JSON with w6_join: three other lists the same to the last digit (only new keys, new names, one row in side.rows).
- Months equal months_2026.csv to its two decimals; January's 20 shares equal january_2027.json.

## For the drawing (static/newlook/pages/*)
Dashboard page.js: 61-62 LISTS; 76 goneFrom ok; 133 (which index is meant: `L.ix`, own sentence for the 500: its index is the Nifty 500, its start is its first purchase); 143 "too short to judge", "never tested on past prices" is NOT true of the 500 (12 months calculated); 260 know/twins only n1000; 450, 448, 253 "in the Total Market portfolio" stay true; 626 sizes: no 250-micro share is possible; 660 ways: the market there is the Nifty Total Market for every list; 928 address words. page.html radio.
Actions page.js: 36 LISTS; 80 goneFrom ok; 273 PLACE has no nifty_500 (never needed: every one of the 500 is in the 750); page.html radio.
Portfolio page.js: 5 and 160, 224 name the two others by hand ("Two others are here", young('small')+young('n1000')); 93 YK/YN; 105 "The two others stand"; 111-112 facts/note; 121 `oldrule` talks of the Nifty 1000's index for every list but small: wrong for the 500; "Nothing before that: only the Total Market has worked-out months" wrong for the 500: here the one line with y.record_from ("This site's record begins in February 2027; earlier months were calculated from past prices."); card "Live ... since it was first bought"; 150 OWN needs n500 (Nifty 500); 151,158 titles; 242 "And the other two paper portfolios?" + name table lacks nifty_500 (prints undefined); 357-361 KS, kinds; 681 SN table. y.recorded is [] and y.months holds 12 "worked out" + running: 13 columns in c-n500.

## Tests
tests/test_s446_pages_a.py new, tests/test_s388_portfolio.py mended. Of s388/s4xx: 1927 pass, 5 fail, and the same 5 fail on 230adfcf (n500/base_wt, a worktree of mine):
test_s388_small_pages::test_the_plan_of_a_paper_list... (counts 2 lists, now 3); test_s427_a_pull_with_readers::test_a_list_that_cannot_be_read_is_tried_once_more x3 (counts one more list read);
test_s440_ahead::test_the_record_files_are_looked_at_and_not_opened (systems.RECORD names track_record_500.json, which does not exist yet, so its state is None).
Not seen: the pages drawn in a browser; February (only with made-up prices in the tests). CHANGELOG/TODO not written.
Figures: n500/a_base (before), a_3 (after); made by n500/figs_a.sh WORKTREE OUT CACHE page... (file server on 8831, stopped).
