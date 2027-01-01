# Screener: notes after the third repair (30 December 2026)

Built by `src/build.js` from `screener.body.html`, `.css`, `names.js`, `screener.js` and `data.json` (`src/data.py`, with `data_r3.py`, `names.py`, `data_names.py`; rows of 09:58 IST). Earlier versions: `tmp/r1/` to `tmp/r4/`; the notes of the second repair: `tmp/r4/notes.md`. DS, FM, DE, ST are the four experts.

## REPAIR3 by number: all 21 are done
**1 to 3, the search.** One box. Code, name, begins with it, old name or code, a later word. Ltd, Limited, The dropped, & is "and"; "India" is dropped only when nothing else is found, or "SKF India" would find too much. The rules are those of the small pages (`family.js`), and all 6,229 names and codes in their lists, typed here, find the same share. *Two things still differ from them:* an unknown name there is "We do not know “x”" (here your words), and "until" there is the day before (Bajaj Nivesh: 7 December, here 8). Here it is the exchange's own date, as in your example of 17 April. **One of the two must give way.** `src/names.py` and `src/names.js` are apart so that both can be one. **151, not 152,** of the 750 once had another symbol by the exchange's own list. Main list 2,675 (rights left out).
- 1,448 in none of our lists. For about 71 the old reason "not worth ₹2,000 crore" would be untrue or unsure (Bayer Cropscience): they get "our list of smaller companies of 30 November does not hold it".
- Bajaj Nivesh trades **₹2.5 Cr a day, not 3.1**: all 20 sessions under both symbols; 3.1 was the old symbol alone. In the file its symbol is BAJAJNIV.

**4 to 8, 18, 19, profit.** 87 lenders on the three lists, 73 of the 750, "as filed". The filed sign is the other way round for 88 of the 1,209; the card gives both.
- "One-off" also leaves the filter, the order and the map, not only the cell.
- **"Hardly any sales" stands only where it is true** (MMTC, Suven: under ₹100 Cr a year). The other five of the seven sell plenty: "a loss larger than its sales" or "more than it sold, by a one-time gain".
- A share's part, all 1,209 looked at: Grasim "loss now"; ICICI Prudential AMC +12.0, on the basis of the profit beside it (+6 is as filed); Vedanta Aluminium and OnEMI "not comparable"; Borosil Renewables −13.5, was +93.7. 33 cards name the one-time gain.

**9 to 15, 20, 21, belief.** Within 10% of the high 94 in 100, passing the filters 87, of all 40, as DS. Sales and profit up 20%: 237 of 655 on unrounded figures, was 239. 5% 100, 2% 46. **More than 20% below stays 426:** the row, the filter and my recount agree; 427 not found. "Best" is left only in the name Best mix. In the two other lists the cost of the middle company says "of the 750", and a size or a times wish says which 250 it leaves out.

**16.** Traded once a week: **four** shares: Reliance Infrastructure (80 of 257 sessions), Swan Defence 32, Ujaas 20, Embassy Developments 13. Mahamaya and Gretex have gaps, but their prices are whole. In the file: the list, the quarter, "counted for the 750 only". **17.** As written, also for sales.

## Found on the way
- After a second line under the headline the table would have moved: that line now takes its room from the headline.
- "Think in bands" stood alone on the two other lists, without a count: gone there, and shorter on the 750 ("Places 101 to 300 move by 47 in five sessions"), or the filters' room would overflow at 1200.
- 320 and 360 px: the longer head of the profit stood on its neighbours; the columns are divided anew, "row: opens" is left out below 380, and a long wish on a phone says "of two sizes" before it drops a part, and "two more filters" for what it drops: the wish of task (a) now stands whole at 390 px.
- A link to "How is a place made?" ended a screen too low in 1 of 8 visits: the map above it was drawn late. It is now brought back: 24 of 24.
- Not changed: the profit a share of the lenders comes in whole per cents (+5.0% for HDFC Bank is 5). ST's smaller points that REPAIR3 does not name are as they were.

## Not now, as decided
The same wish a month ago; once or again and again; the quiet month; the bar under Place; the third panel.


## Checks
All in one run (page 7b05da91). After it two small changes: the words of a long headline, and a link into a fold that holds its place. Layout was run again after the first; figures, use, back, jump and press on the page as delivered.

| Check | Result |
|---|---|
| theme | 0 faults |
| `check_layout.js`, nine widths, with eight new wishes | 867 looks, 0 faults |
| `bar.js` | 776 groups, 0 cut |
| `check_figures.js`: every cell, choice, card, fold, three lists; the filed profits, the steps and the gaps counted again from the source files by `ahead.py` | 113,264 compared, 0 differ |
| `spoil.js`, five new kinds | 15 changed, 15 found |
| `otherday.js`, with the check day past | 112,388 compared, 0 differ; no old date left |
| `check_names.js`, new: every share by code, with Ltd, Limited and "and", every old name and code | 12,014 tried, 0 not found |
| the same in the page, as a reader types: 103 names, both screens, the 29 new companies too | 206 typed, 0 wrong |
| `check_use.js`, `check_back.js` | 348 and 167 tried, 0 not so |
| jump 320, 390, 1280; press 390, 1280 | 752 readings each, 0; 56 pressed, 0 moved |

Read by eye: the cards of ten lenders, Vodafone Idea, Cyient, Eternal, Force Motors; the texts of all states; task (a) (small companies in healthcare near their high, profit up 20%): 15, 8 of them among the strongest 100; on Nifty 1000 it says which 250 are left out, with "Add them", then 19.

Redraw after a wish: 20 ms. Beside the Dashboard (in brackets): computer 5.3 screens (15.8), 249 words a screen (238), colour 1.54% (2.46%), first picture at 3,194 px (805); phone 6.4 (18.8), 125 (106), 1.64% (2.56%), 3,569 px (993). The small map and the bars in the rows are not counted as pictures.

Not checked: real phones, screen readers, other browsers than Chromium; the dates a young share gets its place, beyond the holidays file. **Least sure of:** the line under the headline is now long on the phone (four lines for a full wish); and whether a reader takes "loss without it" for a loss of the company.
