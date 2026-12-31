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
| 29 | fold "Which index should I measure my shares against?" |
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
- From the samples: weights and "falls less" in opened rows, likeness to the Nifty 500 in the list's rows, "can I buy it" as one line.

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

## Repairs of 30 December (statistician, critic)
1. Profit from `profit_v2b`; the renamed ICICI Prudential Life and HEG followed. January to March 2026: Nifty 500 +12, middle +16. The middle company is now the filled bar; reason: oil and metals.
2. Broken lines of 20 rows mended (8 November has no close: the day is left out). New `check_lines.js`; it also found three usual ranges above their picture (range over 100 times: now "over 100").
3. Picture of 104: title since September 2024, a line at 0%, both lines named.
4. Signs of a reading as drawn; "filled" and "open", as on Market.
5. Tabs: Today, All 147, Dear or cheap, Which one (phone: Today, All, Value, Choose). A field to find an index; the link "Look up any index" sorts by name.
6. "About 65 indices have an exchange-traded fund", above the list. "Pharma (medicines)" everywhere.
7. The six stand before the picker. All 24 clever indices on the computer, four on the phone; why 24 and 27.
8. Falls: 2022 to 2025 (10, 18, 19%) and since 2000 (15%) named; New Year; month ends and days parted.
9. +31% in a year here, +23% in 27 months on Market: said under the picture.
10. Out: the styles' column that stood three times. Lists drawn by chance: now a fold.

## Counted by me (`src/data.py`, again in `check_data.py`)
List, usual ranges, styles, falls by year, profit (six indices, nine quarters), oil and metals (39 companies, +73%, 47% of the rise, rest +20%), typical fall since 2000 (14.6).

## Least sure of
- **A sum of profits** is not proven to within some points; the middle company is (exchange's review, June 2026: 18.8 both).
- Price to profit for the 141 is by month ends: a fault of a day is not seen.
- Links to pages not yet built lead to nothing.

## Checks, last build
Figures 3,629 at 1440 and 390: 0 differ; spoilt 12, caught 12. Lines 10,605 and 10,596: 0 leave their picture (page before: 23 places). Theme 0. Jump 19 pictures at 320, 390, 1280: 0. Presses 55, 54, 54: 0. Eight widths: nothing wider.

## Mended on 30 December (S371 to S377; table in `s371/final/indices_mended.md`)
- The market is `nifty_total_market` (`MKT` in `indices.js`, `m` of the six). `data.py` counts `sty.vs`, `sty.line`, `like`, `less` and the oil and metals against it, after proving the same count with the Nifty 500 on approved.json. `check_data.py` counts all of them again by loops.
- approved.json's I3 and I14 are no longer printed; I12 stands as the longer count under the five falls since October 2021; I4, I5, I6, I10, I11 still are, against the Nifty 500 (years before October 2021).
- Checks now 3,793 figures at 1440 and 390, with every opened row of the list ("Moves like the Total Market"); 15 planted faults.

## Repaired on 30 December, evening (statistician and critic; table in `s371/round/indices_repaired.md`, typed sentences in `indices_sentences.md`)
- `data.py` also gives `base` (the days a month, three, six and twelve months ago), `place`, `mark` (companies changed on, jumps of the profit), `gap`, `pf` (first day with a price to profit). Marks and places are no longer read from approved.json's I7; both agree with it except Oil and Gas (a result came in, no change of companies). Six places are kept, the page rounds once. Codes changed since October 2021 are followed; a member that is nowhere stops the count.
- `part(id, fn)` in `common.js`: a part without its figures says so, the rest is drawn. `marksOf(days)`: months, every third month or years for an axis. `gone`: no close for the last day.
- Open now, as the approved table says: "Which index should I measure my shares against?" with the usual fall by size.
- New checks: marks, places and the first figure of all 147 opened rows (`check_figures.js`, own count in `check_data.py`); `s371/round/theme_touch.js`, `theme_back.js`. `check_touch.js` now touches at five heights (in rows the height decides).

## Corrected after the four experts (31 December 2026; `s371/round/indices_experts_done.md`)
- `data.py` gives `mid` (each size over twelve months: middle share, how many of 100 rose, counted, members of the first day; codes followed, last price at most ten sessions old, as on Market) and `yp` (a whole year's profit of the Total Market by the exchange's count: twelve months, since September 2024). `check_data.py` counts both again from the exchange's member lists by loops. The sentences are written in `indices.js` (under the first screen).
- `check_figures.js`: five new sentences and two notes, four new spoils (`--spoil --part=7`, `--part=8`).

## The vote of 31 December (S371, check 5; `s371/round/indices_vote_drawn.md`)
- Page and sources as they stood: `tmp/before_vote/`.
- `data.py` gives `cost` (what the middle one of the 750 costs, by the statistician's rule on `reference/screener_quarters.csv`: 37.1 and 24.3; the site's own profit file `profit_v2b` gives 37.8 and 24.9), `hab` (ten years, small and large: index and middle share), `left` (who left the 750, and what came after for the Nifty 500). `check_data.py` counts all three again from the repository's lists and its long closes; five new spoils (`--part=9` to `11`).
- Folds: `#records` (picture of 104), `#past` (table and picture of the six against their own past), `#left`, `#counted`. The two pictures are drawn when their fold opens (`late`).

## One meaning of "usual range" (31 December 2026; `s371/round/usual_done.md`)
- Page and sources as they stood: `tmp/before_usual/`.
- "Usual range" is 8 of 10 of all days, from the 10th to the 90th of every hundred (was the middle half); "usual" alone is the middle day. `data.py`: `use` (89 indices, price to profit since 1 April 2021) and `pbuse` (111, price to book since 23 September 2024), to four places and more, the page rounds once. The yield has no usual range, as before.
- The headline of the price part is written in `indices.js` (`part('h3')`) from today's price and the middle day; the picture of the whole record has room for the band.
- `check_data.py` counts both bounds again from the repository's own index files and holds every day against them (inside: 79.9 to 82.7 of 100). `check_figures.js`: every bound, the words, both tables, the headline; four planted faults (`--spoil --part=4`, `--part=5`). `tmp/u_head.js`: the headline in every case.
