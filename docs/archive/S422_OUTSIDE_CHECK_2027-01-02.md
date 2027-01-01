# The figures of the new pages beside outside sources (S422 part 3, with the `data-check` skill)

2 January 2027, 01:00 to 01:45 IST, on the closes of Friday 1 January. The figures were taken from the files the pages are drawn from
(`scripts/newlook_night.py` on the branch), the other side each time from the source itself, downloaded for this check. An outside source
is one we did not build: NSE's and BSE's own files, NSDL, the companies' filings.

**Result: no wrong figure on a page. One fault found on the way that would have shown in January, mended.**

| What | Beside | Compared | Result |
|---|---|---|---|
| Last closes | NSE's file of the day | 1,465 shares | all equal; 4 have no close in the ordinary series there (three property trusts, Elcid) |
| Returns over 1, 3, 6, 12 months | NSE's raw closes of those days | about 1,450 shares each | equal but for 71 shares, and each of the 71 has a split, bonus, merger of shares, rights issue or split-off on BSE or NSE (84 pairs to 0.3%; two rights issues counted again by hand) |
| The middle share of Total Market over 1, 3, 6, 12 months | the same closes, on the members of those days | 4 | −4.89, −3.80, −8.82, −10.42; the page −4.89, −3.82, −8.73, −10.44. The rest is three to nine shares without an NSE close at one end |
| Sectors: whose share is in which | NSE's list of Total Market of today | 750 | the same 750 and the same 22 sectors |
| Value of a company | BSE | 64 drawn by chance | all within 2% |
| 147 indices: price to profit, to book, dividend, returns | NSE's index file | 991 figures | all equal |
| Total Market, Nifty 500, the fear index | the same | 3 | 13,299.4, 23,613.1 and 13.28: equal |
| A year's change of the Nifty 500 since 2016 and of Total Market since 2022 | NSE's index files at each year's end | 16 | all equal to one decimal |
| Record of Total Market and how far below | the same, 26 September 2024 | 2 | 13,797.55 and −3.6%: equal |
| Bonds (4 to 8 years), overnight money, gold | NSE's index file and NSE's file of the day | 3 | 3,334.86, 2,645.56 and 101.67: equal |
| Shares up, down, level | NSE's file of the day | 3 | 405, 340, 5; NSE's own sum over its list 403, 339, 5 without three trusts and a stand-in |
| Foreign money, month by month in 2026 | NSDL's table of the year | 12 months | equal to the crore when counted by NSDL's day of report. The page counts by the day of the trade, one trading day earlier, and says so: its December is 29,155, NSDL's 39,027 |
| Trades on Portfolio | NSE's closes | 80 prices | 77 equal as printed by NSE, 3 after a later split or split-off (MCX, TD Power, Vedanta) |
| The list's months | counted by hand from NSE's closes, without costs | 4 | −3.79, 9.41, −1.52, −0.46; the page after costs −4.11, 9.26, −1.60, −0.47 |
| The index lines on Portfolio | NSE | 4 months, 2 indices | equal to four decimals |
| Profit of July to September 2026 | the companies' own filings at NSE | 1,202 companies | 1,193 within 3%; nine explained below |
| Sales of the same quarter | the same | 1,202 | 97.7% within 2%; the others are brewers and traders that file with the duty in |
| Profit of a share, four quarters | BSE | 46 | 36 within 3%; the others are a definition (outside owners' part, new shares) |
| Who owns the company, September 2026: founders, foreign, Indian funds | the filing at BSE | 29 drawn by chance, 87 figures | 86 equal to 0.06 points; GAIL's Indian funds 17.88 here, 17.98 there |
| Highest close of a year | NSE's file of highs | all | above it only where 1 January made a new high, or where a share was with BSE before |

**The nine profits.** Seven are a definition: of five banks and Usha Martin ours is the owners' part, HDFC Bank and Physics Wallah carry a one-off in another line.
Two were a fault in our file of filings: **J&K Bank and Glass Wall Systems** sent their filing a second time with April to September alone, and the file
held the half year as the quarter. The pages were right, because a filing counts there only where Screener's quarter says it is the same one.
But the stock page shows a filing by itself in the days before Screener has the quarter: in January it would have printed nine months as a quarter.
Of 129 filings with one long column alone 112 held the year so far. Mended: such a filing never replaces the quarter that was there, is marked
(`days` in `nse_result_parts.csv`) and is never shown by itself. The two rows themselves are read again after the merge, when the nightly job has written the new column.

**Not checked against an outside source:** the score and the places (a rule of ours; worked out by a second program on 27 December),
what Indian institutions bought (NSE is the only source, and it is where ours comes from), the falls and the years before 2012
(one outside file, compared with NSE on 27 December), the results days still to come (S399, Saturday evening), yearly accounts and cash flow
of the stock page (Screener alone), anything of Backtest (`docs/BACKTEST_RECORD.md`).
