# Stock page: notes (30 December 2026, after the repairs and the new states)

`stock.html`: one file, Sai Life first, a switch for ITC and Ratnaveer; `?state=bank` (Kotak, real), `?state=young` (made up, says so). `src/data.py` -> `data.json`, words `src/words.js`, build `node src/build.js`. The other states: next part. Pictures `shots/` (`phone_15.png` is from the older, longer page; `src/tmp/` is scratch).

## The rules in the code (30 December, evening: both expert papers repaired)
`src/rules.py`: profit in today's shares after a bonus or split, a quarter taken as filed (tax under 0 or over 60 of 100), codes that changed. `part4_shown_750_fixed.csv` (by `src/part4_fixed.py`): 5 of 750 lines differ from the settled list, which is untouched. `src/stuck_before.py`: 40 cases, over every share of the exchange that traded Rs 5 crore or more. What each finding became: `../../s371/round/stock_repaired.md`; what is typed and what it hangs on: `../../s371/round/stock_sentences.md`.

**Other shares through the page:** `python3 src/try_other.py` -> `src/tmp/try.html?co=` TECHM, NLCINDIA, SWIGGY, BOSCHLTD, YOUNG9, LOSTPLACE, NOPLACE, K434, K90 (their typed headings are another share's).

## The states that only sometimes apply (rows 2 and 54 to 59)
`src/states.py` (45 s; `fresh` runs the long steps of part 4 again) -> `src/states.json`; `src/states.js` puts them beside the other shares and makes the three made-up ones. None is in the switch.
- Real: `?state=renamed` Gujarat Energy (GUJGASLTD until 30 June 2026), `?state=new` Manipal Hospitals (98 sessions), `?state=left` Bayer CropScience (off the Nifty Total Market since 30 September, on none of our lists), `?state=limited` STL Tech (Sterlite Technologies: trading limited since 14 May 2026).
- Made up, because no share is in that state on 24 December (all 60 holdings are ranked, every ranked share has a price, every file is there): `?state=unranked` Sai Life out of the index, `?state=noprice` ITC without its 24 December, `?state=missing` ITC with every file but the prices held back; `&file=` names those held back: price, index, rank, book, results, cash, owners, actions, calendar, traded (with commas).
- Gujarat Energy's older prices: the split-off of 2 July is counted as the ranking counts it (factor of the file 0.8825 x 0.98333 = 0.868); known to a hundred-thousandth, so an old price to a paisa.
- We have no money in and out for the three real ones, and no days of Bayer's results: the page says so.

## Checks, on this build
- Build md5 cb8a07a9, all twelve states; nothing wrong:
- **Figures:** words 490, headings 213, folds and rules 185; pictures 13,557 lines with 66,607 figures, 89 scales; 116 sentences of the new states. `young` is made up and held against no file.
- **Layout** 320 to 1440: 1,040 looks. **Links:** 817. All addresses open: no script error, no empty part, no "NaN".
- **Jump** 320, 390, 1280: 17,196 readings, none moves. **Press:** 362, and 372 under the price picture.
- **Touch** 390, 1280: 176 of 176 pictures answer. **Contrast** day and night: 31,590 words, 7,172 marks.
- **Theme:** `theme.js` of Indices taken over; `theme_touch` 30 touches, `theme_back` right at both widths.
- **Against the approved build:** Sai Life, ITC, Ratnaveer and the bank the same in every reading, row, label and word; `young` differs in the two places above.
- Ratnaveer's "about an eighth less" before tax stands on the page's own count of shares (the quarter's average), not on the results file's (the quarter's end), where it would be 24%.
`python3 check_figures.py fresh spoil`: words and headings there; every reading, row, label and scale in `src/readings.py`, each figure held against the one value that belongs in its place. `node contrast.js [company or state]` measures every word (4.5 to 1) and mark (3 to 1) on its real ground, day and night, 390 and 1280; `node press_under.js` presses every choice under the price picture and asks whether a button moved.

## drift/one.js (Dashboard / this page)
| | screens | words a screen | pictures | whole width | colour | first picture |
|---|---|---|---|---|---|---|
| Computer | 15.8 / 10.0 | 238 / 128 | 17 / 11 | 4 / 4 | 2.46 / 0.54% | 805 / 1126 px |
| Phone | 18.8 / 11.7 | 106 / 108 | 13 / 11 | 0 / 0 | 2.56 / 0.57% | 993 / 1254 px |

## Of the two lists: not done, or done otherwise
- **Kotak has the selling ground (Rs 438).** REPAIR counts it among the shares on no list, but the test has held it since 1 December (rule line, statistician).
- Critic 18: the folded picture of 250 ordinary days stays out; one sentence says it.
- Critic 19: the bar shows the room to the price line; the places to 90th are in the rule line.
- Critic 11: the 200-day label moved and blue is filled where the market leads; "blue" is in the how-to only then.
- Statistician 18: he prints the market at +0.9% on Kotak's day; it is 0.845, so +0.8%.
- ITC on the phone, one year: no room for a 200-day label; the reading above names the line.
- By night the edge of the ground has a thin line: both grounds are nearly black.
- One count: 210 of the 750 pass. The test's own 212 is not on the page any more; the rule line gives the place without a total.
- One-offs (ITC Jan-Mar 2025 and that year; Kotak Apr-Jun 2024 and its year) are striped and never compared. Kotak's is a likeness only: its filing was not read.

## Left out of the table, by row
- 1, 18, 20, 26, 27, 33: as decided. 14: Portfolio. 45, 46: Sectors. 51: Guide. 16: the past places are a sentence.
- 23: dividend days: our list ends on 11 December. 35: money bars are cut over 1.5 times the 97th in 100; the reading has the real sum. 37: 1, 3, 5 years, all.
- 39: "How to read it" under each picture instead. 44: "44 pass". 48, 49: one line under "How old each figure is".
- Ratnaveer in rupees, not per cents (under 20 crore). Kotak: owners in two parts, no steps, no money part.

## Figures that differ from other pages
- Prices are of 24 December: 44 of 67 pass (43 on the 29th), Rs 47,801 crore (47,576).
- ITC's highest close: 480 in its own prices, 490 in the ranking file. Open which is right.
- Ratnaveer: months 37, 12, 184, 18 without the days the daily file repeats; usual day 141 as approved, 142 counted here; its place is not said to be within 2 (that check was of the 750).

## Least sure
1. The stepped edge is today's rule drawn back over a year in which another rule was in force; the caption says so.
2. "Where Rs 100 goes" and the area of part 3 need their "How to read it".
3. Kotak's announcement of January to March 2025: 6 May in our file, not confirmed. Its row is left out; its times still count from that day.

## 30 December, mended (index, "stuck")
The market is the Nifty Total Market; only "All" for ITC and Kotak keeps the Nifty 500 (`n5` in data.json). "Stuck" is counted in `data.py` from high, low and close, and checked in `check_figures.py`. List of changes: `../../s371/final/stock_mended.md`.

## 31 December, after the four experts (rows T1 to T5)
What changed and what was counted: `../../s371/round/stock_experts_done.md`; sentences: end of `stock_sentences.md`. Before: `tmp/before_experts/`. New in `src/`: `rules.py` `list_middle()` (middle of the members of a period's first day) and `limited()` (series BE or BZ); state `limited`. New in the checks: `check_figures.py` `experts()` (41 figures of the five rows, all 41 found when spoilt) and `keeps_all()` (537 companies: picture and sentence give one figure for what is kept). Build order: `data.py`, `states.py`, `mk_body.py`, `node build.js`; every check: `tmp/all.sh`. Fixed on the way: even steps between the years under the price picture; two labels on each other at a bar that was a loss a year before (768 px).

## 31 December, after the vote (V4, V7, V18, V19, V20, one count, faults)
What stands where: `../../s371/round/stock_vote_drawn.md`. Before: `tmp/before_vote/`. New in `src/`: `studies.py` writes `studies.json` (shares that doubled, shares 20 to 30% below their high, each beside all shares of the same days; Nifty 500 since 2010; run when a year completes, before `data.py`), `rules.py` `middle_times()` (losses as the dearest), `stock.js` `twoProfits()` (one rule for every company's last quarter, both ways) and `voted()`. New in `check_figures.py`: `after()` counts both studies a second way, `vote()` looks at 77 sentences and figures in all states; spoiled, all 248 are found.
"of all" and not "of others": the 50 and the 56 count every share of the same days, the doubled ones too; without them it is 48 and 54.
