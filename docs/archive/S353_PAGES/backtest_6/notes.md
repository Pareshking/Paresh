# Backtest, step 6: notes (31 December 2026)

Build: `cd src && node build.js`. Data: `below.py`, `days5.py`, `vote.py`, then `data.py` (from `bt_statistician`, step 2 data, `new_figures.json`; Python of `scratchpad/venv`), names: `check_names.py`. Check: `node dump.js && python3 check_figures.py`; `spoil.py` checks the check; `other.py` shows the page on six other states of the data.

## Third repair, 31 December, after the four experts (report: `s371/round/backtest_experts_done.md`)
Rows B1 to B21 of `backtest_decisions.md` C, with the sentences of `backtest_statistician_3.md`. New files: `below.py` -> `below.json` (how far below its high a share stood when the 20% line sold it; needs the session's price files and pyarrow), `days5.py` -> `days5.json` (five buying days of the last three years, a fresh start after all tax; from the statistician's engine run). Run both before `data.py`. `first.js`: where the first screen ends, two builds side by side. `see.js`: pictures of every changed place.
- **Whose rules a change was tried on** (`CAME` in `tool.js`): true while an answer stands that was chosen under the rules until December. The answer says so, Back returns there. `room()` measures every answer with that longer line.
- **Two ways of counting never side by side:** a changed rule is an average of five buying days, so its fall stands beside `J.fall5` (65.9), its year beside `J.mean5` (26.7). A ready set is our own day: its fall beside 67, its year with `y5` beside it (worked out from its two leads; the same sum meets all 165 printed changes within 0.25). "A lucky one": more than 1.5 points over its own average of five.
- **First screen on the phone:** the line for five buying days needs one line, so the falls over half stand in one line there and leave out "58 months" (it stands at the falls).
- `R.old.wider`: the older rule on the list of 750 (Portfolio). It bought a trading day later there and went back to equal parts every month; on our day it lost 24.2% in 2025, not 27.9.
- `spoil.py` now deletes the old reading first: a copy of the page that breaks no longer passes for one without a fault.

## The vote's five lines, 31 December (report: `s371/round/backtest_vote_drawn.md`; the page before them: `tmp/before_vote/`)
All folded, no new box: T1 `lock-0` (f-lock), T2 `groups-0` (f-groups), T3 `yard-2` (f-yard), T4 `alarm` (f-halves, both sets of rules, each with its own dates), T5 `tries-2` (f-tries). Figures: `vote.py` -> `vote.json` (prices traded, the engine's months, the 2,003 sets of 24 December), run before `data.py`; `check_figures.py` counts them again. Not drawn: T6 and T8 (the owner), T7 stays, T9 out. `voted.js`: pictures of the five and the page's length.

## The last round, 31 December (report: `s371/round/backtest_final.md`; the page before it: `tmp/before_final/`)
The user approved the page with five changes.
- **F1** the empty fold of January's list is gone; `.onward`, a line among the folds, leads to `portfolio.html#alone`.
- **F2** the band of the buying days (`ruler()`) and its four sentences are gone. `year2()` keeps the two figures: a changed rule and the rule on the average of five buying days; a ready set also on our own day, with "a lucky one". The range 25.7% to 28.3% stands at the falls only. `D.days` and the sets' `ys` left the data.
- **F3** ten checks open: the three gaps with sentence and word (`data-ck` takes the word from `TEN`), then `#tenl`, seven lines, the soft spots first. The fold "How each was checked" holds the longer texts of all ten, letter by letter.
- **F4** `openYears()` in `pics.js`: from 1024 px the table of the years stands open under its picture, in two halves; below that it waits behind "Figures". Its gaps for January's rules are now worked out from unrounded month ends and the index's own closes (`data/benchmarks.csv`): five last digits moved (2001 -0.5, 2003 +10.4, 2015 +8.8, 2016 -9.0, 2017 +31.7).
- **F5** the cloud of the 165 changes waits in the fold `f-chg`; heading, sentences and caution stand open.
`final.js`: pictures of the five places and the page's length. `dump.js` reads them at 1440, 1024, 1000 and 390 px (`final`), with a dot touched, tried, and Back; `spoil.py 5` plants eight faults for them.

## Repaired on 30 December, evening (papers: `s371/round/backtest_repaired.md`)
**A figure of one set of rules cannot stand under the other.** `facts.py` works out every figure of ONE set; `data.py` calls it twice (`R.jan`, `R.old`). On the page `G` is the chosen set, `F` the index and what holds for both, `J` what is counted only for January. `only()` prints `J` only inside a part marked `data-only="jan"`, and `say()` writes "Rules from January 2027" on every such part (15) when the other set is chosen. `recount.py` is a second count from the raw runs, without `facts.py`: for January it gives the approved figures, for the old rules it is the judge in `check_figures.py`.
**Nothing moves under a changed rule.** `room()` in `tool.js` lays out every kind of answer once, unseen, when the letters are there and when the width changes, and keeps that room from the start; at rest the bars of "What it gave, and what it took" take it (329 px on the phone at 390, 131 on the computer at 1440; before the second reading 276 and 100). Cost: 0.3 s here, 1.4 s on a phone four times slower. To keep it small: "Gain and pain by number of shares" (both sizes) and the growth line of a ready set (phone only) stand in a fold of the answer; the growth line opens by itself where the answer leaves room (`openLine()`), as tall as that room. `still.js`: 219 states at 8 widths, 0 moved.
**No hole under a short answer.** A changed cost, "Best mix" and "Not tested." have no figures of their own: under them the bars of the rule stay, headed "The rule as it stands" (`asis()`), as many rows as the room holds, the most asked first (`RANK`). What is left over under the others goes between their parts. `holes.js`: at most 120 px empty after any choice at 8 widths. Not chosen: letting the room shrink, because then the part below moves when the end of the tool is on the screen.
**One rule for every verdict** (`side`, `near`, `grade`, `verdict` in `tool.js`): 90 or more of 100 in both parts, "Better, on paper." (the test also asks for double costs and four of five buying days); 10 or fewer in both, "Worse."; everything else, "Cannot tell.". 9 to 11 and 89 to 91 are "Just at the line" at the bar, and then the sentence calls nothing clear. `check_figures.py` holds the rule a second time and compares answer, list, table and bars.
**A late date** is marked in the yellow of the theme ("due"), as on the Data page; a red was tried and taken out (31 December, 02:40).
**A number of shares moves the place of sale** (4.5 times as many), as it was tested. A change that replaces a line strikes that line through.

## Every row of the table (O = open, F = folded, T = in the tool)
3 rule as a sentence, three ways of selling O; limits, cost, calendar F "The rest of the rule" · 4 switch O · 5 button in the bar O · 6, 8-11 T · 7 T last group, and the ten checks O, one line each, their texts F "How each was checked" · 12, 13, 68, 69 messages: only a page that runs a test has them; "Not tested", "No result here", "not known yet", "no figure yet" and the date marked late stand where a figure is missing · 14 three pairs O · 15 last sentence word for word O · 16 to the Guide · 17 O in the answer (changed line; "all other pictures stay with the rule") · 18, 19 O "What it gave, and what it took"; 203 of 329 months, 19 of 36 F · 20 O twice · 21 one line under each picture · 22 F, no ± · 23 F · 24, 30, 35 gone · 25 F "What can this test not see?" · 26 F, both on the closed line · 27, 28 O · 29 F eleven beside nine · 31, 32 O, "Figures" with gap and Total Market · 33 Portfolio · 34 F · 36, 37 after tax O, costs one line and F, monthly reset T · 38, 39 O two lines · 40, 41 three O, ten F · 42, 43 O · 44 average win and loss O, best and worst named in the picture · 45 link O · 46 three files O (the lists at month end are new) · 47 F with search · 48 F "on my date" and file · 49 F month by month · 50-52 F · 53 F, two buttons · 54-56 F · 57, 58 F · 59, 60 T ruler, and one line at the falls (no longer under the three pairs) · 61-65 T eight sets, growth line and years (its sum in rupees is gone: it rested on a lucky day) · 66 O in the bar, footer; red when late · 67 O · 70 nothing dropped on the phone.

## Arrived from other pages
Dashboard "When have strong shares led?" F under Doubts · Portfolio: which rule closed each trade F (groups, table, file); "January's list left alone": one line with a link to Portfolio, which has the figures · Configuration 7, 8 (limits, costs) F; 29-37 rules and sets T; 38-45 what each test found F "What earlier tests found, the five that failed too"; 46-48 notes on limits and trading floor T and F · Guide 18-20 weights, 36 skipping five days, 37 monthly against six-monthly F "Whose weights are these". The old answers there are of tests since 2010 with the rule until December; they say so.

## Left out or changed, and why
- Of the samples: the list of the line's questions (length), seven words, "721 times" as a headline, the wedge picture, "what each rule gives" as a table (the tool answers it).
- "57 months" of the old rule's fall reads 58: counted the same way as the other rule's.
- "7 of 26 whole years": 1999 and 2026 are part years and not counted.
- "The later the start, the smaller the gap" is not true in the figures: bars by start year instead.
- After a change of one rule year and fall are the average of five buying days (the rule: 26.7 and 65.9); for the ready sets they are our own day (27.1 and 67.1), because their line is; the year on five days stands beside it. Each says so. Never one against the other.
- Costs: no odds, no try, as decided.
- Chips "winners, losers, open" over the purchases gave way to "newest, most wrong, most right"; the file has all.
- The word "today's rule" is not used: until 31 December it is another one.
- The rule for the averages: a held share is sold only when it is below its 200-day AND not above its 50-day average. That is what the test and the engine do (`src/engine/backtester.py`, line 1710; `monte_carlo_rules.py`, line 167). Of the 79 such sales 50 can be checked against prices: all 50 were below both. PGHL, 26 February 2009, stood between the two and was kept.

## Counted here, not approved word for word
average winner +51%, loser -14%; most wrong and most right (one month after the sale); own falls dated by week ends except two; every figure of the old rules under "Until December 2026" (`recount.py`); gaps by year; Total Market by year (from 2022). `check_figures.py` works them out again.

## Names
679 codes. The name is the one in force when the share was last held. The 84 codes that stood bare have names now, from two more files of the repository: `data/reference/historical_industries.csv` and `nse_index_rebuild/pre2010/names.csv` (`check_names.py` compares). Left as a bare code: 0. 31 names read like their code because the company is called so: ACC, BEML, BPL, BSE, CEAT, CESC, CMC, EPL, FDC, GAIL, GHCL, GTL, HFCL, IBP, ICICI, ICRA, IDFC, ITC, KCP, KRBL, KSB, LMW, LTM, MRF, NCC, NHPC, NMDC, NTPC, SRF, UFLEX, UPL.

## Checks, 31 December, last build
Last build (md5 517973c3; five voted lines in it; the page before them: `tmp/before_vote/`).
- Figures: `check_figures.py` 25,422 compared, 0 not as approved. `spoil.py`: 55 of 55 values found when spoilt; January's facts under December's rules found (25 sentences, 52 pictures); a part without its mark found; 10 of 10 planted word faults found. `other.py`: other data (one share more, rule behind the index, a month later): every sentence still true, 165 of 165 changes answer. The other four copies were read on the build before the vote, not again.
- Looks: `look.js` at 320, 360, 390, 430, 768, 1024, 1280, 1440, both rules, folds closed and open: 0, except the three words of the sentence named under "Not finished". `jump`: 42 charts, 22,971 readings, 0 move. `press`: 35 at 390 and 33 at 1280, 0 move. `still.js`: 219 states at 390 and 1280, 0 move. Back: 2 of 2. `hold.js`: keys and file right. `theme_check`: 0 faults.
- Contrast at 390 and 1280, light and dark, both rules: 0 words too weak. The check names four words of the foot bar at 390 in light: false alarm, it notes the words' colour over a light part and the ground over the dark one; looked at in both places, the bar changes both together.
- `looks.js`: 125 states at 390 and 1280, 0 faulty. `holes.js`: 215 states at 320, 390 and 1280, no empty stretch over 120 px.
- On the build before the vote only: `looks.js` at 320 and 768, `still.js` and `holes.js` at the other widths, night at `look.js`.

## After three new readers, 31 December
Five sentences reworded (page before: `tmp/before_readers/`; list: `s371/round/backtest_vote_drawn.md`, last table). Build md5 75add0b6. `check_figures.py` 25,432 compared, 0 wrong; `spoil.py` 55 of 55 values, 16 of 16 word faults; `other.py` third and behind read; `look.js` 320, 390, 1280 nothing new; jump and press at 390: 0 move. The other checks above were not run again. `same30` left the data: no sentence reads it any more. `readers.js` draws the five places.

## Checks on the last round's build, 31 December (md5 2c62e302)
`check_figures.py` 25,896 compared, 0 wrong. `spoil.py`: 55 of 55 values, 16 of 16 word faults, 7 of 8 faults of the last round named; at the eighth (table of the years open on the phone too) the check broke off instead of naming it: mended after, **not planted again**. `other.py`: all seven copies read. At 320 to 1440 px (8 widths): `look.js` both rules, `jump` 112 charts, `press`, Back, `still.js` 219 states, `holes.js` 215 states: nothing new, nothing moves. `looks.js` 125 states at 4 widths 0; `hold.js`, `theme_check` right; contrast at 390 and 1280, day and night, both rules: 0 but the four words of the foot bar (false alarm, see above).

## Not finished
- Next: `python3 spoil.py 5` once more (eight of eight expected).
- The words inside the sentence are 24 to 35 px high; their touch area is 48 px and more.
- Not counted for the rules until December 2026, and marked so: the nine falls of the index, cash, luck, orders, trading costs, locked shares, dividends, purchases, lists, changes.
- The strip under the sentence shades its three groups under 3 to 1; its limits are drawn in full and named.
- Growth line for a single changed rule; other lists, days, whole shares, a set of one's own: January.
- "Most wrong / most right" one to three months later; table of all ten thousand tries: no figure.
- Two changes at once answer only for number of shares with months.
- The five buying days of the last three years are of an engine that does not wait on locked shares; the January run must give them itself. The orders of the evening-out are counted for January's rules only.
