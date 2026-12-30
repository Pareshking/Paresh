# Watchlist, Data, Guide: notes after the repairs (30 December 2026, prices of 24 December)

`watchlist/`, `data/`, `guide/`: one HTML each. States: Watchlist `?state=empty|typed|missing|old`, `?add=ITC,SUZLON`; Data `?state=late|unchecked`, `?owner`; Guide `#word`, `?from=`.

## Statistician
S1 42 of the 750 (38 low, 4 high), at least 95 of the 405; 147 shares touched, 1,008 "no fault known".
S2 37 corrected, 17 real and standing; marked in the list.
S3, K9 Ordinary dividends in no price; very large ones taken out of it, two places not yet.
S4, K4 "Check one share" names the share's own fault with both figures; stuck too.
S5, K3, S23 Only shares with a price are counted; the others named with their last day, a row each.
S6 "for the size of their swings, over 1, 3, 6, 9 and 12 months".
S7 66 after one day, about 55 after three (my count 70 and 53).
S8, S12 Eight in ten, week and month; none under Year.
S9 "in today's figures"; a line on about 50 older ones, Wipro 9 April 2013.
S10 38 and 4. By the same rule two of the 405 were higher before 2008 (Morepen, GE Power): 97, not printed.
S11 Four of twelve marked "not ranked".
S13 128th of 750, 121st as the rule counts; same in the first 96.
S14 Trucks −5.7, Ratnaveer +1.8; "(cars)", "(trucks)".
S15 See "The index".
S16 15 more, 10 of them rose. S17 "Raymond" and "Bosch", pasted, ask which.
S18 "new ones were issued". S19, K17 After three months a place, after six a chance.
S20, K5 One search (`hunt`, family.js): exact code, exact name, begins with it (larger first), old names, the rest.
S21 "not checked yet" in the list of 172 too. S22, K20 "nearly a year old".
S24 The price file's own factor: 180.04, 315.38.

## Critic
K1 The box stays under the picture, cursor in it. K2 "Not kept yet. Keep this list" beside the ticks; a list not kept lives through a reload; leaving asks once.
K6 "Two more carry a note". K7 The unknown names stay in the box and named.
K8 "old codes, not every old name"; 263 old names come from the exchange's own lists.
K10 "It stands below ₹1,123, where the test sells at its check on 30 December". K11 The orange dot is explained above the bar.
K12 "In force from the check of 30 December". K13 Hindware: its last day and why.
K14 Your sentence, as "How sure?". K15 The edge runs only in the lower half of a phone row.
K16 Rows further apart. K18 "tonight" twice. K19 "One at random".
K21 Lists named. K22 Weeks in ink. K23 A real minus.
Table rows: the price stands under the change, phone too; `?add=` asks; money a day in the Guide's three lists. Bosch whole on Data only. Not taken: the strip of coming days, as "Due" has its own time line.

## The index: every sentence changed
**Watchlist:** "The Nifty Total Market fell 1.5%" · edge "Nifty Total Market −1.5%", phone "the market −1.5%" · reading line · how to read · year: "2 of 6 did better than the market … Of all shares, 44 in 100 did" (326 of 733) · year picture and Figures · empty page · "Blue".
**Guide:** "Is the record real?": live +7.0 / +6.6, 2025 +6.0, bars, table, "The months of 2026 were written down against the Nifty 500, and stand so in Portfolio's table" · "before October 2021": 2022 to 2025 +61 and +59%, "because the other did not exist".
**Data:** "Where does the history begin?" · "And the companies that failed?": Nifty 500, with the reason.

## Checks on the final pages (`sh src/all_checks.sh`)
- **New, `check_list.js`:** from nothing to five shares, two ticks, reload, leaving, kept, ten names pasted, one off, back: 64 steps at 320, 390 and 1280 px, 0 faults. Seen in the pictures and added to it: the box jumped 240 px sideways on the computer; mended.
- **New, `check_every.js`:** all 1,157 shares on a list, each opened, 390 and 1280: 0. Data's 1,155 and the Guide's 750 looked up: 0.
- Theme 0 · 2,813 printed figures counted a second time, 0 wrong; 156,555 values behind the pictures, 0 wrong; 12 spoilt, 12 found · changed data followed.
- 320 to 1440 px, eight widths, every state (1,033 looks): 0 · 93 links, 75 into these pages: 0 · 54 pictures by finger, mouse, keys: 0 · 23 pictures read 6,020 times, 162 things pressed, 0 moved.
- Words a phone screen: Watchlist 110, Data 117 (was 110: the sentences you asked for), Guide 78; Dashboard 106.

## Own additions
All 1,155 shares have real figures on the Watchlist (806 KB, was 300): any share added has its week, band and year.

## Least sure of
Approved words not counted again: 180 failed companies, falls of 41 and 37%, tax 20.8%, "14 of 100". No real iPhone: Chromium only. The Backtest page the menu names is not here yet.
