# Designing the entry, exit and number of stocks: the plan, fixed before any run (S333, 26 Dec 2026)

User, 26 Dec 2026: "run different Backtest once data cleaning till date is done. Keep notes of everything. I want you to design right entry and exit strategy including portfolio stock count etc rules based on different results."

**Why not simply take the best result.** About 9,400 rule sets were read on 2010 to 2026 ([BACKTEST_RECORD](../BACKTEST_RECORD.md) §6), and the winner of one half of those years was often below the middle in the other.
The best of any new list would again be luck. So nothing here is chosen for being first. A rule is taken only if it helps **on average over many other settings, and in two separate periods**.

This lifts the line "this history is used up: do not search it" for 1998 to 2009, at the user's request. After this run it is used like 2010 to 2026, and no unread history is left. The only clean test after this is the months from January 2027.

## Data

- **A:** September 1998 to December 2009, the Nifty 500 of each day, the file of S331 as corrected on 26 December. Costs of the time (1.5, 0.6 and 0.5% a side), at least 10 millionths of NSE's trading to be bought, a share that stops sold at its full last price.
- **B:** January 2010 to 1 December 2026, the Nifty 500, the long file with S331's corrections. 0.15% a side.
- **C:** November 2021 to 1 December 2026, the 750, as a check only: five years, inside B.
- All after today's tax, five review days averaged, ranked on one close and filled at the next, idle cash at 5%, at most 40% of places in one sector.

## What is varied

| Rule | Levels (first is "sell later", live from January 2027) |
|---|---|
| Buy only above the average of | 50 days, 200 days |
| Buy only within this of the 52-week high | 20%, 10%, 30% |
| Sell below the average of | 200 days, 100, 50 |
| Sell past place (times the number of stocks) | 4.5, 6, 3, 2 |
| Sell when this far below the high | 20%, 30% |
| Stocks held | 20, 15, 25, 30 |
| Nifty 100 shares | bought, not bought |
| Last days skipped in the score | 0, 5 |
| No new purchase while the list is below its 200-day average | off, on |

The score's months and weights are not varied: 72 mixes and 2,000 sets showed no lasting difference. Stops, daily selling, sector rules and other indicators are closed questions in the record and stay closed.

## How it is run

1. **400 rule sets drawn at random** (seed 333) from the 4,608 possible, the same sets in A and B.
2. For each level of each rule: its effect on return after tax against the first level, from a regression on all nine rules together, in A and in B.
3. **A level replaces the first one only if** it is ahead in both A and B, and the two effects together are at least twice their standard error. For a rule of risk (stocks held, market state) a level may also be taken if it lowers the deepest fall by
   3 points or more in both periods and costs less than half a point a year in each.
4. The book made of the levels taken is **run once** in A, B and C against "sell later" and "today": return, deepest fall, both halves of each period, 0.6% a round trip in B, resampled histories of 12-month blocks.
5. **It is recommended for a practice book** if it is ahead of "sell later" in both A and B and in at least 80% of resampled histories in each, and not behind by more than a point in C. If not, the answer is "keep sell later", and that is said.

The standard error is of rule sets, not of years: it is too small, as all sets share the same market. That is why both periods must agree.

## What follows

Nothing here changes a live book. A change of the live rules is the user's decision, and the record's rules of January 2027 are frozen.
