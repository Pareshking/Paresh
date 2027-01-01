# p5c, branch b5/s1 (Python part of the stock page's faults)
Scratch: S/s1_work (env.sh, g.py = ground of this copy, t5.py = group 5 old against new, count.py = all groups before and after from pstk_work/out and s1_work/out, lost.py = missing files in s1_work/trial, old.sh = the tests against the old code), cache S/s1_cache.
## Committed: groups 5, 6, 7, 9, 11, 12, missing files, small ones; each test fails on the old code (old.sh)
5: about 193 quarters of 119 shares moved; some keep another sign than the crores, as filed (owners and group went two ways)
6: AJMERA only. Joins: clean with claude/b-stock-page; with origin/claude/a-filings only figures/stock.py clashes (quarters_of, 2 places): in its `without` use
   price_to_profit.business_a_share(eps, net, x, over[i]) for `eps * x / net`, and keep my line `over = ...` above the loop.
page.js gets: W.sec1 null, W.codes[1] null, DATA.sec [null x4], W.sector "the middle share of its sector" where no sector is given.
## Next
1. s1_work/make.py 0 2 and 1 2 (all pages; restartable) -> count.py   2. lost.py   3. pytest s388 s4* -n 2   4. report
