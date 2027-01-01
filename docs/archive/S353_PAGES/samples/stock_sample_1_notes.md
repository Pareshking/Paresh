# Stock page, layout sample 1: the price line as the spine

**Idea.** One dark band carries the price line: large at the top, then small and fixed over the page as you read on. Results, quarters and owners stand under its dates. Touch any date below, and the small line shows the price of that day.

| Row | Where it stands | Picture | Touch gives |
|---|---|---|---|
| 0 stuck | Yellow box over the band; row 12 follows the band | hollow dot, pale last days | fold: 40 earlier cases |
| 1 makes | The line above the headline | ITC: 82 and 72 of 100 boxes, unfolded | the filing's own words |
| 2 notes | Numbered flags on the line, the same numbers under it. ITC's base effect stands under row 3 | flags | |
| 3 own doing | First of three answers under the band; second: the last day among 250 | three bars; 250 strokes | four periods; each day |
| 4 high, level | In the band: shade below the highest close so far, arrow to today, level back to the day it first cost this. ITC folds "what became of such shares" | the spine | price, the day's move, distance from the high, the result of that day. "12 months" adds the Nifty 500 |
| 5 place | Third answer | five points, a line at the 90th | place that day |
| 6 last result | Profit: four steps without other income; an open mark shows "as filed" | steps | both figures |
| 7 growth | Pairs, other income striped on top, under them the session after each result; by year. Then "left of 100", "earned on 100" | pairs; bars | per share both ways, a year before, the quarter before, the session. Total, sales, margin in Figures |
| 8 paid | Profit: one length, two parts; beside it the times, day by day. Ratnaveer: one sentence | bar; line | rupees; each day |
| 9 money | Money: two bars of one scale, made of three years, the gap named; every year folded on the phone | bars; pairs | each year |
| 10 lenders | Money: a column of 100 for each year | columns | each year |
| 11 owners | Owners: one sentence; picture folded on the phone | bands | shares, per cent, holders |
| 12 traded | Owners, folded on the phone; at the top when stuck | bars | each month |

**Changed.** Row 11: bands instead of lines, so that new shares show as a thicker whole and the founders' band stays as it was. Row 5: five held places, not the weekly line, whose last point (Sai 1st) differs from the held 4th. The dark ground is used at the top; the theme keeps it for the end.
**Left out.** From row 3 "19 shares as calm as Sai fell 53%" and "the market explains 10 of 100", as proposed. Row 12: "41 in 100 faded" only for Sai. Row 6: the filing's 3.07 for Ratnaveer. Row 10: loans half a year ago stand in the sentence, not on touch.

**Other income.** "x% of this profit is other income" appears from a quarter up, beside the times of profit. For the latest four quarters none of the three reaches it (5, 11, 19 of 100); ITC's times from May 2025 to May 2026 do (45%), and there it stands in the picture. Growth in four quarters under "paid" stays on the profit as filed.

**Figures of my own** (`src/data.py`, `src/own.json`): growth, steps and profit per share without other income, by the rule of `work/profit_rule`; other income of the last four quarters; the gap of row 9; the range of the margin; daily moves and highs from the held closes.
- The rule counts in whole crore. From the filings themselves: Sai +30% instead of +29%, Ratnaveer -1% instead of -3%. For small companies use the filings.
- Ratnaveer's 6 and 12 months come from the line on the page (+63%, +93%); the older three-bar file says 63.2 and 93.5.
- Orange dot (Sai is on the list) and "90th, the last place kept" are from the finished Actions page. Headlines shorten approved sentences: they need the statistician's eye.

**A bank.** Band, three answers and owners as here. Row 6: two bars, a year ago and now, no steps. Row 7: income and profit a share, no stripes, no "left of 100". Row 8 as here. Money holds one sentence on borrowed money and bad loans; its tab stays.
**Listed two months ago.** The band begins at the listing, beside the Nifty 500, without shade, level or arrow. "Not ranked yet" for the place, no ordinary day. Only the quarters it has, in rupees; row 8 absent; money "first yearly figures in May"; owners at the listing as one bar.

**Checks.** `check_figures.js`: 280 numbers in the sentences, 0 not approved or listed as mine; 19,822 met on the page and by touch, 0 outside the lists (this second count is loose, as the series hold many numbers). `jump_page.js` at 320, 390, 1280, three companies: 17,139 readings, 0 move. `switch.js`: real taps, nothing shifts. No sideways scroll from 320 to 1440.

**Least sure of.** Whether a fixed line of 70 px on the phone is worth its room. Whether ink for the company is warm enough beside blue and orange. Row 6: two growth figures (29 and 15) in one heading ask for a slow reader.
