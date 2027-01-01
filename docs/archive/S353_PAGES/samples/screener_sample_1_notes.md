# Screener, layout 1: the table with a filter bar

**Idea.** One bar over the table: ten names of filters, and under them, in one place of fixed height, the choices of the filter that is open, each with the number it would leave. No panel opens or shuts, nothing lies over the table, the rows answer in sight. The bar's names and the head of the table (with the count, "13 shares") stay on the screen while one reads down.

## Where the nine rows stand
| Row | Where | Form |
|---|---|---|
| 1 which fit, how many | First screen: "13 of 750 fit", bar, table | Count on every choice; four sets of columns: Overview, Returns, Against the Nifty 500, Growth |
| 2 new highs, lows | Sentence and both counts under "Ready wishes", first screen; part 2 | Bars by sector; a line opens into names, date, place |
| 3 many or one bet | Sentence beside the headline; part 3, follows the wish | Bars, thin line = picked blindly; touch narrows the table |
| 4 worth of a place | Note under "Place"; row's card; part 4 | Sentence open, table and bars folded |
| 5 what holds | Notes under "Traded a day", "Ordinary day"; part 4 | Folded bars |
| 6 less against profit | Column with a mark; part 4 | Cloud, folded. No filter |
| 7 trust a row | One sign beside the sector, words in the card; filter "Marks" | "Leave out stuck, restricted, very young", off at first |
| 8 what it would have earned | Part 4 | Sentence open, the second folded |
| 9 not here | "Find a name" answers in words; part 4 | Ratnaveer, AGI Infra, Hubtown by name; all others one general sentence |

## The user's six points
1 highs and lows: ready wish, sentence, part 2, filter, `?hl=high`. 2 both filters: first choice, one touch, 210, File beside it; its sectors and sizes in the headline's sentence and part 3; `?pass=1`. 3 one sector: `?sec=healthcare`; "Returns" shows 1, 6, 12 months. 4 growth: columns and four filters (three at +20%, one "keeps more of each ₹100"). 5 Best mix: ready wish, 174, "practice", record from January 2027. 6 three lists: top; 1,000 and 405 show the count and say the rows are missing in the sample.

## 0, 3 and 750 rows
0: "None fits", and what each filter, let go, would give (`shots/*_rows_0`). 3: the rows, then the same offer (`_rows_3`). 750: the first 50 (phone 25), "Show more" or "All"; the last row is never covered (`_rows_750_end`).

## Speed
From the touch to the finished layout, 750 rows, 390 px, processor slowed four times: filter 34 to 74 ms over four runs, sorting 41 to 75, other columns 41 to 71. "All 750" at once: 0.7 to 1.5 s, the one slow touch. A filter always draws only the first 25 or 50 rows.

## Checks
`src/check_figures.js`: 25,633 figures (every count, every cell of the 750 rows in four sets of columns, the sentences), none differs; a copy with one spoilt figure was caught. `src/check_card.js`: the cards of all 750, the file, the address. `src/check_still.js`: 234 presses at each of six widths (320 to 1440), nothing moves, no note cut. The shared `jump_page.js` found no open chart (the only one is in a fold), so the cloud is tried in `check_still.js`.

## Found in the data
- `rows.json` is rounded to a tenth: "ahead of the Nifty 500" counted from it gives 299, 264, 330 and 146 over all three. Approved are 301, 264, 331, 148. The file keeps the sign of a rounded zero (Lenskart, Ceigall, Bectors Food 0.0, a small lead; Narayana Hrudayalaya -0.0, a small lag); counted by sign the page meets the approved figures. **Samples 2 and 3 meet the same trap.**
- Greaves Cotton and Cohance Lifesciences keep less than nothing of ₹100 (-0.4, -0.3) and yet have a price in times of a year's profit (110, 485). Two ways of counting profit, or a fault: for the statistician.
- Best mix: its own order skips the last five days; `rows.json` lacks that, so the wish shows its pool in our usual order and says so.

## Left out, or changed
- The arrow beside the place is "was 13" in words. The date of each figure stands in "How old each figure is", not in every head.
- "6 new, 4 gone" of a kept wish: only told, a sample has no yesterday.
- The usual move of a place in the card, not its line over a year.

## Least sure of
1. On the phone ten filter names run off the right edge; five are seen. A dot shows which are set, but "Growth" and "Marks" need a swipe.
2. Only two of the filters set fit beside "File" and "Link" on the phone; the rest need a swipe.
3. Five full rows on the first phone screen: list switch, headline, bar and column switch cost 540 of 844 px.
4. "Growing" is a ready wish of mine (sales and profit +20%, more kept of ₹100): the user should confirm it or drop it.
