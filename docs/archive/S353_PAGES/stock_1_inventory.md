# Stock page, step 1: what today's page holds (29 December 2026)

Read in the code of the working checkout on 29 December (`src/ui/views/stock_view.py`, `src/ui/stock_lines.py`, `stock_chart.py`, `lw_chart.py`), not on the live site. It renews
[the list of 28 November](../S238/B_screener_stock_watchlist.md). Its rows P0-P16 and states are all found again; changed since: the rank table and trail have 6, 3, 2, 1 months and now (P8a, P8c), the chart has the 200-day line and an All range (P11b; both restored, S239), the headline colours follow the figure (P11).
Candles (P11b) are gone: the price is a line only. Rows 4 and 5 of [PAGE_INVENTORY](../../PAGE_INVENTORY.md) section 1 are back, except the 20-day EMA, the index line on the price pane and the 1- and 3-month ranges (not restored).
Each number is a row of the before-and-after list the user decides on. "You asked": the row of [STOCK_REQUIREMENTS](../../STOCK_REQUIREMENTS.md).

## A. On the page today (59 items)

| # | Item | You asked | Goes back to |
|---|---|---|---|
| 1 | Top bar, market strip, late and not-ranked notices (as on the Screener, its items 1, 2, 45); the browser tab named after the stock | | today |
| 2 | A line when the exchange changed the symbol: old, new, date | | |
| 3 | "Back to screener" | 1 | |
| 4 | Add to watchlist / In watchlist | 2 | |
| 5 | Share: the short link in a box with a copy button | 3 | |
| 6 | Link to the stock's chart on an outside charting site, new tab | 4 | |
| 7 | Kicker: symbol, sector, index | 5, 36 | today |
| 8 | Headline: company, rank, whether it passes both filters, whether the book holds it | 22 | today |
| 9 | Lede: price and its date (says "a new 52-week closing high"), 12-month change against the market, market cap | 6, 22 | 12 months |
| 10 | "It also ranks …" in other systems, with links | 21 | today |
| 11 | Tile: close and 1-month change | 23 | 1 month |
| 12 | Tile: rank, and rank three months ago | 23 | 3 months |
| 13 | Tile: place among the qualified, or "Out" and why | 23 | today |
| 14 | Tile, when held: the book's return since entry, date, weight | 23, 27 | entry |
| 15 | **1 · Rank:** headline: its place, inside or past the book's lines | 24 | today |
| 16 | Table: rank and qualified place 6, 3, 2, 1 months ago and now, with the dates | 25, 53 | 6 months |
| 17 | Note: what a past rank is, the book's lines, the stock's score, horizons scored | 8 | |
| 18 | Rank trail picture: five points, buy line and keep line dashed | 25 | 6 months |
| 19 | **2 · Filters and sell rules:** headline: would be sold, close to a rule, or clear, with the fall that reaches the nearest | 10 | next check |
| 20 | Price ladder: 52-week low with date, 20%-below-high line, the average a holding is sold below, 52-week high with date, today's close | 13 | 12 months |
| 21 | Rules table: each rule, its line in rupees, the fall that reaches it, today (above 50-day, above 200-day, within 20% of high, place among the qualified) | 26 | today |
| 22 | The book's holding: shares, weight, first buy date and price, return since | 27 | entry |
| 23 | The next check's date; board meetings and ex-dates before the fill, or none, with the last results meeting | 28 | next fill |
| 24 | Link "The plan, share by share, on Actions" | 10 | |
| 25 | Note: highs and lows are closing prices; the all-time closing high and its date | 9, 42 | all |
| 26 | **3 · Returns and falls:** headline: ahead of the market on n of 5 windows; the 12-month deepest fall | 24 | 12 months |
| 27 | Key to the line bars and the market's triangle | 30 | |
| 28 | Table: each window with its first day, line bar, stock return, market return | 14, 29, 30 | 12 months |
| 29 | Same table: lead in points, typical stock's return (wide screen only) | 30 | |
| 30 | Same table: deepest fall, typical deepest fall | 14, 31 | |
| 31 | Same table: Sharpe, rank by return | 14, 15, 32 | |
| 32 | Note on how the table is worked out; phone note on the columns left out; a line when the index's close is late | 43 | |
| 33 | **4 · Price:** headline: sessions above the 50-day average of 60, and relative strength over the chart's range | 24 | 60 sessions; range |
| 34 | **Chart, pane 1:** price line with 50-day and 200-day averages | 12, 33, 34, 47 | range |
| 35 | Pane 2: volume bars, coloured by the day's direction | 49 | range |
| 36 | Pane 3: relative strength against Nifty Total Market, 100 at the start of the range | 47 | range |
| 37 | Range buttons 6M, 12M (opens), 3Y, All; the headline's words follow | 33 | all |
| 38 | Touch, pointer or arrow keys: the date and every value in each pane's line; latest values at rest; drag and pinch; a spoken summary | 48 | |
| 39 | Note on the three panes, adjusted prices, and where the sell rule's own 200-day level differs from the line drawn | 33 | |
| 40 | **5 · Results:** headline: net profit up or down on the year, with sales | 24 | 1 year |
| 41 | Table of the last 8 quarters: quarter, sales or revenue and growth, net profit and growth | | 8 quarters |
| 42 | Same table: operating profit (profit before tax for a lender) and EPS with growth (wide screen; phone says so) | | 8 quarters |
| 43 | Note: basis (consolidated or not), units, last updated, why growth reads "–" | | |
| 44 | **6 · Sector:** headline: its place among the sector's stocks, how many pass both | 37 | today |
| 45 | Table of the 8 best in the sector with this one marked: rank, qualified, stock and name, price | 18, 37 | today |
| 46 | Same table: 1, 3, 6, 12-month returns, from 52-week high, against 50-day average | 18 | 12 months |
| 47 | Note and link "All n … stocks on the Screener" | 37 | |
| 48 | **7 · Data:** headline: nothing to correct, or corporate actions and checks to read | 39 | 12 months |
| 49 | Checklist ✓ / !: carried-forward closes and gaps; enough history; horizons scored; price is today's or older; all-time high's basis | 19, 39 | 12 months |
| 50 | Each split, bonus, rights issue or demerger: ex-date, terms, factor; or "none since …" | 11, 38 | since Oct 2024 |
| 51 | Note on how corporate actions are applied | 11 | |
| 52 | Foot: date of the data; "© Paresh Patel"; disclaimer; a backup-copy remark when used | 44 | today |
| 53 | **Stock not ranked:** headline, why (not a member, too new, listed but in no list, not a symbol, renamed), link to the other system, the new symbol or the Screener; watchlist, Share and the outside chart link stay | 20 | today |
| 54 | Not ranked but held: what the book does with it, link to Actions | | next fill |
| 55 | Too new for a 52-week high: "Out" and rules say so; "No 52W high yet" | 19 | |
| 56 | No close that day: tile and lede name the older close's date | | |
| 57 | When a sale is off the list, the check is done (said without "would"), or a system makes no rebalance | | next check |
| 58 | When the book, the calendar or the exchange's action list cannot be read: said, not shown as none | | |
| 59 | No chart or no volume: a line saying so; "–" for a late index; no results or no sector: the section is left out without a word | | |

## B. Arriving from other pages (none)

Neither "From" table in [PAGE_MOVES](../../PAGE_MOVES.md) has a row headed Stock page.

## C. What January changes, whatever the design

- From the check of 30 December the sell rule is the 200-day average and place 90: items 15, 17-21 and 33 show the new lines; the rules table has four rows (50-day to buy, 200-day to sell) and the ladder shows the 200-day line only.
- Combined ends with December 2026; items 10 and 53 leave it out, and item 57 says so for December.
- The next results quarter (to December) arrives in mid-January to mid-February (item 41).

## D. Seen while reading (for step 5, no decision taken)

- **Stated several times:** rank (items 8, 12, 16, 45), close (9, 11, 20), place among the qualified (13, 15, 16, 21, 45), 12-month return (9, 28, 46), 12-month deepest fall (26, 30).
- **The keep rule is worded two ways:** the rank note (item 17) names place and 200-day only; the rules table (21) also lists "within 20% of the high".
- From January the ladder (20) no longer draws the 50-day line the buy filter uses, while the chart headline (33) and the sector table (46, "vs 50D EMA") stay on it.
- Two measures of "against the market": lead in points (29) and relative strength as a ratio (33, 36).
- Colours: up and down on headline phrases (items 15, 19, 26, 33, 40), returns, rule states, ✓, volume bars and links; amber for "close to a rule" and "!"; the note says "blue when the close rose".
- Words a reader may not know: EMA, RS, pts, max DD, Sharpe, horizons, qualified, ex-date, YoY, EPS.
- A section with no results or no sector goes without a word (item 59); the not-ranked page has no "© Paresh Patel" line.
- Touch today: one frame, all panes under one reading, 6M 12M 3Y All ([list](touch_today.md)); the rank trail, ladder and line bars are pictures.

## E. Not checked

The live page and any phone; touch on a phone; the Nifty 1000, Ultra Nano and Combined pages; a bank's results table; a stock not ranked, seen on screen.
