# Backtest, layout sample 2: the rule as a sentence (30 December 2026)

The page opens with the rule in words; the underlined words can be touched. Beside it stands what that rule made, against the old rules and the Nifty 500. After a change the same place answers in words first. A strip of 500 places under the sentence shows what the words mean: bought, kept, sold.
The bar's choice (January rules, old rules, other rules) goes with the reader, so the rule shown is never in doubt.

## Where everything stands
| Row (one table), B | Where | State, picture |
|---|---|---|
| First screen, B0 | Rule | open: sentence, strip of places, two columns of bars, growth |
| 1, B1 | Rule | open: three lines; dividends, equal list, fund: fold in Shares |
| Gain and pain (your wish) | Rule | open: "It would have given / cost", ten rows of bars |
| 2, B2 | Past (dark) | open: depth under the last high, a sum to type; nine falls: fold |
| Cash, B18 | Past, under the falls | open: 330 bars, and what it spared and missed |
| 3, B3 | Past | open: 28 pairs; press a year for its months |
| 4, B4 | Past | open: rules divided by index, five waits shaded |
| 5, B5 | Past | open: each start month a stroke, rules up, index down |
| 6, B6 (Dashboard) | Past | fold: four bars; the dots of the months are not drawn |
| 7, B7 | Luck | open: three clouds of 100 dots, the luckiest ringed |
| 8, B8 | Luck | open: 165 dots; a pressed dot goes into the sentence |
| 9, B9 | switch at the growth picture; lines in Shares | open |
| 10, B10 | Shares | open: 329 months as dots, five averages |
| 11, B11 | Shares | fold: eight waits as lengths |
| 12, B12 | Shares | open: 1,445 strokes, best tenth, without the best and worst; table and groups: folds |
| 13, B13 | Shares | open: three blocks of 100; 5 to 40 shares, given above, fallen below |
| 14, B14 | Shares | fold: two halves with the band of chance |
| 15, B15 | the sentence and the sheet of rules | always |
| 16, B16 | Shares | fold: works for 330 month ends |
| 17, B17 | dark end of the page | open |

**The eight results.** 1: Rule, Past. 2: Past and its folds (halves, 2010, 2020, calendar, falls). Rising, flat, falling months: in "given". 3: Past, "Five years at a time". 4: Shares. 5: Shares, fold. 6: Luck; reshuffled years is an outline. 7: Shares, "With dividends ..."; eight sets in the sheet. 8: Shares folds, end.
**Settings.** In the sentence: shares, months, place, review, cost, list. In the sheet, five groups with a search: which shares may be bought; how strength is measured; when a share is sold; how the money is shared out; money, costs, orders. Configuration's rules and limits are in the same groups.
**From Portfolio.** Which rule closed each purchase: fold with a picture. January's list left alone: outline.

## What works
Number, months, place, review and cost; number with months (60 pairs); all 165 tested changes by search or by dot; the eight sets. Everything else says "Not in the sample". Two other changes at once: "Not tested", with a way to each one alone. For the old rules the falls and the years follow; elsewhere a line says the picture is still the January rules'.

## Checks (scripts in src/)
- `check_figures.js`: every sentence, axis and reading in twelve states, about 87,000 numbers (in the four longest pictures every third reading), against approved.json and its series: none missing. It proves a number is in the file, not that it stands beside the right words; small whole numbers would pass anywhere. I wrote each pair from the file; nobody has read them a second time.
- `jump_page.js` 320, 390, 1280: no reading moves a picture. `press.js` 390: nothing moves. `check_layout.js`, eight widths: in order, but at 320 px the sentence takes five lines. `check_use.js`: twelve changes on the phone.

## Mine, not the statistician's: please check
- Odds for the eight sets come from `5_sets_tries_luck.json`; he named only their returns, fall and verdict.
- "Orders a year" after a change is twice the purchases; ₹34,500 for the old rules is 100,000 less 65.5%.
- "Worse" is put as "clearly behind in both", 10 of 100 or fewer: true for all 165.
- The filters in the second sentence (20%, 50-day) are from the Screener page. "Off" and "None" in the sheet are read from the list of tests, not from the engine.
- About 150 old share names are written from memory, for example Birla Global Finance.

## Least sure of
- "These months" says little until it is touched.
- The page is long: 13 screens on the computer, 19 on the phone.
- On the phone the growth picture starts below the first screen; the strip and the bars stand in it.
- A changed rule has no growth line: no file holds one.
