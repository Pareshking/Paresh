# S434 state, 2 January 2027, about 09:00 IST (stopped for the limit)

Only reading so far. NOTHING is built, counted or committed: branch own_stats is unchanged at 8741ba02, its tree is clean.
Research sources opened so far: none (WebSearch and WebFetch are loaded, not used). parity.md: not written yet; the facts for it are below.

## Third position of the page's switch: no for the whole page, yes for its structure
- 88 sentences with figures in say() of page.js: 53 `put` follow the switch, 35 `only` are hidden for the old rule already (trades, orders, costs, "did selling help", list on a date).
- "1999" stands 37 times in lines 1-477, beside "Nifty 500", "place 90" (4); wrong for another list or other dates. All pictures share one axis of weeks (D.w, T0, T1).
- SOLD, D.buys, D.groups, D.sell, D.lists are fixed when the page loads, not per set.
- My estimate: about a day for the page, a morning for folds. The data blocks are the same, so the page stays possible later.
- So: server returns counts.facts-like blocks; theFall, theYears, theMonths, theRoll, theLead, theCal, marks() get a data argument and a host; drawn in folds of the Result sheet. tf() marks the held day of the page: in the sheet use frame().

## Decisions
- Counting on the server, in a new module in src/engine/owntest/. In the full case the live rule's months come from data/backtest_page.json own.sets[0].me (330 months, start 100); for other dates run_one runs the live rules anew ("live").
- Paired monthly log gaps; counts.pieces(): blocks of 12 months, wrapped round, fixed seed. Before 2010 and since apart. Same definition as counts.Verdicts (90 / 10 of 100).
- A single run gets no "Better, on paper": that verdict needs five buying days and double costs. Say how often it was ahead, and call 11 to 89 a coin toss or not clear.
- Sharpe: named in page.js line 364 (#t-meas) and in the result, no interest taken off, no +- beside each (approved 30 December: backtest_5_table.md, row 22); the paired difference instead. data/fear_bonds_cash.csv has overnight money only since 23 June 2016: not fit for 1999. Fixed 6.5% (config.RISK_FREE_RATE) only as a second figure, called an assumption.
- Gone for good, not to be brought back: "right 51%", "every 3-year period made money", the +- in the table of measures, the column from 2012.
- Trades on demand (a new `do` in own_test.answer), kept packed: bench keeps 40 results of about 15 KB; 1,467 trades must not ride with each. CSV made in the browser.
- "Older answer": only the tab's sessionStorage (TAB) can hold an answer without the new block; saved tests keep rules and run again. Guard on the block being there.
- Costs: each review has `cost` and `turnover` (Account.reviews), so the cost at which a lead ends can be worked out from one run; check it against real runs at 0.6 and 1.0%.
- Sectors over time: run(books=True) keeps the parts after every fill; Panel has the sectors.

## Parity facts
Old page for any settings: S353_PAGES/backtest_1_inventory.md items 18-66. Default run only there: 36-39 (costs, reset, tax) and 59-60 (other days).
New page for today's rule: all in page.js lines 218-475, page.html has the order.
Own result now: rowsOf() (a year, after tax, deepest fall, 1 lakh, years ahead, sold a year), after() (shares held, days, won, waits), growth line, luck(), own odds only for a tested single change or a ready set.
results.own_run already counts and short() drops: years, by rule why sold, after_a_sale, middle result, bought/sold, trades.

## Next steps, in this order
1. parity.md. 2. The computing layer and tests/test_s434_*.py in the coordinator's order (Sharpe and rolling; how sure; falls; years and months; trades; costs; worst month and best five; cash and sectors; other days). 3. Drawing in the same order. 4. Sources and docs/archive/S434_OWN_TEST_STATISTICS.md.
First command: find the price files for a local run: look at scratchpad/s426/bt_files and s415 (BACKTEST_PAGE_FILES); measure the seconds of one run. Site: s426/app_t.sh 8620 <worktree>, needs the file server on 8600. Load was 15 on 4 CPUs at 08:50 IST.
