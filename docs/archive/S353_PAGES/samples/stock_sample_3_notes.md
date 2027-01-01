# Layout sample 3: the company first, the share second (29 December 2026)

**Idea.** The headline says what the company makes and what it keeps of ₹100 of sales; the first large picture is that ₹100, split. Then down the page: what one share earned, money in and out, and only then the price. The share has a small card on the first screen, so nobody waits for "how is it doing".
`stock.html` (`?co=ITC`, `?co=RATNAVEER`), built by `src/mk.sh`. Words `src/text.js`, pictures `src/charts*.js`, figures `src/data.py`.

| Row | Where | Picture, touch |
|---|---|---|
| 0 stuck | Yellow band under the headline, only Ratnaveer | Usual day beside 24 December. The 40 earlier cases: fold under the price |
| 1 makes | Headline; "What it lives on" | ITC: one bar of five parts. Sai, Ratnaveer: a sentence, no bar of one part |
| 2 know | "Know this first" | Hotels, new shares also on the price line |
| 3 how | Card; "Share", first of three | Three bars, 1 to 12 months; bracket over the price line shows the months |
| 4 high | "Share", large line | Grey = below its high so far; level line to the first day at this price; marks = results. ITC: week ends and named days |
| 5 place | Card; "Share", third | Line of five days |
| 6 result | "Profit" | Five steps, sales to one share; under it the last 8 results days |
| 7 growth | "Profit" | Pairs, quarter or year, four measures; ₹100 in the business in the fold |
| 8 paid | Card; "Share", second | Two bars that together are as long as the price's. Ratnaveer: the reason |
| 9 money | "Money" | Two bars for three years, every year under them; the bank beside |
| 10 lenders | "Money" | One column of ₹100 a year |
| 11 owners | "Owners", dark | Pile of shares, grows with new shares; folded on the phone |
| 12 traded | "Owners" | Months; folded on the phone; Ratnaveer also in the band |

**Other income:** striped in every profit bar and in the ₹100. The line beside "times paid" appears by itself from 25% of the last four quarters' profit. Today none of the three reaches it (Sai 5, ITC 11, Ratnaveer 19); it stands on ITC's profit of a year ago: 45%.

**Left out or changed**
- "Sector's middle 47, 33" is a sentence, not a mark. "Middle move of 654 shares" left out: one comparison too many.
- Place: five held days over six months, not a year. The yearly series ends at 1 for Sai Life, the approved place is 4.

**Figures I took myself** (not in the approved list)
- The ₹100: yearly table, twelve months to September. ITC's five parts: its filing of March 2026.
- Profit without other income for each share: `profit_xoi.parquet` over the approved count of shares. July to September: Sai 4.49 against 3.47 (+29%), ITC 2.98 against 3.66 (-18%), Ratnaveer 2.54 against 2.61 (-3%). Older years: other income less that year's tax.
- 5, 12, 11, 45, 19, 6% other income; lowest and highest price of 12 months.
- No quarter shown has a tax outside 0 to 60%. Ratnaveer's January to March 2024 has (-1%), Sai's April to June 2024 too (-25%); both lie before the eight quarters shown, but inside a year in "By year", which uses that year's own tax.

**Please check**
1. Ratnaveer: the rule turns +11% into -3%. In whole crore small figures are rough: its filings' exact ones give -1%. The headline says only that it did not rise.
2. Ratnaveer, 12 months: approved 93.5, its own price file gives 92.7 (six months 63.2 and 62.5). I print +93.
3. Sai Life, 12 months to September without other income: +39%, as filed +29%. Row 8 uses +29 (profit as filed); the pairs give no per cent for that bar.

**A bank:** the ₹100 of sales, steps, margin, money and lenders go. The headline keeps only what it does; the first picture becomes income and profit a share by year; "Money" is one sentence, so three tabs. This idea loses most on a bank: 117 companies of the 750.
**Listed two months ago:** card "since listed" beside the market; no per cent in the pairs, only bars it has; "Paid" and "Place" give their reason in words; "Money" says when the first yearly figures come. The ₹100 needs four quarters.

**Orange** is this company here, on other pages the list. ITC is on no list: a decision for the theme.

**Least sure of:** the ₹100 for ITC (sales without excise duty); whether five steps are one too many; grey owners' pile, four tones apart; three headings of three lines on the phone.

**Checks:** `jump_all.js` (three companies, 320, 390, 1280), `touch.js`, `check_figures.js` (each number is looked for in the approved lists and series: it finds a stranger, not a right number in a wrong place), `theme_check.js`.
