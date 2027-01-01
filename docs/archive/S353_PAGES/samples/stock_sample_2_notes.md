# Stock page, sample 2: five questions, a short answer each, each opens into its part

**The idea.** The first screen is the page in small: name, price, five questions with an answer in four words, the figure behind it and a small picture. A touch leads to the part, whose heading is that answer and whose first picture is that small picture, large. Whoever stops after the first screen has read the page.

| Row | Where | Picture, and what a touch gives |
|---|---|---|
| 0 stuck | Yellow band above the name; link to part 5, where "Can I sell?" then stands first, open, with the 40 earlier cases | Months of trading, 24 December in yellow |
| 1 makes | Line beside the name; ITC's five parts in part 2 | Two bars of 100, earned and sold: crore of each part |
| 2 must know | Marks on the price line, notes under it | |
| 3 own doing | Part 1 | Share, sector, market over 4 periods; its 250 days sorted, 24 December dotted |
| 4 high, since when | Part 1, the large line: high, level back to its first day, shade below the high, results marks | Day, price, distance; a results mark opens that result in part 2. "Shares that far below": fold |
| 5 place | Under the name, and part 1 | Line of the year. Ratnaveer: five dots |
| 6 last result | Part 2 | Four steps, with and without other income; its last 8 results days |
| 7 growing | Part 2 | Each quarter beside its twins, other income hatched; quarters or years; a share, profit, sales, margin. Touch: also against the quarter before. Earned on ₹100: fold |
| 8 paid | Part 3 | Price, profit, times; times day by day. Stuck: the number of shares |
| 9 money | Part 4 | In and out as two bars, the gap named; year by year |
| 10 lenders | Part 4 | Columns of 100 by year |
| 11, 12 | Part 5, on the phone the pictures are folded | All shares as one column, four groups; 13 months |

**Changed.** Row 10: all years instead of one bar. Row 11: columns instead of lines, so new shares show as height. Row 6 before row 7, as in the table. Growth in headings is without other income, as filed beside it.

**Other income.** The line "x% of this profit is other income" stands beside the times from 25% up. Last four quarters: Sai 5, ITC 11, Ratnaveer 19, so none shows it today; touch ITC's line between May 2025 and May 2026 and it says 44 or 45%.

**Left out.** Loans half a year ago as a picture (in words). Sector's middle for Ratnaveer's times (not shown while stuck). The two sentences the table proposes to drop.

**Figures I took myself.** Growth without other income: `profit_xoi.parquet`, for each share = approved profit a share x that part. Years the same way from the held year table. A quarter with tax outside 0 to 60% is drawn as filed and says so (Sai June 2024, Ratnaveer March 2024); I did not take the whole company as filed. ITC's parts: filings of March and September 2026. "On the list": holdings of December. The steps before and after tax.

**A bank.** Same five questions. 2: income and profit a share, no margin, no steps, nothing hatched. 4: the sentence "it lives on borrowed money" and money in the bank go; the small picture becomes own money for each ₹100, else the row says "not held yet". **Listed two months ago.** 1: the line since listing beside the market, no fall. 2: the quarters it has, in rupees. 3: "after four quarters". 4: "first yearly figures in May". 5: owners at listing. The five rows stay, so the first screen never has a hole.

**Least sure.**
1. Ratnaveer "3% less": the held table is in whole crore. From the filings it is about -1%, Sai +30, ITC -19 (printed: +29, -18). The site needs crore with decimals before this goes live.
2. My 25% bar cut: ITC, March 2025, is drawn with a break (₹15.76 on top), or all others would shrink to a quarter.
3. Place line: rebuilt, off by up to three places (24 December: 1st rebuilt, 4th held; I print 4th).
4. Ratnaveer on the phone: the band pushes answer 5 below the first screen.
5. The phone page is 12 to 13 screens long. If that is too much, fold "ordinary day" and "session after each result" first.

**Checks.** `check_figures.py`: 371 figures in words, none unknown; 18,713 read by touch and in tables, 2 unknown (axis marks 1,500 and 2,000). `touch.js`: 14 of 14 pictures answer by finger and by pointer, none moves; switching company holds the picture; 7 widths, nothing outside. `jump_page.js`: 11,697 readings, 0 move. `theme_check.js`: 0 faults.
