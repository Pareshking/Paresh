# Portfolio, step 1: what today's page holds (29 December 2026)

Read in the code of `main` on 29 December (`src/ui/views/portfolio_page.py`), not on the live site. It renews
[the list of 27 November](../S238/C_portfolio_backtest.md): since then the correlation table and "How each month was made" were restored (S239) and the shadow systems' table was added (S243).
The experts do not get this list before step 5. Each number is a row of the before-and-after list the user decides on.
"You asked": the row of [PORTFOLIO_REQUIREMENTS](../../PORTFOLIO_REQUIREMENTS.md).

## A. On the page today (46 items)

| # | Item | You asked | Goes back to |
|---|---|---|---|
| 1 | Strip on every page but the Dashboard (decided for Market on 29 Dec: it goes, the label is corrected on 7 January) | | today |
| 2 | Headline: the book up or down since its start, and how many points ahead of Nifty Total Market | 1 | start |
| 3 | Lede: money put in, date, whose rules, number of stocks, after costs; which months were worked out afterwards | 1 | |
| 4 | Five tiles: value and cash; since start in % and ₹; the day; this month; below its peak today; the market beside each | 1, 4 | today, start |
| 5 | Links to eight parts | | |
| 6 | **Current book**: 14 sortable columns: stock, sector and size, entry date and days, quantity, entry price, price, value, weight, today, P&L in ₹ since the fill, return since entry, against the 200-day average, from the one-year high, rank 3 months ago, 1 month ago, now | 11, 23, 24, 26, 38, 39 | entry |
| 7 | Marks in it: past a sell rule's line (red), close to one (amber), an old close (⏸), left the list; how many of each | 39 | today |
| 8 | Totals row: value, weight, the day, P&L since the fill | 24 | |
| 9 | Note under it: what the rupee figures are, the three sell rules, when they are checked, what "Out" and "Left" mean; link to Actions | 12 | |
| 10 | **Sectors now**: the book's weight, the list's weight, over or under, number of holdings, strong, turning or weak; the large sectors it does not hold | 13, 28, 41 | today |
| 11 | The book by size at every rebalance, stacked bars | 13, 40 | start |
| 12 | One sentence: large and middle companies at the first rebalance against now | 40 | start |
| 13 | Sectors at every rebalance, a table of shades | 40 | start |
| 14 | How they move together: average, the three closest pairs, every pair (folded) | 27, 48 | 90 sessions |
| 15 | **Returns by period**: today, 1 week, this month, 1, 3, 6 months, this year, financial year; the book, Total Market, lead, Momentum 50. From January also 12 months | 29 | start |
| 16 | A note: which periods come once the record is a year old; an index that is late | 29 | |
| 17 | This year against seven other indices, and a mix in the book's own sizes | 2, 30 | start |
| 18 | One sentence: why Total Market is not the only fair yardstick | 30 | |
| 19 | **Growth of ₹100**, day by day: book, Momentum 50, Total Market | 7 | start |
| 20 | Below, how far under their peak the book and the market were | 7, 42 | start |
| 21 | Four tiles: below its peak today; deepest fall with dates and recovery; worst day; worst month-end; the market beside | 4, 5, 6, 43 | start |
| 22 | Risk, five tiles: volatility, beta, tracking error, up and down capture over 60 sessions, how they move together | 10, 32, 44 | start |
| 23 | Risk by window: whole record, last 12 months, each year. **Shows from January 2027** | 45 | start |
| 24 | Two "What it is, how to read it" with the figures as tables | 20 | |
| 25 | **Month by month**: the lead over the market, bars | 8 | start |
| 26 | Months and quarters, a grid: book, market, lead, Momentum 50, Nifty 500 as recorded; five buttons choose the rows | 3, 31, 46 | start |
| 27 | Calendar years: book, market, lead, Momentum 50, months ahead, deepest fall | 31, 46 | start |
| 28 | Financial years: book, market, lead, Momentum 50 | 31 | start |
| 29 | A note: frozen months stay as recorded against the Nifty 500 | 3 | |
| 30 | **How each month was made**: recorded or worked out, on which list, frozen on, rebuilt on (folded) | 49 | start |
| 31 | **Day by day**: lead today, over 5 sessions, sessions ahead of 20, sessions ahead since start | 9 | start |
| 32 | The lead of the last 20 sessions, bars | 9 | 20 sessions |
| 33 | **Trades**, five tiles: won, average and middle win, average and middle loss, days held, stocks changed at a rebalance | 14, 18 | start |
| 34 | Which rule closed each trade: number, average, middle | 15 | start |
| 35 | Three best and three worst trades, with dates | 16 | start |
| 36 | Trade history (folded): every trade in 15 fields; all, winners, losers, open | 33, 47 | start |
| 37 | Rebalance lines (folded): bought, sold, kept, by month | 18, 34, 47 | start |
| 38 | Two CSV files: trades, rebalance lines | 33, 47 | |
| 39 | **The systems side by side**: this month, since the day all have traded, since each started; the market | 35 | each start |
| 40 | A note: what the common window is; who joins when; a system that ended | 35 | |
| 41 | **Shadow systems**: return since start, the Nifty 750 book over the same months, the lead; those without a finished month named | 17 (S243) | each start |
| 42 | Foot: date of the data | 22 | |
| 43 | When there is no book, no record, no valuation | | |
| 44 | When members had no price on the day the book was formed | | |
| 45 | When a system is too young: no chart, no day by day, no risk, no closed trade | | |
| 46 | "–" with its reason: no close, no index that day, no index for the smallest companies | | |

## B. Arriving from the Dashboard (5, all need work)

The rows headed Portfolio in [PAGE_MOVES](../../PAGE_MOVES.md): 4 (return since 1 January, worked out and live apart), 5 (months ahead, the same split), 8 (sectors by strength, 6 months and 1 year),
13 (is each holding's sector gaining or fading), 9 (days to sell the least traded holding).

## C. What January changes, whatever the design

- The first book under the new sell rule (200-day average, rank 90) is the January book, first checked on 30 December. Items 7, 9 and 34 then speak of two rules: the trades closed until December fell to the old one.
- The practice book "Best mix" starts: item 41 gets a row without a finished month until February.
- The record passes one year: items 15, 22, 23 and 27 get windows they never had.
- So the experts of step 2 get December's figures, with these three changes named, and the samples need a January day as well.

## D. Seen while reading (for step 5, no decision taken)

- **The return since the start stands in eight places:** items 2, 4, 15, 17, 19, 26, 27, 39. The deepest fall in three: 4, 21, 27. The day's lead in three: 4, 15, 31.
- **Nine of the eleven finished months were worked out afterwards.** Items 3 and 30 say so; the headline, the tiles, the chart and the year tables do not. The Dashboard's items 4 and 5 come here to be split for this reason.
- **"Close to a sell line" has two definitions:** here 12% below the one-year high, on Actions within 5% of the line at 20% (`exit_watch.WATCH_HIGH_CUSHION`). One is enough; the user's choice (open since S264).
- Item 22 calls a low average "well spread" by a fixed cut of 0.3.
- Colours: item 6 uses red and amber, which the new look does not have. The model book's and gain or loss colours are open and belong to this page's samples (S354).
- Touch today: three charts answer (19 with 20, 25, 32); the trade history has buttons ([list](touch_today.md)).

## E. Not checked

The other three systems' pages, which leave parts out (no size mix below the 1000, no history before their start), and the page on a day without prices.
