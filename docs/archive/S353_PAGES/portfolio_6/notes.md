# Portfolio page: notes (29 December 2026, after the statistician's 14 and the critic's 20)

`portfolio.html` is one file and asks the network for nothing. Rebuild: `python data.py && node build.js` in `src/`. Figures: `pf_statistician/approved.json`; the 20 of the two young lists: `data/portfolios/holdings_december_2026.csv`.

## Where the 46 items stand
| Items | Place |
|---|---|
| 2, 3, 4, 25, 32 (lead), 42 | First screen: headline, three results, "earned under the old selling rule", the line of 24 December, the strip, one date |
| 5 | Four tabs: Result, Shares, Record, Doubts |
| 26 · 29, 30 | Folds: Every month and quarter · How was each month made? |
| 35 | Open: Who did the work (39 by name). Folds: did a few make it; what put it behind |
| 17, 18 · 15, 16, 31, 32 · 39, 40, 41 | Folds: other indices · this week, this month · other portfolios |
| 6, 7, 9, 12 | Open: What does it hold. 6 (the rest), 8: fold All columns, sortable |
| 33, 34, 36, 37 | Fold: What did it buy and sell? |
| 10 · 11, 13 · 14 | Open: sectors. Folds: always these sectors, this size · do they fall together |
| 19, 21 · 20, 22 | Open: two pieces from zero, the falls. Folds: below its high · how bumpy |
| 27 | Open: 2022 to 2025, then skill or luck |
| 24 · 38 | Under the charts and in the foot · two links beside "Can I check this?" |
| 43-46 | `?list=small`, `?list=n1000`, `?day=missing`, `?day=late` |
| 1, 28 gone; 23 waits | as decided |

**The user's five parts:** return since 1 January, months ahead: first screen and Record; sector strength, each holding's sector: Shares; days to sell: Doubts.

## Charts and what touch gives (finger, pointer, arrow keys; the line above is always filled)
Strip: month, list, index, points · 39 shares and "a few": points · sectors in two stretches · other indices · last 20 days: day, lead over 5 and 20 · 20 shares: prices, change, both parts · size and sectors by list · 2026 by day, Momentum 50 on touch · falls: both, average share, day it was back · October · below its high · years · random lists: beaten, middle, 90 of 100 · what could be sold in a day · five versions · January's list · young lists: their live months.

## Changed against table, brief or the critic's words, and why
- 84% in the smaller companies, not 85%; four portfolios since the close of 2 November (statistician).
- 15 and 31/32 share one fold. "Combined" is not drawn: its December could not be rebuilt; the fold says so.
- The index is always drawn full: the exchange's own figure. Only the years before stand on dark.
- `?day=past` says "since 23 Dec": the page's date is 24 December.
- Falls: "38 (55) trading days **after** its old high", not "below": by closes it was below on 37 and 54 of them.
- Young lists: no empty strip; their months as bars, the 20 shares, one narrow line for "nothing before".
- One name everywhere: the short ones (Everyday goods, Financials). "All columns" has one order at every width.
- "1.5, 1.4, 1.6 times" is from Ruling 2 of the statistician's vote, not in approved.json.

## Checks (last build)
Theme 0 faults · 6,893 figures and 1,819 dates at two widths and on both young lists, none different; eleven planted errors, all found · jump 0 px in 3,476 readings · nothing wider than the screen, no label on another, folds closed and open: today at seven widths, the six views at 320, 390, 1024, 1440 · every chart answers · links land open · the page is the same after the list is changed there and back · 8,862 px and 11,988 px long.
The figures check reads a number, not its meaning. 23 sentences are held word for word; a wrong figure outside them can slip through if it also stands elsewhere in the same claim. Six numbers and two dates are passed by hand, with reasons in `check_figures.js`. Figures of `past` and `january` are made up.
Ratnaveer's -33.3% was looked up: closes of 514.55, 411.65, 329.35, 296.45 on the last four days, no split.

## Least sure of
- The phone has 12 px left to its limit; any new line goes over it. Three views are over it: past 12,061, missing 12,054, january 12,613 px.
- By night the ground of the years before is only a shade darker than the page.
- The holdings bars show time, not gain.
- The young lists do not say which of their shares are past a selling line: no approved fact.
- Computer: "Before" and "Worked out" stay half empty, as does the left under "Who did the work".
- `actions.html` and the menu have no page behind them here. "Does it move to cash" belongs on the Guide.
- Not tried: a real phone, Safari, a screen reader, printing.

**30 December:** "In October 19 of the 20 fell" (twice) is now "From 7 to 23 October 19 of the 20 fell": over the whole month 13 of 20 fell (found by the statistician of the Guide). 33 and 31 presses, none moves.

**30 December:** the sector table has the figures and company counts of the Sectors page (exchange's own list: healthcare 67, construction 23; services one month +0.6, chemicals six months -5.8), and one set of names on every page: Finance, Property, Technology, Automobiles. No figure of the 20 shares moved. Checks: 6,893 figures and 1,823 dates, none different; theme 0 faults; 1,738 readings, 0 move.

**S365, 30 December.** Words a screen on the phone 135 to 123, page 12,008 to 11,293 px. On the phone only, these stand in a fold instead of beside the picture (nothing left out): 57 of 59 stretches → "Did a few shares make it?"; sectors' points → "What put it behind"; "set back to 5% every month" → "All columns"; sectors not held and "a little better the month after" → "And the sectors it does not hold?"; 41.0% and 36.8% → "How far below its high"; why another index → "Is it ahead in most months?"; how the random lists are made, and "beat all 2,000" → "Can I check this?". Shorter on the phone: the next check (stands on Actions), the 50 strongest shares, two half sentences. Selling line: both averages.
