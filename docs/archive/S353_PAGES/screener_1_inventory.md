# Screener, step 1: what today's page holds (29 December 2026)

Read in the code of the working checkout on 29 December (`src/ui/views/ranking_view.py`, `src/ui/screener_table.py`, the top bar in `src/ui/components.py`), not on the live site. It renews
[the list of 28 November](../S238/B_screener_stock_watchlist.md). All its rows (0.1-0.4, S1-S19) are found again except these, which are changed or gone: the Stop loss and Chandelier exit columns and their "Exits" group (S9, S9a; gone, [PAGE_INVENTORY](../../PAGE_INVENTORY.md), section 3);
the "750 of the 750" lede (S2; "Drop the repeat", built). New since then: the Best mix preset (in S6, S9d), the 200-day column, the grey line for stocks not ranked, the disclaimer.
Each number is a row of the before-and-after list the user decides on. "You asked": the row of [SCREENER_REQUIREMENTS](../../SCREENER_REQUIREMENTS.md).

## A. On the page today (51 items)

| # | Item | You asked | Goes back to |
|---|---|---|---|
| 1 | Top bar: name (home link), quick page links on a computer, menu of all pages, date pill "Prices · closes of …" (amber "Late:" when behind), skip link | | today |
| 2 | Market strip: index against its 200-day average, index level, number of stocks, above 50-day average, near 52-week high (count and share) | | today |
| 3 | Kicker "Screener" and headline: how many of the top 50 pass both filters, and how many of them were not in the top 50 a month ago | 15 | today, 1 month |
| 4 | Lede: how many stocks, which list, the close's date, what the book buys and keeps | | today |
| 5 | Chip when fewer stocks pass both filters than the book has places | | today |
| 6 | **Export CSV**: the filtered rows, every ranking column (also those not in the table), in rank order or the preset's order; its hover text says so | 9 | today |
| 7 | **Search** by stock (opens its page; old and new symbols after a rename; companies listed in the last year and not yet ranked), index, sector, and the exchange's three finer industry levels | 2 | |
| 8 | A link from a stock page arrives searched to that sector | | |
| 9 | **Presets with counts**: All, Top 50 qualified, Top 50 not qualified, Pass both filters | 3 | today |
| 10 | Preset Big movers (150 places or more in a month, up or down), biggest climbs first | 3 | 1 month |
| 11 | Preset Volume spike (today's volume 1.5 times its 20-day average) | 3 | today |
| 12 | Preset Best mix (no count): a note that it is a practice rule, its own order and place column | 3a | today |
| 13 | **Filters & columns** (a sheet on a phone): index (several), only stocks that pass both, column set with its count (Executive, Core, Full Quant; Full Quant first), Reset, a line on sorting by header | 4 | |
| 14 | Filters kept in the address, and still set on return from a stock | 4 | |
| 15 | **Key**, four paragraphs above the table (folded on a phone as "How to read the table"): Qualified, Rank before, Held, Big movers and Volume spike | 22 | |
| 16 | **The table:** every ranked stock in rank order, first 50 shown, "Show all" and "Show first 50" | 1, 14 | today |
| 17 | Header click or Enter sorts every row, with an arrow; Rank and Stock stay fixed sideways; a fade and "more columns →" | 1, 13 | |
| 18 | A row or symbol opens the stock; the company's name on hover | | |
| 19 | Columns: rank, stock, price (whole rupees), rank 3 months ago, 1 month ago | 19, 20 | 3 months |
| 20 | Qualified place now ("Out" if none), and Score | 5 | today |
| 21 | Company: index, sector, market cap in Cr | 17, 18 | today |
| 22 | From the 52-week high ("New high"), from the all-time high (the peak's date on hover) | 8 | 12 months, all |
| 23 | Against the 50-day average, against the 200-day average | 7a, 8 | today |
| 24 | Volume (Spike or Normal) | 3 | 20 sessions |
| 25 | Above 50-day average and Near 52-week high, ✓ or ✗ with the distance; why a new listing cannot pass | 7 | today |
| 26 | At all-time high, ✓ or ✗ | | all |
| 27 | New highs in 1 month and in 3 months (count of sessions) | | 1, 3 months |
| 28 | Return for 1, 3, 6, 9 and 12 months | 8 | 12 months |
| 29 | Sharpe for the same five windows | 8 | 12 months |
| 30 | Deepest fall (max DD) for the same five windows, with † where the stock is younger than the window, and the footnote | 8 | 12 months |
| 31 | Price gap ✓ or ✗ (⏸ for an old close), share of days filled, horizons scored (n/5) | 12 | 12 months |
| 32 | A 60-session price line in each row | 13 | 60 sessions |
| 33 | Group headings over the columns | 23 | |
| 34 | "Held" tag on the model book's stocks | 6 | today |
| 35 | Lines under the 20th qualified and the last place kept, named on the row (rank order only) | 6 | today |
| 36 | Phone list (Executive, Core): rank, stock with sector, line, price with the 3-month return | 13 | |
| 37 | **What moved:** kicker with the date, headline: how many entered and left the top 50, who climbed furthest into it | 10, 16 | 1 month |
| 38 | Note: the two dates compared, and why a "–" stands | 25 | 1 month |
| 39 | Biggest jumps 1 to 10, two tables: stock, sector, Held, rank then, now, places, 1-month return | 10, 21 | 1 month |
| 40 | Every stock that entered the top 50, same columns | 10, 21 | 1 month |
| 41 | Every stock that left the top 50, same columns | 10, 21 | 1 month |
| 42 | Nifty 1000, Ultra Nano, Combined: how many are ranked, and every unranked name with why (too new, history being collected, no recent close) | 11 | today |
| 43 | Foot: date of the data, stocks ranked, with a price gap, on an old close, with a short history | 12, 24 | today |
| 44 | Foot, amber "Late:": which of prices, market caps or all-time highs are behind, or carry no date | 24 | today |
| 45 | Top of the page when something is behind or missing: "Late:" prices notice; grey or amber line naming the stocks the system cannot rank | | today |
| 46 | Disclaimer "Not investment advice", under every page | | |
| 47 | When a filter matches nothing: "No stock matches these filters. Clear the search or pick another preset." | | |
| 48 | When Best mix has no list: no stock passes, or it could not be worked out | 3a | |
| 49 | When the model book cannot be read: the key says no stock is marked | | |
| 50 | When nothing is ranked: "No stock is ranked yet", or a page-wide message asking to reload; when data is the backup copy, or a system asked for has ended, a line saying so | | |
| 51 | When the trail of qualified places or the past ranks are missing, the headline drops its second sentence and the columns go or read "–" | | |

## B. Arriving from other pages (1, needs work)

From Market ([PAGE_MOVES](../../PAGE_MOVES.md), "From Market", [item 36](market_5_table.md)): shares that made a new high or low in 20 sessions: the sentence, the list with sector and date, the filter; linked from Market.
There today only in part: items 26 and 27 (new highs counted over 1 and 3 months); no lows, no dates.
Nothing from the Dashboard is headed Screener.

## C. What January changes, whatever the design

- From the check of 30 December a holding is kept to place 90 (was 40) and above its 200-day average (was 50-day). Items 4, 15 and 35 read the new numbers; the 90th row is far below the first 50 shown.
- Best mix is "recorded from January 2027" (item 12).
- The list for the Ultra Nano Cap and the Nifty 1000 changes with January; Combined ends with December 2026 and its address opens the 750 (items 42, 50).
- 7 January (TODO S351): the strip's "Near 52W high" reads "Within 20% of 52W high" (item 2).

## D. Seen while reading (for step 5, no decision taken)

- **"Pass both filters" stands twice as a control:** a preset (item 9) and a switch in Filters (item 13).
- **The same counts twice:** the headline's first figure and the "Top 50 qualified" count; "not in the top 50 a month ago" and "entered the top 50" (items 3, 37).
- **Two words for one state:** "Qualified" and "Pass both filters".
- **The keep rule is worded differently:** the lede says only "while it is in the top N"; the key adds the average and the 20% from the high (items 4, 15).
- **"Near 52W high" means within 20%.** S351 renames it in the strip, not in the column.
- The top-50 cut here against the Dashboard's top 40, whose turnover moves to Actions.
- Score, Sharpe, filled share, horizons and new-high counts have no line in the key. Words a reader may not know: EMA, Sharpe, max DD, Filled, Horizons, Executive / Core / Full Quant.
- Colours: up and down colour on returns, Sharpe, distances to averages, rank changes, ✓ and the 60-day line; drawdowns and distance from a high are plain; ✗ is grey; amber for "Late:" and the chip.
- Full Quant, the default on a phone too, has about 39 columns and scrolls sideways; the compact phone list (item 36) shows only after choosing Executive or Core.
- The CSV keeps rank order, not the order a header click put on screen.
- Touch today: no chart ([list](touch_today.md)); the table's headers and rows answer.

## E. Not checked

The live page and any phone; the Nifty 1000, Ultra Nano and Combined views beyond the code; how many rows carry ⏸ or † today.
