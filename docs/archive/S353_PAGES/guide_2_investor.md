# Guide (private investor)

**First five seconds:** a box "Which word or question?", and below it the ten questions as closed lines. I arrive from another page with one question; the link must open **that** answer, and a way back. No introduction.

## The ten questions, in their order (each at most 40 words)

| # | Question | Answer | Comes from |
|---|---|---|---|
| 1 | Is this advice? | No. One private person's notebook: 750 shares put in order of strength, and a paper list of 20 kept by fixed rules. No money is in it. It does not know you, and its owner is not a registered adviser. | Dashboard, Actions |
| 2 | What does "place 128 of 750" mean? | 127 shares had risen more strongly by that evening. HDFC Bank stood there on 24 December 2026. It says nothing about whether a company is good, cheap or safe. | Screener, Watchlist, share page |
| 3 | How is the place worked out? | The rise over 1, 3, 6, 9 and 12 months, each divided by how wildly the price swung, then compared with the other shares. They count 10, 30, 30, 20 and 10 parts of 100. | Screener, Configuration |
| 4 | Will a share in a high place go on rising? | Nobody knows. In 60 months to November 2026 the strongest fifth beat the weakest fifth in 39, and trailed in 21. That is about 150 shares together; one share is far less sure. | Screener, Market |
| 5 | When does the paper list change? | Once a month. Next: chosen from the closing prices of Wednesday 30 December 2026, exchanged on paper at Thursday's close. Between two checks nothing is done, whatever happens. | Actions, Portfolio |
| 6 | Why does a share leave the list? | At a check, for any one of these: placed below 90th among the shares that pass, below its 200-day average, more than 20% below its highest close in a year, or out of its index. | Actions, Portfolio |
| 7 | How badly can it go? | In 2025 these rules lost 28% while the market index gained 6%. The deepest fall was 41%, from October 2024 to March 2026. It was made up only in October 2026. | Portfolio, Backtest |
| 8 | Did the past results really happen? | Only from October 2026. Everything before was worked out later, on past prices, by someone who could already see them. Read it as a test, not as money earned. | Portfolio, Backtest |
| 9 | Why does my share show another change than my broker? | Perhaps a split. When one share becomes two, the price halves and nothing is lost. We shrink the older prices to match. Dividends are not counted. | share page, Data, Watchlist |
| 10 | Can I always sell at the price shown? | No. The exchange limits a day's move. At the lowest price allowed there may be no buyer: Ratnaveer fell 20%, 20% and 10% on 22, 23 and 24 December 2026. | Watchlist, Actions |

## What makes the answers work: seven items, best first

**1. A figure beside each rule that can go wrong.** Of 86 finished trades this year 50 lost money; the middle one lost 3%.
Normal: many small losses, few large gains (best +332%, worst -28%). Misleads: January to September were worked out later. Show under question 7: one row of 86 dots, sorted; touch gives the share. Sure 90. `trades.csv`

**2. "Place" shown, not explained.** Two shares, both up 51% in six months: Glenmark is 9th, Urban Company 88th. Glenmark fell at most 14% on the way, Urban Company 27%.
Normal: a share moves 36 places in a usual week. Misleads: the other windows count too, so the pair is an example, not a proof. Show: two small lines, same end, different road. Sure 90.

**3. The three words that sound alike.** *Place* (order today), *on the list* (one of the 20 held on paper), *passes* (allowed to be bought: 210 of 750 on 24 December).
8 of the 20 held are not among today's 20 best that pass, and that is within the rules. Misleads if one word serves for two. Show: one share through all three. Sure 90.

**4. One example runs through all.** Sai Life Sciences: 14th when chosen on 30 October, bought on paper at 1,542.30 on 2 November, 4th on 24 December at 2,250.60 (+45.9%). **It flatters.** Pair it always with Raymond on the 1,000's list: 1,324.00 on 1 December, 1,084.80 on the 24th (-18.1%). Show side by side, same size. Sure 95.

**5. "Average line" and "one-year high" in one picture.** ITC, 296.50: 200-day average 295.90, one-year high 406.60. Misleads: 70% of falls below that average were undone within ten sessions. Show: a price line with two marks; touch names each. Sure 90.

**6. Words, one sentence each, opened where they stand.** Session: a day the exchange is open. Crore: ten million. Weight: a share's part of the list. Drift: weights moving with prices between checks. Split; bonus; split-off; locked; delivery-only; index; paper list. Not needed: Sharpe, momentum, EMA, buffer, drawdown, universe. If a page needs one, change the page. Sure 80.

**7. What the rules do not see.** Debt, honesty, price against profit, news, your tax, your need for the money. The score is prices only. Show as a closing line under question 3. Sure 95.

**Does not belong:** the history of the site; formulas (fold one, for those who want it); "how to use this to earn"; praise of the method; study results; settings; a tour that starts by itself; a chat that answers "should I".
**Missing, late, wrong:** every date and figure above goes stale: draw them from the files, print "as of". If a rule changes, show the old one with its last day (sale at place 40 until 1 December 2026, at 90 from 30 December). A word not found: offer the nearest three, never an empty page.
**Asked, not answered:** Should I buy it? How much of my money? Why did *my* share fall? What would I have after tax?
**Failed:** ordering by the site's pages (reader does not think in pages); one long text (I would leave); answering question 4 with the average gain alone (+1.8% against +0.9% a month): it hides the 21 months.
**Not checked:** which questions readers really bring: the order is my judgement. The adviser sentence needs someone who knows the rules. Limits of a day's move are read from prices, not from the exchange's notice.
