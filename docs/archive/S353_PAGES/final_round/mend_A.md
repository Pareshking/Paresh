# Group A: the theme, Dashboard, Portfolio, Actions (S371, step 7)

Before: `*_before_mend.html` in each page's `tmp/`, sources in `tmp/src_before_mend/`. Every change is one asserted replacement in `studio/work/mend_a/{dash,pf_recount,pf,act,pf_checks,act_checks}.py` (run it, then the page's own build). D Dashboard, P Portfolio, A Actions.

| Row | Page | Before | After | State |
|---|---|---|---|---|
| F2, S387 | D, table | "Price in times of profit", middle 92 / 37 | "…, without other income"; by `one_profit.md`: the list 93, the market 38 (Nifty 1000 91 / 36, smaller 55 / 33), fastest fifth 40, the others 35; Greaves 93 with its reason; Raymond "not clear" with its reason; a loss says "loss" | done |
| F13 | D | "about 1 day in 100 since October 2021" | + "in the Nifty 500 since 2010 on about 1 day in 10". My count by the page's recipe is 1 in 9.4, by weeks 1 in 12; the reader had 1 in 11 | done |
| F5 | P, live line | 1 Oct −0.4%, 5 Oct 0%, 2 Nov −4.5% | the Dashboard's line: −0.7, −0.2, −4.6. All 59 days print the same on both pages (compared on the pages). 28 of 58 days, −12.6%, +7.0% stay | done |
| F6 | P | market with two decimals | four; 11 worked-out days and two leads moved by 0.1 | done |
| F8 | P | the sentence | stays | – |
| F12, F15, F18, F20 | P | "by the shares that trade…"; "the Dashboard counts some of these from 1 October"; "software and IT"; "eight companies or more" | "our estimate, without what founders hold"; gone; "technology"; "ten or more" (the smallest sector in that table has 12: no row goes) | done |
| L1, L9 | D P A | a name led nowhere (A: 19 px high) | to the share's own page, 44 px. D: name, on the phone "Its own page →" in the opened row. P: "All columns", every trade, the 20 of the young lists. A: every name; the smaller companies by NSE's own list of codes | done |
| L3 | A, "Yours" | its own store; an empty box answered only to the ear | reads and writes the one list (`mine`, the Watchlist's rows too); a list saved before still opens and is joined once; counts and prices stay beside it; a line in sight for an empty box; "Your list, on Watchlist →" | done |
| L5 | D P A | links to page tops or toasts | real addresses with their part (`anchors.md`). The menus still end on their own page: they become real when the site is built | done |
| L6 | D P A | no way on | D "How the rule works, in the Guide →" after the first sentence; P → Backtest; A → Portfolio | done |
| L11 | P | three lines of small print above the headline | only the page's name; the sentence under the headline (phone) | done |
| L12, L23 | theme | folds in 3 sizes, tabs at 523 to 677 px | one rule for `.ask`, `.qa`; tabs from the left edge | done |
| L18, L19, L22 | D P A | "How each kind…"; arrow down for files | "What the marks mean"; full stops were there; its own sign for a file | done |
| Point 8 | P A | "on paper" | "On paper, no real money" on the first screen of every list and example, 390 and 1280 | done |
| Words | D P A | old / new selling rule, list day, replay, practice, the model, crore | the rules until December 2026 / from January 2027, the check, worked out, "tried beside it, live", the list, Cr | done, but see below |
| Phone, space between parts | P | 45 px | 56, as elsewhere | done |

**Left as the owner approved it, named here:** D "fell 37% at worst since October 2021, 67% since July 1999"; A "the model sells six and buys six at tomorrow's close", "can fall 4.5% before it reaches the line"; the legal text at the foot of all ("the model book", "the test's rules").

**Checks, last builds.** Dashboard: 17,799 figures 0 different; 326 sentences of other days 0; price to profit counted a second way 65 of 65; planted errors: my seven and 25 of the others, all caught (one of mine first slipped through; the check now holds it). Portfolio: 7,255 figures and 1,828 dates 0; 2,592 on the example days 0; 38 planted, 38 found. Actions: 10,120 figures 0; 19 of 19; the shared list 590 presses 0 faults, 3 planted, 3 caught; Dashboard, Watchlist and Actions tried in a row with one list. All: jump 0; press 0 (Dashboard 1, known); theme_check 0; contrast 4.77 at the least, day and night, folds open; nothing wider than the screen at 320, 390, 1280. Length on the phone: Dashboard 16,553 to 16,646, Portfolio 10,730 to 11,204, Actions 7,370 to 7,602 px.

## Questions for the owner
1. Actions keeps the approved "the model sells six and buys six…"; everywhere else it is now "the list". One word there too?
2. Blue: Portfolio's sector bars and Actions' dots for shares not on the list are blue still. The decision names Sectors and Indices; the theme calls blue "the market and its shares". Ink here too?
3. "Clear it" on Actions now clears the one list of every page (the Watchlist keeps the shares as "watched"). Right?

## Not checked
A real phone, Safari, a screen reader. The rest of the Dashboard's planted errors (about 45) were not run again after this change. The way back from a share's page works by the browser's referrer: only on a served site. `theme_touch.js` calls 38 rows of Portfolio's two-column picture and 20 of Actions' room wrong, as before: the tool reads one column only.
