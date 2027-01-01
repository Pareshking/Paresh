# Stock page, extra round: check the new questions, then merge them into one page (29 December 2026)

Four people named questions that would make the stock page richer: `stock_step3b/{fund_manager,company_analyst,investor,data_scientist}.md`. The 13 questions there already: `stock_step3b/one_table.md`, part "Stock page"; approved figures of those: `/home/user/Paresh/docs/archive/S353_PAGES/scr_stock_3_statistician_approved.json` (search it, do not read it whole). Rules of the round: `stock_step3b/BRIEF.md`. Folder: `/tmp/claude-0/s/737984279691/scratchpad/studio`; write only in `work/stock_stat3b/`.

**New since they wrote: the companies' own filings** at the exchange, in `stock_step3b/filings/` (XBRL; March and September 2026, September 2025; `alone` = the company, `group` = with subsidiaries). The coordinator saw:
- **Ratnaveer's profit per share, July to September: 3.24 against 3.07, +5.5%,** not -1% and not +10 to +12%: our table divides by the shares of the quarter's end, the filing by the quarter's average. Sai 4.63 against 4.01, ITC 3.32 against 4.09: agree.
- "Loans" in the company tables hold leases too: Sai 620, of which loans 448; ITC 491 and 243; Ratnaveer 264 and 264.
- Cash from the business of March 2026 agrees for Sai (509) and Ratnaveer (-48).
- ITC's sales in the filing hold excise duty (+44%), in our table not (+4%).

## 1. Check (verdicts first, one row each)
Compute again, with your own code, every figure a merged question needs for the three companies: from the filings where they hold it, else from `three_companies_tables.md` ("if confirmed"), prices and share counts from `data/`. True / reworded / not proven / false; what must stand beside it. Settle:
1. One rule for profit per share when new shares came (filed figure, average count; what about older quarters?).
2. "Does it earn more, or do people only pay more for it": the split of a year's price change; how it is shown for ITC (a one-off gain in March 2025), for a loss, for a stuck share. For how many of the 750 can it be shown at all? Is "of 367 that fell, 243 earned more" right?
3. "Does the profit arrive as money, and who pays for the growth": over which years, one or three or all; the ITC gain; which companies get no row (lenders, insurers, others?).
4. Loans, with and without leases, against what: own money, a year's operating profit, or interest's part of it? One measure, the one a lay reader misreads least.
5. Return on the money in the business: is it worth a row for a reader, or does it need more words than it gives?
6. Owners in shares, not in per cent; ITC's jump in 2022-23 (new label?); Ratnaveer's founders and the August rights issue: what may be said without calling it a sale or a refusal?
7. Results days: the same measure for "a results day" and "an ordinary day".
8. What the data scientist adds: each claim, how many cases stand behind it.

## 2. Merge: the page as one table
At most **12 rows on an ordinary day**, in at most five groups with a heading each, first screen first. Columns as in `one_table.md`: place, question (at most twelve words), the answer today for Sai, ITC, Ratnaveer, picture and touch, open or folded, how often it changes, whose idea, what must be said beside it. The user has decided that growth by quarter and by year, and the latest result, have a place. Every one of the 13 old rows is accounted for in a short list: kept, joined, folded, or proposed to go (the user decides). Name the two or three questions of this round that did not make it, and why.
A reader with a lender (a bank) and one with a two-month-old share must find a page that makes sense: say per row what stands there instead.

## Deliver
`verdicts.md` (at most 7 KB), `one_table_stock.md` (at most 9 KB), `approved.json` (`read_me` first: what no one may write; then one entry per row with sentence, figures of the three companies, dates, files, caution; series ready to plot: quarters, years, cash, owners in shares, price path since listing or ten years). Save after each step; each command under a minute. No git, no web, no other agents, no price website or data vendor by name; `/home/user/Paresh` is read-only. No "cheap", "good", scores, forecasts or advice.
Reply in at most ten lines: the page's groups and rows in one line each, what you overturned, the weakest point.
