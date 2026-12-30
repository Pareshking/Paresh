# Screener: notes after the repairs (30 December 2026)

`screener.html` is built by `src/build.js` from `screener.body.html`, `.css`, `.js` and `data.json` (`src/data.py`, from `scr_step6/rows*.json` of 08:54 IST). The version before: `tmp/r1/`.

## The market is the Nifty Total Market (asked during the repairs)
Filter "Ahead of the market", the row over Returns, the card's lines and the file: −0.4, +4.4, +2.2, −0.4% (1, 3, 6, 12 months), all three lists. Counted again, 750 / 1000 / 405: 302, 401, 178 ahead in a month; 265, 340, 145 in six; 326, 444, 188 in twelve. Seven answers of the 750 changed. The map does not rest on it.

## The statistician
- S1 Room orders by room, both ways, three lists. S2 money traded for all 405: 183.
- S3 38 young shares: "No one-year high yet", with their closes; in neither filter: 222.
- S4 a kept wish is counted, and opens, in the order it was kept in; "Since you kept it".
- S5 "two to four"; "36 on two". S6 "Counted on the 750; for this list not counted" in the closed line, under "Is that a lot?"; no 47 there.
- S7 "Counted for the 750 only"; "109 not drawn" and why. S8, S9 as written.
- S10 the line under the headline (phone: under the chips, so the chip just touched stays put).
- S11 every count by `fails`: 426, 324; Hindalco prints 20.02. S12, S14, S15, S17, S19 as written.
- S13 solved by the new rows. S16 17, 32 and 45, by the exchange's date.
- S18 "Next check: 30 December." **What decides it:** `data.py` takes the last trading day but one of the month; the page names it only while it is later than the last close and the reader's date in India is not past it. Otherwise "at its next check".

## The critic
- K1 with S13. K2 the step is read off the lines drawn. K3, K6, K9, K15 to K18 as written.
- K4 both ways told in the head; an arrow at each row's end. K5 with S11.
- K7 on tablets too: there the bars now stand under their figures; beside them they were too short to read.
- K8 with S4. K10 "Kept in place of: …", with Undo.
- K11 the name read leads to the card (mouse: a click on the dot; keys: Enter). A share outside the wish says so, and gives the wish back.
- K12 Back: sheet, card, page; from a dot, back to the map. K13 the note stands over the head or at the screen's foot, six seconds after a touch.
- K14 a bar that is cut is broken near its end. K19 Close, and Escape. K20 a long name stands over its dot.
- Orange bar of the stock page: done. Table row 5 (fewer pass than places) went to Actions by the approved table.
- Rows 49 to 51: `?state=nobook`, `norank`, `part`. Without places our lists stay marked, their price lines too.

## The first 3,000 px
**The map in small beside the headline, from 1200 px on.** It draws the wish: what fits in colour, the rest grey, ours orange; no figure; a touch leads to the large map. Eight rows stay on the first screen (898 of 900 px). A headline too long for both takes the whole width and the picture goes. Not on the phone: there it would push the table down.

## Not done, or as before
- 250 of the 1000 and all 405: no times of profit, profit a share or "keeps"; the page says so.
- Compare two to five shares: later, as decided. Watchlist, Backtest, Data, Guide: links end at the foot.
- `near: 5` ("close") is not yet confirmed (S369, item 3).

## Checks, on the page as delivered
| Check | Result |
|---|---|
| theme | 0 faults |
| `check_figures.js`: every cell, choice, card and fold, three lists | 112,015 compared, 0 differ |
| `spoil.js` | 10 changed, 10 found |
| `otherday.js`, with the check day past | 112,045 compared, 0 differ; no old date left |
| `check_use.js`, 1440 and 390 | 320 tried, 0 not so |
| `check_layout.js`, nine widths, cards on each list, every state | 795 looks, 0 faults |
| `bar.js` | 776 groups, 0 cut |
| jump 320, 390, 1280; press 390, 1280 | 752 readings each, 0; 56 pressed, 0 moved |

`drift/one.js`: redraw after a wish 33 ms; this page beside (the Dashboard):

| | Screens | Words a screen | Pictures | Whole width | Colour | First picture |
|---|---|---|---|---|---|---|
| Computer | 5.2 (15.8) | 241 (238) | 1 (17) | 1 (4) | 1.68% (2.46%) | 3,136 px (805) |
| Phone | 6.2 (18.8) | 121 (106) | 1 (13) | 0 (0) | 1.70% (2.56%) | 3,479 px (993) |

It does not count the small map (125 px high) nor the bars in the rows as pictures.

Not checked: real phones, screen readers. Least sure of: whether a reader opens a row or only touches the name.
