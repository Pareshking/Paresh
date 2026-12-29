# Sectors: notes (29 December 2026)

Build: `python src/data.py`, `node src/build.js sectors`. Checks: `check_count.py` (second count), `check_figures.js [spoil]`, `check_touch.js FILE`, `check_folds.js`, `press.js`, `widths.js`, `jump_open.sh`, `tc.sh sectors`. Shared with Indices: `theme.*`, `common.js`, `page.css` (`take.sh`).

## The 44 rows
| Row | Where it stands |
|---|---|
| 1, 6, 15, 41, 43, 44 | strip and link gone; date, tabs, foot, "without dividends" stay |
| 2 | switch Sectors or Industries (27 ranked); groups under ten behind one button, not ranked |
| 3, 4 | headline and its sentence |
| 5, 13, 14, 25, 27 | gone, as decided |
| 7, 8 | map; mark "ahead over both" (six months and last month); other spans in the opened row |
| 9 | one sentence in "A whole sector, or one company?": 0.9 points |
| 10, 16 | fold "How to read this page, and what is too young" |
| 11, 28-33 | map: then and now in words, the two that lifted most, "Pick a sector", Figures |
| 12, 19, 24, 42 | opened row: lead week by week with usual range; middle company, its index, Nifty 500; where none exists the row says so |
| 17, 18 | "big ones better" by five points or more: 14 of 18 |
| 20-23 | opened row: finer kinds, the exchange's indices with first day |
| 26 | fold "Month by month", without a sum |
| 34, 35 | button "Breadth": "50 of 68" |
| 36 | opened row: in the best 50, middle share, leaders (top of the ten best) |
| 37, 38 | opened row: ten best by place, now and 23 November; orange is the model's 20 |
| 39, 40 | fold "All 68: returns, falls, volume, filters", until the Screener link works |

New parts: my share or its sector; profits against prices; does a lead last; folds on lifting and falls. `?late` and `?missing` show made-up examples.

## Changed or left out, for the user to decide
- **20:** price to profit of the 37 indices stands only on Indices (linked). **8:** the nine-month span is gone.
- **37:** "all 68", not 67: the ranking file gives Sudeep Pharma and CMPDI another sector.
- S10 (pairs) and S14 (size bands) are in neither table nor brief: not shown.
- "All 750 above average" reads 37 (277 of 739); S2's caution said 38, rounded twice.
- Finance's middle company in 2026: -10.4, approved -10.6. The company renamed on 8 December is now counted.
- **S9 under the new profit rule:** price is the middle of all companies of the record day, profit the middle of those with a profit then. So "almost everywhere" replaces "every sector": building materials about 0%. Property has eight with a profit: "8 of 12 earned more". Metals and consumer services "over 50%". Capital goods' price -12% (approved -11.5).

## Pictures and what touch gives
| Picture | Reading |
|---|---|
| map | lead, breadth, both on 23 November, its middle company |
| lead week by week | six months to that week, lead, usual range |
| twelve months | day; middle company, index, Nifty 500 |
| whole sector or one company | with and without the largest, middle one |
| my share | sector, how many did worse; slider |
| profit and price | both, companies counted, above that day's price |
| does a lead last | 11 half-years, monthly starts, points |
| month by month; lifting | month and points; points, weight, middle one |
| falls; 40% down | depth, wait, now; further, a year and three years later |

## Counted by me (`src/data.py`), for the statistician
1. Leads over 1, 3, 6, 12 months for sectors and 55 industries (S1's method), breadth now and a month ago, places, best 50, ten best.
2. The weekly lead since December 2023, each week with its own members; usual is the middle half.
3. The month's value and who lifted it; 2026 with, without the largest, middle one; both months and 12-month lines.
4. Profit from `profit_v2.parquet`: healthcare +17%, medicines +18% (as Market), technology +14%.
5. The 750 in equal parts against the Total Market (closes carried forward): 0.9.

Held against approved.json: one difference (Finance, above). A second script with another table of members gives the same.

## Least sure of
- Whether "ahead over both" and "big ones better" (the limit of five points is mine) are understood without help.
- **Profits of construction, building materials and consumer services** depend on whether loss-makers count: 15 or 28, 1 or 15, 54 or 35.
- Industry names in plain words are mine ("Lenders", "Brokers, exchanges, funds").
- Six young indices join the companies' line at its height on their first day.
- An opened row is three to four phone screens long. A place is not a filter: a share high in the ten may fail one.
- Legend: "Without colour" as on Indices; the line under it names orange here.
- Not tried: a real phone, Safari, a screen reader. Links to pages not yet built lead to nothing.
