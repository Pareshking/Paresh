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

## Step 4, S437, S438, S439
S437: 19 tables and 6 cards gone through. Mended 7 places: both sector tables ("6M, points", "1M"; phone "6M", "1M"); All columns ("Place 1M ago", "Place 3M ago", "new" without a place that day, "no place" for one that was held then; the days stand once in the note above); "How bumpy" (figure, market and date shared one cell; now a column each); "a month later" ("From the close of" once in the head); "Every trade" ("Price sold, or now", the word "now" left the rows); Left, each with its own date: "Recorded on" (4 different days), practice "Since", a share whose last price is older; "Counted from" in the day figures of the year picture (two values, they part worked out from live); "Five trading days" and the like are names of rows.
S438, selling rule: 6 places (RULE, NEAR, crossed, overLine, the trades' reasons with their csv and the sentence that counts them through actions.in_order; the label under a row of the picture of the 20 has narrower letters at 360 and 320). Readings: 20 pictures + 2 of the younger lists swept (press/w6_pf/reads.js), 13 had figures without words or with unclear ones, mended: c-who (rest and share), c-turn, c-days, c-char, c-falls, c-below, c-luck, c-sell (2), c-alone, c-small, c-n1000; fine already: c-strip, c-few, c-others, c-hold, c-size, c-year, c-oct, c-years, c-exact.
S439: marks and names looked for in page.js (bold, xl, shaded, first row, fixed names). Two: in c-char only the first sector of a reading had the orange sign; the practice sentence named "Best mix" alone by its name in the code (now all that wait, by their month). Fine: worst year (computed, explained), the first five (explained), the list among other indices (its own colour, explained).
Tests: tests/test_s437_portfolio.py; changed because they pinned old words: test_s388_second_reader (crossed), test_s401_other_days x2 (NEAR, random lists).

## Step 5, finds and the two things of 10:58 (b98dc4b1)
Selling rule: "below 90th place; more than 20% below its one-year high; or below its 200-day average", places and percent and days from F.rules (RULE, UNDER, NEAR, the trades' reasons through in_short, the head "Above its 200-day average"). The 50-day one stands only beside a share it keeps now (new field `kept`; none today, tried with e_kept.js).
Sentences right when written, wrong today or soon: 17 found and mended. "One month cannot tell"; "no pattern" of the starting days; the sector cap 40%; the tax of 20 and 20.8%; "One date for the whole page" (the random lists are older: said); "beat all 2,000"; "how many of 2,000 random lists"; "Both by the rules until December 2026"; "which chance alone can do"; "Chance alone does that often"; "most of these companies are smaller still"; "not counted here yet" (now: not counted, and why); "stands a little lower here"; "The deepest was mostly its own"; "See the 20"; "Read the 20 shares"; "a full column 40% of the money".
Left, with reason: "Too early to say" (a rule of the page: it stays so for five years), "Every price at which it bought or sold is the exchange's close" (how the record takes prices; the restated are counted under it), "Months ahead come in runs" (past data, fixed), facts that carry their own date, SMALLPOOL (theme.js).
Finds: mended P2/38, P3, P4, P6, 39, 40 (younger lists' card with last day, month so far, below its high; their pictures rest on the newest month; opened Figures stay after a change of list; heads of the wide table keep their height when sorted; "Gain since 31 Dec"). P5 and F1: account A's. Left: P1 (the younger lists' shares stay a table; a line says what only Total Market has), 31 (the wide table has no side frame to touch).
Second way for the card: Nifty 1000 +0.4/-0.1 as on the Dashboard, high 9 Dec 2026 by own count; Smaller high 7 Oct by own count.
Tests: tests/test_finds_portfolio.py; changed for the words: test_s388_second_reader, test_s437_portfolio.
Final pictures taken again from b98dc4b1 (final_*.png).

## READY 2
READY 2: b98dc4b1. nptests.sh: 1906 passed.

## READY portfolio A: **e58baff5**
- "same rules and costs to December 2026" is gone in both places: the costs are the same throughout, the rules changed in December 2026 and January 2027, with a link to "How was each month made?", which tells it in full from track_record's own dated settings (no more back to 5% each month, only the 750 scored, averages from 30 closes, high of 365 days).
- Live: "from the close of 30 September", and in the fold, the key and under the picture of the shares "The first live portfolio was bought on 1 October; what that day made is still September's."
- Healthcare's 20 points: by the 750 of 1 July, and the sentence now says so. Chosen because the table, the other fold and the page Sectors count by the members at the start of a span; today's 750 would favour those that came in because they rose.
- A place: the Guide's sentence, shorter. Set back to 5%: what holds since November too (March and September; none past 15% at other checks).
- Figures from the settings or the page's figures: 2,000 and 1,000 crore, 12 and 16 November, end of the first year, 10 crore, 90 days, 20 shares, 40th place, 50 days.
- The statistician's two: the 61 of 100 hangs on January to September 2026 (told only while the years before stand behind the middle random one), and the 49 stretches overlap.
- Left: names of the practice portfolios ("30 shares, kept to 90th place") are typed; they are names, and theirs are other rules.

## READY portfolio B: **96b8e28e**
- All about 130 places with "list" are written anew (page, pictures, readings, tables, files, words for a screen reader): "The paper portfolio" first, then "the portfolio"; "in the Total Market portfolio too"; "no longer in its index"; "at each check"; random lists are "random portfolios"; "January's shares, left alone"; file column "portfolio %", the third file is called "Portfolios" (file name portfolio_lists.csv stays).
- Heading "When it fell, did the market fall too?"; the question of the luck part is shorter, so no heading has a line more at 360, 390 or 1440. One line more only in the first column of the practice table and the heads of one small table, both in folds.
- The two older tests (s372, s409) are mended, and those that pinned "random lists", "the list", "list left alone".
- Stays: addresses, ids, keys, file names, the disclaimer. theme.js still says "this list" in SMALLPOOL; Portfolio no longer uses it, Actions and Dashboard do.

## READY portfolio C: **d9c8c2ae**
- The fall: −41.0% is by the rules until December 2026, on the 750, by days. Beside it now: 36.8% by the rules from January 2027 on the same 750 (link Dashboard) and 29.2% without the 250 smallest, by week ends (link Backtest). 2025: −27.9%, Backtest −14.5% (older rules −14.0%) without the 250 smallest. All read from the files; without a file the page says nothing. No figure changed.
- Today's rules on the 750 in one sentence: October 2021 to November 2026, 23.8% a year against 10.2%, falls 36.8% and 19.0%, worked out afterwards, before tax. New keys a_year_pct, index_a_year_pct in rule_on_past_prices(); a short line also beside 2022 to 2025.
- Smaller companies, October 2026: dated finding (STL Networks had no prices when it was recorded, fell 21%; with it −6.6% before costs; the recorded −5.7% stays). Recounted here from the closes: −21.1% and −6.58%. It is shown only while the record has that figure.
- A place is said to be one "of those that pass": head "Place now", the selling rule, the line of the younger portfolios, under the trades.
- 320 px: the switch over the months table stood 20 px past the edge since "The list" became "The portfolio"; mended in page.css. newlook_check: no fault (was 4).
- Heads of the two small tables in folds are back to their old height; no heading has a line more at 360, 390, 1440.
- nptests 2453 passed, ruff clean.
- Left: names of practice portfolios ("kept to 90th place": their own rules, typed), file name portfolio_lists.csv, words in theme.js ("this list" in SMALLPOOL and INCASH).
