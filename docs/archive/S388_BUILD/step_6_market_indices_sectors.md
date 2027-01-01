# Build 6: Market, Indices, Sectors with their real figures (31 December, branch `s388-market`, nothing pushed)

All three are built, tested and run in the frame. With NEW_LOOK off today's site is unchanged.

## Weak points first
1. **Market must not go live before the new Screener.** The names of shares with a new high or low in 20 days leave Market (approved, 36). It links to `screener?fresh=high` and `fresh=low`; today's Screener does not know these words and opens unfiltered.
2. **The first reader after a restart or a new day waits longer than today:** Market 14.5 s (today's page 10.7), Indices 5.3 (1.4), Sectors 7.3 (3.7). "No slower than today" is not met there. Later visits are faster: 0.6 to 1.6 s until all stands, today 2.8 to 3.3. Making the figures once after the nightly sync would end the wait.
3. **Six things are not here yet** (below); each says so on its page. "Who did the lifting" was a whole part of Sectors, now one line.
4. **Indices is heavy:** 461 KB, 241 packed; a third is 520 weeks of 147 indices for the opened rows and the CSV.
5. **Read by nobody else:** the sentences for a fall, a new year, missing closes and indices are my wording after the statistician's rules, tried on made-up days.

## Figures that differ from the drawings (24 December), and why
**One rule:** a company that left keeps its last price, as on the Dashboard; the drawings left it out.
- **Market:** 750 companies (747); weakest fifth -39 (-40); healthcare 73 companies, 21% (72, 20%); monthly saving -43.9 / -35.5 / -13.6 / +17.7 (-43.6 / -35.7 / -13.8 / +17.5); five years held 46 and 86% (47, 87); usual gap of small to large 11.8 (11.7), the fifth ended 8 May 2026 (April); 26 companies of 2010 below their price (27). Foreign money ends 23 December, the last day held: 21,800 Cr (20,500), 21 days +46 (+42). Highs less lows -2.7 (-2.4). The 100 strongest ahead in 63 and 59 of 100 months (64, 60).
- **Indices:** index figures equal to the last decimal. Middle company costs 37.8 times (38.0), all together 25.7 (25.8), 732 counted (737). Lists drawn blind: 1 to 3 of 100 off (own fixed draw). Years to rule out luck: 17, 25, 47 (18, 26, 48): the site's rule is the population deviation.
- **Sectors:** breadth, places, months, falls, "down 40%" equal. Healthcare over 12 months +21.0% (+19.8), the same as on Market: 18 of 18 sectors agree, and a test holds the two counts together. Since 2021 the lead lasted in 5 of 10 half-years (5 of 11: one is not over); by monthly start 83, 71, 57 of 100 (85, 68, 55). Price to profit by the site's one recipe: consumer services 65 (57), everyday goods 44 (41). 27 industries ranked (28).

## Not here yet, and what each needs
| Page | What | File, size, writer |
|---|---|---|
| Market | gold, government bonds, a cash fund | three funds by day since 2008, 200 KB; nightly index sync |
| Market | shares locked at their limit in falls | each share's high and low since April 2016, 90 MB once, then five lines; nightly NSE closes |
| Market | the strongest inside each size | five columns in `data/momentum_health.csv`; its monthly job |
| Indices | how much of 100 rupees lies in finance, in the ten largest | the founders' part of each company by quarter, 60 KB; quarterly Screener job |
| Indices | which indices have a fund | matched by hand, dated so; NSE's list of funds, 20 KB, monthly |
| Sectors | who did the lifting since the quarter's end | the founders' part, same job |

Left out, not countable here: "half had reported by 31 January", "35 of 100 names change each month".

## Nothing dropped (`section_diff.mjs`)
Every heading and table carries new words, so every old line is a "-". I went through them by the approved tables; each is answered there. Before the switch:
- **Market:** verdicts and votes (8, 11, 17, 22, 25), the 750-share line (6), 10-, 20-, 100-day averages (32, 33) go. Yardsticks and month ends (26, 28) stand on Indices, the note on October 2021 (27) on Guide.
- **Indices:** six cards (12), "years led" (28), nine months (35) go; lines (36) stand in the opened row; 520 weeks (18) are a CSV on this page, not on Data.
- **Sectors:** macro sector, basic industry (2), 19 cards (12), "what would change the answer" (14), run and summed months (25, 26), three of the map's averages (30) go. The 37 indices (20) are in the rows and on Indices. Returns, falls, volume, filters (39) stay in the row until the new Screener takes a sector.

## Checks
- Python alone: Market 10 s, Indices 7 to 12, Sectors 10 to 16; 790 to 890 MB for the process. Profit without other income is counted anew by each page, 2 s; kept once it would save 4.
- `newlook_check.mjs`: no fault. Mine: 179 charts over 8,476 readings, no jump; 102 buttons, none moves; contrast of 20,600 texts, no true fault; every fold opened at 390 and 1280.
- `headless_smoke.py` passes with all three; `ruff` clean; the whole suite passes but for six errors in `test_nse_prices.py`, which want the file CI fetches. It found four breaches of house rules in my code; mended.
- Not done: TODO, CHANGELOG, PAGE_INVENTORY; keys beyond `newlook_check`.

## Shared files
Changed: `lib/market_figures.py` (`by_trading_day`, inside Market's first commit, not its own), `lib/names.py` (three short names), `headless_smoke.py`, the lists of two house-rule tests. Wanted: making the figures after the sync; `newlook_check.mjs` should see a part that failed to draw (one passed it; `mkt5/miss.js` finds it); the Screener's `?fresh=`; sending a row's figures when it opens.

## Pictures (30 December's data)
`mkt5/s_{market,indices,sectors}_30_{390,1280}_light.png`

## Read by a second pair of eyes (31 December, 20:55 IST)
- Counted again from the files, not from the page's code: the record's age and the longer waits (27.1, 76.2, 57.8 months; -18.8, -64.3, -68.0%), monthly saving over 1, 3, 5 and 10 years,
  one sum over 1 to 10 years, the fall inside 2026, the six sizes over a day, a week, a month, three months and a year, 183 up and 565 down, 36 of 100 above their average, 27 of 100 down by more than
  25%, the middle share by size: all equal. Of 18 sectors 16 were equal; healthcare (9.0, mine 9.8) and chemicals (-14.7, mine -14.9) differ by one company: Sudeep Pharma is Chemicals in NSE's own list
  and Healthcare in the older reference file. The page follows NSE's list.
- Mended: on Indices the row on records had no title and two sentences run into each other; on Market the figure of the three cases was in the caption's size on a phone (15 px, the drawing has 28) and in its grey
  everywhere; one word on Sectors was paler than its sentence. All three came from the wrapper around a filled-in figure, which a rule for `span` then catches. `wrap.js` looked for it on the nine pages: no other case.
- Not yet looked at by anyone else: the sentences for a falling year, a new year and missing files.
