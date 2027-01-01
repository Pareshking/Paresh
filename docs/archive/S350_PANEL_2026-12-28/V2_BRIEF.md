# Version 2 of Design A: what the owner approved, 29 December 2026

The owner chose your design as the base and has now decided on all 39 items: **22 stay, 16 go to other pages, one goes completely.** Keep A's order, look and calm. This is a second version, not a new design.

## 1. Where figures and sentences may come from
- `work/coordinator/facts_v2.json` (new; it wins where two disagree), `work/statistician2/approved_facts_round2.json` (round two), `work/statistician/approved_facts.json` (round one). Nothing else.
- Read `work/statistician2/verdicts.md` first: section 2 (signals), 3, 6 and the fall test. What it strikes may not appear.
- Your own marks files and `work/sceptic/review.md` hold the faults to repair. `work/fund_manager/page_marks.md` is now open to you.

## 2. What stays on the page
| Part | Must hold |
|---|---|
| First screen | Where the list stands; must anything be done; when. The list is the subject: "The list makes no trades before Thursday", never "you" have nothing to do. "Paper list" in the first label. A **warning box directly under the headline** when a holding may be impossible to sell or meets a selling rule. One short line saying what the list is, for a first visit |
| The list | Return this month and for the last finished month, beside the market and NSE's five momentum indices (`five_momentum_indices`: a range, one named, Nifty500 Momentum 50); live record; weights by company size; one sentence on the largest sector; its fall from its own high |
| Next change | How many would be sold and bought if decided today; **all 20 shares in the order of least room, with the nearest rule named and place 3 months ago, 1 month ago, now** (`places_and_nearest_rule`, use its order; small trail on a computer). No "sliding fast". How many usually change (five; between three and six) and that the selling rule is new. Results days of the holdings under "Dates ahead" |
| List evening only | The names going out and coming in lead the page. On other days no names of coming purchases; a link to the Actions page |
| Is buying strong shares working? | One sentence, how long it can lag (`long_waits`, drawn; the 50 strongest may be the longer line), and the approved `trend_line` in full or not at all, low on the page |
| Foreign money | One line (`foreign_money`) with `foreign_buying_no_guide`, and a link to the Market page |
| The market | The 494 dots; a small table index / average share / middle share / share that beat the index, 3 and 12 months (`market_three_ways`); company sizes; price against profit with its usual level. **Price against profit must not start on the record day of September 2024**: that makes shares look cheapest |
| Around it | One line "how to read it" under each picture; a table for each; links at the end of each part; date of the prices; a notice when they are late; the closing text of section 5 |

**Leaves the page:** return since 1 January; months ahead; beta and bumpiness; next-in-line names; the share above the 50-day average; style leaders; sector groups; climbers into the top 40; the lead month by month; the full signals table; flow charts; breadth by size; yesterday's moves; any count of signals. Your own replay bars, the one-year column and "the longer you hold" also go.

**New facts:** choose at most five of the ten ranked in `verdicts.md` section 1, where they answer a question the page already raises. `jumpy_shares`, `long_waits`, `one_bet_in_a_bad_month`, `day_you_invest` (with the rupee figures beside it) and `how_bad_is_this_fall` are the likely ones. Say why you left the others.

**Also add:** "What this page cannot tell you" (short); the two sides of the live and worked-out record never added together.

## 3. Repairs
All faults the critic listed for A, and "What all three lack" 1, 3, 4, 5 and 7 (rupees belong on the Actions page). In particular: the chosen list's own figures everywhere, each list with its own yardstick (`fair_yardstick_other_lists`), a picture that belongs to one list named as that list's; words about the size of a fall worked out from the figures by the approved limits, not fixed.

## 4. Other days, built, not described
A small preview switch **outside the page** (a strip at the very top marked "Preview only") that shows the page on: today · list evening · buying day · a bad week (index -7.2% in four days, -6% in one) · prices three days late · one figure missing. Made-up figures for those days must carry the word "Example" on the page itself.

## 5. The site around it
- A slim site header that works at 360 px: Dashboard, Actions, Screener, Portfolio, Market, Indices, Sectors, Watchlist, Backtest, Configuration, Data, Guide (links that go nowhere for now), and the choice of list.
- The site runs in a frame whose bottom right corner may be covered on a phone (about 60 px). Keep nothing needed there; test your bottom bar with that corner covered.
- Closing text, word for word: "Not investment advice. This is a personal website, for my own use: a test of a rule-based (quant) strategy. I am not registered with SEBI as a research analyst or an investment adviser. The ranks, the lists, the model book and every “buy” or “sell” here are what the test’s rules give, not recommendations: do not use them to buy, sell or hold any share. The returns of the model book and the backtests are on paper, and past returns do not promise future ones. Prices and figures can be late or wrong. Shares can lose you money: do your own research, or ask a SEBI-registered adviser, before you invest."
- The owner's standing rules: no data source or vendor is named on the page (NSE's own index names are fine); whole rupees for prices, returns to one decimal at most, "₹1.39 lakh Cr" style for large sums, a true minus sign, dates as "24 Dec 2026"; "–" with a reason for a missing figure; no download buttons; every chart gives its values on touch and pointer; no "buy" or "sell" spoken to the reader.
- Never use colour alone; keep the contrast, focus, reduced-motion and 44 px rules of the first brief. Light and dark.

## 6. Length and deliverables
Aim for ten phone screens or fewer at 390 x 844; say what you got. In `work/designer_a/v2/`: `dashboard.html` (one file, no network, under 2 MB), `notes.md` (under 600 words: what changed, what you refused and why, what is not checked), `shots/` at 390 and 1440, for today on all three lists and for each other day on one. Do not touch version 1.
Check every figure on the page against the three facts files by script, for all three lists, and look at every screenshot yourself before you finish. Do not claim anything about the first screen without measuring it at 390 x 844.
