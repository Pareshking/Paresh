# w6_pf: Portfolio (branch b6/b-portfolio, base 622bc18c)

## Step 1, S441 (years)
Places counted (page.js of the base): 41. Fixed year or "the years before": 46/48 card "The years before", "A bad year, just before 2026", 171 "no total for 2026", 172-173 months without year, 226 aria "The months of 2026", 245 swing, 251-256 heading, note and question of the years, 262 luck "to 30 November … 2025", 292, 294, 323 alone, 506, 544, 547, 563, 568, 592 ages and marks. Days and months without a year that soon come round again: LIVE0 x21, GAPD, FL.*, F.side.from, ML, CL, w.day, worst month, bought dates, rows of the tables. All mended but:
- "since the check of 30 December" on Smaller companies comes from the shared theme.js (SMALLPOOL): needs its year from autumn 2027 on. Report.
Same list, same rule? docs/archive/S353_PAGES/portfolio_3_engine_years.md: the engine on the record's own settings gives each month of 2026 within 0.23 points, together +50.4 against +50.0: 2022-2025 and 2026 are like for like (750 members of each date, rules until Dec 2026, 0.3% costs, before tax, no dividends, price index). Differences said on the page: 2026 counts from the close of 1 Jan 2026 (first purchase); nine months worked out 1 Oct 2026, three recorded; from the list of Jan 2027 other selling rules.
Second way (press/w6_pf/second.py: ledger, past-prices file, index closes): 2021 +16.94/-0.53, 2022-2025 equal the file's years, 2026 +48.30/-0.76, its parts +44.40/-6.78 and +2.70/+6.46, 2027 -0.5/-0.1. All equal to the page.
Tried: clock 4 Jan 2028 and 4 Jan 2029 with made-up months (later.py), no years before (e_nob), no 2027 (e_no27), months without a figure (e_hole), nothing worked out (e_noa). With e_noa the two line pictures of Record (c-year, c-below) say "The figures of this part have not come": as in the base, left.
Tests: tests/test_s441_portfolio.py (6); changed because they pinned old sentences: test_s388_portfolio (nothing is added up across), test_s389_rule_past (same), test_s415_portfolio x2 (Jan of a new year names it; the luck heading).

## Step 2, S443 (the table of months)
New part "How did each month go?" (#months) right under the first picture, before the folds. One row a year (newest first), 2027 to Nov 2021; phone: months down, years across, newest first. Switch: The portfolio / The market / The difference (S447 words). The fold "Every month and quarter in figures" is now #quarters: quarters with all six columns, months only with Nifty 500, points ahead of it and Momentum 50; the strip's own "Figures" table went (the same 63 months), a link to the table stands in its "How to read it". Dashboard's link portfolio#months ("The record, month by month") so lands on the open table.
Checked a second way (press/w6_pf/compare.py against second.json): 840 cells (63 months + 7 years, 3 positions, wide and phone, light and dark): none different; 63 readings of the strip: none different. Classes (hatched/live/ahead/behind) of every cell checked too.
Contrast of the painted cells: lowest 6.73 by day, 4.59 by night (the darkest grey stripe). No figure leaves its cell at 320, 360, 375, 390, 414, 600, 768, 900, 1024, 1200, 1440, 1920 (fit.js), nothing pushed sideways; from 9 years on (2029) the phone puts the oldest in a second small table.
Tried: a month without a figure (–, no total), no 2027, nothing worked out, no years before, Jan 2029.
Tests: tests/test_s443_portfolio.py (6); test_s389_rule_past: the sentence "Every quarter is of one kind".
Pictures: press/w6_pf/final_*.png

## Step 3, S442 (words that send the reader elsewhere)
19 places. Already links and landing right (8): See the 20; What the rule would change: Actions (3); How the rule did in other years: Backtest (3); How old each figure is. Gone with S441/S443 (2): "2026: see Record", "the picture above" (random lists). Mended now (9): "the buttons above lead to the two other lists" (two links), "only the Total Market list has worked-out months" (2, one on each younger list), "as on the Dashboard", "that stands in the table of months", "the calendar years above", "the five of the line above" (now "the first five of each"), "the other sectors are under Figures" (a button that opens them), "the falls below".
Pressed all 13 links of main at 390 px with the folds shut (press390.txt): each lands 64 px under the top on its part, folds open. Left: "point at the picture" in two readings, it speaks of the picture it stands in.
Test: tests/test_s442_portfolio.py (2).

## READY 1
READY 1: acfbb9ec (merge 0ccc4504 of c3ffa82a without a conflict; page.css without the !important, same sizes at 360, 800, 1100, 1440; the test looks for id="months"). nptests.sh: 1734 passed, 1 skipped. Dashboard's and Guide's links portfolio#months pressed at 390 and 1440: the open table, part 64/72 px under the top.
