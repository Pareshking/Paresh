# Screener: notes after the second repair (30 December 2026)

Built by `src/build.js` from `screener.body.html`, `.css`, `.js` and `data.json` (`src/data.py`, from `scr_step6/rows*.json` of 09:58 IST). Earlier versions: `tmp/r1/`, `tmp/r3/`. The market is the Nifty Total Market everywhere on the page.

**State: every finding of REPAIR2.md is done and built: statistician 1 to 12, critic 1 to 14, K4, K13, the small picture. Open: none.** (One figure differs from the list, statistician 4 below.)

## The statistician
1. New rows: 212, 267, 102 have a place among those that pass. Raymond, Spectrum, Ratnaveer: "no place now: more than 20% below its high"; every other share without one: "no place". **Jash, Gopal Snacks and Foseco now have one (88th to 90th)**, so their cards say "The test would keep it, but would not buy it now".
2. Jio Platforms as written; so for all 21. In the fold: 21 too young, 1,450 in none.
3. An unknown name gets both answers; "2,676 companies on the exchange's main list".
4. New highs and lows 55 and 40, Nifty 1000 170 and 144. **Differs from the list: 9 younger shares at their highest, not 8.** Steamhouse (68 closes) was at its highest on 27 November and 2 December, its 49th and 52nd closes; the 8 came from a rule that begins at the 60th. At their lowest: 8.
5. Free places are counted: 0, 2, 3. 6. "At these closes the test would sell / keep it."
7. In the fold. 8. "too young". 9. "Best 50 of the smaller companies". 10. Link dropped. 11. "Limited." dropped. 12. 18, 33, 45.

## The critic
1. Card: "**127** as filed, other income counted; **133** without it, as on its own page". 26 shares with a first figure have no second; the card says why (23 a loss without other income, 3 a quarter missing). File: both columns.
2. "Site's place, a month ago". 3. As written. 4. In the line over the table; phone: note of the head.
5, 10, 11, 14. As written.
6. **Back.** One step for each change on the computer, one for each "Show" on the phone. Typing is none; a jump to the map, a card and the sheet are one each. The sheet: Show, the cross and a touch beside it keep the choices; Back and Escape leave it as it was. The reader stands again where they stood.
7. The number opens "What are the three lists". 8. The one line on both; row 8 ends at 898 of 900 px.
9. The marker follows at once. 12. "Ready wishes", and lands there. 13. "fits", "does not" only with a wish.
- K4: larger, in ink, in the table's head. K13: the note stands at the foot of the screen, over rows without a control.
- Small picture: the test's 210 in blue, "in blue: the 210 the test may buy from"; with a wish, what fits.

## Found on the way
- The reader's own order could give a share the place of another after sorting twice, and stuck when the list was changed. Mended; `check_back.js` watches it.
- The words of the own order stood twice on one screen; now once. The young are told shorter in the bar ("Too young to count: …"), or it was cut at 1200.

## Not done, or as before
- 250 of the 1000 and all 405: no times of profit, profit a share, "keeps"; the page says so.
- "Next check: 30 December": the last trading day but one of the month, until that day is past.
- Table row 5 went to Actions by the approved table. Comparing shares: later. Watchlist, Backtest, Data, Guide: links end at the foot. `near: 5` not yet confirmed (S369, item 3).

## Checks, on the page as delivered, one after another
| Check | Result |
|---|---|
| theme | 0 faults |
| `check_figures.js`: every cell, choice, card, fold, three lists | 112,172 compared, 0 differ |
| `spoil.js` | 10 changed, 10 found |
| `otherday.js`, with the check day past | 112,203 compared, 0 differ; no old date left |
| `check_use.js`, 1440 and 390 | 342 tried, 0 not so |
| `check_back.js`, new: three starts (another page, a wish in the address, a share's page), 1440 and 390, no loop | 167 tried, 0 not so |
| `check_layout.js`, nine widths | 795 looks, 0 faults |
| `bar.js` | 776 groups, 0 cut |
| jump 320, 390, 1280; press 390, 1280 | 752 readings each, 0; 56 pressed, 0 moved |

`drift/one.js`; this page beside (the Dashboard):

Redraw after a wish: 16 ms.

| | Screens | Words a screen | Pictures | Colour | First picture |
|---|---|---|---|---|---|
| Computer | 5.2 (15.8) | 247 (238) | 1 (17) | 1.61% (2.46%) | 3,136 px (805) |
| Phone | 6.3 (18.8) | 123 (106) | 1 (13) | 1.68% (2.56%) | 3,499 px (993) |

The small map and the bars in the rows are not counted as pictures.

Not checked: real phones, screen readers, other browsers than Chromium. Least sure of: whether a reader opens a row or only touches the name.
