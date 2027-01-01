# Watchlist, Data, Guide: notes after the fourth repair (30 December 2026, prices of 24 December)

`watchlist/`, `data/`, `guide/`: one HTML each. States: Watchlist `?state=empty|typed|missing|old|unchecked`, `?visit=2026-12-02`, `?add=ITC,SUZLON`; Data `?state=late|unchecked`, `?owner`; Guide `#word`, `?from=`. The pages before: `tmp/r3/`. What nobody named is as it was; the hundred squares and "Can I have the figures?" stay.

## Guide
1 Done. The words have no arrow (nothing more stood behind it); the questions keep theirs.
2, 3 Done. The line over the heading said the same as the new heading; now "Help for every page of this site".
4 Done in both pictures, the small signs and the key; the hundred dots of "Will it go on?" follow (full yes, open no).
5 Done. The open answer repeated line 2 word for word; now: "The list shows what fixed rules hold on paper, not what anyone should hold."
6 and 18 Months under half, of 61, ranked on a month's last evening, one and two earlier: **19, 21, 24** (`count_goon.py`). Printed: "In about one month of three …", by year only "between 46 and 61"; the three counts are under "Figures". The test ranks on the last evening but one: 21. As it trades (bought at the last close) it is 17. The "54 of 100" is of the last evening; the others give 53. "Typical share" became "middle share" in this answer.
7 Done; nineteen words, and the heading says so.
19 Done, in "What do the costs cover?". Taken from the statistician, not counted by me.
21 The sentence stands word for word in the answer to "How far can it fall?", the only place where 37% stood; no word and no fold had it. 67% stands there and in the picture, which now shows both falls side by side on one scale (₹33,000 and ₹63,000), and in its table. The line under it gives ₹, the way back (58%, 204%) and the months of both. Figures from `bt_statistician/approved.json`, GUIDE; not counted again by me. The short form was needed nowhere.

## Data
8 **Three words fewer:** "All 1,155 prices of 24 December are in. Three faults are known; they touch 143 shares." With "of 1,155" a second time the heading takes three lines, five on the phone, and pushes the picture down. "143 of 1,155" stands over the faults. Under the heading: "The closes themselves are right".
9 PTC India, Genus Power, Gujarat Energy. 10 Done for every share; Tata Motors keeps its own words. 11 Done, with a small 0.
12 **Not "17 were real falls": of the 17, 13 were rises.** Printed: "Since 2017 our rule took 53 large moves for splits; 17 were real, and those are kept." Dots: 99 of 143 are smaller companies.
20 "And its dividends?" under the sum (`data_paid.py`). 827 of 1,155 paid, 812 have both figures. A reason instead of a figure: 6 younger than a year, 4 with a part split off after the payment, 2 whose price files differ, 1 without an exchange price a year ago, and **Trent and Goodluck, where the notices name two amounts** (Trent 4 and 6). PTC and Federal-Mogul Goetze: the large dividend is put back into the old price and counted once, so "without" is not the year's change on other pages; the line says so. Of the 750: middle difference 0.62 points; the statistician has 0.6.

## Watchlist
13 Done, under the headline, on the phone only: on the computer the opened share says it.
14 Done. 15 An open square, in the picture, its line and both keys.
16 The button stands under "My list"; under the picture a link leads to it.
17 Done; the small tag "delivery only" stays, the Guide explains it.

## Still true from earlier rounds
One test for stuck shares on both pages (`names.py`). 1,523 unranked shares: price and one week only. "HEG (graphite)" for HEG Limited, or two shares would have one name. The mark is 10% times the root of the weeks away, none beyond a quarter.

## Checks on the final pages (`sh src/all_checks.sh`, one full run on these files)
- Theme 0. 3,571 printed figures counted a second time, 0 wrong, every figure spoken for; 162,975 values behind the pictures, 0; **spoilt on purpose 14, found 14** (two of them new); young shares 60, 0.
- New, `check_paid.py`: the dividend line read off the page for all 1,155 shares against a second count from the exchange's own closes: 0 wrong. ITC 14.50 not 29, Bosch 13.50 not 270, PTC 31.50 and Federal-Mogul Goetze 94, each once.
- New, `check_open.js`, 320 and 390: opening and shutting the ten answers moves nothing above the finger; "Keep this list" stands once: 282 looks, 0.
- 320 to 1440 px (1280 too), every state: 2,096 looks, 0. Putting in a list 67 steps, three widths, 0; brokers' lists 0; every share opened or looked up, 390 and 1280, 0; searches 48, links 106, finger and keys 54, 0. The Backtest page is not here yet.
- Jump 0 of 6,020 readings, press 0 of 128. No price site is named in any file.

## Least sure of
The week's change of an unranked share: a small bonus issue would not show. Brokers' files are imitated. Taken as given: 89 and 47% in cash, 37%, tax 20.8%, "14 of 100". Chromium only, no real iPhone.
