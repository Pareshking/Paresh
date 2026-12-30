# Screener: notes (30 December 2026)

`screener.html` is built by `src/build.js` from `screener.body.html`, `.css`, `.js` and `data.json` (`src/data.py`, from `scr_step6/rows*.json` rebuilt at 08:25). The test's numbers stand in one line, `RULE` in `screener.js`; `near: 5` ("close") is not yet confirmed (S369, item 3).

## Changed against the table, and why
- **The test's rules (rows 19, 20):** place now, a month and three months ago, all of 750; the place among those that pass stands alone, "of 212". The deepest fall moved to Returns: it is no rule of the test.
- **Room (New 2):** no "falls 4.5% more and it is sold". Card: "The test's price line stands 4.5% below its price, at ₹904 … Checked on 30 December. Its place can also sell it: 50th, line 90." I wrote "below its price", not "above the line": 4.5% is counted from the price; from the line it is 4.7%.
- **"Held" reads "On our list".** On the phone an orange dot, named in the head of the table.
- **The card says where any share stands,** in six wordings. One is mine: a share that passes but is not among the 20 strongest "The test would keep it, but would not buy it now". "May buy it" would contradict the row under the 20th.
- **His own order:** both marked rows, "On our list", room, the places before, the two "best 50" wishes and "What is a place worth" go; the head says "your order"; the way back is in sight.
- **What a place is worth:** 53 and 50 in 100, the 750 since November 2021, not the approved sentence's 54 and 51 (Nifty 500 since 2010). The 60, 37, 22, 14 were already of the 750: counted again.
- **"New in the best 50: 22, usually 24"**, counted again (61 months; 20 to 29).
- **Ten filters:** sales and profit growth are one group; flags and "fails a filter" are one.
- **"Could hardly be sold on 24 December",** not "could not": ₹6.7 crore did change hands in Ratnaveer.
- **Kept wish:** 6 new, 6 gone: what the rows give since 23 November, not the brief's 6 and 4.
- **Healthcare 67 companies, 30 new highs,** the approved text 68 and 31: Sudeep Pharma stands under Chemicals in the rows.
- **Added:** "What if the months counted otherwise?" (from Configuration), a page part "Many shares, or one bet?" beside the map.

## Left out, or not in the rows
- Nifty 1000 and the 405: whose shares our lists hold is not in the rows, so no orange and no room there. Times of profit, profit a share and "keeps" exist for the 750 only; in the 405 "Worth" and 12 months take their columns. Traded a day is missing for 83 of the 405: "–".
- Compare two to five shares (New 6): later, as decided.
- The arrow of the order stands from 1200 px on; below, the head is underlined.
- Watchlist, Backtest, Data and Guide are not drawn yet: their menu links end at the foot of this page.
- Entry dates before 1 October 2026 are marked "worked out afterwards".

## Checks
| Check | Result |
|---|---|
| `theme_check.js` | 0 faults |
| `check_figures.js`: every cell, choice, card, fold, 30 pairs, by a second way | 89,393 compared, 0 differ |
| `spoil.js`: ten values changed | 10 found |
| `otherday.js`: 30 shares changed, shuffled, other dates | 89,419 compared, 0 differ; no old date left |
| `check_use.js`: keys, sheet, back, links, search, own order, 1440 and 390 | 180 tried, 0 not so |
| `check_layout.js`: 320, 360, 390, 430, 768, 1024, 1200, 1280, 1440 | 606 looks, 0 faults |
| `bar.js`: choices cut by the bar's fixed height | 528 groups, 0 |
| jump 320, 390, 1280 | 752 readings each, 0 move |
| press 390 | 29 pressed, 0 moved |
| Wider than the screen, nine widths | none |
| Words outside table and folds on a phone screen | 60 at most |
| Redraw after a wish, computer, middle of nine | 17 ms |

`drift/one.js`:

| | Screens | Words a screen | Pictures | Whole width | Colour | First picture |
|---|---|---|---|---|---|---|
| Dashboard, computer | 15.8 | 238 | 17 | 4 | 2.46% | 805 px |
| This page, computer | 5.2 | 237 | 1 | 1 | 1.58% | 3,138 px |
| Dashboard, phone | 18.8 | 106 | 13 | 0 | 2.56% | 993 px |
| This page, phone | 6.2 | 117 | 1 | 0 | 1.71% | 3,458 px |

The table with its small bars is not counted as a picture; the map stands under its first 50 rows, as asked.

Least sure of: `near: 5`; the bars of "place" (a scale of steps, not of equal places); whether readers open a row rather than only touch the name.
