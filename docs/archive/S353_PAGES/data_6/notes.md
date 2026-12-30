# Watchlist, Data, Guide: notes after the third repair (30 December 2026, prices of 24 December)

`watchlist/`, `data/`, `guide/`: one HTML each. States: Watchlist `?state=empty|typed|missing|old|unchecked`, `?visit=2026-12-02`, `?add=ITC,SUZLON`; Data `?state=late|unchecked`, `?owner`; Guide `#word`, `?from=`. The pages before this repair: `tmp/r2/`. The first two rounds stand, but for what is named here.

## All pages
A done: one test (`names.py`, `at_limit`) for both pages. RATNAVEER, HUBTOWN, AGIIL stuck, 2 days; MARSONS 3, EMUDHRA 2, RELINFRA 12 at the limit (7 at one price).
B done. C done: 54 + 1,437 + 31 + 1, each close from the exchange's own file. Differs:
- 236 old codes of unranked shares, not 194: the whole list of changes; and their old names since 2024.
- "HEG (graphite)" for HEG Limited, or two shares would have one name. In what ratio it was given is not in our notices, so "shares of both" and no picture of halves.
- An unranked share has its change for one week only (1,479 of 1,523 traded on both days). Under Month, Year or `?visit=2026-12-02`: its price, no dot, and why.

## Watchlist
1 A week is five trading days: 2 December 18, two months 29, thirteen weeks 36; a quarter back from 24 December has 62 trading days: 35.
2 Done. Your example does not occur: at a mark of 18% Tanla (−18.9%) is past it, so the headline names it. With a share whose change is not known: "None of the 4 whose change is known …".
3, 4, 7, 8, 9 done. 4: of all ranked shares 51 days in the last ten were over 50 times the usual one; each is shares times price, so true.
5 Done: all 59 changed days of the year on Data stand here. 6 The state brings Bosch (23 December) and Shivalik (24th, so "today").
10 Done. A statement's row is one share. In a statement the codes AVG and TOTAL are left out as headings; alone they are asked about. "Raymond" or "Bosch" alone still asks which one.
11 Done; 2020 counted again: 29.6 of 100.

## Data
1 to 5, 7 done: 143 touched, 1,012 not. 5 Nine of twelve, with Camlin Fine (850th of the Nifty 1000).
6 53 over 3%: notices of 12 months, splits taken out, one notice of two sources counted once.
In `unchecked` the file of splits is late in every table. "Printed" is now "the exchange's".

## Guide
1 Left as it was. 2, 3, 7, 8 done. 4 My own count: 36 and 67 of 100 since April 2016, 35 and 66 since November 2021.
5 As decided: "51 and 59 by months". My count by months gives 50 to 58, or 51 to 57 in nine of ten draws; 19 of 60 months under half. Shares of Vodafone Idea × 12.4.
6 No share of the list was split since 25 November: 87 holds either way.
8 In: the test, the Nifty Total Market, the close. Out: "Late" and "Cost"; "On the list, the 20" became "The test, its list of 20". Still eighteen.

## Checks on the final pages (`sh src/all_checks.sh`)
The full run was done once; it found a tag too wide (Watchlist, `unchecked`, computer) and two labels on Data, phone. I mended them and repeated what they touch, on the final files.
- Theme 0. 3,435 printed figures counted a second time, 0 wrong; 162,975 values behind the pictures, 0; 12 spoilt, 12 found; young shares 60, 0.
- **New, `check_paste.js`:** 48 statements of six forms, both orders of columns: 360 shares, 350 added, the others asked about or a heading; wrong shares 0. All 2,675 listed shares in 13 ways of writing: 0 wrong.
- **New, `check_groups.js`:** the kinds of C with three shares each (of unknown there is one), both pages; `unchecked`; short lists since 2 December; 112 looks at 390 and 1280: 0.
- Every share opened: 1,157 ranked, 1,523 not ranked, and those looked up on Data: 0. Any share on Data and Guide: 0.
- 320 to 1440 px, every state: 1,817 looks, 0. Putting in a list 67 steps, three widths: 0. Searches 48, links 101, by finger and keys 54: 0. The Backtest page is not here yet.
- Jump 0 of 6,020 readings, press 0 of 162. "Four faults" left: 0. Price sites named: 0 files.

## Least sure of
The week's change of an unranked share: no fall past the 20% limit is in it, but a small bonus issue between 17 and 24 December would not show. Real files of brokers: mine are imitated. Taken as given: 89 and 47% in cash, 37%, tax 20.8%, "14 of 100". Chromium only, no real iPhone.
