# Indices and Sectors, sample 1: you pick one, the page is about it

**Idea.** A list in the header ("Your index", "Your sector") and the rows of the first picture choose one; headline, answers and pictures follow. **The one picked is dark, the market blue, all others grey and never absent:** each of the three answers on the first screen stands on a line where every other index or sector has its mark. Who picks nothing reads the Nifty 500 and healthcare.
Files: `indices.html`, `sectors.html`, `?pick=smallcap250`, `?pick=finance`. All of it works.

| Indices: row / the user's part | Where | Picture |
|---|---|---|
| 1 **latest day** | Yours, first screen | six rows, a bar each; week to year beside it (phone: day and year, rest one touch away) |
| 2 **own past, now and a month ago** | Yours one line; Past open | six rows on three yardsticks, filled and empty diamond |
| 3 **style** | Better, open | four groups of three bars |
| 4 clever against plain | Yours one line; Better open | four named rows, all 24 on a button |
| 5 which to measure by | Yours (words); Years open | columns, one a year |
| 6 last year's best | Better, open | pair of bars a year |
| 7 **dear or cheap** | Yours one line; Past open; list | six lines, three marks each; medicines and IT as the two ends |
| 8 records | Past, open | one mark an index by month |
| 9, 11, 12, 13, 14, dividends | Better, six folds | table, boxes, bars |
| 10 **ten-month average** | Years, open (table: folded) | two lines, the rule dashed |
| list of every index | Better, last fold, sortable | none |

| Sectors | Where | Picture |
|---|---|---|
| 1, 2, 3 strong, how many, one company | Yours: three strongest, three weakest, yours; All: 18 rows | bars, bar of 100 with a mark for 23 Nov, bar of the largest |
| 4 my share | Yours one line; Share open | a dot a company, a line to move |
| 5 does a lead last | All, open | 11 boxes a period |
| 6 lifting | Share, open | rows of points |
| 7 falls, waits | Falls, open | two bars a row |
| 9, 10, 12, 13, 14 | Share, folds | bars, tables |
| 8, 11 | Falls, folds | boxes |

**Nifty 500:** drawn as one of six rows and as the page's own choice. If it replaces the Total Market, one row goes, nothing else changes.

**Touch.** Yardsticks: both days, the level. Dear: three places, times profit. Records: name, date, change since. Styles: points, own change. Best: both years, two names (all five in Figures). Ten-month: both sums. My share: how many did worse.

**Left out, for the user to decide.** A "with dividends" switch (only yields are approved). Funds by name, funds' yearly gap, 35 different things, joined or left an index (not approved). The names of companies above their average, or beside my share (not in the file). Media, utilities, paper, diversified: named, not ranked. Bands since 2010 (three dates only). In the list, an index whose companies changed on 30 September has no place, only the day and the jump.

**For the statistician.** (1) S4's sentence says 12 of 100 in healthcare, its own table 8 of 73 = 11: I print 8 of 73. (2) I9 says 3% "above" the index, the one table "away". (3) S1 counts 72 healthcare companies, S2 68, S4 73: each stands with its figure. (4) Four headlines are mine, made from approved figures: "Only the Smallcap 250 is nearer its high", "Which is yours? The one of your companies' size", "Value trails over one and three", "It did once. Since 2021 it is a coin".

**Checks.** `src/check_figures.js`: every figure, two widths, all 24 picks, every reading: none differs; it cannot see a right figure in a wrong sentence. `src/look.js`: 320 to 1024 px, night, a tap on ten charts: nothing moved, nothing wider than the screen. The theme's own check names 11 places in `ix.css`: spacing, and the choice list in the header, which the theme lacks.

**Least sure of.** Whether the grey marks on the three lines are understood without touching. Whether "points ahead of the market's middle company" is a headline a stranger grasps. Links to other pages lead nowhere yet.
