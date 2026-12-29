# Four small pages, sample 2: a tool first

**The idea.** Every page opens with the same framed object in the same place: on its upper edge what the reader touches, inside it the answer in one large sentence and one picture. The tool already carries part of the answer: the two shares that need something are marked in the box itself, the choices of months say how many shares they change. Everything else is one quiet line each, with its answer in the line.

No tabs: at 390 px the pages are 2 to 5 screens long, the frame is the page, the rest are folds.

Build: `node src/build.js`. Check: `node src/check_figures.js`: 272 rows, dots and table lines held against their series, 1,174 other numbers looked up in the approved file or in a short list with its source in the script; none missing (`--spoil` shows it can fail). It proves that a number is approved, not that each sentence uses it rightly. Pictures: `node src/shoot.js`. `jump_page.js` (320, 390, 1280), `press.js` (390): 0 moved; charts inside folds were not tried. `tmp/` holds trial pictures only.

## Watchlist
| Row | Where |
|---|---|
| 1 | headline; first row; its touch: ten days |
| 2 | marked in the box; "Which one?" stays until answered (it works) |
| 3 | "What counts as something?": line open, small things folded |
| 4 | **the picture**: one line a share, index a line through all, grey = under 10% |
| 5, 7, 8, 9, 10 | in the touch of the share; mark, place, arrow in its row |
| 6 | line open, last year's dates folded |
| 11 | orange dot |
| 12 | foot of the frame |
| 13 | fold |
| 14 | **the tick "I hold it"**: last column on a computer, under the opened share on a phone. Without one list: column and last fold go, nothing else moves |

## Configuration
| Row | Where |
|---|---|
| 1 | five bars in the tool, headline |
| 2, 3 | **the picture**: twenty named dots, 3 or 9 open; one month folded |
| 4 | "Is that a lot? No.": four rows of dots |
| 5 | open, one paragraph |
| 6, 7, 11 | folds. Row 6 opens by itself once he has ticked shares: not built |
| 8, 9 | foot of the frame |
| 10 | own part, three cards: can go alone |
| 12 | a rule, not printed |
| 13 | last line |

The frame is whole in itself: it could be lifted as it stands into a fold on the Screener.

## Data
| Row | Where |
|---|---|
| 1, 2 | headline, ten squares |
| 3, 4 | the search, Bosch open: **the picture**, both lines from one starting point |
| 5 | ten newest open, all 167 folded |
| 6 | fold; also TATAMOTORS in the tool |
| 7 | four open, each "is, should be"; the first screen links there |
| 8, 10, 11, 13, 15, 16 | folds |
| 9 | three lines |
| 12, 14 | answer open in the line, picture or names folded |

## Guide
| Row | Where |
|---|---|
| 1 to 10 | closed on the first screen, each with its small picture; at most 36 words. Computer: the answer opens where the ten pictures stood |
| 11 to 21 | "More questions" |
| words | "The words"; the search shows them at once |

`guide.html#price` opens that answer, with the way back above it.

## Changed or left out, with the reason
- **Data, first screen: four faults, not three.** The statistician added (d).
- **Nifty 500 for month (−0.4%) and year (−0.8%)** is not in this approved file; taken from `ix_statistician/approved.json` (I1), as on Indices.
- **Figures only in his verdicts, not in the file:** −4.25 and −4.02%, Bosch at 3.1 times, 66 in 100, +72%, 87 times. From the tables alone: the ₹23 and ₹94 dividends, the 40% sector limit, 15%, 0.3%.
- Bosch, "true" line: drawn as what a holder had (20 shares for 1), so both lines meet before the split; the reading gives the site's own divided price.
- "Steady so far is not safe" became "promises nothing from here": the word is forbidden.
- Guide 6: "drag one share" is drawn, not draggable. Guide 11 to 21 have words only.
- Late prices, a first visit: not drawn. An empty list is (take all seven out).
- The calendar entry (Watchlist 6) and the names of the 17 young shares: not in the file.
- "Keep", "Copy", "Use this order" only change their word; the steppers are drawn, marked "Example".

## Least sure of
1. Watchlist: six dots stand close together, because one scale must hold −42%. I kept it: the distance is the message, the figures stand beside it.
2. Data: the search asks about one share, the headline speaks of all 1,155. Two answers in one frame.
3. Configuration may still be too much page for its answer, "3 of 20".
4. Configuration's bars: the 100 of "Only 12 months" is drawn on a smaller scale than the 30s, else the strip would be twice as high.
5. The yellow mark on two shares: is TATAMOTORS as urgent as Ratnaveer?
