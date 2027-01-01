# Portfolio page: notes (29 December 2026, after the statistician's 14 and the critic's 20)

`portfolio.html` is one file and asks the network for nothing. Rebuild: `bash build_all.sh` in `src/` (seven steps in their order); every check: `bash check_all.sh` (logs in `tmp/k_*.log`). Figures: `src/approved.json` (written by `recount.py` from `pf_statistician/approved.json`, index and 200-day average counted again); the 20 of the two young lists: `data/portfolios/holdings_december_2026.csv`.

## Where the 46 items stand
| Items | Place |
|---|---|
| 2, 3, 4, 25, 32 (lead), 42 | First screen: headline, three results, "earned under the old selling rule", the line of 24 December, the strip, one date |
| 5 | Four tabs: Result, Shares, Record, Doubts |
| 26 · 29, 30 | Folds: Every month and quarter · How was each month made? |
| 35 | Open: Who did the work (39 by name). Folds: did a few make it; what put it behind |
| 17, 18 · 15, 16, 31, 32 · 39, 40, 41 | Folds: other indices · this week, this month · other portfolios |
| 6, 7, 9, 12 | Open: What does it hold. 6 (the rest), 8: fold All columns, sortable |
| 33, 34, 36, 37 | Fold: What did it buy and sell? |
| 10 · 11, 13 · 14 | Open: sectors. Folds: always these sectors, this size · do they fall together |
| 19, 21 · 20, 22 | Open: two pieces from zero, the falls. Folds: below its high · how bumpy |
| 27 | Open: 2022 to 2025, then skill or luck |
| 24 · 38 | Under the charts and in the foot · two links beside "Can I check this?" |
| 43-46 | `?list=small`, `?list=n1000`, `?day=missing`, `?day=late` |
| 1, 28 gone; 23 waits | as decided |

**The user's five parts:** return since 1 January, months ahead: first screen and Record; sector strength, each holding's sector: Shares; days to sell: Doubts.

## Charts and what touch gives (finger, pointer, arrow keys; the line above is always filled)
Strip: month, list, index, points · 39 shares and "a few": points · sectors in two stretches · other indices · last 20 days: day, lead over 5 and 20 · 20 shares: prices, change, both parts · size and sectors by list · 2026 by day, Momentum 50 on touch · falls: both, average share, day it was back · October · below its high · years · random lists: beaten, middle, 90 of 100 · what could be sold in a day · five versions · January's list · young lists: their live months.

## Changed against table, brief or the critic's words, and why
- 84% in the smaller companies, not 85%; four portfolios since the close of 2 November (statistician).
- 15 and 31/32 share one fold. "Combined" is not drawn: its December could not be rebuilt; the fold says so.
- The index is always drawn full: the exchange's own figure. Only the years before stand on dark.
- `?day=past`: past the line since 24 December; made up is only Sigma's one-year high.
- Falls: "38 (55) trading days **after** its old high", not "below": by closes it was below on 37 and 54 of them.
- Young lists: no empty strip; their months as bars, the 20 shares, one narrow line for "nothing before".
- One name everywhere: the short ones (Everyday goods, Financials). "All columns" has one order at every width.
- "1.5, 1.4, 1.6 times" is from Ruling 2 of the statistician's vote, not in approved.json.

## Checks (last build)
Theme 0 faults · 6,893 figures and 1,819 dates at two widths and on both young lists, none different; eleven planted errors, all found · jump 0 px in 3,476 readings · nothing wider than the screen, no label on another, folds closed and open: today at seven widths, the six views at 320, 390, 1024, 1440 · every chart answers · links land open · the page is the same after the list is changed there and back · 8,862 px and 11,988 px long.
The figures check reads a number, not its meaning. 23 sentences are held word for word; a wrong figure outside them can slip through if it also stands elsewhere in the same claim. Six numbers and two dates are passed by hand, with reasons in `check_figures.js`. Made up: in `past` one one-year high, in `missing` that Ather's price is missing, in `january` December and January.
Ratnaveer's -33.3% was looked up: closes of 514.55, 411.65, 329.35, 296.45 on the last four days, no split.

## Least sure of
- The phone has 12 px left to its limit; any new line goes over it. Three views are over it: past 12,061, missing 12,054, january 12,613 px.
- By night the ground of the years before is only a shade darker than the page.
- The holdings bars show time, not gain.
- The young lists say which shares are past the 20% line (`past.json`), not who is past 90th place or below both averages: not counted.
- Computer: "Before" and "Worked out" stay half empty, as does the left under "Who did the work".
- `actions.html` and the menu have no page behind them here. "Does it move to cash" belongs on the Guide.
- Not tried: a real phone, Safari, a screen reader, printing.

**30 December:** "In October 19 of the 20 fell" (twice) is now "From 7 to 23 October 19 of the 20 fell": over the whole month 13 of 20 fell (found by the statistician of the Guide). 33 and 31 presses, none moves.

**30 December:** the sector table has the figures and company counts of the Sectors page (exchange's own list: healthcare 67, construction 23; services one month +0.6, chemicals six months -5.8), and one set of names on every page: Finance, Property, Technology, Automobiles. No figure of the 20 shares moved. Checks: 6,893 figures and 1,823 dates, none different; theme 0 faults; 1,738 readings, 0 move.

**30 December, mended (S372, S373, S377):** the index is the Nifty Total Market, for the smaller companies the Nifty Microcap 250; the recorded figures against the Nifty 500 stay in the tables of months. The 200-day average is the record's own. Names of indices instead of "50 largest". What turned round, what is left and what I saw in the day views: `s371/final/portfolio_mended.md`. New: `recount.py`, `spoil.js` (15 planted errors). `check_figures.js` now also refuses "Nifty 500" anywhere but in the places allowed (`LEFT=1` lists them). Checks: 6,982 figures and 1,835 dates, 0 wrong; 0 moved; `check_pages.js` per width (`320,360`), all at once takes over two minutes.

**30 December, example days mended:** one price a share in every view, sums and places follow, the date at the top of `january` follows the part being read. Source: `days.part.js`; `join_days.py` puts it into `portfolio.js`. New: `check_days.js` (what may differ from today's page is held line by line) and `spoil_days.js`.

**30 December, repaired after the statistician and the critic (S371):** every finding by number: `s371/round/portfolio_repaired.md`; the sentences still typed by hand, with their opposites: `s371/round/portfolio_sentences.md`. New in `src/`: `past_lines.py` (shares of the young lists past the 20% line), `calendar.json` (days of the check, days of recording; written by `data.py.txt`), `other_data.js` (pictures on turned-round and on missing data, copies in `tmp/`), `check_far.js` (phone: the answer to a touch far down the two tall pictures). Pictures take totals, days and scales from the data; `draw()` keeps one broken part from stopping the page. "The record" means only what is live since 30 September 2026. `days.part.js` is the source of the example days: after a change run `join_days.py`, then `build.js`.

**31 December, after the four experts (P1 to P10):** what changed and what was counted: `s371/round/portfolio_experts_done.md`; sentences: end of `portfolio_sentences.md`; before: `tmp/before_experts/`. New in `src/`: `trading.py` (limited trading, stuck prices, the live trades at a limit and their cost a session later: claim P35), `weights.py` (the market's sectors by the shares that trade: P20), `check_experts.py [spoil]` (the ten rows counted a second time from the files), `read_text.js`. `theme_touch.js` calls 38 touches of "Who did the work" at 1280 wrong, as on the approved page: it takes the two columns for one.

**31 December, after the vote (V5, V8, V15, V16, V17; the fourth trade):** what stands where: `s371/round/portfolio_vote_drawn.md`; sentences: end of `portfolio_sentences.md`; before: `tmp/before_vote/`. New in `src/`: `wait.py` (how long a better rule stays behind: claim P36, the bell curve and 40,000 draws of the real months must agree). `trading.py` now looks for a close at the limit against us, and says at which of these the share stood there all day; `weights.py` also counts the small and the micro companies in the market. `check_experts.py` counts all of it a second time (the swing of the lead from the site's own engine, the January list from its own lines). The sector table is a fold, first in "More about its make-up"; `t-str` and `t-not` keep their names.

**31 December, later (D6; `s371/round/dashboard_next_done.md`):** "in the market 14%" (was 15): `weights.py` takes what small and micro companies weigh from NSE's closing levels since the review of 30 September, `check_experts.py` counts it again down a chain of other indices. The sectors' weights in the same file still rest on the founders' holdings. Before: `studio/tmp/before_next/fin_portfolio/`.

**31 December, one quote (`s371/round/usual_done.md`):** 'the Dashboard's "more than a third"' is now "the Dashboard's 37% since October 2021", taken by `build.js` from the Dashboard's own facts (`fin_dashboard/facts/facts_j.json`, `j_falls`: 36.8 exact, the same fall). `check_figures.js` reads the number from the Dashboard's page and asks for it in both places; one more planted error. Before: `tmp/before_usual/`.
