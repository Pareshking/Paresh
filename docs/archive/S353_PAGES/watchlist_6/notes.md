# Watchlist, Data, Guide: notes (30 December 2026, prices of 24 December)

`watchlist/watchlist.html`, `data/data.html`, `guide/guide.html`: one file each, no network. States: Watchlist `?state=empty|typed|missing|old`; Data `?state=late|unchecked`, `?owner`; Guide `#word`, `?from=page.html` ("Back to where you were").

## Changed against the table, and why
**Watchlist.** "3 of your 7" is "2 of 6 did better; Ratnaveer is stuck and not counted. Of all shares, 45 in 100 did" (S371; 45.2% of the 733 of the 750 with a whole year). The mark follows the span: 10, 15, 25, 40%. "Inside our mark" replaces "nothing unusual". Grey band: nine of ten of the share's own weeks or months in two years; for a year ten years, none for a young share. `old` looks like `empty` but names the iPhone: a page cannot tell the two apart. `typed` is also the normal example, because TATAMOTORS waits for an answer in it.
**Data.** 1. Changed days: **172, not 167**. The approved list was made by today's codes; five days stand under old ones (Tata Motors, HEG twice, Acutaas, Avenues AI). So 35, not 34, of the 750 in the last year, and 17 split-offs, all written 0%. 2. All-time highs: S371 says 37 (36 too low, ITC too high). By the same rule, our own close of the very same day over 1% lower, three more are too high: Edelweiss 200.98 / 187.45, PTC 244.00 / 216.08, ABFRL 126.89 / 119.65. **Printed: 40 (36 and 4)**; back to 37 is one line in `data_data.py` (`over`). 51 shares touched, none among the best 20. 3. The one of 751 is no young share but the exchange's place for a company still to be listed (DUMMYINXGN).
**Guide.** "Will it go on doing better than the others?" (S371). "How does a share get on" is answered under "Why is the 14th not on the list?"; "Why is your price not the one in my app?" is a fold, as Data answers it whole. "15 between the two averages" is not printed. New: the scene of all 750, and "Five looks back", the sum of any share.
**Not on the three pages:** the model's own monthly record (Portfolio), acting on it (Actions), monthly against six-monthly (Backtest).

## 200-day averages
Long price file, pandas `ewm(span=200).mean()`: ITC −0.4, Sai Life +53.4, Raymond +25.1, HDFC Bank +7.3, Suzlon −29.6, Tata cars −20.1%. Approved figure kept where they part: Tata trucks −4.4 (pandas −5.7), Ratnaveer +2.6 (your 1.8; mine 2.5, with its days before the split adjusted).

## Checks on the final pages (`sh src/all_checks.sh`, venv python)
- theme_check 0 faults · 2,490 printed figures compared with a second count, 0 wrong; 61,505 values behind the pictures, 0 wrong; nine spoilt figures, nine found.
- Width 320 to 1440, eight widths, every state, fold, row and choice open (902 looks): nothing wider, cut or overlapping. Every one of the 1,155 and 750 shares drawn once in Data's and the Guide's picture (390 and 1440 px): 0.
- jump_page 23 pictures, 6,020 readings, 0 move · press, phone and computer: 162 pressed, 0 moved · 54 pictures read by finger, mouse and arrow keys, 0 faults.
- 93 links, 75 into these pages, all on an open answer, at 390 and 1280 px; `#out #rules #before2021 #price`, used by finished pages, too.
- Changed data (`check_changed.js`): headline, counts, folds and dates followed; it showed three set phrases, now filled by code.

## Beside the Dashboard (`drift/one.js`)
| | screens | words a screen | coloured | first picture |
|---|---|---|---|---|
| Dashboard, computer / phone | 15.8 / 18.8 | 238 / 106 | 2.46 / 2.56% | 805 / 993 px |
| Watchlist | 3.7 / 3.7 | 170 / 109 | 10.8 / 6.9% | 400 / 220 |
| Data | 4.9 / 6.5 | 152 / 110 | 2.6 / 3.7% | 631 / 666 |
| Guide | 5.5 / 5.9 | 176 / 78 | 3.0 / 3.4% | 540 / 1070 |

## Where things are
`src/build.js` (`--data= --out=` for other figures), `data_*.py` make `data_*.json`, `family.css|js` hold what the three share, `<page>.body.html|css|js`. `shoot_all.js` made `shots/`. One place each: "close to a line" 5% (`NEAR`, watchlist.js), "late" (`lateBy`, data.js), the rules (`rule`, data_guide.py).

## Least sure of
The band "nine of ten" is my own count. Approved words taken as they stand, not counted again: 54 of 100, 17 and 13, 66 of 100, about 180 failed companies, the 41% and 37% falls, tax 20.8%. The Backtest page the menu leads to does not exist yet. No real iPhone tried: Chromium only.
