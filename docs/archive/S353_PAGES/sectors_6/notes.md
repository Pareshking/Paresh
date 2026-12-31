# Sectors: notes (29 December 2026)

Build: `python src/data.py`, `node src/build.js sectors`. Checks: `check_count.py` (second count), `check_figures.js [spoil]`, `check_touch.js FILE`, `check_folds.js`, `press.js`, `widths.js`, `jump_open.sh`, `tc.sh sectors`. Shared with Indices: `theme.*`, `common.js`, `page.css` (`take.sh`).

## The 44 rows
| Row | Where it stands |
|---|---|
| 1, 6, 15, 41, 43, 44 | strip and link gone; date, tabs, foot, "without dividends" stay |
| 2 | switch Sectors or Industries (28 ranked); groups under ten behind one button, not ranked |
| 3, 4 | headline and its sentence |
| 5, 13, 14, 25, 27 | gone, as decided |
| 7, 8 | map; mark "also ahead last month"; other spans in the opened row |
| 9 | one sentence in "A whole sector, or one company?": 0.9 points |
| 10, 16 | fold "How to read this page, and what is too young" |
| 11, 28-33 | map: then and now in words, the two that lifted most, "Pick a sector", Figures |
| 12, 19, 24, 42 | opened row: lead week by week with usual range; middle company, its index, Nifty 500; where none exists the row says so |
| 17, 18 | "ahead by value" by five points or more: 13, and construction through one company |
| 20-23 | opened row: finer kinds, the exchange's indices with first day |
| 26 | fold "Month by month", without a sum |
| 34, 35 | button "Breadth": "49 of 67" |
| 36 | opened row: in the best 50, middle share, leaders (top of the ten best) |
| 37, 38 | opened row: ten best by place, now and 23 November; orange is the model's 20 |
| 39, 40 | fold "All 67: returns, falls, volume, filters", until the Screener link works |

`?late` and `?missing` show made-up examples.

## The round of repairs (30 December)
1. Sector of a company is the exchange's own list: healthcare 67, chemicals 44, construction 23, services 24. Healthcare's middle company now +13.4%, Larsen & Toubro 71% of construction.
2. Profit from `profit_v2b.parquet`. The count stands for property, construction, building materials, consumer services (lowest: 8 of 13).
3. "Ahead by value" on 13, "one company: Larsen & Toubro" ("1" on the phone); no verdict in the rows.
4. Map: hollow square, line, full square for the picked one and the three biggest moves; a touch picks the sector.
5. Value that fell: "held against it". Falls: **four** short records stand apart, not three: private banks began in January 2016.
6. Tabs Today, My share, Profit, Past; the lifting stands under "A whole sector, or one company?".
7. Headline, second sentence, "ahead: 6 months and 1" (a full point before rounding, only under Strength; services prints +1 and has 0.6, so no mark).
8. Opened row on the phone: 1.8 to 2.1 screens (18 sectors); the rest in folds; "Close" at the foot.
9. The critic's four small ones (19, 20) are done.
10. From Indices: `common.js`, `page.css`, `theme.css`, the tabs of `build.js`.

## Changed or left out, for the user to decide
- **20:** price to profit of the 37 indices stands only on Indices (linked). **8:** the nine-month span is gone. S10 and S14 are in neither table nor brief: not shown.
- "All 750 above average" reads 37 (277 of 739); S2's caution said 38, rounded twice. Finance's middle company in 2026: -10.4, approved -10.6 (a renamed company is now counted).

## Pictures and what touch gives
Every picture: name or day, then its figures. Map: lead, breadth, both on 23 November, and it picks the sector. Lead by week: usual range. Twelve months: middle company, index, Nifty 500. Whole sector: with and without the largest, middle one. My share: how many did worse; slider. Profit: price, profit or count, above that day's price. A lead: half-years, monthly starts. Months; lifting; falls; 40% down; held up: their own figures.

## Counted by me (`src/data.py`), for the statistician
1. Leads over 1, 3, 6, 12 months for sectors and 55 industries (S1's method), breadth now and a month ago, places, best 50, ten best.
2. The weekly lead since December 2023, each week with its own members; usual range is 8 of 10 weeks (since 31 December; before, the middle half).
3. The month's value and who lifted it; 2026 with, without the largest, middle one; both months and 12-month lines.
4. Profit from `profit_v2b.parquet`: healthcare +17%, medicines +18% (as Market), technology +14%.
5. The 750 in equal parts against the Total Market (closes carried forward): 0.9.

Held against approved.json: one difference (Finance, above), and the four sectors of repair 1, which only the second script holds. That script uses another table of members and agrees throughout.

## Least sure of
- **The industry of the two companies that changed sector is my label** (Sudeep Pharma: Chemicals; CMPDI: Business services): the exchange's list gives only the sector. CMPDI makes Business services the 28th ranked industry, with exactly ten.
- Whether "ahead by value" (the limit of five points is mine) is understood without help.
- Industry names in plain words are mine ("Lenders", "Brokers, exchanges, funds").
- Six young indices join the companies' line at its height on their first day.
- Not tried: a real phone, Safari, a screen reader. Links to pages not yet built lead to nothing.

## Mended on 30 December (S371 to S377; table in `s371/final/sectors_mended.md`)
- The market is the Nifty Total Market: `mkt` (line of twelve months), `lift` (who lifted it), `pf`, `back` and `py` (profits of its companies). `data.py` proves each count first with the Nifty 500 on approved.json's S6 and S12.
- A share without a price on the last day (`LAST`, `here`) is not in that day's figures; `change(..., month=True)` keeps it in a month in which it traded; `gone=True` is only for the proof on approved.json.
- `above()` uses the record's 200-day average, from 160 closes (the site's `ma_warmup`); `check_count.py` calls the record's own function (`with_exit_average`), read only.
- Paths point to `fin_sectors` and `fin_indices`. Do not run `take.sh`: the shared files have differed since S365.

## Repairs after the statistician and the critic (30 December, evening; `s371/round/sectors_repaired.md`)
- Python with parquet: `/tmp/claude-0/s/737984279691/scratchpad/venv/bin/python src/data.py`. Order: `data.py`, `node src/build.js sectors`, `check_count.py`, `check_figures.js`.
- Changed company codes come from the exchange's list (`renamed()`), not from a table by hand; `sec0`, `ALI0` serve only the proof on approved.json. `LOST` stops the build when a traded member has no sector.
- `falls`, `held`, `forty`, `spells`, `lifted`, `tells` are counted in `data.py`; of approved.json only S5 is still drawn.
- `part(id, fn)`: a part without figures says so, the others stand. `named()`: a long name is set narrower or on two lines. `follow`: the map's choice goes to My share.
- Tests on changed data: `tmp/mut.js` (sentences), `tmp/miss.js` (missing parts), `tmp/back.js` (Back, My share).
- Typed sentences for January: `s371/round/sectors_sentences.md`.

## Corrected after the four experts (31 December 2026; `s371/round/sectors_experts_done.md`)
- `data.py`: `deal` (5,000 blind deals of the companies into groups of the same sizes, for sectors and for industries; an end holds when fewer than one deal in twenty reaches as far) and `alone` (the deepest fall of each index and the Nifty 500 over the same days). `check_count.py` counts both by other means, and how dear the market was on the record day. Three more planted faults in `check_figures.js`.
- The line `#order` stands only under Strength; the words of the lifting, of the falls and of the foot of the list are filled in `sectors.js`.

## The vote of 31 December (S371, check 5; `s371/round/sectors_vote_drawn.md`)
- Page and sources as they stood: `tmp/before_vote/`. Every change is an edit on those copies: `tmp/vote_page.py`, `tmp/vote_data.py`, `tmp/vote_count.py`, `tmp/vote_check.py`.
- `data.py`: `pe` per ranked sector (middle, span of 100,000 redraws, companies, losses; the statistician's rule and file, `screener_quarters.csv`, not `profit_v2b`) and `again` (ten sector indices, 30 of 59). `check_count.py` counts both again by plain loops from the repository's own files, and gives each share's change by its code.
- `check_figures.js`: every name of the list is typed into the field once and its three figures, ring and slider are held; the price row word for word; one way on the map; four more planted faults.
- The own share's change is that of the dots (a payout of 10% or more taken out); a share in the list only since then has the record's. PTC India, Vedanta and India Glycols therefore differ from their 12-month figure in the list "All" (docs/DATA_FINDINGS.md F80, F93).
- `tmp/mut.js`: lead_holds, no_again, no_pe.

## One meaning of "usual range" (31 December 2026; `s371/round/usual_done.md`)
- Page and sources as they stood: `tmp/before_usual/`.
- The band of the weekly lead is 8 of 10 weeks (`use` in `data.py`: the 10th and 90th of every hundred), its reading says "usual range"; "the usual one" elsewhere is the middle one and stays. No sentence rests on the band.
- `check_count.py` counts every week and both bounds again for 56 sectors and industries (`ur`): the largest difference is the rounding. `check_figures.js`: bounds, words, two planted faults (the old middle half; an upper bound).
