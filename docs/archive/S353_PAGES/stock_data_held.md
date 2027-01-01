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
| 2 | **Dividends**, each with its date and rupees | 582 shares paid 1,782 since October 2024 (each once; the file lists many twice); older years are in the store on R2 | What has it paid? **Only where it matters** (user: companies pay less than ten years ago): the index's 1.5% of 2012 and 1.1% of 2026 may not be compared, the exchange counts anew since 2021 and October 2026, F100; the middle payer gives 0.7%, 111 of the 750 more than 2% (ITC 4.9%) | The older years must be joined and checked first |
| 3 | **Prices of its whole life**, NSE since 1997, BSE since 1991 | 348 shares from 2008 or before, 254 of them also before 2010 | Each calendar year against the market; how it did in 2008, 2020, 2024-26 | Adjusted closes; name changes joined |
| 4 | **Index history since 2010** | Seven indices, each change with its date | How it grew: micro, small, middle, large; when it joined and left | Membership lists of each date |
| 5 | **Shares in issue since the 1990s** | 747 of 750 | Company value then and now; how much of the growth came from new shares | One row a change, with its source |
| 6 | **The model's own history with this share** | 106 trades since January 2026; the lists worked out since November 2021 | Was it on the list before, how often, and how did that end? | Worked out and live never in one figure |
| 7 | **High and low of each day since 2010** | Every NSE share | How far it swings within a day; gaps at the opening | As printed, not adjusted |
| 8 | **Industry in four levels** | 2,484 shares | Its nearest companies, not the whole sector | Some groups have three members or fewer: then the wider level |
| 9 | **Futures and options: yes or no** | The exchange's list | Can it be stuck? Such shares have no fixed daily limit | - |
| 10 | **Part of the trading that was delivered** (BSE) | 942 companies since the 1990s | Is it traded or held? | Collected once by hand to 26 December 2026; not renewed at night |

## C. On pages we already download, not read yet: confirmed

`scripts/screener_earnings.py` downloads a company's whole page each week it has something new, and reads one table of it, the quarters. **Opened on 29 December with the user's yes: Sai Life, ITC, Ratnaveer, once each. All three carry:**

| Table | Sai Life | ITC | Ratnaveer | A question |
|---|---|---|---|---|
| Sales and profit by year | from March 2019 | from March 2015 | from March 2020 | Is it growing over years, not one quarter? |
| Balance sheet, to September 2026 | 9 dates | 13 | 8 | How much does it owe, against what it owns? |
| Cash flow, free cash flow | 8 years | 12 | 7 | Does the profit arrive as money? Ratnaveer: -39% of its operating profit, and free cash flow of Rs -155 crore |
| Return on capital, days of stock and unpaid bills | 8 years | 12 | 7 | How well does it use its money? ITC 39%, Sai Life 20%, Ratnaveer 12% |
| Who owns it, by quarter, and how many holders | 8 quarters | 12 | 12 | Who comes, who goes? |

No further downloads. Work: a reader for five tables, a store on R2, tests, and a check of a few companies against their annual reports: **none of these figures is checked yet.** Its own yearly growth, P/E and "peers" texts are not taken. Built after the freeze.

## D. Not held

News and the reason for a move, forecasts, orders in hand, pledged shares, live prices. The page says so where a reader would look for it.

## How it enters the process

Step 3 of the stock page is dated 29 December. Before step 4 one short extra round: the four experts get this list, each names at most five questions that B, C and the results by quarter ([S360](../S360_EARNINGS_MOMENTUM_PLAN_2026-12-29.md), part A) can answer for Sai Life, ITC and Ratnaveer; the statistician checks them; [the one table](scr_stock_3_one_table.md) takes the best. Then the three layouts.

**Done on 29 December, evening:** four lists ([fund manager](stock_3b_fund_manager.md), [company analyst](stock_3b_company_analyst.md), [investor](stock_3b_investor.md), [data scientist](stock_3b_data_scientist.md)), checked against the companies' own filings: [verdicts](stock_3b_statistician_verdicts.md), **[the page as one table](stock_3b_one_table.md)** (it replaces the stock part of the older table), [figures](stock_3b_statistician_approved.json).
**New source, proven for the three:** the exchange's filings hold each quarter's results as filed, balance sheet and cash flow twice a year, and sales and profit by business ("of Rs 100 ITC earned, 82 came from cigarettes"). Older years and owners' per cents are still unchecked.
