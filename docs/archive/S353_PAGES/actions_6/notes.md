# Actions page: notes (29 December 2026, after the statistician's 19 and the critic's 20)

`actions.html` is one file and asks the network for nothing. Rebuild: `python recount.py && python data.py.txt && node build.js` in `src/`. Views: `?day=one|check|after|missing|own|nobook|ended|few`, `?list=n1000|small`.

## Where the 38 items stand
| Items | Place |
|---|---|
| 2, 3, 4-6, 7, 14, 17 | First screen: headline, calendar, room |
| 13, 18, 19, 20, 22 | Check evening and after: one sum box ("5 lakh" is read), two tables with totals, what does not fit |
| 12 · 21 · 27, 28 | Folds: order file, every line above the button · how an amount is worked out · book after the trades |
| 8, 9, 11, 31 · 10 | Open: Yours beside the model's plan, "Not saved", "not ranked" · folds: broker's file, buy prices |
| 26, 35 · 16 | Open: Next in line, names are links · company dates, one line with a fold |
| 30 · 32-34 | Folds: the 20 in three lines, All columns · first ten of 210 |
| 23 · 36 | "Since the last change", ahead at 29 of 60 · date at the top (it follows the part being read), ages in the foot |
| 37, 38 | `?day=nobook` (Nifty 1000 in October), `?day=ended` (Combined in December): the sentences of today's site |
| 1, 15, 24 gone; 25 Portfolio; 29 Guide | as decided |

**The user's parts:** climbed and fell, next in line: Moves · orders for a sum: check evening · own shares: Yours · why each stays or leaves: room, All columns, "Why does the 58th stay" · three portfolios: switch at the top.

## Charts and what touch gives (finger, pointer, arrow keys; the line above is always filled)
Calendar: day, what was shown or how often it held · Room: share, place now and a month ago, room to both price lines · The 20 and Yours: place, distance, side · Climbed, Fell: from, to, on the list or not · Last change: day, three values. The 60 boxes are a count without touch.

## Not taken over from the two checks
- Tabs in full width (critic); one sixth of own proceeds (statistician 4); no purchases for own counts (critic 8): decided otherwise.
- "61 of 100 came in" is not beside the queue: no evening drawn here has about five leaving. It stands in the fold "How an early plan held", with that condition.
- Own shares by the model's count of places (13): that count is not in our sources. A place is printed down to 96th only.
- Text kept while typing (critic 18): the page says "once you press the button" instead.
- The box "Not saved" keeps the theme's pale ground, as on the other pages.

## Changed against the table, and why
- "How often" stands beside the calendar, the 29/14/4 line under the room: both within 900 px.
- On the phone Yours comes before the model's plan. Below about 1,230 px the room takes the phone's form.
- "Stuck at the limit", "missed", "one day late": open on the check evening, folded otherwise.
- All columns: the places one and three months ago carry their dates (23 November and 24 September; on 28 December 27 November and 28 September, as the live page names them). "Did not pass" where the live page says "Out". The three-month column was left out of the first build and put back by the coordinator.
- A one-word name is taken only if one of the 750 begins so and this page prints it; else "not saved" with the symbol it may mean.

## Not in the approved file, so not printed
Places on 30 November of the six newcomers · sectors and sizes of that book · "held since", except Cupid · 3 and 6 months, except Navin Fluorine · all 750 on 28 December · company dates for the two other lists · Combined's shares.
**Other sources:** the live page of 28 December, `table_750.csv` (own shares, Gland's 23rd place), exact weights of the six leavers, `daily_value.csv` (the 5% limit: 4.78% on 1 December, so it does not bind), the site's tests (nobook, ended).

## Checked on the final build
theme_check 0 · 9,451 figures and 1,068 dates, none different; nine false figures, all caught · 2,148 readings: 0 px · 8 widths x 10 views, folds open: 0 faults · presses, links, order file (₹20,000 to 25 lakh, own counts) at five widths: 0 faults.
**Not checked:** a screen reader, a real broker's file, a real phone.

## Least sure of
1. Totals are counted first and rounded last (30 December): the rupees printed above them can add to ₹1 or 2 more or less.
2. On the first phone screen the tabs lie on names in the room.
3. The lower half of the check evening shows 24 December, so a real one is not yet seen.

**30 December:** the table of the 20 says that a place counts only the shares that pass the filters (Leela on 24 September: 146th of those, 168th of all 750). "Company dates" no longer moves by 4 px. 19 and 16 presses, none moves.

**30 December:** "Financials" reads "Finance", as on every page.

**30 December, mended (S372, S373, S374, S377):** the market is the Nifty Total Market; the room before the 200-day average is the record's own; "stuck" only where a seller finds no buyer (HFCL, STL Tech), Sigma stood at its upper limit; the two Tata Motors are kept apart in the search. Table, what is left and what I saw: `s371/final/actions_mended.md`. New: `recount.py` (writes `src/approved.json`, which build and check now read) and `spoil.js`. Checks: 9,457 figures, 1,060 dates, 0 wrong; 0 moved; `check_touch.js` one width at a time.

**30 December, evening, after a statistician and a critic (S371 round):** all findings in `s371/round/actions_repaired.md`; what is still typed by hand in `s371/round/actions_sentences.md`. New in the data step: one count of places for all lists (`places()` in `recount.py`), the foot's counts, earlier codes of a share, how far the company dates reach (`data.py.txt`). New check: `what_if.js` (18 other evenings: one leaves and none can come in, out by the averages or the index, December turned round, figures missing); `check_width.js [page] [widths] [views]`. On a slow machine `check_touch.js` takes over a minute a width.

**31 December, after the four experts (A1 to A5, the line on luck):** what changed and what was counted: `s371/round/actions_experts_done.md`; sentences: end of `actions_sentences.md`; before: `tmp/before_experts/`. New in `src/`: `LIMITED` in `data.py.txt` (shares of the three lists whose every trade must be delivered, and since when), `little()` in `actions.js` (rule 6 of the sentences, now filled), `check_experts.py [spoil]` (the rows counted a second time from the files), `read_text.js`, `check_all.sh` (every check, logs in `tmp/k_*.log`).

**31 December, after the vote (V1, V9, V26; the fourth trade; the fault of the room):** what stands where: `s371/round/actions_vote_drawn.md`; sentences: end of `actions_sentences.md`; before: `tmp/before_vote/`. Rebuild now: `python recount.py && python data.py.txt && python exits.py && node build.js`. New in `src/`: `exits.py` (how far below the high the 20% line sends a share out; how often a share in limited trading closes at its limit; the live trades at one), `limits()` and `QUIET` in `actions.js`. `check_experts.py` counts all three another way: ranks and lists of the site's own engine (25 trades in limited shares there, 27 in our replay: both have one that was stuck).
