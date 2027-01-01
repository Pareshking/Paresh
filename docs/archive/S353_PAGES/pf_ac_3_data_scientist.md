# Second round: Portfolio and Actions, after reading the Dashboard (data scientist)

Closes to 24 December 2026. The record's years before 2026 are the engine's (`pf_ac_step3/engine_years.md`): 2025 is **-28%**, not my -27%. "Two lists" = Total Market (61 checks) and Nifty 500 (203 checks), new rule, my panel; they overlap since 2021. t under 2 = chance can do it.
**Settled since round one:** the two names in December's list I could not explain (Kotak Bank, Shyam Metalics) come from the older way of opening the windows; the engine file explains it.
**Where the line runs.** Portfolio: what is held, what it has done, how far to believe it. Actions: anything with a place, a line, a sale or a queue in it. A sentence with "would" belongs to Actions. The table of the 20 stands on the Dashboard; neither page repeats it whole.

## Portfolio

| My item | Verdict | Why, in one line |
|---|---|---|
| 1 The bad year before the record | **change**, first on the page | The Dashboard shows the *new* rule's 36% fall; here stands the *record's* rule: 2025 -28% (Total Market index +6%), 2025 and 2026 together +8% against +9%, fall of 41%; 2022 to 2025 together +28% against +61% |
| 2 Skill or luck, random lists | **merge** with strategist 6, fund manager 14, data expert 1 | One finding, one strip per year; "in 2026 it beat nearly every random list, in 2025 nearly every random list beat it" |
| 3 Worked out and live | **change** | The Dashboard has both sums; add only the months one by one, the return since 1 January in its two parts, and new item A |
| 4 A few shares made it all | **merge** with strategist 7, fund manager 9, data expert 12 | The Dashboard shows December only; here the whole year: five of 92 shares gave 60%, without the best ten nothing is left |
| 5 What it bets on | **merge** with strategist 3 and 12; size: **strike** | Size today is on the Dashboard; how the sectors changed over the year is not. Joins the user's two sector parts and new item B |
| 6 When it proves anything | **strike** | The Dashboard says "62 or so" months. Mine were 111 to 138, so the number hangs on the lead one assumes: see the note below |
| 7 Another starting day | **merge** with fund manager 3 | One row per monthly start, portfolio and market; the next question after "+7.0%" |
| 8 How deep, how long | **merge** with fund manager 1 and 2, strategist 13 | The Dashboard has the replay; here only the record's two real falls (13.4% and 12.7%) and who caused them, the market or the list |
| 9 The day of the month | **change** | Take the engine's figure: one trading day earlier, 25% a year instead of 17%. It is the page's error bar, one sentence under item 1 |
| 10 Late, or a month missed | **other page** (Actions) | Merge there with fund manager 6, strategist 6, data expert 9 |
| 11 Do the 20 move together | **strike** | Dashboard: "In a bad month they fall together" |
| 12 Best and worst months | **merge** into 8, folded | One sentence: its 20 worst months of 203 were all months in which the market fell |
| 13 New selling rule | **other page** (Actions); here a mark on every chart at 31 December | My "better by 3 points" falls: on equal days the engine finds no clear winner |
| 14 Two portfolios, one bet | **keep**, merge with strategist 14, data expert 10 | 14 of 20 shares are the same as in the Nifty 1000 list; the Dashboard's switch does not say so |
| 15 How solid the numbers are | **merge** with data expert 4, 7, 9 | One folded part "how this was worked out": four recalculations, 0.15% each way, what is left out |

**New**

**A. "How often is it ahead?"** (the user's "months ahead", given its yardstick)
Against the Nifty 500: 8 of 9 worked-out months, **0 of 2 live ones**. Usual for this rule, engine, before 2026: 56 of 100 months; in 2025, 4 of 12. At that rate 8 of 9 comes about one time in 25, and 0 of 2 one time in five: the live part is ordinary, the worked-out part is the odd one. The longest wait was 4 months in a row behind. *Show:* 11 boxes, two kinds, "about 6 in 10 is usual". Sure: 92. `record_total_market.json`, `engine_years.json`.

**B. "My shares' sectors are fading. Is that bad?"** (must stand beside the user's sector part)
Sectors by the return of their middle share, places over 6 months against 12: autos (6th to 3rd) and consumer services (13th to 4th) gain; capital goods (4th to 13th) and chemicals (9th to 14th) fade; the others moved two places or less. So 4 of the 20 sit in gaining sectors, 4 in fading, 12 neither. Healthcare is 2nd and 1st. **It has told nothing:** held shares from gaining sectors did not beat those from fading ones the next month (-1.1 points, t -1.2; -0.2, t -0.3). Strong sectors as a whole ran on a little on the Nifty 500 (+0.8 a month, t 3.2), not on the Total Market (0.0). *Show:* three words per sector, "gaining, steady, fading", steady for two places or less (else 15 of 20 would read "fading"), no colour, one sentence that the rule does not use it. Sure: 85. Closes, `rankings`, `lists/classification.csv` (today's labels).

**Note on "62 months" (for the statistician).** From the engine's 61 months beside the Nifty 500: the record's rule led by 0.7 points a month with a swing of 4.9, which needs about **208** months to tell from chance; the new rule by 1.1, about **76**. "62" assumes a larger lead than either. And before 2026 the record's rule had **no lead at all**: 0.0 points a month over 50 months; 2022 to 2025 together +28%, the Total Market index +61% (new rule +75%). One sentence of that belongs under item 1.

**First five:** 1 the year before (1) · 2 months one by one, two kinds, with A (3) · 3 the random strips (2) · 4 the few shares that made it (4) · 5 starting at another time (7).

## Actions

| My item | Verdict | Why, in one line |
|---|---|---|
| 1 Leaves against comes | **keep**, merge with strategist 7 | Nobody guesses it: bought minus sold -1.7 and +0.6 points, both chance; two of us counted it on the same prices, so it is one finding |
| 2 "Past the line" is not "will fall" | **merge** with fund manager 10, strategist 4 | 50 of 100 such shares rose the next month, 54 of 100 inside ones; stands directly under the reader's own shares |
| 3 My own shares against 20 at random | **keep**, merge with fund manager 9, strategist 4, data expert 10 | "2 of 20 inside is the middle of chance, 0 to 5 is normal": new against the others' "12 of 100" |
| 4 How near is near | **merge** with strategist 3, fund manager 3 | The Dashboard has the room in places; this page adds what it is worth: the chance to leave, by place and by days left. My own part: a share at 60 to 120 moves 13 places in one session |
| 5 Nothing special about 90 | **change** to one sentence, folded | Answers "why not 80 or 100"; beside data expert 6 ("decided by a hair") |
| 6 Which reason matters | **keep** | Nobody else has it: only "more than 20% under the high" said anything (-0.6 a month, t -3.7 and -4.5); place 90 is housekeeping |
| 7 How many changes are usual | **merge** with strategist 5, fund manager 4 | The Dashboard has "about five"; add that many or few changes foretell nothing |
| 8 Bought back dearer | **merge** with fund manager 13 (his Portfolio list) | A note on a returning share, on the check evening only |
| 9 New share falls at once | **change**, evening after only | One sentence; the two lists disagree on the rest |
| 10 It has doubled, it has fallen | **strike** as an item | Becomes a design rule: no gain since purchase beside "stays" or "leaves" |
| 11 One close to the next | **merge** with fund manager 7, strategist 8, data expert 7 | Price and "could it be done" are one part |
| 12 Which month | **strike** | Nothing found, nobody asks |

Trust in a list before its day belongs to the fund manager (1), strategist (1) and data expert (1): three counts, one finding, first on the page on ordinary evenings.

**New**

**C. "Who climbed near the top, who fell out?"** (the user's part, given its meaning)
Since 24 November, into the 50 strongest from below 150: Force Motors (198 to 16), HAL (257 to 25), Neuland (201 to 44), Aegis Logistics (222 to 48). Out of the 50 to below 150: South Indian Bank (25 to 303), Entero (42 to 151). A **quiet** month: usually 8 come and 6 or 7 go this way. Climbers are guests: 41 to 42 of 100 were still in the 50 a month later, of those already there 58 to 65. They earned no more and no less than the residents (+0.6 and -0.3 points, t 0.8 and -0.6), and the fallen did about like the average share. *Show:* six names with both places, and "four in ten stay a month". Ordinary evenings, folded. Sure: 88. `rankings/total_market_750.parquet` (earlier places among today's members), panel.

**D. "Why does it keep number 58 and leave number 8 outside?"** (the Dashboard shows the places and does not say)
Because nothing is sold for something better. Navin Fluorine (8th), Glenmark (9th), Force Motors, Akums, Rubicon and Eternal wait; Shyam Metalics (58th) stays. It has cost nothing that can be measured: the first six in the queue against the held shares past place 40, next month: -0.7 and -0.6 points for the queue (t -0.8 and -1.3). *Show:* the one sentence where the queue stands; it also keeps the queue from reading as a tip. Merge with fund manager 12, strategist 9. Sure: 85.

**E. "Four stay only because the rule was changed. Are they the weak ones?"**
Allied Blenders, Shyam Metalics, Sigma and Welspun would have gone under the old rule. In the past such shares (4 to 5 a month) did as well next month as those both rules keep: +0.7 and +1.1 against the average share, the others +1.1 and +1.0 (difference t 0.5 and -0.2). *Show:* once, on 30 December, with strategist 12 and data expert 12, then to the rules page. Sure: 82.

**First five:** ordinary evening: 1 if it were decided today, and how often that held (others' 1) · 2 how near each share is, with its chance (4) · 3 my own shares, with 20 at random and "half rose" (3, 2) · 4 the queue, with D · 5 who climbed and fell, with C. On the check evening the orders come first (fund manager 2), then the reason per share (6), then item 1; on the evening after, both prices (11), then item 1.
