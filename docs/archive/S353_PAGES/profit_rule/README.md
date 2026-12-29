# One profit rule for the whole site (user, 29 December 2026: "With your recommendation"; "We must exclude it, isn't it ?")

**The rule.** Wherever the site says how many companies earn more, how fast, or what the middle company earned, profit is **net profit without other income, after tax**; banks and lenders as reported.
It is `pat_xoi` in `scripts/screener_earnings.py`, the rule of the live Indices page since November, **with one fault mended**: where a company's tax lies outside 0 to 60% (a tax credit, a one-off), the plain
rule gives nonsense for that company. There the figure is profit before tax without other income, less 25%. Raymond, September 2025: a one-off loss of 131 crore and tax of "-109%"; the plain rule said
+112 crore, the business made a small loss (-13). For groups the mend changes little, for single shares it decides. **One exception, 30 December** (found by the statistician of Indices): where the mend turns a filed profit into a loss that is unlike the company (its usual quarter is a profit and the plain figure is nearer to it), the plain
figure stands (net profit less other income x 0.75). NTPC, Power Grid and NHPC, January to March 2026: a tax credit and a fall in profit before tax of the same size met in one quarter, and the mend dropped only the credit. 39 quarters of 32 companies
in all; Nifty 500, that quarter: sum +12% (the mend alone +8), middle +16%; the quarter to September does not move. `v2b.py.txt`. Known limits: a tax rate just over 60% (Grasim, 62%) and NLC India are described badly either way.
**With the build in January the same mend and exception go into `pat_xoi`** (the live Indices figures move:
Nifty 50's middle company from +22.8 to +25.4, Nifty 500's from +21.1 to +21.3).

Prices in times of profit stay on the exchange's own profit (an index) or profit as filed (a share); from a quarter up the page says how much of it is other income (S363).

**Market, changed on 29 December** ([page](../market_6/market.html), [facts](../market_3_statistician_approved.json): S2, R14, R2d, R15)

| Figure, quarter to 30 September 2026 | As filed | The rule |
|---|---|---|
| Nifty 500: earned more, of 100 | 74.0 | **76.4** (the most of the nine quarters; the one before 72.8) |
| Nifty 500: the middle company | +18.0% | **+21.3%** |
| Total Market (750): of 100; the middle company | 73.6; +20.0% | **75.6; +22.1%** |
| Price since September 2024 by growth of profit, weakest to strongest fifth | -38, -30, -16, +2, +5 | **-38, -27, -16, +1, +11** |
| The middle medicine company, yearly profit | +14.6% | **+17.6%** |

The middle company is counted among those with a profit a year ago; 41 of 496 had none (as filed 27). Counting those too it would be +24%.

**Dashboard, "What stands behind the 20 prices", changed on 29 December** ([page](../../S350_PANEL_2026-12-28/design_d/dashboard.html), `src/one_profit_rule.py.txt`)

| List | Earned more, of 20 | The middle one of the 20 | The middle one of the range |
|---|---|---|---|
| Total Market | 17 (17) | +72% (58) | +22% (20) |
| Nifty 1000 | 17 (17) | +83% (64) | +23% (21) |
| Smaller companies | 19 (19) | +61% (54) | +31% (28) |

(In brackets: as printed before.) Each dot, when touched, and the table also give the profit as filed. Greaves stays drawn by profit per share.

**What fast growth costs: said carefully.** The page said "even the fastest-growing fifth of the 750 cost 39 times". Without other income it is 31 to 33 times when companies with a loss a year ago are left out,
39 when they are in; the others cost 30 either way. The page now says "31 to 39 times, by how growth is counted, the others 30". My first version ("31, no dearer at all") was too strong; the
[second reader](second_reader.md) found it. That reader's other points are built in too: one treatment for the 20 and the range, whose middle it is, and what other income holds.

**Checks:** Dashboard 17,434 values, Market 12,159 figures and 3,691 dates, none different.
**Still open:** the profit of one share when new shares were issued (F101: Ratnaveer +40% for the company, about +11% for a share), to be decided with the stock page.

Scripts beside this file (`*.py.txt`): `count`, `v2` (the mend), `v3` (a wider version, tried, not used), `v2b` (the rule with its exception), `apply` (Market's facts), `fifths_v2`, `growers`, `dash`, `tax`, `steady` (how often other income is one-time).

**Market with the exception, 30 December** (`apply_b.py.txt`): quarters to March 2026 68.3 to 69.2 in 100 (middle +15.3 to +16.0), December 2025 71.5 to 71.7, September 2024 61.5 to 61.3; the last quarter does not move (76.4, +21.3). Fifths by growth of profit: -39, -27, -17, -1, +11. Industries by the exchange's own list: healthcare 30 new highs of 67, chemicals 8 of 44, services 24, construction 23 companies.
The Dashboard prints the same as before (+22, +23, +31); none of its 20 shares is touched. Checks of Market: 12,159 figures, 3,691 dates, none different; theme 0 faults.
