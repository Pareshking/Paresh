# Portfolio, sample 1: the reader's doubt comes first

**Idea.** Three kinds of result, three inks, everywhere on the page: full = recorded, striped (as a line: dashed) = worked out in October, empty = the years before. The first screen sets the three side by side on one scale, most believable first; 2025 is one of the three, so nobody can miss it. The tabs follow the reader's doubt: Result, Doubts, Shares, Limits.

| Row / the user's part | Where | Picture |
|---|---|---|
| 1 **since 1 January, split** | first screen; Result, open | twin bars; two lines, a wall between them, each from its own zero |
| 2 **months ahead, split** | Result, open | one bar a month: 50 empty, 9 striped, 3 full |
| 3 2025 | first screen; first of the Doubts, open | twin bars by year, 2025 marked, then a break |
| 4 held and gone | Shares, open | one bar a share, two groups |
| 5 behind and back | Shares, folded | twin bars, five sectors |
| 6 a few shares | Doubts, open | one place a share, worked-out above, live below |
| 6b January's list alone | Doubts, folded | twin bars; 2026 without a figure |
| 7 falls | Result, open; grey bands in the two lines | hanging bars |
| 8 what it holds | Shares, open | table; bar "held since" turns from striped to full on 30 September |
| 9 **sectors 6 months, 1 month; each holding's sector** | Shares, open; a column in the table | two bars a sector, one word |
| 10 character | Shares, folded | five strips, twelve lists |
| 11 trading, tax | Limits, open | three lines of ₹100 |
| 12 **days to sell** | Limits, open: the heading | one bar a list |
| 13 luck | Doubts, open | five ranges, the rule's mark |
| 14 other start | Result, folded | table |
| 15 other lists | first screen, one line | none |
| 16 can I check | Doubts, open | five bars, one a version |
| 17 cash | Shares, folded | sentence |

**Moved against the table:** 9, 12, 13, 16 are open: the first two are the user's, the others are the doubt itself. 5 is folded.

**The switch** is in the header, as on the Dashboard. `sample.html?list=small` and `?list=n1000` show a young list: finished months as a table, the two worked-out kinds stay as empty places that say "Nothing for this list". Shots: `*_young_*.png`. Parts that need years are then left out, not shown empty.

**Touch.** Two lines: day, kind, both values. Months: difference, list, index. Falls, years, luck: the row's values. A few shares: name, both parts apart. Sectors: its shares by name, weight, both strengths. Held and gone: name, points, sector. Lists: the day's limit. It works already (tapped on four).

**Left out:** one figure for 2026, wherever the file has one (50.4, 54.3, 54.5, 14.9): the years break off, luck says "all", January's list says "ahead". The rule's own yearly figures in luck and in 6b differ a little from row 3 (other start days); 6b says so, luck prints none. The share-by-share trading table of row 12.

**Check.** `node src/check_figures.js`: 4,488 figures, 1,188 dates, both widths, folds open, every reading position; none differs. Of seven spoiled figures it found six: it cannot see a right figure in the wrong sentence (57 of 59 made 51 of 59, both are in the claim). Sentences I read by eye. Number words are not checked.

**For the statistician:** in luck the mark for 2026 stands at a place on the scale that joins both kinds of months. For the smaller companies the Dashboard has −7.4% against +8.3%; your file has only the two months, so the large figure is missing there. "Nothing for this list" means: nothing in your file.

**Least sure of.** Whether striped and empty are told apart in the thin month bars on the phone. Whether four open doubts are one too many: the exactness part is the driest. The 20 rows make three screens on the phone. The theme check finds small faults: spacing of shared parts set in sample.css. Night looked at for the first screens only; 320 px does not overflow.
