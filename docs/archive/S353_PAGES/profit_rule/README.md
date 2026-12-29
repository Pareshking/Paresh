# One profit rule for the whole site (user, 29 December 2026: "With your recommendation")

**The rule.** Wherever the site says how many companies earn more, or what the middle company earned, profit is **net profit without other income, after tax**;
banks and lenders as reported. It is `pat_xoi` in `scripts/screener_earnings.py`, the rule of the live Indices page since November. A one-off gain is then no growth.
Prices in times of profit stay on the exchange's own profit (for an index) or profit as filed (for a share).

**Market, changed on 29 December** ([page](../market_6/market.html), [facts](../market_3_statistician_approved.json): S2, R14, R2d, R15)

| Figure, quarter to 30 September 2026 | With other income | The rule |
|---|---|---|
| Nifty 500: earned more, of 100 | 74.0 | **75.8** (still the most of the nine quarters; the one before 72.2) |
| Nifty 500: the middle company | +18.0% | **+21.1%** (the live file's own figure: 21.24) |
| Total Market (750): of 100; the middle company | 73.6; +20.0% | **75.2; +22.4%** |
| Price since September 2024 by growth of profit, weakest to strongest fifth | -38, -30, -16, +2, +5 | **-38, -28, -14, -2, +10** |
| The middle medicine company, yearly profit | +14.6% | **+15.3%** (printed as 15 both times) |

The middle company is counted among those with a profit a year ago; 40 of 496 had none under the rule (27 before).

**The rule breaks for one company with an odd tax line.** Raymond, September 2025: a one-off loss (-131 crore) and a tax credit (tax "-109%"). The rule then gives a profit of 112 crore
without other income, while the business itself made 43. (I first called this "Raymond's profit fell from 112 to 10"; that was wrong.) So: **a single company whose tax lies outside 0 to 60% in one
of the two quarters is taken as filed.** For groups it changes nothing that is said: without the 43 such companies of the Nifty 500, 77 of 100 earned more and the middle one +22%, still the best of
the nine quarters.

**Dashboard, "What stands behind the 20 prices", changed on 29 December** ([page](../../S350_PANEL_2026-12-28/design_d/dashboard.html), `src/one_profit_rule.py.txt`)

| List | Earned more, of 20 | The middle one of the 20 | The middle one of the range |
|---|---|---|---|
| Total Market | 17 (17) | +72% (58) | +22% (20) |
| Nifty 1000 | 17 (17) | +86% (64) | +23% (21) |
| Smaller companies | 19 (19) | +67% (54) | +31% (28) |

(In brackets: as printed before.) Taken as filed: Greaves (per share, as before), Raymond, Kabra Extrusion, Shukra Medtech. Each dot, when touched, and the table also give the profit as filed.
One sentence changed its sense: "even the fastest-growing fifth of the 750 cost 39 times" is **31 times, the others 30** without other income: fast growth is not dearer at all.
Checks: 17,434 values compared, 0 different; the other days 320, 0; phone 5,715 readings, 0 moves; 75 widths, none too wide.

**Still open:** the profit of one share when new shares were issued (F101: Ratnaveer +40% for the company, about +11% for a share), to be decided with the stock page.

Scripts: `count.py.txt`, `fifths.py.txt`, `dash.py.txt`. `growers` and `tax`: counted the same way. Not checked by a second reader yet.
