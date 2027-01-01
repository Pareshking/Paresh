# Watchlist, step 1: what today's page holds (29 December 2026)

Read in the code of the working checkout on 29 December (`src/ui/views/watchlist_view.py`, `src/ui/watchlist_lines.py`, `watchlist_store.py`, the shared table), not on the live site. It renews
[the list of 28 November](../S238/B_screener_stock_watchlist.md) (W1-W10: all found again; new in the table since, the 200-day column; under the page, the disclaimer). [PAGE_INVENTORY](../../PAGE_INVENTORY.md) notes only its two-sentence coloured headline.
Each number is a row of the before-and-after list the user decides on. "You asked": the row of [WATCHLIST_REQUIREMENTS](../../WATCHLIST_REQUIREMENTS.md).

## A. On the page today (41 items)

| # | Item | You asked | Goes back to |
|---|---|---|---|
| 1 | Top bar, market strip, late and not-ranked notices (as on the Screener, its items 1, 2, 45) | | today |
| 2 | Kicker "Watchlist" and headline: how many of your stocks are in the top 20 qualified; how many the book holds and would sell at the check | 14 | next check |
| 3 | Lede: the system and close ranked on; what the book would buy and sell of your stocks "if today's prices hold", and who is next in line | 23, 26 | next check |
| 4 | **Add a stock** by name or symbol (search) | | |
| 5 | A box for many symbols at once, and "Save watchlist" | 2 | |
| 6 | "Remove a stock" | 3 | |
| 7 | **Export CSV** of the ranked listed stocks, every ranking column | 4 | today |
| 8 | A line: kept in this browser only, how to add and empty | 5 | |
| 9 | Stars on stock pages add here; an old shared link's symbols are merged in once; the list is the same in every system | 6, 11 | |
| 10 | **Against the book's lines:** headline: which are buys, and the nearest below the buy line | 15, 22 | today |
| 11 | Note: the buy and keep lines | 22 | today |
| 12 | Group rows with count and meaning: Top 20; 21st to 90th; past the 90th; fails a filter | 22 | today |
| 13 | Under each name, how far it is from its line, "not held", or which filter it fails | 22 | today |
| 14 | "Held" tag | 13 | today |
| 15 | Columns: rank, stock, price, rank 3 and 1 months ago | 10, 16 | 3 months |
| 16 | Qualified place 3 months ago, 1 month ago and now | 12, 16 | 3 months |
| 17 | Plan column headed with the check's date: Buy, Sell, Hold, Next in line, "–" | 23 | next check |
| 18 | Index, sector, market cap | 17 | today |
| 19 | Returns 1, 3, 6, 12 months and the 3-month deepest fall | 10 | 12 months |
| 20 | From 52-week high, against 50-day and 200-day averages | | 12 months |
| 21 | Volume, above 50-day ✓/✗, near 52-week high ✓/✗ | | today |
| 22 | 60-session line in each row | | 60 sessions |
| 23 | Sort by any header (groups drop; Rank brings them back); a row opens the stock; all rows shown | 10 | |
| 24 | Phone: stock, price, qualified place, plan only, with a note naming what is left out | 19 | |
| 25 | Key: Qualified, Rank before, the plan column and Held, sorting | | |
| 26 | **Not ranked:** headline: how many and why | 7, 24 | today |
| 27 | Table: symbol, why (renamed with date, not a member, too new, in no list, not a symbol), where it is now with a link to that system | 24 | today |
| 28 | In that table, what the book does with a held one | | next fill |
| 29 | "Replace with …" button for a renamed symbol | 24 | |
| 30 | **Before the fill:** headline: how many board meetings or ex-dates, for which stocks | 25 | next fill |
| 31 | The list: stock, to buy / to sell / held / next, what, date | 25 | next fill |
| 32 | Note: when your stocks last held results meetings, how far the calendar and ex-dates reach | 25 | 2 months |
| 33 | Foot: date of the data, how many of your symbols are ranked, horizons scored, price gaps | 20 | today |
| 34 | "© Paresh Patel" and the disclaimer | 9 | |
| 35 | Empty list: "Your watchlist is empty." with how to add | 8 | |
| 36 | None of the symbols ranked: a heading saying so | 7 | |
| 37 | "Reading the plan…" while it loads; when it cannot be read: the lede says so, the column reads "–" and the key says why, no "Before the fill" | | |
| 38 | Check evening: said as done ("buys … at the fill"), no "would" | 23 | next fill |
| 39 | A system with no rebalance (Combined in December): the plan's line instead, column headed "Plan", "Hold" until the record ends | | December |
| 40 | Nifty 1000 without its list: a sentence that the Nifty 750 is ranked | 26 | |
| 41 | When the model book cannot be read, no stock is called "not held" | | |

## B. Arriving from other pages (none)

Neither "From" table in [PAGE_MOVES](../../PAGE_MOVES.md) has a row headed Watchlist.

## C. What January changes, whatever the design

- From the check of 30 December: keep line 90 (was 40) and the 200-day average; items 10-13 change, and "past the 90th" will often be empty.
- Item 39 is December only; from January the Combined address opens the 750.
- 7 January (TODO S351): the strip's "Near 52W high" wording (item 1).
- Symbols renamed or moved between lists in January show in items 26-29.

## D. Seen while reading (for step 5, no decision taken)

- **One plan told four times:** headline, lede, section headline and plan column (items 2, 3, 10, 17); sales also in the groups and "Before the fill".
- "3M ago" and "1M ago" stand twice side by side, for rank and for qualified place (15, 16).
- The key is under the table here and above it on the Screener.
- "Kept in this browser" is said in the empty lede, the kept line and two button helps.
- **The calendar unread is not said here as on the stock page:** by the code, with no board-meeting file the heading still reads "No board meeting or ex-date is announced" and only the note's sentence drops (inferred from `events_before_fill`, not tried).
- The keep rule in item 11 names the place and the 200-day average, not the 20% from the high.
- The plan says "Buy" and "Sell"; on 24 December the user asked for a disclaimer and said "don't use buy or sell to be clear" (also noted for Actions).
- Colours: up and down on headline phrases, Buy and Sell words, returns, ✓ and the 60-day line.
- Two ways to add stand side by side (items 4, 5).
- Words a reader may not know: qualified, EMA, max DD, next in line, fill.
- Touch today: no chart frame; the watchlist was empty when tried ([list](touch_today.md)).

## E. Not checked

A filled list on screen, on a computer or a phone; the browser's storage failing; the other systems' pages.
