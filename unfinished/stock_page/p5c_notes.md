# p5c, branch b5/s1 (Python part of the stock page's faults)
Scratch: S/s1_work (env.sh, g.py = ground of this copy, t5.py = group 5 old against new, count.py = all groups before and after from pstk_work/out and s1_work/out, lost.py = missing files in s1_work/trial, old.sh = the tests against the old code), cache S/s1_cache.
## Committed: groups 5, 6, 7, 9, 11, 12, missing files, small ones; each test fails on the old code (old.sh)
5: about 193 quarters of 119 shares moved; some keep another sign than the crores, as filed (owners and group went two ways)
6: AJMERA only. Joins: clean with claude/b-stock-page; with origin/claude/a-filings only figures/stock.py clashes (quarters_of, 2 places): in its `without` use
   price_to_profit.business_a_share(eps, net, x, over[i]) for `eps * x / net`, and keep my line `over = ...` above the loop.
page.js gets: W.sec1 null, W.codes[1] null, DATA.sec [null x4], W.sector "the middle share of its sector" where no sector is given.
## Paused 1 Jan (limit). HEAD 8665af44, nothing uncommitted
All pages made twice; counts before -> now: 5: 8 -> 0 quarters (years 13 -> 3: GMRAIRPORT, SUNDROP, PINELABS); 6: 1 -> 0; 7: 4 -> 0; 9: 253 -> 0 and 12 -> 0; 11: 458 -> 0; 12: 22 -> 1 (ORISSAMINE, true: a late filer)
pytest s388 + s4*: 503 passed, 1 skipped. Missing files, second trial (lost2.log): screener and stock ok without equity_l.csv and without actions.parquet.
## Next
1. ONE OLDER TEST FAILS: tests/test_s359_words.py::test_the_years_of_the_picture_begin_after_a_part_left_and_the_lenders_part_is_not_asked_of_every_trade
   AttributeError at src/newlook/figures/stock.py:441 (found by running the other tests that read my files: 158 passed, 1 failed). Cause not looked into; most likely its made-up share lacks a field I read. Full CI would be red until mended.
2. old.sh once more (the later tests against the old code: not yet run)   3. merge-tree with a-filings again   4. the final report (500 words)
