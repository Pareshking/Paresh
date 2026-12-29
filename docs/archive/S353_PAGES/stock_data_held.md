# Stock page: everything we hold about one share (29 December 2026, S359)

User, 29 December: "now we have lots more information for stocks, check inventory and handover it when it's design comes because current stock page is having very less information, i would love to see it made very beautifully like other pages".
Goes to the four experts before step 4 of the stock page, and to its designers. Read in [DATA_CATALOGUE](../../DATA_CATALOGUE.md), in the experts' files and in the code; counts are for the 750 shares of the Total Market.
**More is not better by itself:** a part comes onto the page only when it answers a question a reader has about this share, with its warning; the length limit of the other pages holds.

## A. Used: today's page (59 items) or the experts' 13 questions

Price and averages, volume, place now and before, the lines, returns against the market, falls, 8 to 13 quarters of results, price against profit, sector and its best shares, splits and bonuses, board meetings, the promoters' part, trading a day, stuck at the price limit.

## B. Held, and used by neither

| # | What | How much | A question it could answer | To mind |
|---|---|---|---|---|
| 1 | **Day of every results filing since 2007**, with the hour | 745 of 750 shares, 64 filings for the middle one (ITC 79) | How does it move when results come? The experts used the last 8 to 14 only | Filings after the close belong to the next day |
| 2 | **Dividends**, each with its date and rupees | 582 shares paid 3,403 since October 2024; older years are in the store on R2 | What has it paid, and what is the return with dividends? Every return on the page leaves them out | The older years must be joined and checked first |
| 3 | **Prices of its whole life**, NSE since 1997, BSE since 1991 | 348 shares from 2008 or before, 254 of them also before 2010 | Each calendar year against the market; how it did in 2008, 2020, 2024-26 | Adjusted closes; name changes joined |
| 4 | **Index history since 2010** | Seven indices, each change with its date | How it grew: micro, small, middle, large; when it joined and left | Membership lists of each date |
| 5 | **Shares in issue since the 1990s** | 747 of 750 | Company value then and now; how much of the growth came from new shares | One row a change, with its source |
| 6 | **The model's own history with this share** | 106 trades since January 2026; the lists worked out since November 2021 | Was it on the list before, how often, and how did that end? | Worked out and live never in one figure |
| 7 | **High and low of each day since 2010** | Every NSE share | How far it swings within a day; gaps at the opening | As printed, not adjusted |
| 8 | **Industry in four levels** | 2,484 shares | Its nearest companies, not the whole sector | Some groups have three members or fewer: then the wider level |
| 9 | **Futures and options: yes or no** | The exchange's list | Can it be stuck? Such shares have no fixed daily limit | - |
| 10 | **Part of the trading that was delivered** (BSE) | 942 companies since the 1990s | Is it traded or held? | Collected once by hand to 26 December 2026; not renewed at night |

## C. Not held, but on pages we already download

`scripts/screener_earnings.py` downloads a company's whole page each week it has something new, and reads one table of it, the quarters. By its public layout the same page also carries (**to be confirmed on three pages before anyone counts on it**):

- sales and profit by year for ten years or more;
- the balance sheet: debt, reserves, fixed assets;
- cash flow by year;
- return on capital, days of stock and of unpaid bills;
- who owns it: promoters, foreign and domestic institutions, the public, by quarter.

No further downloads would be needed. Work: a reader for five tables, a store on R2, a check against annual reports of a few companies, tests. **The user decides**; built only after the freeze.

## D. Not held

News and the reason for a move, forecasts, orders in hand, pledged shares, live prices. The page says so where a reader would look for it.

## How it enters the process

Step 3 of the stock page is dated 29 December. Before step 4 one short extra round: the four experts get this list, each names at most five questions B (and C, if the user says yes) can answer for Sai Life, ITC and Ratnaveer; the statistician checks them; [the one table](scr_stock_3_one_table.md) takes the best. Then the three layouts.
