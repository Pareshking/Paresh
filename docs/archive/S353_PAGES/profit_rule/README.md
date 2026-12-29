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

**Dashboard, not changed yet: "What stands behind the 20 prices".** Its figures under the rule:

| List | Earned more, of 20 | The middle one of the 20 | The middle one of the range |
|---|---|---|---|
| Total Market | 17 (17) | +72% (58) | +22% (20) |
| Nifty 1000 | 16 (17) | +71% (64) | +23% (21) |
| Smaller companies | 18 (19) | +61% (54) | +31% (28) |

(In brackets: as printed today.) It is not a plain swap: for a single share the rule can turn the sign. Raymond's profit rose from 14 to 32 crore as filed, but fell from 112 to 10 without
other income, because a one-off loss stood in the year before. So the picture must give both when touched. It is drawn once, together with the profit of one share when new shares were issued (F101).

Scripts: `count.py.txt`, `fifths.py.txt`, `dash.py.txt`. Not checked by a second reader yet.
