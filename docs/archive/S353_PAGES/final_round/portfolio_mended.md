# Portfolio: mended (30 December 2026)

`work/fin_portfolio/portfolio.html`, closes of 24 December. Build: `python recount.py && python data.py.txt && node build.js` in `src/`. `recount.py` first gives back the approved figures against the Nifty 500, then counts with the page's index. NTM: Nifty Total Market.

| Where | Before | After |
|---|---|---|
| First view: since 30 September, list +7.0% | Nifty 500 +7.2% | NTM **+6.6%** |
| January to September, worked out | -7.7% | -6.8% |
| December · to 25 November | -3.0% · +8.8% | -2.9% · +8.2% |
| Lead on 24 December · over five and twenty days | 0.7 · 0.7, 8.4 points | 0.6 · unchanged |
| Ahead on 28 of 58 days, 14 of the last 20 | | unchanged |
| Months ahead: 8 of 9, 0 of 2, 28 of 50 (18 of 25, 10 of 25), 4 of 12 in 2025, 26 of 48, longest run 4 | | counted again, all unchanged |
| Since 2 November · practice November | +6.4% · +9.7% | +6.2% · +9.4% |
| Falls of the index | -10.7, -2.9, -12.9% | -10.6, -3.1, -13.5% |
| Other starts · worst day · worst months | +8.1, -3.0 · +0.6 · -0.8% | +7.9, -2.9 · +0.5 · -1.2% |
| Table of months | list, Nifty 500 | list, NTM, points; then Nifty 500, points, as recorded |
| Nifty 1000, since 2 November | Nifty 500 +6.4% | NTM +6.2%; "NSE's own Nifty 1000 has no history until January 2027." |
| Smaller companies, since 1 October, list -7.1% | Nifty 500 +8.3% | Nifty Microcap 250 **-5.0%**; "the nearest there is: these companies are smaller still" |
| Above the 200-day average (record's rule) | Sai Life 53.9, Ather 52.3, Leela 32.1, Shreeji 39.8, Allied Blenders 27.4% | 53.4, **50.3**, 31.5, 36.5, 27.2%; the other 15 unchanged |
| Sizes | 50 largest, next 50, 100 largest | Nifty 50, Nifty Next 50, Nifty 100 |

`with_exit_average` itself on the 20 and ITC: difference 0.0. All 20 agree with Actions. No Tata Motors, no "stuck" here.

## What turned round
- **Smaller companies.** Headline "behind the market in both finished months" is now "**behind its index in one of two finished months**". October -5.7 against -7.8% (ahead), November -1.9 against +5.0% (behind), December so far +0.4 against -1.8% (ahead). Since October 2.1 points behind, not 15.4.
- **Sign only:** the Total Market list was 0.2 points behind since 30 September and is now 0.4 ahead. "Level with the market" and "Behind in both finished months" stay true.

## "Nifty 500" left, and why
Table of months, its sentence and CSV, Figures of the young lists: the record as kept. "Other indices", live periods: lists of indices. "Why this index?": the change and the small difference (+61, +59%).

## Checks on the last build (30 December, 18:40 IST)
Today, both lists: 6,982 figures, 1,835 dates, 46 sentences: 0 wrong; 15 of 15 planted errors found. Example days (`check_days.js`, new): 2,561 figures and sentences, 0 wrong, no "nan", "undefined" or empty sentence; 13 of 13 found. All views: touch 0 faulty, eight widths 0 faults, jump 0 in 13,038 readings (320, 390, 1280), press 0 moved. Pictures: `shots/`.

## Example days, read from top to bottom
Market: the NTM. Made up is only what is named here; "Example" stands at the top and at the shares.

| View | Stood there | Stands there now | How counted |
|---|---|---|---|
| `past` | Sigma at 895.00 among the shares, 947.20 in the trades; sums not adapted | 947.20, -7.5%, -3.0% on the day, everywhere | the real closes. Made up is only its one-year high: 1,200 (real 1,130.60, 5 October) |
| | past the line "since 23 Dec" | "since 24 Dec", -21.1% below its high | 947.20 / 1,200; the day before 976.05 = -18.7%, inside |
| | place 50 | "did not pass"; Allied Blenders 51, Shyam Metalics 57 | past 20% it fails the filter, those behind move up by one |
| `missing` | Sigma: "no price", but 947.20 in the trades and the spoken label | **Ather** has no price: none in picture, label, tables, trades file, list of a thousand | its close of 23 December (2,159.90) is 0.70 from the next: results, leads, weights, sectors counted again, none moves |
| | total 1,54,52,828, gain +3,93,742 | 1,54,52,557 and +3,93,471, "Ather at its price of 23 Dec" | 387 shares at 2,159.90 |
| | "One date for the whole page" | "24 December; Ather's price is of 23 December." | |
| `january` | below its high "0%, a new high" | "of 18 Dec", **0.4%** | +7.8% against +8.2% on 18 December |
| | +7.8% against the Nifty 500 | +7.8% against +7.2% | real to 30 November (+3.9, +9.8); made up: December +3.4, -2.5, January +0.4, +0.1 |
| | "All three: earned under the old selling rule" | "To December: ..." | January: the new one |
| | spoken label: 0 of 2 months, December ahead | 1 of 3, January ahead so far | from the months drawn |
| | 4 January over figures of 24 December, young lists too | 4 January over the first view only; below "From here on the figures are the real ones" and on the young lists 24 December | the date follows the part being read |
| `late`, young lists | | nothing wrong | |

**Weak point:** no close of January 2027 exists. The first view of `january` is made up, agrees with itself and is marked.

## Also seen, left alone
- `portfolio.css` redefines the theme's `p.slim` (one theme fault, already in the original).
- `work/pf_statistician/approved.json`: P3 was set to the Nifty 500 on 30 December, 03:44, against the user's rule. This page no longer reads that file.
