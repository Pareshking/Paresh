# Stock page: notes (30 December 2026)

`stock.html`: one file, Sai Life first, a switch above for ITC and Ratnaveer; `?state=bank` (Kotak, real), `?state=young` (made up, says so). Figures: `src/data.py` -> `data.json`, words `src/words.js`, build `node src/build.js`. Pictures: `shots/`.

## Checks
- `theme_check` 0. `jump_page` 320, 390, 1280: 2,055 readings, 0 move; ITC, Ratnaveer, bank, young at 390 and 1280: 0. `press` 390 and 1280, all five: 0. `src/check_layout.js`, 320 to 1440, folds open, every choice: 395 looks, 0 wider, cut or overlapping. `src/links.js`: 322 presses, 0 lost. `src/touch.js`: 0.
- `src/check_figures.py`, sources read again: 400 figures of the words in their order, 0 wrong; 15,682 in readings, tables, labels, 0 wrong. **Spoil test:** one figure at a time made wrong: words 400 of 400 caught, readings 367 of 399 (last digit), 384 of 398 (first); a quarter changed inside the page was found. Yearly profit without other income is taken from `data.json`, not counted again. The young share is made up and not checked.
- The check found and I mended: Ratnaveer's months (a file lacked sessions: May 37.5, now 29), its older prices without the August shares, "a year ago 19" beside a bar of 18, ten figures rounded twice.

## drift/one.js (Dashboard / this page)
| | screens | words a screen | pictures | whole width | colour | first picture |
|---|---|---|---|---|---|---|
| Computer | 15.8 / 10.0 | 238 / 131 | 17 / 11 | 4 / 4 | 2.46 / 0.56% | 805 / 1134 px |
| Phone | 18.8 / 12.3 | 106 / 105 | 13 / 11 | 0 / 0 | 2.56 / 0.58% | 993 / 1263 px |

Colour stays below: a page of one share has orange only for price and place, and ink for the company. ITC has less still.

## Left out or changed, with the table's row
- 1, 18, 20, 26, 27, 33: gone as decided. 14: weight and number, on Portfolio. 45, 46: Sectors. 51: Guide.
- 16: the five past places stand as a sentence in "How its place is made".
- 23: next check and next result are there; dividend days are not: our list ends on 11 December.
- 35: money bars are cut where a day is over 1.5 times the 97th in 100; the reading gives the real sum.
- 37: 1, 3, 5 years, all (your brief), no 6 months. Over six years one close a week.
- 39: no note of its own; "How to read it" under each picture.
- 44: "43 pass, 64 in 100; of all shares 29" is short: "44 pass".
- 48, 49: one line under "How old each figure is". A failed check is not drawn.
- 2, 54 to 59: a changed code, no price that day, off the list, file missing: not drawn.
- Part 3: one area (profit x times = price) instead of two split bars; it cannot add up wrongly.
- Ratnaveer: rupees instead of per cents (under 20 crore). Kotak: owners in two parts, no more is held; no steps, no money part.
- On a computer each fold is one line over the page: side by side, the right one moved when opened.

## Figures that differ from the brief or other pages
- Prices are of 24 December: 44 of 67 pass (43 on the 29th), Rs 47,801 crore (47,576), middle fall 31% (30.6; the table has 30.5).
- ITC's highest close: 480 in its own prices (today is 38% below it, the approved sentence); the ranking file has 490 (39.5% below). Which is right is open.
- 212 pass by the test's count; the ranking file marks 210 (two cannot be bought). "Pass" in a sector is counted in that file.
- Ratnaveer: usual day before the fall 141 as approved, 142 counted here; 200-day line 289 here, "about 290" approved. Its place is not said to be within 2: that check was of the 750.
- Kotak: the middle financial share (-9%) uses today's members, the others those of the first day. Its market reaction is not held against the Nifty.

## Least sure
1. The dark ground under the price: it begins at the lower of price and 200-day line. One sentence says so; a first reader may take it for a floor.
2. "Where Rs 100 goes" and the area of part 3 need their "How to read it".
3. Kotak's words are mine, counted from `data/`; the statistician has not seen them.
