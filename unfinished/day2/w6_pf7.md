# w6_pf7: Portfolio, seventh round (branch b6/b-portfolio on fa7de81f)
READY first state d0bbdd93 (P1, P12, P11, P11b; 998 tests of the page and ruff passed before the commit)

## Mended
- P1: d0bbdd93. The card names the deepest live fall with its days; each younger portfolio its own.
- P2: d0bbdd93. "The old rules for selling" is a link to what changed, no longer bold.
- P12: d0bbdd93. Table "% a year": older rules, newer rules, market, over the same years. Until the Sunday job writes "same_years" the page uses figures counted on 2 January 2027, for 60 days at most.
- P11, P11b, figures 2: d0bbdd93, aaeedf6d. One table of the deepest falls, under the picture of the falls; the heading gives the three falls and the market's.
- pictures 80, P7: d692b021. Each name in "20 shares" is a link to the share's page (pressed at 360, 390 and 1440: reached).
- pictures 81, half, X3: d692b021. "Every trade" fits 1440 px (1267 in 1267); what kind the trades are stands once above them.
- pictures 78: d692b021. Under "The market" nothing is hatched, framed or called worked out.
- P10: d692b021. No sign in the key for the Momentum 50, which has no line. P8: d692b021, "since bought". P9: d692b021, "half did worse than".
- Sizes for all pages: d692b021. Midcap 150, Smallcap 250, Microcap 250, with a test that finds the old names. "Without the 250 smallest" stays: it is the run since 1999, older than the Microcap 250.
- Price to profit: nothing to do, Portfolio prints none.
- P6, figures 4: 38c260fa. "For practice: nine more", one line each; a test asks for a line when the engine gets a new one. Six have a finished month, three wait.
- P14: 38c260fa. First what it takes to hold all 20, then the crores.
- X2: 38c260fa. The year, and "worked out on 1 October", once above the rows of the three tables.
- P13, figures 12: aaeedf6d. Plainer words and "before tax".
- pictures, weight 1, "of 100": aaeedf6d. "About 70 of 100" like the other strips; the strip that beat them all keeps "all 2,000".
- X4: 43ea8852. What the two words mean stands above the sectors.
- P5, part: aaeedf6d. The line says "prices corrected later". The 0.2 stays in it, or the line would not add up; "Can I check this?" explains it.
- P4, part: 43ea8852. One clause less in the key of the months (it stands in "Every month and quarter in figures").

## Open
- pictures 81, other half: "All columns" is 2784 px in 1267 at 1440. Gaps alone do not do it: columns would have to go or be split. A choice for the owner.
- t-quarters still slides at 1280 (721 in 676) and on the phone; "How each month was made" at 1024 and on the phone.
- P3: larger letters under "Jan-Sep" in the strip of months.
- P4, rest: a test holds the other sentences.
- pictures, weight 1: "points" on the scale of the strips in "Skill or luck?".
- At 1440 the check still reports an overlap in the first heading ("worked out afterwards"); it was there before this round.

## For others, not touched
- book_figures.py SIZES, guide.py and market.py GROUPS/SIZES, and the pages Market, Guide and Dashboard still carry "150 middle-sized", "250 small", "250 micro". Portfolio reads the parts by the index, so a new name there does not break it.
- figures 2: the Guide's 25.3% for the older rules is another way of counting than the 17.2% of the record as it was kept.
- The split file holds one bonus twice (PASHUPATI, 13 November 2026, two series). Whoever multiplies its factors must take each once; I did not check the site's own code for this.

## Proofs
- Older rules 6.3% and 17.2% a year: months of the record multiplied; again from the held years and by a replay by hand.
- Newer rules 15.0% and 23.8% a year: the Sunday job's own run; replay by hand from shares and closes (75.08 and 196.21% in all against 75.11 and 196.27).
- Falls 36.8 and 41.0: job and replay. 66.0, 29.2 and 19.0 are read from held files, not counted again.
- Nifty 1000, 8.3%: replay from its held baskets and closes gives 8.3%, the same days.
- Smaller companies, 17.1%: replay gives 17.6%, the same days. The likely reason is STL Networks' fall in October, which the record leaves out (-5.7 recorded, -6.6 with it; the replay's October is -6.6). Not reckoned to the last tenth.

## Length in px, before and after
Folds shut: 360: 14791, 14765. 390: 14108, 14057. 1440: 10097, 10067.
Folds open it is longer: 390: 31556, 31780. 1440: 21463, 21907 (the nine lines of P6 and the heads of X2).

Tests: 1007 of the page passed before the last commit; after them one line of style was added and 89 run again. ruff passes. Own site stopped.

## Four rows of another blind reader (b2f4b7b7)
- 27: the held file counts to 30 November, so December cannot be counted in from it. The page now says "December joins on Sunday, 3 January". The Sunday job's count, run on the held prices without writing, ends on 31 December and gives: the portfolio +2.7%, the middle random one +2.4%, beat 52.5 of 100. Cut off at 31 December prices the same run gives the held strip (71.45) again. So the heading goes from "about 70 of 100" to about 50 by itself after that run.
- In the same run "61 of every 100" of all worked-out months comes out as 64 (64.1 against 61.4 held), with prices cut off too. I did not look for the reason.
- 14: "past 90th place" in all four places.
- 4: the table began with the rules in use already; a test holds it now.
- 28: "Momentum 50: touch the picture" is gone; the key says what it is and how to read it.
- Tests: the whole run had one failure, from where a new line stood (1008 passed); line moved, then the Portfolio files run again and passed.

READY b2f4b7b7
