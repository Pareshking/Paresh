# Sample 3: a picture first (Watchlist, Configuration, Data, Guide)

**The idea.** Each page opens with its one picture, large, and the picture is also its index: touch a part and the words belonging to it open there. One grammar for all four: *full* is what is, *open* is what waits, was printed or would go; a dot is a share, a line through all rows the market, a ring "I hold it". The same few pictures return: Data's cliff in Guide, Configuration's bars in Guide, Watchlist's one scale in Data's list of changes.
**Tabs:** none on any of the four; a first picture and folds are enough. Header: the site's pages, then the page's purpose where other pages have tabs.
Copied look: `src/theme.css, theme.js, page.css, common.js`; own: `src/family.css, family.js` (no colour or size of its own).

## Watchlist
1 stuck: first row, yellow, words open; ten days in its touch · 2 TATAMOTORS: second row, two open dots, three buttons · 3 what changed: headline; small things folded under the picture; the grey band is the limit (10, 25, 40%) · 4 mine or the market: the picture · 5 ITC's fall: link in its row · 6 due: HDFC in its row, the rest folded · 7 Raymond: mark in the row, words in the touch · 8 place: small in the row, a week ago in the touch; the two that passed the limit of their place (Ratnaveer 3rd to 90th, Raymond 33rd to 58th) say "was" instead of an arrow · 9 old high: ITC's touch · 10 split: folded; Bosch as the example · 11 on a list: orange dot · 12 who sees it: one line under the box · 13 name not clear: folded, words only · **14 the tick "I hold it": in "Your list", right under the picture; it rings the dot.** If the user says no to one list, the column goes and nothing else moves.
Quiet week: answer "Both", take Ratnaveer off. Empty list: take all off.

## Configuration
1 whose order: headline, five bars · 2, 3 the choices: three cards, each with its bars and count; twenty named dots, those out open, "In instead" under them · 4 is that a lot: four strips of twenty, usual and this time · 5 which months: open, one sentence · 3b one month, 6 shares I know, 7 own numbers (drawn, not at work), 11 too young: folded · 8, 9 break, keep: one sentence and two buttons in one place · 10 which list first: three cards, last part · 12 rule for the page, not shown · 13 link, last line.
**Shrinks well:** the first part alone is the whole page, or the fold on the Screener; part three can go without a trace.

## Data
1 fresh: ten squares under the picture · 2 right: headline; "no second witness" under the picture · 3 check one share: beside the picture (phone: under it) · 4 Bosch: the picture; the upper line is one old share and its twenty new ones, not a price · 5 ten newest: rows on one scale, all 167 folded · 6 split-off: folded · 7 known wrong: **four, not three** (his D7d), linked from the first screen · 8 diary: two open, one folded · 9 ages: three lines · 12, 14 open lines · 13 folded · 10, 11, 15, 16 the dark part, folded.

## Guide
1 to 10: ten small pictures; the answer opens under its row, what is above stays put; each at most 40 words (checked) · 11 to 21, "More questions", and twelve words: folded, in words only · search over all 33; not found gives the three nearest · `#split`, `#stuck` ... open that answer, with "Back to where you were".

## Figures
`node src/check_figures.js`: 0 faults. It opens every state and compares by number, then more strictly by named source; it cannot see a right figure in a wrong sentence. The Nifty 500's month and year (−0.4, −0.8%) are not in the approved file: taken from the approved file of Indices.
From the table only, not counted by the statistician: the rule's own numbers (Guide 5, 14: 40, 5, 15, 0.3%, 40th).
Left out, because not in the approved file: Stylam's split of 8 January; "36 places". **Said in notes only:** prices late, first visit, settings lost.

## Least sure of
- Data's upper line is no price anyone saw. Is "one old share" clear without the line under it?
- Guide on a phone: the ten pictures take one screen and a half; the "results" lie below the first.
- Three doors (Guide 5) look like pillars.
- Watchlist by year: the line of the index runs behind the names on a phone.
- With fifteen shares the picture is two phone screens; the marked ones stay on top.
