# Indices: notes (29 December 2026)

Build: `python src/data.py`, `node src/build.js indices`. Checks: `check_data.py` (second count), `check_figures.js [--spoil]`, `check_touch.js`, `check_press.js`, `tc.sh` (theme). **For Sectors:** `theme.*`, `common.js`, `page.css`, `build.js` know no page; `node build.js sectors` takes `sectors.html`, `sectors.js`, `data_sectors.json`.

## The 49 rows
| Row | Where it stands |
|---|---|
| 1, 6, 12 | gone, as decided |
| 2, 5, 39-41 | header, line over the headline, foot |
| 3, 4, 10 | headline and sentence of "Is it dear or cheap" |
| 7, 8, 9 | same part: picked index large, its line, Figures |
| 11 | same part, six rows, three dates |
| 13 | two columns of the list |
| 14-17 | fold "The whole record since 2012": one picker, three measures, every change of count drawn, no usual range on the yield |
| 18 | gone from here (Data page) |
| 19, 22, 23 | fold "Quarter by quarter": bars; with and without finance; profit or sales |
| 20 | open, "Did the companies earn more?" |
| 21 | `?season`: one line over that picture |
| 24 | open, "Which style leads"; alpha and equal weight in the list and two folds |
| 25-27 | fold "How long can a good one stay behind?" |
| 28 | fold "And the styles, year by year?"; no "years led" |
| 29 | sentence in "Which index should I measure against?" |
| 30, 31 | fold "Each size, year by year" |
| 32, 34 | "Which index did best": three and three, with the Nifty 500 |
| 33, 35-38, 42 | fold "Every index: all 147"; a row opens to its line |
| 43-47 | `?missing`, `?late`; a dash with its reason |
| 48 | one line where each applies |
| 49 | "Figures" under every picture |

The five that arrive: table of six; "against its own past" (table open, picture folded); styles; dear or cheap; fold on the ten-month average.

## Changed, for the user to decide
- **30, 31:** the "large" row is the Nifty 50, as in the table of six; the Nifty 100 stays in the table of the fold. The Nifty 500 is added.
- **8:** the 3 and 5 year buttons are gone, as the table says. The six are drawn day by day, the other 141 by month ends.
- **24:** value and low volatility also show both their indices.
- From the samples, not in the table: weights of the Nifty 50 and 500 and "falls less" stand in opened rows, likeness to the Nifty 500 in the list's rows, "can I buy it" as one line. Records by month: only as the first picture.

## Pictures and what touch gives
| Picture | Reading |
|---|---|
| 104 indices since the record | name, change, day of its own record |
| a year of closes (six, all 147) | day, close, change, average |
| style less the Nifty 500 | day, both indices |
| under its best lead; longest wait | week or name; now, worst |
| best and worst | name, 12 and 3 months, from the high |
| own past | index, measure, both days, the level |
| price to profit, picked; whole record | day, times, usual or which count |
| six among their days | place on three dates |
| profit; quarter by quarter | whole index, middle company, counted |
| clever; last year's best; styles by year | both figures; both years; points |
| blind lists; sizes by year; ten-month rule | of 100; change and deepest fall; both sums |

## Counted by me (`src/data.py`), for the statistician
1. The list: first day, price to profit, to book, yield, from the high, four spans, for 147. Closes are rounded once; approved figures of two places gave -0.3 where -0.35413 is -0.4 (Nifty 500, a month).
2. Usual range (middle half of days since 1 April 2021, three years at least): 89 indices; price to book since 23 September 2024.
3. Styles: value and low volatility's second index; lead over the index each picks from; how far under the best lead; points by year.
4. Usual fall in a year, 2022 to 2025: Nifty 50 9.8, 500 11.9, Midcap 14.2, Smallcap 18.0, Microcap 18.9.
5. **Profit growth from `profit_v2.parquet`:** members at each quarter's end; middle one of those with a profit a year ago; Tata Motors out of three quarters.
6. "Over 100 times": the exchange printed up to 44,692 when profit was near nil (Smallcap 250, 2016); such days lie at the top edge.

## Least sure of
- **The whole index's profit growth** (+31% for the 500). v2 moves the sum more than the middle: January to March 2026 reads +8, today's live page +14. A second reader has not checked the sums.
- Price to profit for the 141 is by month ends: a fault of a day is not seen.
- "Fell 38% since 2012" and the counts "28 older than February 2012" come from the table and the file, not from approved.json.
- Phone length: about 10,300 px with folds closed.
- Links to pages not yet built lead to nothing.

## Checks, last build
Figures 3,518 at 1440 and at 390: 0 differ; spoilt 11, caught 11 (`--part=1..6`). Theme 0. Jump 22 pictures, 4,573 readings, 0. Touch 27, 0. Presses 51, 50, 50: 0. Eight widths, folds open: nothing wider.
**For all pages:** `overflow-anchor:none` works on `body`, not on `html` where `theme.css` has it (this page moved 318 px; mended in `page.css`).
