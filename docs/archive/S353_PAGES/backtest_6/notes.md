# Backtest, step 6: notes (31 December 2026)

Build: `cd src && node build.js`. Data: `data.py` (from `bt_statistician`, step 2 data, `new_figures.json`), names: `check_names.py`. Check: `node dump.js && python3 check_figures.py`; `spoil.py` checks the check; `other.py` shows the page on six other states of the data.

## Repaired on 30 December, evening (papers: `s371/round/backtest_repaired.md`)
**A figure of one set of rules cannot stand under the other.** `facts.py` works out every figure of ONE set; `data.py` calls it twice (`R.jan`, `R.old`). On the page `G` is the chosen set, `F` the index and what holds for both, `J` what is counted only for January. `only()` prints `J` only inside a part marked `data-only="jan"`, and `say()` writes "Rules from January 2027" on every such part (15) when the other set is chosen. `recount.py` is a second count from the raw runs, without `facts.py`: for January it gives the approved figures, for the old rules it is the judge in `check_figures.py`.
**Nothing moves under a changed rule.** `room()` in `tool.js` lays out every kind of answer once, unseen, when the letters are there and when the width changes, and keeps that room from the start; at rest the bars of "What it gave, and what it took" take it (329 px on the phone at 390, 131 on the computer at 1440; before the second reading 276 and 100). Cost: 0.3 s here, 1.4 s on a phone four times slower. To keep it small: "Gain and pain by number of shares" (both sizes) and the growth line of a ready set (phone only) stand in a fold of the answer; the growth line opens by itself where the answer leaves room (`openLine()`), as tall as that room. `still.js`: 219 states at 8 widths, 0 moved.
**No hole under a short answer.** A changed cost, "Best mix" and "Not tested." have no figures of their own: under them the bars of the rule stay, headed "The rule as it stands" (`asis()`), as many rows as the room holds, the most asked first (`RANK`). What is left over under the others goes between their parts. `holes.js`: at most 120 px empty after any choice at 8 widths. Not chosen: letting the room shrink, because then the part below moves when the end of the tool is on the screen.
**One rule for every verdict** (`side`, `near`, `grade`, `verdict` in `tool.js`): 90 or more of 100 in both parts, "Better, on paper." (the test also asks for double costs and four of five buying days); 10 or fewer in both, "Worse."; everything else, "Cannot tell.". 9 to 11 and 89 to 91 are "Just at the line" at the bar, and then the sentence calls nothing clear. `check_figures.py` holds the rule a second time and compares answer, list, table and bars.
**A late date** is marked in the yellow of the theme ("due"), as on the Data page; a red was tried and taken out (31 December, 02:40).
**A number of shares moves the place of sale** (4.5 times as many), as it was tested. A change that replaces a line strikes that line through.

## Every row of the table (O = open, F = folded, T = in the tool)
3 rule as a sentence, three ways of selling O; limits, cost, calendar F "The rest of the rule" · 4 switch O · 5 button in the bar O · 6, 8-11 T · 7 T last group, and F "All ten checks" · 12, 13, 68, 69 messages: only a page that runs a test has them; "Not tested", "No result here", "not known yet", "no figure yet" and the date marked late stand where a figure is missing · 14 three pairs O · 15 last sentence word for word O · 16 to the Guide · 17 O in the answer (changed line; "all other pictures stay with the rule") · 18, 19 O "What it gave, and what it took"; 203 of 329 months, 19 of 36 F · 20 O twice · 21 one line under each picture · 22 F, no ± · 23 F · 24, 30, 35 gone · 25 F "What can this test not see?" · 26 F, both on the closed line · 27, 28 O · 29 F eleven beside nine · 31, 32 O, "Figures" with gap and Total Market · 33 Portfolio · 34 F · 36, 37 after tax O, costs one line and F, monthly reset T · 38, 39 O two lines · 40, 41 three O, ten F · 42, 43 O · 44 average win and loss O, best and worst named in the picture · 45 link O · 46 three files O (the lists at month end are new) · 47 F with search · 48 F "on my date" and file · 49 F month by month · 50-52 F · 53 F, two buttons · 54-56 F · 57, 58 F · 59, 60 T ruler, and one line at the falls (no longer under the three pairs) · 61-65 T eight sets, growth line and years · 66 O in the bar, footer; red when late · 67 O · 70 nothing dropped on the phone.

## Arrived from other pages
Dashboard "When have strong shares led?" F under Doubts · Portfolio: which rule closed each trade F (groups, table, file); "January's list left alone" F, no figure, says what it will show · Configuration 7, 8 (limits, costs) F; 29-37 rules and sets T; 38-45 what each test found F "What earlier tests found, the five that failed too"; 46-48 notes on limits and trading floor T and F · Guide 18-20 weights, 36 skipping five days, 37 monthly against six-monthly F "Whose weights are these". The old answers there are of tests since 2010 with the rule until December; they say so.

## Left out or changed, and why
- Of the samples: the list of the line's questions (length), seven words, "721 times" as a headline, the wedge picture, "what each rule gives" as a table (the tool answers it).
- "57 months" of the old rule's fall reads 58: counted the same way as the other rule's.
- "7 of 26 whole years": 1999 and 2026 are part years and not counted.
- "The later the start, the smaller the gap" is not true in the figures: bars by start year instead.
- After a change of one rule the year is the average of five buying days (the rule: 26.7); for the ready sets it is our own day (27.1), because their line is. Each says so. Never one against the other.
- Costs: no odds, no ruler, no try, as decided.
- Chips "winners, losers, open" over the purchases gave way to "newest, most wrong, most right"; the file has all.
- The word "today's rule" is not used: until 31 December it is another one.
- The rule for the averages: a held share is sold only when it is below its 200-day AND not above its 50-day average. That is what the test and the engine do (`src/engine/backtester.py`, line 1710; `monte_carlo_rules.py`, line 167). Of the 79 such sales 50 can be checked against prices: all 50 were below both. PGHL, 26 February 2009, stood between the two and was kept.

## Counted here, not approved word for word
average winner +51%, loser -14%; most wrong and most right (one month after the sale); own falls dated by week ends except two; every figure of the old rules under "Until December 2026" (`recount.py`); gaps by year; Total Market by year (from 2022). `check_figures.py` works them out again.

## Names
679 codes. The name is the one in force when the share was last held. The 84 codes that stood bare have names now, from two more files of the repository: `data/reference/historical_industries.csv` and `nse_index_rebuild/pre2010/names.csv` (`check_names.py` compares). Left as a bare code: 0. 31 names read like their code because the company is called so: ACC, BEML, BPL, BSE, CEAT, CESC, CMC, EPL, FDC, GAIL, GHCL, GTL, HFCL, IBP, ICICI, ICRA, IDFC, ITC, KCP, KRBL, KSB, LMW, LTM, MRF, NCC, NHPC, NMDC, NTPC, SRF, UFLEX, UPL.

## Checks, 31 December, last build
Figures 24,711 compared, 0 not as approved; 27 changed values and 4 faults in the words planted, all found; January's facts under the old rules: found in 24 sentences and 52 pictures; a part without its mark: found (`spoil.py`) · nothing moves: 219 states at 320, 360, 390, 430, 768, 1024, 1280, 1440 (`still.js`) · empty stretch at the same widths (`holes.js`) · nothing too wide, cut or overlapping, both sets, folds closed and open, by night at 390 and 1280 (`look.js`; it names three words of the sentence as small: their touch area is larger, see below), and in 125 states at 320, 390, 768, 1280 (`looks.js`) · contrast 0 (`contrast.js`, `contrast.py`; the four words of the foot bar at 390 by day are read while it changes ground) · jump 0 · press 35 and 33, moved 0 · theme 0 faults · Back 2 of 2 · held day, keys, files (`hold.js`). Computer 12.2 screens.

## Not finished
- The words inside the sentence are 24 to 35 px high; their touch area is 48 px and more.
- Not counted for the rules until December 2026, and marked so: the nine falls of the index, cash, luck, orders, trading costs, locked shares, dividends, purchases, lists, changes.
- The strip under the sentence shades its three groups under 3 to 1; its limits are drawn in full and named.
- Growth line for a single changed rule; other lists, days, whole shares, a set of one's own: January.
- "Most wrong / most right" one to three months later; January's list; table of all ten thousand tries: no figure.
- Two changes at once answer only for number of shares with months.
