# Figures rounded once; the stock page on the evening of a sale (31 December 2026 UTC)

Branch `s388-round-once` (4b8fe774) Nothing pushed. claude/amazing-hopper-kwcpmz is merged in twice: at the start, and at 20:56 UTC (25d49cbb), because the past-prices file had come into conflict; its two falls are now sent by the new rule. The proof below was made before that second merge; after it the tests ran again, and the new browser check on ten pages (not on the stock page).

## Weak points first
1. **The check in the browser is a sample.** `scripts/newlook_check.mjs` draws each page twice, every sent figure that ends in a five a hair up and a hair down; what is printed must stay the same. It sees that night's figures with every fold open, at 1280 px: no hover, no other choice of list. Figures in rupees are left out, so "₹19 Cr or ₹20 Cr" is seen but a bare "₹9,40,672" is not. GitHub's browser run has not run it yet; here the whole check ran against the site for the Dashboard: no fault.
2. **The Python test is complete only for two and three decimals.** `tests/test_s388_rounded_once.py` lists every figure sent with two or three plain decimals (prices, profit for each share, links 0 to 1); a new one fails until somebody looks at the page. A figure sent with ONE decimal and shown whole is only caught by the browser check. **Other helpers' new `number(x, 2)` will fail this test at the merge: that is meant; use `to_show(x)` or `number(x, 4)`, or add a price to the list.**
3. **Two-sign packed lines stay as they were** (Indices: price to profit by day under the pointer, 8,100 steps). Up to 0.1 off in about 1 to 2 of 100 hover values. More signs would make that page about 100 KB larger.
4. **A sum beside its parts can differ by 0.1.** Each figure is rounded by itself from four or six decimals (Dashboard's steps, Portfolio "who", Sectors' lift). Where a page subtracts two figures it shows with one decimal (Market's years: −35.4 and −33.6 make −1.8, exact −1.7) I left the difference of what is shown.
5. **Exact halves go away from nought.** The exchange gives price to profit with two decimals: 20.65 is now 20.7 (a browser alone prints 20.6). Ten such figures on Indices changed for this reason only.
6. **One row more on Portfolio.** Smaller companies, "Days to sell the thinnest share": the part that can be sold was sent as 0.0, so the row was silently left out; it is 0.049 crore and the row now says 2043 (as the page writes it, without a comma).
7. The stock page's proof covers 8 shares in the browser and 69 in the words; the size is for all 3,213.

## 1. Rounded once: how
- `number(v, 4)` for figures the page counts with; `to_show(v)` for long lists that are only shown; `to_show(v, 1)` for figures shown with one decimal in one place and whole in another; `shown()` is the same for the Screener and the stock page. All keep a figure that ends in a five a hair to its own side: −32.152 is sent as −32.152, 9.4619 as 9.499 (reads 9.5 and 9, not 10).
- Four plain decimals alone were not enough: of 1.2 million roundings tried, 22,218 were wrong with two decimals, 7,769 with four, 0 now.
- Rupees counted by the page (Actions) take weights with six decimals. Prices keep two. The Screener's file for download keeps today's decimals.
- Colours, words and counts: compared on 8 pages and 3 shares, class by class: none changed. One sentence of Indices changed with its figure, "usually 21.6 to 27.4" to "21.7".

| Page | before, KB | after, KB | packed, before | packed, after |
|---|---|---|---|---|
| Dashboard | 62.3 | 63.9 | 17.4 | 18.1 |
| Actions | 55.4 | 56.0 | 21.0 | 21.3 |
| Screener | 542.0 | 550.6 | 148.9 | 154.1 |
| Portfolio | 84.6 | 85.7 | 22.6 | 23.0 |
| Market | 225.6 | 227.6 | 66.1 | 66.6 |
| Indices | 451.6 | 452.9 | 246.9 | 247.2 |
| Sectors | 263.2 | 266.0 | 136.8 | 137.7 |
| Watchlist | 8.9 | 8.9 | 3.3 | 3.3 |
| Data | 76.2 | 76.6 | 29.1 | 29.5 |
| Guide | 87.3 | 90.9 | 32.2 | 33.7 |
| Stock page, each share | 48.6 | 48.6 | 18.2 | 18.2 |

**Proof.** Same prices, old code, new code, and the old code with nothing rounded; ten pages and 8 shares of the stock page with every fold open. 52 figures changed: 42 now read as the unrounded figure rounds; the other 10 are the exact halves of point 5. Data, Guide and Watchlist: none changed so; under the pointer some did (Guide +15% → +14%, Data 576 → 575). Buttons, sliders and pointer (a sample of each) were tried on the ten pages, not on the stock page, against the unrounded figures: what still differs is an exact half, an order among equals, or a figure the page rounds to "about" on purpose. The old pages give 82 faults in the new browser check, the new ones none.
Before → after (unrounded): Cupid 32.1 → 32.2 (32.152), 122.8 → 122.7 (122.746), 57.9 → 57.8 (57.849); Sai Life 37.0 → 36.9 (36.948); Standard Engineering 36.5 → 36.4 (36.445), 8.7 → 8.6 (8.645), 5.0 → 4.9 (4.947), 10.3 → 10.4 (10.354), 31.9 → 31.8 (31.847); Glenmark 13.8 → 13.9 (13.853); Reliance 13.3 → 13.2 (13.245).
Dashboard 3.1 → 3.2 (3.1505), 9 → 8 (8.459), 10 → 9 (9.480). Actions ₹9,40,672 → 9,40,742 (9,40,742.2), ₹4,70,410 → 4,70,371 (4,70,371.1), 2.5 → 2.6 (2.551). Market 38 → 37 of 100 (37.47), 4 → 3 (3.486). Indices 24,432 → 24,431.
Sectors 5.8 → 5.7 (5.7495), 0.3 → 0.4 (0.3503), 8 → 7 (7.4998), 108 → 107 (107.499), 43 → 44 (43.538), 22 → 23 (22.505). Portfolio 0.3 → 0.2 (0.2498), 26.3 → 26.2 (26.221), 13.3 → 13.4 (13.358), 9.9 → 9.8 (9.830), 11 → 10 (10.46).

## 2. The stock page on the evening of a sale
- "The rule for the Nifty Total Market sold it at the close of 31 December: at its check it was more than 20% below its one-year high. The rule for the Nifty 1000 sold it too, for the same reason." (Cupid). The reason is the one in the record's own trade list, as on Actions.
- All 24 sales read (2 + 5 + 17): more than 20% below the high; below both averages; no longer one of the companies the list chooses from. Four sold by the smaller companies' list are held or bought by the Nifty 1000 list: both are said (Filatex, Krishana, Standard Engineering, SSWL).
- Purchases that evening said "has held it since 31 December, from ₹3,361: level"; now "bought it at the close of 31 December, at ₹3,361". Three new tests.
- Found on the way: six shares' pages could not be made at all (a list of days without days): 8K Miles, HDIL, Parsvnath, Sunshine, Onelife, Securekloud. Mended.

## Tests
- 489 passed on the merged branch: tests/test_s388_*.py, test_s389_*.py, test_s391_route.py, test_s393_night.py, test_unnamed_sources.py, test_doc_references.py; `ruff check . -q` clean. The browser check's new part run on all 11 pages (stock page: three shares, before the second merge): no fault; the check's older parts were run for the Dashboard only.
- Files for download on Portfolio and Indices hold the same figures as before; Screener's too, by its own list of decimals.
- Expectations changed in test_s388_data, _lib, _screener and test_s389_sectors, only in the last decimals.
