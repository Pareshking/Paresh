# S434, what was still open: items 7, 5, 8, 9 (worktree w6_bt, branch b6/b-own-stats), 2 January, from 10:09 UTC
- Merged f2cf26ef first (account A's single sales), as told. A fast forward.

## READY b) the five best months: **958d2f9e**
- New fold "Would the lead be there without its five best months?", in every result (no press needed). Server: measures.few, measures.alone. Adds 1.3 kB (23.8 to 25.1 kB), no time that can be measured (0.98 and 0.95 s).
- What is usual stands beside it: the index by itself 13.1% a year, 9.3 without its five best; today's rule on it 14.1 and 11.2 points; in how many of 100 reshuffled pasts such a lead hangs on five months.
- Second way: press/w6_bt/second_b.py, 3 real tests, 216 figures, none differs. Tests: 5 in test_s434_measures.py, 3 in test_s434_page.py. 413 pass.

## READY c) the trades as a list and a file: **a3ab843b**
- Fold "Every purchase and its sale", right after "What did single sales make?". Server 0.1 s (0.6 s when another test came between), 124 kB for 1,903 purchases, kept packed in 48 kB. Ten rows first, then 40 more at a press; search by name; CSV (own_test_trades.csv).
- Second way: press/w6_bt/second_c.py reads the downloaded file: 1,817 of 1,873 results from the two closes of the price files (56 run over January 2010), 388 of 388 on the 750, none differs; its sums by pandas are those of the single sales (48 of 100, +59.7%, -13.8%, 4.07, 184 and 89 days).
- Mended in account A's fold "single": days stood as "157.500001" for today's rule; its tables of the best and worst ran 12 px out of the sheet at 360.
- NOT built, as told ("only the list and the file"): a count by reason ("why sold") and "did selling help" (results.by_rule is there). The reason stands with each trade and in the file.

## d) cash and sectors over time (item 8)
- Price files: press/w6_bt/files now points at audit2/files_new; site from press/w6_bt/site_new.sh (8821). Today's rule there: 1,447 sales, 48 of 100, +50.7%, −13.7%, as data/backtest_page.json.
- Found and mended: the cash of a test was the average of the reviews. Rules that sell between two reviews had more in cash than the page said (stop 8%: 2.3 said, 8.2 true; trail 15%: 3.0 said, 11.2 true), so
  "today's rule with as much in cash" was too low for them. Now every close counts: one figure for the note, the swings, the comparison and the new fold. Today's rule 2.2 -> 1.8.
- Seconds: at hand when the fold is opened (0.00 s), 0.4 s when another test came between; first answer +0.07 s a run. 8.6 kB, packed 3.0 kB.
- Second way: second_d.py: 8,049 figures in four tests, 0 differ; 331 month ends of today's rule against the lists of the page's file: equal to 0.001 points.
- Pictures: 360, 390, 1440, light and dark (press/w6_bt/pics/d1 to d4): nothing wide, no faults.
- Left out: the index by sector over the years (not on file; said in the fold). No overlay of today's rule in the strips: too crowded at 390 px, its averages stand in each strip's line.

READY d) 112b756f, with fa7de81f merged: 06de8543. Page tests 429 passed, ruff ok.
e) other buying days: built, 02cf8ce6 (30 s first, 14 s after; 0.4 kB). See w6_bt7.md. READY 02cf8ce6
