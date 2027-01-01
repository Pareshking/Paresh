# Stock page, step 6: the statistician's check (30 December 2026)

Counted with my own scripts, `stat/a_` to `g_`. Prices of 24 December.

## Findings, worst first

| # | Where | It says | Print | |
|---|---|---|---|---|
| 1 | Ratnaveer, part 5, heading and line | "The founders hold as many shares as a year ago, but a smaller part. … none of the 58% went to them." | **False by the page's own table:** 2.69 crore in September 2025, 3.25 now (+21%); 0.56 of the 3.09 crore new shares are theirs. "The founders hold more shares than a year ago, but a smaller part." / "3.25 crore, a year ago 2.69. As many as before the new shares of August, so their part went from 45.5 to 38.7%." | **must** |
| 2 | ITC, part 2, quarters and years | "One of the last four quarters beat the year before"; Jan-Mar 2025 +26%, Jan-Mar 2026 −14%; year to March 2025 +11%, 2026 −6% | The low tax (8%) of the quarter with the gain is taken for the business too: it reads 5,648 crore, at the usual 25.5% about 4,540; the year 20,097, about 18,100. Then Jan-Mar 2026 is **up**, not down (operating profit +6%), the year to 2025 about the same, 2026 about +5%. "Two of the last four quarters beat the year before"; no per cent against Jan-Mar 2025 or the year to March 2025, both hatched: "holds a one-off gain; not comparable" | **must** |
| 3 | Ratnaveer, part 4 | "In the last of these years the business itself lost 48." | It made a profit of 64 that year. "… the business itself used up 48 crore of cash." | **must** |
| 4 | Kotak, part 2, "Income" | "₹73,545 of income", under "Other income is part of a bank's business, so it stays in" | That is interest alone. "Interest earned"; or all income: ₹1,15,822 crore, last quarter 29,427 after 24,902, +18% (not +15%) | **must** |
| 5 | Ratnaveer, money traded by month | May 29, June 14, September 172, December 2025 19 | **The mend was the fault:** `raw_daily_2010_on.parquet` repeats the day before on 12 market holidays (25 December, 26 January, 1 and 28 May …). Without them: **37, 12, 184, 18**; the other months stand. Before the fall: 142; 141 as approved may stay | **must** |
| 6 | Young share, place and its fold | "A place needs three of five periods, so at least six months" | Not the rule (`settled.md`, "Also found"). "A place needs 63 sessions of prices; this share has 45." | **must** |
| 7 | Kotak, the session after each result | "Jan-Mar 2025: 7 May 2025, +1.0%" | Our file says Tuesday 6 May, 36 days after the quarter; its eight others are Saturdays, after 18 to 32. On Monday 5 May it fell 4.6%. I remember 3 May, without a source. Leave the row out until confirmed | should |
| 8 | ITC, part 1 | "The market fell 1%. This fall is its own." | Its sector fell 11% beside it. "The market fell 1%, its sector 11%, ITC 27%." | should |
| 9 | ITC, its parts | "Of each ₹100 it sold": cigarettes 41 | These sales hold ₹11,045 crore of excise duty (filing, March 2026); elsewhere the page leaves it out. Without it **33, 27, 24, 10, 6**; or write "with the excise duty it passes on" | should |
| 10 | Kotak, its place | "31st of the 212 that pass", no word on the year | Sai Life gets its bad weeks, Kotak not. Add: "In 42 of 54 weeks it stood outside 90 or did not pass." | should |
| 11 | "How to read it" of the place | "within 2 places of what the test held in 96 of 100 cases" | Checked for places 1 to 40 only; Sai Life's line goes to 183rd, Kotak's to 350th. Add "among the first 40" | should |
| 12 | Place, "of 212" | 212 for 24 December, in a table whose 53 other weeks count only what can be bought; Actions prints 210 | In picture, table and heading 210; the rule line keeps 212, with "two held shares counted in" in the fold | should |
| 13 | "How its place is made" | "before it was 129th six months ago" | Counts today's 750 back; the picture says 91st that week, among those that pass then. Add "counted over today's 750" (405) | should |
| 14 | Ratnaveer, part 1 | "the middle smaller share of capital goods +25%" | Of **today's** list; the others use members of the first day. "… of today's list" | should |
| 15 | Kotak, sector, 6 months | −9% | With the members of 24 June: **−10%** (−9.6). The rest stands: −4, −6, −9 (−4.4, −5.7, −9.4) | should |
| 16 | Kotak, years and quarters | year to March 2026 −13%; Apr-Jun 2025 −40% | Apr-Jun 2024 stands 40% above the quarter before and falls back at once: looks like a one-off, filing not read. No per cent against it | should |
| 17 | Ratnaveer, 200-day line | ₹289 in the picture, "about ₹290" in the rules | "about ₹290" in both | should |
| 18 | Kotak, next session | "+2.4%" alone | "+2.4%, the market +0.9%", as for the others | could |
| 19 | Sai Life, part 1 | "everything here covers two years" | Parts 2 and 4 begin in 2019. "the price covers two years" | could |
| 20 | Reading aloud, last result | "as filed +17% +31%" | "+31%, as filed +17%" | could |

## ITC's highest close: 480 is right

- Printed that day, 26 September 2024: 522.75. The hotels left on 6 January 2025: close 481.60, then 442.65. Our rule (DATA_CORRECTNESS, decided 13 October 2026) is close over the last close: **x 0.9191 = 480.47**, 38.3% below, in the long file the page reads.
- 490.03 is 522.75 x 0.9374: the factor of the outside list of highs. `recent_adjusted_close.parquet` uses it in its weekly closes before January 2025 (so the 27th, a week's end).
- **No sentence of ITC changes.** With 490 these would: 39.5% below, two years −34% from ₹448.50, 31 times then, −29% for each rupee, x 0.937; "June 2017" stays.
- **To mend elsewhere:** `all_time_highs.csv` and the ranking's "% ATH" (−39.5) must follow, or the Screener contradicts this page.
- A rule, not a fact: by the hotels' first close (₹171.85, one for ten) it would be 504, 41% below.

## Kotak's words

Every figure counted again; right but for 4, 7, 10, 15, 16 and 18. The rule line (519.70, 438, 424, 31st) is the same as on Actions and Portfolio.

## Counted again and right

- **Places:** 54 weeks of Sai Life, ITC and Kotak with the members of each day: every place the same.
- 71 + 9 + 5 + 15; middle company 8.0; 12.15 x 74 = 899, 16.90 x 133 = 2,248; ITC 14.54 x 30.2, 13.45 x 22.0. Yearly profit without other income: all 27 years follow the rule from the company tables; only ITC 2025 misleads.
- 44 of 67, 9 of 43, 27 of 117, 26th of 83; changes over 1, 3, 6, 12 months, falls 19, 37, 20 and 31%; 157, 378, 735, 19; Sai Life's, ITC's and Kotak's months; all rows of money, lenders, owners, results days against `approved.json`: 0 wrong. Every chart read first, middle, last.
- Same as Dashboard, Actions, Portfolio, Sectors: price, place, since when, gain, distances, market value. Only 210 and 212 differ.

**Strongest:** the rule line: right for all four, and the same on Actions and Portfolio.
**Weakest:** years and quarters beside a one-off (2, 16), and sentences written past their own table (1).
**Not checked:** filings before March 2026; Kotak's 2,988 times since 1999; Ratnaveer's 17 weekly places; the 40 stuck cases, "60 and 14", "40 and 71 in 100" (taken as approved); the made-up share; Sharpes (read, not recounted to the digit).
