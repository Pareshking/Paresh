# Portfolio: mended (30 December 2026)

`work/fin_portfolio/portfolio.html`, closes of 24 December. Build: `python recount.py && python data.py.txt && node build.js` in `src/`. `recount.py` first gives back the approved figures against the Nifty 500, then counts the same with the page's index and writes `src/approved.json`. NTM: Nifty Total Market.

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

`with_exit_average` itself, run on the 20 shares and ITC: difference 0.0. All 20 agree with Actions. No Tata Motors and no "stuck" on this page.

## What turned round
- **Smaller companies.** Headline "behind the market in both finished months" is now "**behind its index in one of two finished months**". October -5.7 against -7.8% (ahead), November -1.9 against +5.0% (behind), December so far +0.4 against -1.8% (ahead). Since October still behind, by 2.1 points instead of 15.4.
- **Sign only:** the Total Market list was 0.2 points behind since 30 September and is now 0.4 ahead. The headline "Level with the market since it went live" and "Behind in both finished months" stay true.
- Nifty 1000: still behind in November, ahead in December. Every other sentence holds.

## "Nifty 500" left, and why
Table of months, its sentence and its CSV; Figures of the two young lists: the record as kept. "Other indices", live periods: lists of indices. "Why this index?": names the change and the small difference (+61% and +59%).

## Checks on the last build
6,982 figures and 1,835 dates, 46 sentences word for word: 0 wrong; 15 planted errors, 15 found · touch 0 faulty · eight widths, all lists and days, folds open and closed: 0 faults · jump 0 in 2,607 readings (days and lists too) · press 33 and 31, 0 moved · drift as before · length unchanged at 1280 and 390; the young lists are 41 px longer on the phone (the index line). Pictures: `shots/`.

## Day views and lists: wrong or against the first view, left alone (all in made-up examples)
1. `day=past`: the holdings show Sigma at 895.00 rupees, -12.6%; the trades table still says 947.20, -7.5%. The total (1,54,52,828), the gain (+3,93,742) and Sigma's 4.2% were not changed with it.
2. `day=missing`: Sigma has "no price", yet the trades table and the picture's spoken label give its price and -7.5%, and the total counts it.
3. `day=january`: "Below its high 0%, a new high" cannot be: +7.8% is about 0.4% below the high of 18 December (+8.2%). "All three: earned under the old selling rule", though January runs under the new one. The strip's spoken label still says December. I set its made-up index to +7.2% to follow the change of index.
4. `day=late`: nothing. Lists: nothing beyond the headline above.

## Also seen, left alone
- `portfolio.css` redefines the theme's `p.slim` (one theme fault, already in the original).
- `work/pf_statistician/approved.json`: P3 was set to the Nifty 500 on 30 December, 03:44, against the user's rule. The page no longer reads that file; whoever does will get the old index back.
