# Guide, step 1: what today's page holds (29 December 2026)

Read in the code of `main` on 29 December (`src/ui/views/guide_view.py`), not on the live site. It renews
[the list of 28 November](../S238/A_dashboard_actions_config_guide.md) (part 4): since then "a year" was added to the Questions (11 December), and the selling rule, the six-monthly reset and the cost figures are read from the rules.
The experts do not get this list before step 5. Each number is a row of the before-and-after list the user decides on.
"You asked": there is no requirements file for this page; a date is given where the code records the user's word.

## A. On the page today (49 items)

| # | Item | You asked | Changes |
|---|---|---|---|
| 1 | Shared top: links and menu, prices date, market strip, late and unranked notices | | daily |
| 2 | Kicker "Guide", title "How the ranking picks the book, and how to act on it", and a sentence under it | 24 Nov | |
| 3 | Links to seven parts | | |
| 4 | Five steps, Universe: how many shares Nifty Total Market lists, as published on each date | | rarely |
| 5 | In it: what the prices are adjusted for, and that the other systems follow the same steps | | |
| 6 | Step Score: return over volatility in five windows, ranked, blended, with the weights | | |
| 7 | Step Filters: above the average and within a % of the one-year high | | |
| 8 | Step Book: how many shares, most per sector, what keeps one, the twice-a-year reset | | |
| 9 | Step Trades: once a month, when; nothing sold in between | | |
| 10 | A line: the figures are on Portfolio and Backtest; the one test quoted here is dated | | |
| 11 | **The score**: windows are calendar months, with a worked date example and what stands in for a missing day | | |
| 12 | The change of 5 December 2026 in how a window opens; earlier months keep the old way | | |
| 13 | The formula of one window: return, volatility, their ratio | | |
| 14 | That it is not an annual Sharpe ratio | | |
| 15 | Ranked against the others: extremes pulled in, z-score, capped at 3 | | |
| 16 | The formula of the score | | |
| 17 | A short history is scored on the windows it has | | |
| 18 | These are the record's weights; Configuration changes them for the Screener and Backtest only | | |
| 19 | How it differs from NSE's and MSCI's momentum indices | | |
| 20 | The version that skips five sessions runs as a shadow book | | |
| 21 | Scored over members of the day only, from a given date; earlier months left as recorded | | |
| 22 | **Filters**: trend, and what an EMA is against a simple average | | |
| 23 | Near the high | | |
| 24 | When a holding is sold: the three reasons, the kept-but-below case, and when and why the rule changed | 25 Dec | at the January book |
| 25 | No liquidity filter | | |
| 26 | So many closes needed before an average exists | | |
| 27 | A new listing waits about six months | | |
| 28 | The one-year high is of closes, not the day's highest price; what today's tables measured it on; why it reads nearer | | daily (the basis) |
| 29 | **The book**: size, share of the account at a reset, size of a new buy | | |
| 30 | Caps: a sector's limit, the next share takes the place, a winner trimmed only above its cap | | |
| 31 | Buffer: held while within the line, with an example | | |
| 32 | Costs for a round trip; returns are before tax, with the exceptions | | |
| 33 | No stops | | |
| 34 | **Weighting**: equal weight | | |
| 35 | Six-monthly reset: what happens at a reset and between | 8 Nov | |
| 36 | The dated test of monthly against six-monthly reset (15.4% and 15.3% after tax), why on the Nifty 500, and where the live figures are | 8 Nov | fixed |
| 37 | Inverse volatility, can be tried in the Backtest, with its formula and what it does not promise | | |
| 38 | **Acting on it**, step 1: after the second-last close, open Actions | | |
| 39 | Step 2: sell, then buy; the broker's basket, what it carries, how to import it | | |
| 40 | Step 3: place the orders on the last session; what the record did until December | 1 Dec | |
| 41 | Step 4: hold; Actions shows how close each holding is to a rule | | |
| 42 | **Questions**: are the returns after tax? | | |
| 43 | How a return "a year" is worked out, and when it is shown | 11 Dec | |
| 44 | Why is a share ranked 14th not in the book; and rank against qualified rank (two questions) | | |
| 45 | Does Nifty Total Market's trend change the model? | | |
| 46 | What "pts" means; what a max drawdown is (two questions) | | |
| 47 | What the costs cover, what is left for the spread, and the 60 and 100 point reruns | | |
| 48 | What draws the charts: the chart library's notice (name, version, copyright, link, licence), which its licence asks for | | rarely |
| 49 | Foot with copyright only (no date), and the disclaimer under it | 24 Dec | |

All rows of the older list (G0 to G10) were found. Changed: the count in item 4 is now read from the membership record (it read 751), and the statutory cost in 47 from the rules.

## B. Arriving from other pages (2, both need work)

| From | # | What arrives ([PAGE_MOVES](../../PAGE_MOVES.md)) | There today |
|---|---|---|---|
| Dashboard | new | "It was ₹38 once. Can it go back?" (Vodafone Idea: a low price is not a cheap share); until live it stays on the Dashboard | No |
| Market | 27 | A note: before October 2021 the index is the Nifty 500, scaled | No |

## C. What January changes, whatever the design

- The first book under the new selling rule is January's. The code already states the rules of the next check, so items 7, 8, 24, 31 read the new rule now (inferred: the next check is 30 December).
- The small-company list is renamed from its first new list (30 December): item 5 changes its words.
- The record's first fill at a month's last session is 31 December: the bracket in item 40 becomes history.
- The strip's "Near 52W high" wording changes on 7 January (S351, item 1).

## D. Seen while reading (for step 5, no decision taken)

- **Told twice or more:** the six-monthly reset (8, 29, 30, 35), sector cap (8, 30, 35), costs (32, 47), after tax (32, 42), when a share is kept or sold (8, 24, 31), when to trade (9, 38, 40).
- **Two definitions of "within the top":** step Book (8) says it "ranks within the top 90"; Buffer (31) says rank among the shares passing both filters and those the selling rule keeps.
- **Who the weights reach:** item 18 says Screener and Backtest; [Configuration](configuration_1_inventory.md) says in one place "ranks on every page".
- Typed, not read from the rules: the 15.4% and 15.3% test, "14 Oct 2021", "18th to 24th", "14th", the November date example.
- Page names are in bold or plain words; the text part has no link to Actions, Portfolio, Backtest or Configuration.
- Three share counts that a reader meets on different pages (members, ranked, listed in the index files) are not explained against each other.
- "Must lose every mention of RRG and Breadth" (PAGE_DESIGN): none seen in the code.
- No up or down colour. No chart, so nothing to touch ([list](touch_today.md)).
- Words a reader may not know: EMA, SMA, z-score, standard deviation, population SD, ln, Sharpe, winners run, buffer, basis points, STT, bid-ask spread, inverse volatility, drawdown, shadow book, qualified rank, "the record".

## E. Not checked

The page as drawn (live site, phone). The statements were not checked against the engine. The filled-in numbers (weights, dates, lines) were read as names in the code, not produced by running it.
