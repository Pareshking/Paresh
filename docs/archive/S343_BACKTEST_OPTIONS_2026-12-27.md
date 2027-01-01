# S343: Backtest settings, results and after-tax returns still to build (27 Dec 2026)

**State.** The user rejected the first preview on 27 Dec: "I asked lots of things including Backtest parameters etc additional options, none is considered". This is the joined
list of what they asked for from 20 to 27 Dec, read from the session records and this repo; on seeing it: "Almost covered". Then: **"Yes, show after-tax returns for any settings, hold re-design"**.
"Tested only" means run in research and told in chat or a document, never an option on the page. Times are UTC.

| Part | State | Done when |
|---|---|---|
| Engine: the settings below, each off by default | Being built on a local branch, not pushed | Every option off gives the same trades and equity as `main`, from 2010 and from Jul 1999; each option has a hand-worked test; no option reads a price after its signal |
| After-tax return, end value and deepest fall for any settings, index and start | With the engine. Replaces November's "no after-tax figure for custom runs" | The live rules' figure on the page does not move; a year whose tax rate is not on file says so |
| The results below (20 to 28, and those offered) | Not started | Each on the page with one or two plain sentences |
| Page redesign | **On hold until the user says go.** The first preview is a local branch | A new preview with these rows marked done or not, and the user's yes |
| What was missed | The user's "Almost": what else is not known. Eleven more sessions read: 12 more items, 31 to 42, saved by the user | Discussed with the rest |

**Rules for building.** Today's settings first, the rest grouped and folded. An option that lost in the tests is still offered, with what the tests found beside it. None of 124 changes
beat the live rules by more than luck ([S337](S337_MONTE_CARLO_RESULTS_2026-12-26.md)), so changed settings show the odds of luck. Sector labels that are only today's are said to be so on old years.
Nothing goes live before the 5 January freeze read and the user's yes.

**How the page is made (user, 27 Dec):** "Save 12 extra items and when it comes to design the back test page we must discuss everything first, finalise it and you will test and deliver it". So, in this order:
1. Discuss all 42 items with the user: what each does, where it sits, its default, what is left out.
2. The user finalises the list and the layout. No page code and no preview before that.
3. Build, test every item, show the preview with each item marked done or not.
4. Live on the user's yes, after the 5 January freeze read.

## Settings

| # | Asked (user) | On the page today | Will be added |
|---|---|---|---|
| 1 | "different indices, different back history ... have a proportional test not like buying 20 stocks from Nifty 50" (24 Dec 18:49) | Missing. Holdings is a fixed number | Holdings as a number or as a % of the list; the keep place moves with it |
| 2 | "We cannot compare today's liquidity with past" (24 Dec 19:06) | Part. Share of all trading works before 2010 only | The same setting for every year, beside the rupee amount (0 = off) |
| 3 | Skip the most traded stocks: "small small point return can only make a stronger framework" (24 Dec 19:32) | Missing. Tested only | Skip the most traded x% |
| 4 | "Even people add technical indicators" (24 Dec 19:32); "RSI above 70 may works well ... We should not just use traditional levels" (19:39) | Missing. Only the EMA | RSI with a chosen period, lowest and highest level, to buy and to keep; fast average above slow average |
| 5 | "many time stocks from top momentum slips out and come back even more stronger" (24 Dec 19:16) | Missing. Tested only | Wait before buying back a stock just sold (0 = no wait); first places two reviews running |
| 6 | "Should we make 25% below its 52-week high" and "real example of top loss making stocks (ignore corona ...)" (24 Dec 20:11) | Setting yes, the list no | Largest losing trades, live rules beside the changed rules, with a period that can be left out |
| 7 | 52-week distance against the 200-day average for the exit (24 Dec 20:12, 20:39) | Part. The average cannot be switched off | On/off for each buy and each keep rule |
| 8 | "weekly or bi weekly buy/sell ... or exit on trigger, add on rebalancing day" (24 Dec 20:15) | Part. Every N days yes, sell on trigger no | Sell the day after a rule breaks; replace at once or on the next review day |
| 9 | "Add market, indices, sectors ..... for better back test" (24 Dec 20:48) | Missing. Tested only | Market filter (no buying, or all sold, below the chosen index average); most stocks from one sector; strongest sectors only |
| 10 | "100-day average, rank 60 ... Did we tested it ?" (25 Dec 01:45) | Yes | - |
| 11 | "we never tested different buying strategies like we did for selling" (25 Dec 02:43) | Missing. Tested only | At or away from the high; leave out the wildest x%; not up more than x% in a month; not more than x% above its average |
| 12 | "additional filters or rules to improve my return" (24 Dec 18:29) | Missing. Tested only | Items 3, 4, 9, 11 and the stops in 13 |
| 13 | "fine new entry and exit rules" (26 Dec) | Missing. Tested only | Stop below cost; trailing stop; sell after x months; sell when no gain after x months; buy in two halves |
| 14 | "different inputs for example lookback, portfolio stocks like 20, 25, 10, 5" (26 Dec) | Inputs yes, comparison no | One table: the chosen settings at 5, 10, 15, 20, 25, 30 stocks and with other lookbacks |
| 15 | "Best mix button ... OK" (25 Dec 01:13) | Missing here (on Configuration only) | One click loads a named rule set: live, Best mix, 100-day average with place 60, and others tested |
| 16 | Market cap data, "must have" (26 Dec 18:03) | Missing. Data built | Smallest and largest market cap, by rank or rupees; buy only large, mid, small or micro |
| 17 | Minimum traded value "should keep it optional" (26 Dec 06:20) | Yes | - |
| 18 | "keep starting portfolio size at only 50K" (26 Dec 06:51) | Missing | Starting amount, with whole shares only, on or off |
| 19 | "Use current rules we are using for portfolio ... Backtest will get automatically changed" (26 Dec 17:35) | Agreed for after 5 January | As agreed |

## Outputs

| # | Asked (user) | On the page today | Will be added |
|---|---|---|---|
| 20 | "missing many inputs or /and outputs" (24 Dec 20:22): seven additions, approved | Four of seven | Fair sizes (1 to 3), nearby settings with the odds of luck, sell on trigger (8) |
| 21 | "which rules trigger exit, return after one month of exited stocks" | Yes, section 7 | - |
| 22 | "Rolling one year return, 3y"; "Daily, weekly, monthly etc rolling returns" (20:18, 20:25) | Months only | Day, week and month steps |
| 23 | "gain vs pain analysis for all entries and exit rules" (20:39) | Exits only | The same for entries: place when bought, distance from the high, ups and downs, sector |
| 24 | "checked for years if it stopped working, seasonality" (20:43) | Missing | Lead over the index year by year with a rolling line; result by calendar month |
| 25 | "both halfs"; "Momentum before 2020 was having different behaviour" (24 Dec 08:14) | Halves in a note | Table: first half, second half, before and after 2020 |
| 26 | "outperformance are because of Mid cap, Small cap and micro cap" (25 Dec 01:20) | Missing | Return and share of profit by size group |
| 27 | "Let's test luck as well to understand what is real vs luck" (26 Dec) | Missing. Documents only | Monte Carlo range for the chosen settings, and odds against random picks |
| 28 | "how many different strategies or combinations we had run till date ?" (25 Dec 13:46) | Missing | The count, with the results in one searchable table |
| 29 | "small explanations also so reader can understand output" (20:34) | Yes | Same for everything new |
| 30 | "add the index with dividends" (27 Dec) | Built, waits for after 5 January | As agreed |

## Offered on 24 Dec, never answered

Included unless the user says no: interest on idle cash; money invested over time; best and worst point during a trade; profit from the few best trades; results by rank group; trading cost that depends on how much the stock trades.

## Twelve more items, saved by the user on 27 Dec (first asked for in another project of the owner's)

Found in eleven other sessions. On the list to discuss with the 30 above. New against the list above:

| # | What | Note |
|---|---|---|
| 31 | Buy after a new high, then a base of at least N weeks, then a cross above the 100 or 200-day average | 1,080 versions run as research there, none passed |
| 32 | Review by calendar: monthly, quarterly, half-yearly, yearly, and in which months | Today: every N sessions |
| 33 | Weights by score; stock and sector limits in the form | |
| 34 | No purchase or sale of a share locked at its price limit; it trades the next day | Costs by traded value: offered above |
| 35 | Results in rising, falling and flat markets and in the named falls: 2008, 2011, 2015-16, 2018-19, 2020, 2022, 2024-25 | |
| 36 | Against all shares of the list held equally | Beside the index with dividends (30) |
| 37 | Average fall, Calmar, beta, alpha, information ratio, cost and tax a year | Folded |
| 38 | Returns by day, week, month, quarter, calendar year or financial year | Widens 22 |
| 39 | Market filter with a part in cash (such as half), not only all or none | Widens 9 |
| 40 | Every five-year block: share of blocks ahead of the market, said plainly | Figures are in section 8 |
| 41 | Limits on ups and downs (such as 10 to 15%) and a smallest rise (such as 5%) | |
| 42 | The default page prepared each night, so it opens in seconds, not about 25 | Offered 24 Dec, not answered |

Holding for a fixed number of months is 13; small changes to the settings and the odds of luck are 20 and 27; leaving out the Nifty 100 is on the page. Not possible with the data held: surveillance lists by date, company results.

## Good ideas in another public Backtest app (user, 27 Dec: "we should benchmark any good things if it adds value")

Read in its public code. Ideas only: no licence, so no code or data is copied. For the discussion, after the 42 above.

| # | What it has | Ours today | Worth it? |
|---|---|---|---|
| 43 | Buy and sell at the next day's **open** | Next day's close | Yes: closer to how orders are placed. Needs the adjusted open (S338, from 1997) |
| 44 | Money moves to **gold** when gold has done better than the index | None | Test first, on dated gold prices; it says nothing before 2009 |
| 45 | Stop loss with a set number of re-entries | Stop loss is 13 | Joins 13 |
| 46 | Tax and cost rates the user can change (STT, stamp duty, GST, tax rates, yearly exemption) | One cost figure | Yes, folded; goes with after tax |
| 47 | Save a set of rules under a name and look at it again | None | Yes, but private to the user: it lets anyone save |
| 48 | The ranking and holdings on any past date | Trades table only | Yes: easy to check a trade by |
| 49 | Compare with a mutual fund or an index fund | Indices only | Yes: what one could really have bought |
| 50 | A tab that says which shares lack prices | Data checks | Ours is fuller; say it shorter |

Not worth taking: month-end prices only (hides falls inside a month), leaving out companies without a price, filling a suspect price with the average of its neighbours, borrowing to buy more after a fall.

## Speed, both live pages in one browser (27 Dec)
| Live, seconds | Theirs (from 1999) | Ours from 2010 | Ours from Jul 1999 |
|---|---|---|---|
| Page opened to first figures | 17.4 to 18.1 (3 visits) | 11.2 (1) | not measured |
| One setting changed | 12.2, 12.6 | 17.7 | 32.6, 33.4 |
| Back to a setting already run | 12.6 | 0.8 | not measured |

So the user is right on a change: over the same years theirs takes 0.4 of our time. Theirs ranks on month ends; ours reads every day, a member list each month and more rules. The work in this branch took the same change from 27.3 to 10.5 s on our test machine; the live site has it only after the merge.
Next, by gain: keep scores, highs and lists between runs (a change of holdings 7.9 to 4.1 s in a trial); show the old figures while the new ones are worked out; stop a run when Apply is pressed again; do not build the live ranking for this page.

## Design sessions, 28 Dec 2026, 03:30 to 08:30 IST, every half hour (user, 27 Dec, 23:38 IST)
"Start preperation using different ensemble of experts from 03:30 AM IST onwards, let's ensemble experts including data scientist, Quant manager, Academic, Investor and others you want with all discuss one thing at a time first, later whole idea and prepare rendering. Page should be easy to understand, easy to tune or select or add parameters etc etc. ... Once everything finalised, I will see it and give inputs."

This changes the order above: a proposal and a rendering come first, the user's inputs after. Still no change to the live page, and no engine option goes live, before the user's yes and the 5 January freeze read.

**The seats:** data scientist (luck, overfitting), quant manager (what is tradable, cost, size), academic (method, bias), investor (plain reader, own money), page designer (phone and desktop), and a sceptic whose task is to argue for leaving each thing out. They are AI reviewers with set roles, not real people: each writes its view before seeing the others', each names what it would remove, and disagreements are written down, not averaged away.

| Visit, IST | One topic | Settled when |
|---|---|---|
| 03:30 | Who the page is for, the one question it answers, the first screen; inventory of today's page | One sentence and an ordered list of first-screen parts |
| 04:00 | How settings are chosen, tuned and added: ready-made rule sets, the few always shown, "add a rule" for the rest | The control pattern, one worked example |
| 04:30 | Which list, dates, holdings, review days, money (1, 2, 14, 16 to 18, 32) | Each: shown, folded or left out, with its default |
| 05:00 | Buying rules (3, 4, 9, 11, 12, 31, 41) | The same |
| 05:30 | Selling rules, stops, waiting, market filter (5, 7, 8, 13, 34, 39, 45) | The same |
| 06:00 | Costs, tax, fills, weights (33, 43, 46, offered items) | The same |
| 06:30 | Results: headline, falls, rolling returns, blocks, markets (22, 24 to 26, 35 to 38, 40, 49) | An ordered list of results |
| 07:00 | Luck and honesty: odds, nearby settings, count of tries, data gaps (15, 20, 27, 28, 50) | The warning's wording and place |
| 07:30 | The whole page together: cut, merge, order; speed (42, 47, 48) | All 50 items marked in, folded or out, each with a reason |
| 08:00 | Rendering, desktop and phone, on real figures | Pictures made |
| 08:30 | Checks, before/after list, hand over to the user | The user has the rendering, the decisions and the open points |

**Decisions:** written here visit by visit.


### Visit 1 (03:30): what the page is for, and the first screen
**For** the owner, deciding whether to keep or change the rules his own money follows. **The question:** "Would these rules have beaten the index by enough, and how bad did it get?" All six seats chose this, in other words.

**First screen, in order**
1. **Rules bar:** list, years, shares held, rule set, cost; the settings open from it (how: visit 2). Two lines on a phone. It also says: tested on the Nifty 500, the portfolio picks from the 750.
2. **Heading:** "Since July 1999 these rules made 28.6% a year before tax; the Nifty 500 made x%." After a change: "Your changed rules made x% a year; the live rules made y%."
3. **The loss, at the same size, in rupees:** "At the worst, ₹1 lakh had become ₹35,500, and it took n months to come back. Today it is x% below its peak."
4. **One luck line:** "A replay of the past, not a promise. 124 changes were tried; none beat these rules by more than luck." After a change it becomes that change's own verdict, with how many tries were made.
5. **Four figures, the index with dividends under each:** a year (after tax beneath), ₹100 became, whole years ahead, trades a year.
6. **Growth chart with the falls under it.** On a phone it starts below the first screen.

| Split | For | Against | Settled |
|---|---|---|---|
| Open from 1999 or 2010 | 1999: academic, data scientist, investor, sceptic (2010 hides 2000 and 2008: worst fall 38.8% in an old run, 64.5% from 1999) | 2010: manager; designer in doubt (speed) | **1999**, with the opening run prepared each night so speed does not matter. Changes today's default: owner to confirm |
| Luck as a panel beside the chart, or one line | Panel: academic, data scientist | Line: investor, designer, manager, sceptic ("daily warnings become wallpaper") | One line above, the full panel as its own section below |
| Settings in sight or behind a button | - | Sceptic, against his own view: "one button can look like the same refusal" of the first preview | Goes to visit 2 |

**Moves down, nothing dropped:** the lead and months ahead (to the year section), the long settings sentence (inside the rules bar; it was the owner's row 3, so he decides), the word list, the chart's notes. **Words changed:** max drawdown to worst fall; keep to rank 90 to "sold when it drops below 90th place"; bps to %.
**Before any rendering shows them:** random picks (18.0% in an old run), reshuffled histories, after tax and costs of 1% must be run again on the new prices; old figures are not reused.

### Visit 2 (04:00): how settings are chosen, tuned and added
**Always in sight, two rows above the heading** (they wrap on a phone, which shows a two-line summary first):
1. Five settings, tap to change: **Rule set · List · From · Shares · Cost**.
2. Every group by name, with how many rules it holds: **Buying (n) · Selling (n) · Waiting (n) · Market (n) · Money and costs (n) · Find a rule**. This row answers "none is considered": the options are named on the page, not behind one button.

A tap opens the group **in the page**, under the bar, as a full list: rule, on or off, its number, what our test found. No left panel (it narrows the chart), no pop-up on a desktop.

**Rule sets:** Live rules · Best mix (practice book) · Middle exit (100-day average, sold below 60th place) · Rules until December 2026 (50-day, 40th place). Each says only what differs from the live rules, and its trades a year. Best mix and Middle exit add "chosen after seeing these same years". No returns in the list.

**Worked example, "sell if it falls 15% below cost"**
1. Tap **Selling**, or type "stop" in **Find a rule**.
2. Row: "Sell if it falls below what you paid · Off". Under it: "Tested at 15% and 25%: about no difference."
3. Switch it on: "Sell if it closes [15]% below what you paid." Quick picks 10, 15, 20, 25, or any number. "Checked at each close, sold at the next close; a gap can lose more." At an untested number: "This number was not tested."
4. Under the bar: "1 change, not run yet · **Run** · Undo".
5. While it runs: "These are still your last results. Running, about 20 seconds." Old and new figures are never mixed.
6. After: "Your changed rules made x% a year; the live rules made y%. Luck alone could do that. Change 4 you have tried."
7. The change stays as a chip, "Stop 15% below cost ✕". The switch turns it off and keeps the number; ✕ removes it. **Back to live rules** undoes all.

**What failed our tests is offered like any other,** with one verdict in words, no colour: "did worse", "about no difference", "helped one period, hurt the other", "not tested". Never "better" alone: "higher, within luck". The verdict says it was tested alone on the live rules with the Nifty 500, so it may not hold for other settings.

| Split | For | Against | Settled |
|---|---|---|---|
| Groups named on the page, or one "Add a rule (30)" button | Groups: designer | Button: the other five, though all five feared it "reads as the same refusal" | **Groups named.** Costs one row of height |
| In the page, or a dialog | Page: designer, investor | Dialog: academic, data scientist, manager | **In the page**; full screen on a phone. The chart moves down while it is open |
| Returns beside each rule set | Investor | Academic, data scientist, sceptic: he would shop for the best past figure | **No returns.** They appear once a set is run |
| A switch as well as remove | Five | Sceptic: on or removed is simpler | **Both**, so on and off can be compared without typing again |
| Item 31, new high then base, left out | Sceptic: 1,080 versions, none passed | The user asked for it | Goes to visit 4; not dropped here |

**Weak points:** ready-made sets were picked after seeing this history; the count of tries is easily ignored; all verdicts are from the old prices and are run again before the rendering shows them.
**Not checked:** that the page can keep old results on screen while a new run works (Streamlit needs a draft and a separate run state; to be built and timed).

### Visit 3 (04:30): list, dates, shares, size, money, review
| Setting | Where | Default | Words, and what it warns about |
|---|---|---|---|
| **List** | In sight | Nifty 500 | Each list shows its first month: Nifty 500 and 50 July 1999; 100 and Next 50 February 2000; Midcap 150 and Smallcap 250 April 2016; Microcap 250 October 2021; 750 November 2021. The changed run is compared with the live rules over the same months |
| **Shares** | In sight | 20 | On another list it follows the list: 4%, at least 5, sold below 4.5 times that place. "Nifty 50: 5 shares, sold below 23rd place · Keep 20 instead" |
| **From** (To inside) | In sight | July 1999 | 1999 · 2010 · 2020 · Last 5 years · pick a month. Too early: "Smallcap 250 starts April 2016, so the test does too"; his date returns with an older list. Under five years: "Too short to judge" |
| 5 to 30 shares side by side; lookbacks of 1, 3, 6, 9, 12 months | Own section under the results | Live rules, prepared nightly | After a change: "Compare (about 2 minutes)". His row is marked, no winner is |
| **Company size** | Buying | Any size | Large 1-100 · Mid 101-250 · Small 251-500 · Micro 501 on, or places from-to. Rupee limits one tap further ("₹5,000 crore meant more in 1999"). Always says how many places stayed in cash and how many shares had no size on file |
| **Smallest trading** | Buying | Off | "₹[ ] of every ₹10 lakh traded that day" for all years, or ₹ crore a day; one at a time |
| **Starting money, whole shares only** | Money and costs | ₹50,000, off | Off gives the rules' own result; the whole-share result stands beside it on the first screen (below) |
| **Review** | Waiting | Every month, last trading day | Month · Quarter · Half-year · Year, then which months; the day of the month; every N trading days stays, folded. "On other days these rules made x% to y%" |

Nothing is left out. The sceptic asked to drop the day of the month as a setting; it is on today's page, so it stays, folded.

**₹50,000 tested, because all six seats split over it** (new prices, before tax, whole shares at that day's price):

| Start | Any amount | ₹50,000, whole shares | ₹2 lakh, whole shares |
|---|---|---|---|
| 1999 | 28.6% a year | 27.9% | not run |
| January 2010 | 24.8% | 23.1% | 24.4% |
| January 2020 | 29.8% | 24.1%, 23% of it idle | 28.2% |
| January 2024 | 7.4% | 0.4%, 52% of it idle | 6.1% |

At 20 shares each place gets ₹2,500, and many shares now cost more than that. So a run from 1999 hides the problem (the account had grown before prices rose), and a start today shows it. **Settled:** the headline stays free of size; under it one line gives his amount: "With ₹50,000 and whole shares: 27.9% a year from 1999; from 2020, 24.1%, because a fifth of it could not be invested." When whole shares are on, a choice: leave the money in cash, or buy the next ranked share he can afford (to be built and tested).

**Fewer shares on a small list, tested:** Nifty 50 with 5, 10, 20 shares: 18.0%, 15.5%, 13.7% a year, worst fall 46%, 42%, 41%. Nifty 100: 17.9%, 17.7%, 16.0%; 54%, 50%, 44%. Holding 20 of 50 is close to owning the list. This is why the number follows the list, as the user asked; five shares also means a deeper fall and more luck.

**Weak points:** 4% with a floor of 5 is our choice, not a tested best. In the whole-share test about one price in ten had no printed price for the day under that name, and the adjusted one was used, which makes the loss look smaller than it is. It charges no flat fee per sale, which weighs more on ₹2,500. **Not checked:** share counts for company size before 2010, list by list.

### Visit 4 (05:00): buying rules
**Order.** First **On now**, open: the live rules that are on. Then four closed sub-heads with a count, one open at a time, at most 8 lines: **Ranking · Must pass · Leave out · How it buys**.

Figures: points a year against the live rules, before 2010 and since; new prices, Nifty 500, 20 shares, average of five review days, costs of the time. Each rule was tested alone.

| Rule, as written on the page | When switched on | Before 2010 / since | Verdict on the page |
|---|---|---|---|
| **On now** | | | |
| Rank by the rise over [3 and 6 months most] | live | 0 | your rule |
| Price above its [50]-day average | live | none: -0.1 / +0.7; 200-day: -0.4 / +0.6 | your rule; others about no difference |
| Between [0] and [20]% below its 52-week high | live | within 5%: +0.4 / -1.0; at least 10% below: +0.8 / -3.9; 20 to 40% below: -12.7 / -13.8 | your rule; far below the high did worse |
| At most [40]% of the money in one sector (or [8] shares) | live | 4 shares: -1.1 / -0.1; 2: -2.0 / -0.7 | your rule; tighter: about no difference |
| **Must pass** | | | |
| RSI over [14] days between [0] and [70] | off | at most 70: +2.7 / +0.2; at least 70: +2.9 / -3.1 | at most 70: higher, within luck. At least 70: helped early, hurt since |
| [50]-day average above [200]-day | off | -1.0 / +0.1 | about no difference |
| Up at least [5]% over [6] months | off | -0.5 / -0.1 | about no difference |
| In the first places [2] reviews running | off | +2.4 / -0.6 | helped early, not since |
| New high, a base of [8] weeks, then above [200]-day (folded, last) | off | not run again | 1,080 versions, none passed |
| **Leave out** | | | |
| The [20]% that swing most | off | +3.8 / 0.0 | higher, within luck |
| Any share that moved over [10]% in a day in the last month | off | +2.2 / +0.5 | higher, within luck |
| Up more than [30]% in a month | off | +0.3 / -0.4 | about no difference |
| More than [50]% above its 200-day average | off | -2.0 / -0.1 | about no difference |
| The [20]% most traded | off | -2.1 / +2.2 | hurt early, helped since |
| All but the [3] strongest sectors | off | +2.6 / -4.6 | helped early, hurt since |
| **How it buys** | | | |
| Half now, half at the next review | off | -0.2 / -1.6 | smaller falls, lower return |

Company size and smallest trading (visit 3) sit under Leave out.

**Merged:** near and away from the high are one line with two numbers. **Item 41:** the smallest rise is its own line; the ups-and-downs limit joins "swing most", in % or as a share of the list; the biggest one-day move is the "any share that moved" line. Our reading of his words, to be confirmed. **Item 34** (no trade at the price limit) moves to visit 6: it concerns sales as well. **Item 31** stays, folded last; five seats for, the sceptic against ("none passed").

**The score** is one choice: Live · 3-6-9 · 6-12 · All equal · 12 months only · My own. Only My own opens five steppers that add up to 100%. Two switches under it: skip the last [5] days; divide by ups and downs.

**Too few shares pass.** RSI at least 70 with "not up more than 10% in a month" fight each other: 13.2% a year against 27.1%, and 72% of reviews could not fill 20 places. So the page says, before the return: "In 72 of 100 reviews fewer than 20 shares passed; on average 35% stayed in cash. Much of this result is cash." A lowest number above the highest is refused with the reason.

**After two or more changes:** "This combination has not been tested by us. Try number n." Verdicts for one rule are not shown as if they covered the mix.

**Weak points:** 32 more changes were run for this visit, so with the earlier 124 there are 156 tries; the best of so many looks good by luck. "Within luck" here rests on the block test for each rule alone, not a joint test over all 156. Before 2010 traded value counts both exchanges, after it NSE only; since 2010, 7.9% of members had no traded value under the same symbol and were never skipped. Both can move the "most traded" line. **Not checked:** the base rule on new prices.

### Visit 5 (05:30): selling, stops, waiting, the market
Figures as in visit 4: points a year against the live rules, before 2010 / since. **Each verdict here also carries the worst fall**, because a stop is bought for the fall, not the return (live: 65% before 2010, 33% since).

| Rule, as written on the page | When switched on | Points a year | Worst fall | Verdict on the page |
|---|---|---|---|---|
| **Selling: On now** (open) | | | | |
| Sold when it drops below [90]th place | live | 60th -0.4 / -0.2; 20th -4.6 / -3.3; no place rule -3.5 / -1.4 | | your rule; 20th did worse |
| Sold below its [200]-day average, unless it still passes the buying rules | live | off +0.1 / 0.0; 50-day -1.8 / -2.1 | | your rule; off: about no difference |
| Sold when [20]% below its 52-week high | live | off -3.1 / +0.9 | | your rule |
| **Stops** | | | | |
| [15]% below what you paid | off | -0.4 / +0.2; 10%: -2.1 / -1.1; 5%: -3.0 / -3.1 | 64 / 31 | about no difference; tight ones cost |
| [20]% below its best close since you bought, or [2.5] times its own usual monthly swing | off | 20%: +0.3 / +0.9; 25%: -0.7 / +0.3; 15%: -3.1 / -1.2; 10%: -10.1 / -4.5; by swing -0.8 / +0.4 | 57 / 31 at 20% | smaller early fall, return within luck; tight ones cost |
| At most [2] buy-backs after a stop | off | - | | not tested |
| **Other sales** | | | | |
| No gain after [6] months | off | -0.3 / +0.1 | 66 / 33 | about no difference |
| Held [12] months, whatever | off | -0.9 / +0.4 | 65 / 33 | about no difference |
| Sell half once it has doubled | off | -1.9 / -0.4 | 63 / 33 | lower, within luck |
| RSI falls below [40] | off | -0.5 / -0.6 | 66 / 36 | lower, within luck |
| Sell in two halves | off | - | | not tested |
| **Waiting** | | | | |
| Review: month, quarter ... (visit 3) | live | every 2 months -3.3 / -0.1; 3 months -3.7 / -2.9 | | your rule |
| Wait [30] days before buying back | off | 30 days -0.1 / 0.0; 180 days +0.3 / -0.2 | 65 / 33 | about no difference |
| **Market:** while the [Nifty 500] is below its [200]-day average | off | buy nothing +4.4 / -2.8; half in cash +1.0 / -3.7; all in cash +4.4 / -6.2 | 56 / 34; 56 / 32; 52 / 35 | helped early, hurt since |

**The three "price" sales, told apart in one line each:** "from what you paid: it never moves"; "from its best close since you bought: it only rises"; "from its 52-week high: even one it made before you bought". One example under them: "Bought at ₹100, rose to ₹150: 15% below cost sells under ₹85, 15% below its best close sells under ₹127.50." And: "Checked at the close, sold at the next close. If it falls 30% overnight, you get that price, not 15%."

**Two switches for the whole group:** "Sell: **at the review** · the day after a rule breaks" (stops are always the next day; the 200-day rule on daily checks: -0.6 / -0.5), and "The money: **waits for the review** · buys the next share at once" (shown only when something can sell between reviews; not tested). All six seats wanted group switches; two noted this cannot mix daily for one rule and monthly for another.

**The market rule is never shown as one figure.** Two lines of equal size: "1999 to 2009, all in cash: 4.4 points a year more, worst fall 52% instead of 65%." "Since 2010: 6.2 points a year less, worst fall 35% instead of 33%." The months in cash are shaded on the growth chart. Other indices: "not tested".

**Traps, run on the new prices**
- A tight stop with money waiting looks calm because it is idle: 10% below the best close left 40% in cash and made 18.9% a year against 27.1%.
- "All in cash" and a 20% trailing stop together: worst fall 43% before 2010, but 24.5% a year and 38% in cash; since 2010, 5.6 points a year behind.
- Selling by place alone, no average and no 52-week rule: -2.3 / +1.7, and a worst fall of **81%**. Turning off both price rules asks "Are you sure? Your worst fall would have been 81%".
- A market rule beats "buys at once": while the market is weak nothing is bought. The page says so.

**Splits:** the sceptic would drop "at most n buy-backs" (waiting changed nothing); it stays as he asked for it, marked not tested. The investor wants the worst single trade with and without a stop beside the result: yes, in the trades section (visit 7).

**Weak points:** the big early falls come from two events, 2000 and 2008, so what a stop saved there is thin evidence. 9 more pairs and levels were run here: 165 tries in all. **Not checked:** buy-backs, halves, money put to work at once; market rules on another index.

### Visit 6 (05:45): money and costs
From here the visits run back to back (user, 28 Dec: "Continue if one task is finished so you can finish it early").

| Rule, as written on the page | Default | What is known |
|---|---|---|
| **On now** (open) | | |
| Buying and later selling costs [0.3]% | live, in sight | at 1% since 2010: 27.3% a year, not 28.6% |
| Before 2010, charge the costs of the time (3% to 2000, 1.2% to Sep 2004, 1% to 2009) | on | off flatters the early years |
| Every share gets the same money; back to equal every [6] months; a winner may grow to [15]%; at most [5]% in one share when bought | live | equal every month -1.6 / +0.5: about no difference |
| **Costs and tax** | | |
| Each charge by itself: brokerage, STT, stamp duty, GST, a fixed fee a sale (item 46) | today's | adds up to the cost line |
| Tax: [20.8]% short, [13]% long above ₹[1.25] lakh a year | today's rates, every year | 24.2% after tax |
| Charge more for thinly traded shares | off | not run on new prices |
| **How orders fill** | | |
| Trade at the next day's [close] or open (item 43) | close | open: not built |
| No trade in a share stuck at its price limit; it trades the next day (item 34) | off | slightly lower on old prices; run again |
| **How the money is split** (item 33) | | |
| Equal · more to higher scores · less to shares that swing more | equal | by swings +0.4 / -0.9: about no difference; by score not tested |
| Hold less in rough markets | off | -5.7 / -0.9: lower, within luck |
| **Your money** | | |
| Start with ₹[50,000], whole shares only (visit 3); idle cash earns [0]% a year | off; 0 | visit 3; interest not run |

The sector limit stays in Buying only.

**After tax sits beside every return, not behind a button.** It is worked out from the same run's own sales, so there is no second run to wait for (to be built and timed; today's version cannot run on the site). First figure on the page: "28.6% a year before tax, **24.2% after**", both easy to read. Under it: "Today's rates for every year. The yearly exemption is one for all your shares." Rules and index are always taxed alike: sold at the end, 24.0% against 12.7%.

**Whose tax:** run at five sizes. From 1999: ₹50,000 24.9%, ₹2 lakh 24.5%, ₹1 crore 24.2%. From 2020: 26.7%, 26.7%, 26.1%. The page uses ₹1 crore, the lower figure, and his own amount when he sets one.

| Split | Settled |
|---|---|
| Heading before tax (four seats), or after tax as the main figure (investor; designer in doubt; academic wants both in the heading) | **Both in the heading line, before tax first** because every test and index figure is before tax. The user may prefer after tax first: asked at the hand-over |
| Price limit and dearer thin shares as defaults (manager, data scientist) | **Not yet:** run first, then the user decides once, with the change in the headline shown |
| Drop single charges, thin-share cost and interest (sceptic) | **Kept, folded:** the user asked for the first, and approved nothing out |

**Traps:** lowering the cost improves every rule without a better rule; under 0.3% the page says "cheaper than your live test", under 0.22% "less than the charges the law sets". A busier rule can win before tax and lose after it, so a changed run shows both differences and trades a year; if they disagree, that is said first.

**Weak points:** 0.3% leaves about 0.08% for the gap between buying and selling prices, which nobody here has measured. The user's own contract notes would settle it.

### Visits 7 and 8: results, luck and honesty
**First screen:** as visit 1, with a new line, **Lately**: since July 2024 the rules made 3.3% a year, the Nifty 500 with dividends 4.2%. The three-year lead is 1.3 points a year, smaller than in 92 of every 100 such periods since 1999. The sceptic asked for this alarm; it goes on the first screen, not in a table.

**Sections, in order:** 1 Falls · 2 Is it still working? · 3 If you had started at a bad time · 4 Luck · 5 Something simpler · 6 Tax, costs and your amount · 7 Other settings · 8 Trades · 9 Sales · 10 What this test cannot see. 1 to 6 open, 7 to 10 folded with the answer in the heading.

**Luck, three pictures:** 1,000 random portfolios against the rules (middle 17.9%, best 24.8%, the rules 27.9% in the same test); every change tried as a dot, before 2010 across, since 2010 up (165 tried, 14 higher in both, none beyond luck); the same months in another order (over ten years: unlucky 8.5%, middle 28.6%, lucky 52.5% a year; halved on the way in 21 of 100). Under them the searchable list of all tries.

**After a change the heading is the verdict, not the return:** "This change made about no difference." A return in the heading would read as a gain when it is one day's luck: moving the review day alone changes the live rules' result from 25.9% to 28.7%.

**Asked to be dropped by one seat or more, kept because the user asked:** results by calendar month, rank groups, best and worst point in a trade, beta and the information ratio, day and week steps. Each is folded or still to be built; the user may drop them.

### Visit 9: the whole page together
All six looked at the drawn page. Changed after it: the verdict heading; the live rules' 28.6%, 27.9% (simpler test) and 27.1% (five-day average) no longer stand side by side without a label; "the rules recover sooner" was wrong for 2000 (both came back on 14 December 2004) and now says so; "a coin toss" left out that random sales do worse; the ₹50,000 line now shows a 2024 start; two-line summary on a phone; Sharpe, Sortino, volatility, turnover, before-cost return, Nifty200 Momentum 30 and Nifty Total Market put back.

### Visit 10: the rendering
A working page with real figures, private to the user: rules can be switched on, run, combined in pairs and undone. Made from the new prices; the text of its scripts is in [S343_work](S343_work/extra_rules.py.txt). Checked: no page errors, no sideways drag at 1280 and 390 px, no NaN; one change, a pair, three changes, search and "back to live rules" each tried by script. **Not checked:** a screen-reader pass; the time a real run takes.

**Where each of the 50 went**

| Place | Items |
|---|---|
| In the preview, working | 3, 4, 5, 7 (on and off), 8 (next day for the 200-day rule), 9, 10, 11, 12, 13, 14, 15, 24, 25, 27, 28, 29, 30, 35, 36, 39, 40, 41 |
| In the preview as a tested figure or a fixed table; runs on the real page | 1, 2, 6, 16, 17, 18, 20, 21, 22 (months), 26 (large against the rest), 32 (1, 2, 3 months), 33, 37, 46, 50 |
| Named, to be built on the real page | 19 (follows the live rules by itself), 23, 38, 42 (prepared each night), 47, 48, 49 |
| To be tested before it is offered | 31 (offered, folded, "none passed"), 34, 43, 44 (gold), 45 |

"Offered on 24 Dec": money added monthly, the few best trades: in the preview. Interest on idle cash, best and worst point in a trade, rank groups, costs by trading: named, to be built.

**Before and after, section by section** (B-numbers: today's page)

| Today | In the new page |
|---|---|
| B1 the long settings sentence, first on the page | **Changed:** the rules bar; the owner's row 3 put the sentence first, so he decides |
| B2 "Change the test" | Changed: the two rows of settings and groups |
| B2a note "the ... system does not change these runs" | **Left out, owner to decide**; the page says "your portfolio picks from the 750" |
| B3, B4, B4a heading, lede, moved-start note | Changed; the moved-start note appears in From |
| B3b word list | Moved to section 10 |
| B5, B5a lead, months ahead | Moved to section 2 (in the period table) |
| B5b growth and falls chart; dividends line | Kept; **the index with dividends is a figure here, not a line on the chart: to be put back when built** |
| B5c Sharpe, Sortino, volatility, turnover, before costs | Moved to section 6 |
| B5d four notes | Halves in section 2; "why the Nifty 500" **left out, owner to decide** |
| B6 falls | Kept, section 1; days below the peak replaced by dates |
| B7 year rows (tick strips), monthly grid | Kept, section 2; **this rule and index a year are not columns in the preview: to be put back** |
| B8 costs, tax, after-tax index | Kept, section 6; "monthly reset" moved to Money and costs; "from March 2012" column **left out, owner to decide** |
| B8d Momentum 30, Total Market | Kept, section 5 |
| B9 trust table, ten checks | Section 10, shorter: sector cap, second source and the index before 2012 **to be put back** |
| B10 trade tiles | Kept, section 8; gains over losses (3.72) **to be put back** |
| B11 download, B12 every trade and the review log | Kept on the real page; not in the preview |
| B13 data date, B14 empty states | Kept on the real page |
| B16, B16a sales right or wrong | Section 9; sales by combination of rules and the ten named examples **to be put back** |
| B17 rolling returns | Section 3 |
| B18 other review days | Section 7, one line; the table **to be put back** |
| B19 compare with another rule | Changed: every change stands beside the live rules; two saved sets side by side to be built |
| Source line under the chart | **Left out, owner to decide** (owner, 20 Nov: "Let's not show source") |

**Answered by the user, 28 Dec:** "Open from 1999, before tax first, test fewer shares at ₹50,000 first (yet to be decided, what is your view ?)".

**Open for the user:** what to do at ₹50,000 (below); the four "owner to decide" rows; what he meant by "limits on ups and downs".

**Found on the way, outside the page:** 41 more changes were tried on the new prices; none passes in both periods. They belong in BACKTEST_RECORD when the new prices go live.

### ₹50,000: fewer shares, or skip the dear ones (28 Dec, on the user's word)
Whole shares, that day's price, ₹16 a sale (our assumption for the depository fee), before tax. Average of 23 starts, December 2019 to December 2024, each held to November 2026.

| | A year | Idle | From Jan 2024 |
|---|---|---|---|
| 20 shares, any amount, no fee | 20.0% | | 7.4% |
| 20 shares, ₹2 lakh | 18.6% | 11% | 5.7% |
| 20 shares, ₹1 lakh | 16.0% | 21% | 2.6% |
| 15 shares, skip over ₹3,333 | 18.0% | 17% | 1.9% |
| **20 shares, skip over ₹2,500** | **16.6%** | 18% | 3.2% |
| 15 shares | 14.4% | 29% | -2.1% |
| 20 shares as now | 12.5% | 35% | -1.0% |
| 10 shares | 12.3% | 23% | -1.1% |
| 5 shares | 4.0% | 16% | -7.0% |

Skipping dear shares did better than 20 as now at every one of 43 starts since December 2014; over the whole run from 1999, at any amount, it costs 0.8 points a year (27.8% against 28.6%). **Our view:** keep 20, skip what one place cannot buy, and move towards ₹2 lakh; not fewer shares. 15 with a limit scored higher here only because 15 did better in these years at any amount too (22.6% against 20.6% with limits); from 1999 the two are equal (27.9%, 27.8%).

**Weak points:** the starts overlap and end on the same day, so they are far fewer than 23 separate tests; one review day; the limit stays at ₹2,500 while the account grows; skipping changes which shares are held, so the account no longer matches the live portfolio.

### The user's idea: amount = dearest share at the start x 1.1 x 20 (28 Dec)
"just check highest cost of 1 share at the time of start of back test, we should invest that amount*1.1*20 ... so we have approx 10% additional cash after first portfolio formation". Read as: the dearest of the first 20 shares. Whole shares, ₹16 a sale, before tax, starts every quarter, each held to November 2026.

| | 61 starts from 2010 | 21 starts from Dec 2019 | Idle, from Dec 2019 |
|---|---|---|---|
| Any amount, no fee | 23.8% | 20.2% | |
| His amount | 21.6% | 17.7% | 13% |
| ₹3 lakh fixed | 22.9% | 18.9% | 8% |
| ₹2 lakh fixed | 22.6% | 18.7% | 11% |
| ₹50,000 | 18.1% | 12.6% | 35% |

Cash after the first purchase: 9.5% on average, as he expected. **But one share sets the amount:** month by month since 2020 it runs from ₹60,000 to ₹8.9 lakh (middle ₹2.1 lakh; October 2026 ₹2.15 lakh). It is too small when the first 20 happen to be cheap (March 2023: ₹95,000, 22% idle later), and the 10% is not kept: the next review spends it. **Our view:** use his formula to show the least amount for the chosen start, and never go under ₹2 lakh; a fixed ₹2 lakh as the default keeps two runs comparable.

**Settled by the user, 28 Dec:** "Yes, ₹3 lakh default with my formula as minimum?" The account starts with **the larger of ₹3 lakh and his formula**, whole shares only, on by default; this replaces the ₹50,000 of 26 December, which stays as a choice (dear shares skipped, still to be confirmed). Tested: ₹3 lakh alone 22.9% a year over 61 starts, with his formula as the least 23.0% (from Dec 2019: 18.9% and 19.0%, idle 8% and 7%). The formula asks for more than ₹3 lakh in 35 of 82 months since 2020 and once for ₹15 lakh (June 2017), so the page shows the amount used and lets him set his own. From 1999: 28.4% a year with whole shares and ₹16 a sale, against 28.6% for any amount. A changed run uses the live run's amount, so the two stay comparable.

**Changed by the user, 28 Dec, later:** "I would suggest buy any amount, so no problem at all. Have a option in settings to have starting amount". So: **any amount by default** (28.6% stays in the heading, as in every other test), and a **Starting amount** setting under Money and costs. Typing one turns on whole shares and shows his formula as the suggested least. One line on the first screen says that any amount is assumed and what ₹3 lakh would have made (28.4%), so the assumption is not hidden. This replaces the ₹3 lakh default above. Dates on the page always carry the year (he asked "which 30 Nov?").

### The vote on four items and on the preview (28 Dec, asked for by the user)
| Item | Data scientist | Manager | Academic | Investor | Designer | Sceptic |
|---|---|---|---|---|---|---|
| Long settings sentence | fold | fold | fold | fold | fold | fold |
| "Why the Nifty 500" | fold | fold | fold | fold | fold | drop |
| "From March 2012" (user's own, 22 Nov) | fold | fold | fold | drop | fold | fold |
| Note on another system | keep | keep | drop | drop | drop | drop |

**The preview: "approve if" from all six, none outright.** Their conditions, done: Momentum 30's worst fall is now compared over the same months (five seats); the ₹50,000 table says not to compare it with 28.6% (three); the amount line shows recent starts, not 1999 (four); yearly returns of both beside the lead (manager); two plainer sentences (investor); the four items back on the page, folded (sceptic). **Not done:** "with dividends 14.9%" in the heading (academic), as the figure stands in the tile under it; "Lately" below the tiles on a phone (designer), as it is the main warning; a check of the ₹100 gap after a run against the 16 review days (data scientist), for the build. They have not voted again since. Correction: the first note to the user said the "March 2012" and "Why the Nifty 500" items were for him to decide; no seat had asked to drop them, the preview had left them out.

### Approved by the user (28 Dec): "Yes, approved, keep all four items, build after 5 January"
The design as in the preview, with the four items as they are there. The user then asked for the old selling rule against the new one. Both on the prices after the January check, Nifty 500, cost 0.3%, engine of `S343_work/run_with_tax.py.txt`; the old rule is `exit_ema_period` none (50-day) and `buffer_n` 40:

| | To December 2026 | From January 2027 | Nifty 500 |
|---|---|---|---|
| July 1999 to Nov 2026, a year before / after tax | 25.6 / 20.7% | 28.6 / 24.2% | 13.2% |
| Worst fall; sales | -62.4%; 2,563 | -64.5%; 1,466 | |
| July 1999 to 2009 / 2010 to Nov 2026 | 33.8 / 20.8% | 35.6 / 24.4% | 17.4 / 10.8% |
| July 2024 to Nov 2026 | -0.5% | 3.3% | 3.3% |

Ahead in 15 of 26 whole years. This does not change the verdict of BACKTEST_RECORD: not proven by the plan's own line, and behind on the 750's list on the site's own review day (23.8 against 25.3%).

### After the approval, 28 Dec: skip 5 days, which rule sells, ready-made sets
Nifty 500 and the 750, prices after the January check, 0.3%, before tax. Engine figures by the site's own backtest; "five days" is the average of five review days.

**Skip the last 5 days** (user: "current vs Proposed rule - Skip most recent 5 days"):
| A year | To December | To December, skip 5 | From January | From January, skip 5 |
|---|---|---|---|---|
| Nifty 500 from Jul 1999, site's day (after tax) | 25.6 (20.7) | 26.6 (21.4) | 28.6 (24.2) | 28.4 (23.9) |
| 1999-2009 / 2010-2026 | 33.8 / 20.8 | 35.1 / 21.6 | 35.6 / 24.4 | 36.2 / 23.8 |
| Since July 2024 | -0.5 | -5.2 | 3.3 | 0.7 |
| Worst fall | -62.4 | -60.0 | -64.5 | -58.2 |
| 750, Nov 2021 on, site's day | 25.3 | 22.3 | 23.8 | 28.3 |
| 750, five days | 23.7 | 23.5 | 25.3 | 25.8 (ahead on 2 of 5) |
| Nifty 500 since 2010, five days | - | - | 24.5 | 25.1 (ahead on 3 of 5) |

Cannot tell, as in studies 8, 9, 15, 21 and 28 of the register. The 750's +4.5 on the site's day is that day: the old rule loses 3.0 by the same change.

**Which rule sells** (user: place 90 "will never trigger, distance from 52W high will trigger first"; then "we should have that record on Backtest page also"; then "how does it fared after 1M,2M and 3M"). Rules from January, finished sales, every rule broken counted:
| | Place 90 | 20% below high only | That and 200-day | 200-day only | Left the list |
|---|---|---|---|---|---|
| Nifty 500, 1,446 | 676 (47%) | 454 (31%) | 214 (15%) | 79 (5%) | 23 |
| of them 1999-2009 / since 2010 | 32 / 58% | 42 / 23% | 19 / 12% | 6 / 5% | 1 / 2% |
| 750, 312 | 185 (59%) | 101 (32%) | 17 (5%) | 5 (2%) | 4 |
| Sold share 1, 2, 3 months later, Nifty 500 | 3.1, 5.4, 8.1% | -0.9, 1.4, 2.1% | 2.2, 5.0, 3.8% | 1.1, 3.0, 5.7% | |
| Bought instead | 2.9, 6.8, 9.8% | 1.4, 3.5, 4.9% | 0.1, 2.5, 1.9% | 2.8, 6.2, 6.2% | |
| Nifty 500 | 1.3, 2.8, 4.1% | 0.3, 1.2, 2.1% | 0.5, 2.7, 2.3% | 1.0, 6.3, 7.4% | |

The place rule cannot sell while fewer than 90 shares pass: 38% of months before 2010, 14% since. Points a year against the January rule, 1999-2009 / 2010-2026, five days: place off -3.5 / -1.4; 200-day off +0.1 / 0.0; 52-week high off -3.1 / +0.9 with a worst fall of 71%; place 60 -0.4 / -0.2 (with skip 5 +0.3 / +0.3); place 40 -0.7 / -2.1. So the user is right about the 200-day average, and wrong about place 90. The preview's first table named only the first broken rule, 300 sales for the 200-day average; corrected.

**Ready-made sets** (user: "different pre-build rules ? Including running inverse of volatility ranking, low volatility momentum, plain return"), lead 1999-2009 / 2010-2026 over the January rule, five days:
plain return on our months -6.1 / +0.1; plain 12 months less the last, no filters -6.7 / -2.5 (worst fall 79%); calmest 20, no filters -11.5 / -10.5 (14.1% a year, worst fall 45%), with our filters -14.4 / -8.2; momentum in the calmer half +2.8 / -1.6 (53%); wildest fifth left out +3.8 / 0.0; half momentum half calm -5.0 / -5.0, with our filters -9.4 / -5.0; nearest the 52-week high -17.0 / -6.5; like NSE's Momentum 30, not its exact method -2.8 / -0.3. None passes in both periods.
Seats: five say yes to more sets, the sceptic to one only; all six: no returns in the list, fixed order, both periods and worst fall after a run. Four would list "wildest fifth left out"; not taken, as it has the best past figure of the table and is a switch already: the calmer half (academic, sceptic) is listed instead. In the preview, eight: Live, Until December 2026 / Best mix, Middle exit, Low-volatility momentum / Plain return 12 months, Calmest 20, Like a momentum index. Plain return on our months and sizing by inverse volatility are switches.

About 30 more tries on this history today: add them to the 165 in the count when the page is built.

### The luck study run again, takeovers at full price (28 Dec)
January rule 28.6% on the site's day (was 27.9), worst fall 64.5%, 16 review days 26.7 to 29.5% (was 25.9 to 28.7). 1,000 random picks through the same filters: middle 18.5, best 24.1% (was 17.9, 24.8); any share on the list: 13.4, best 21.0%. 500 books with the same number of sales at random: middle 24.3%, 2 of 500 ahead of the rules. 165 changes: 11 ahead in both periods, none passes. Without the five best shares 24.5%. The preview carries these, an old-against-new block (five days: +2.3 points a year, 0.8 to 3.9) and both analysts' wording corrections. Not taken from them: dropping Sortino, Calmar and the calendar months (the user's density rule), and the index with dividends in the heading (it is in the first tile).

### Shares locked at a price limit (S349, 28 Dec; added to the approved preview, waits for the user)
| Before | After |
|---|---|
| "No trade in a share stuck at its price limit": named, not built | A setting under Money and costs, How orders fill: trade anyway, wait if locked at the close, wait if locked all day |
| First screen: nothing | One line: how many trades fell on locked days, and the return when they wait |
| Trades: nothing | "When a share is locked and cannot be traded": what it is, eight real cases, the four lists |
| Every sale: no mark | A mark on each sale of a locked share, and a filter for them |
| What this test cannot see: locked days not included | How they are found, and what daily prices cannot show |

Nothing left out. **Decided by the user, 28 Dec: "yes, wait on locked shares by default".** The page opens with "wait if locked at the close"; a
reader can switch it off. So every figure on the page (heading, falls, luck, other settings, trades, sales, tax) is run again with it on: the
preview's still trade anyway, and its rows of changes must be compared with the new base. The live record is not part of this decision.

**For the build, found 29 Dec while making the design figures** ([design_data](S343_work/design_data/README.md), run with waiting on): our industry
files spell two sectors two ways ("Oil Gas" / "Oil, Gas & Consumable Fuels"; "Media Entertainment" / "Media, Entertainment & Publication"), so the 40%
sector limit counts each as two. Join them; the default run stays the same (27.1%). Done when no sector name differs from another only by a comma.
