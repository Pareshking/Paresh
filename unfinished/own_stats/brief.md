# S434: a reader's own test gets its statistics (for account B, from 09:50 IST, 2 January 2027)

**The user's words, 2 January, 08:50 to 08:58 IST,** looking at the Result of "Your own test" on a phone:
"What's benefits if we don't have required Statistical analysis of custom Backtest ? You need to understand what a research based Backtest output gives, check recent famous research papers on Backtest" · "Should have all the analytics" · "Show Sharpe, rolling returns, other important outputs, make a list first" · "There was new Backtest page was designed, check it also".
The user has the list and has been told: folds inside the Result sheet, not the whole page as a third set (reasons in `state.md`).

**Their own example:** Nifty 500, sold below 40th place, at most 20% below the highest price ever, only the 3 strongest sectors, and one more change: 27.2% a year against 27.2%, 16% in cash.

## The list, in this order
1. Sharpe by name (no interest taken off, and the page says so), yearly swing, Sortino. Rolling 1, 3 and 5 years: middle, worst, best, made money, ahead; the line of the last 12 months.
2. How sure: yours against today's rule AND against the index, by replaying blocks of 12 months ("ahead in N of 100"), with the range of the gap a year; before 2010 and since apart; what is left after the number of tries.
3. Falls: the line under water, the deepest with dates and days to recover, days below the peak; the worst month and the worst 12 months.
4. Calendar years and month by month, with the lead.
5. Trades: win rate, middle and average, gains over losses, best and worst, why sold, did selling help, every trade with a download (fetched when its fold is opened).
6. Costs at 0.3, 0.6 and 1.0%, turnover, the cost at which the lead ends.
7. How much of the lead was made in the five best months.
8. Cash and sectors over time.
9. The same test on other buying days, as an extra button, if the seconds allow.

First one sentence that answers ("Yours was ahead in 55 of 100 replays: a coin toss"), one small picture of the range with zero marked, the short table; all else in folds with headings that answer. The page's own drawing functions with other data, no second version of a picture. Each new figure beside today's rule and the index where that makes sense.

## Binding
- Approved on 30 December and not to come back: see "Gone for good" in `state.md`. Cash must not pass as skill. No advice. Plain words.
- A single run never gets "Better, on paper" (that needs five buying days and double costs).
- Phone first (390), then 1440, light and dark. Nothing to press or read in the lower right 140 x 46 px (`--mark`, the `corner` check).
- A saved test opens as before; an older answer without the new block shows the old words, no fault.
- Research: open each source (Bailey and Lopez de Prado on the deflated Sharpe ratio and on overfitting; Harvey and Liu, "Backtesting"; Harvey, Liu, Zhu 2016; Arnott, Harvey, Markowitz 2019; McLean and Pontiff 2016; Ledoit and Wolf 2008; Menkveld and others, "Nonstandard Errors"; what is new in 2024 to 2026). Table: statistic, the reader's question, source, built or refused and why. Into docs/archive/S434_OWN_TEST_STATISTICS.md.
- Every figure once more by a second method. Planted cases: two identical runs, a clearly better one, three years only, mostly cash, another list.
- Sharpe is to be named on the page itself as well (page.js, `#t-meas`).

Files that are yours for this job: static/newlook/pages/backtest/*, src/engine/owntest/*, src/newlook/own_test.py, src/newlook/figures/backtest.py. Base: `claude/a-third`.
