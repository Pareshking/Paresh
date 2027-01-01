# What a follower of these portfolios needs on the page

Prices to 24 December 2026. Numbers are in `figures.json`, code in `scripts/`. Current holdings come from `holdings_december_2026.csv`, rules from `facts.md`.

## What the portfolios are

Three paper portfolios of 20 stocks, each picked monthly from a ranking of past rises, adjusted for how jumpy the ride was. Results are after an assumed 0.3% per trade, before tax.

| Portfolio | Live since | Result to 24 Dec | Nifty 500 | Since 1 Dec (index -2.4%) |
|---|---|---|---|---|
| Total Market | October | +7.1% | +7.2% | +2.6% |
| Nifty 1000 | 2 November | +7.1% | +6.4% | -1.0% |
| Smaller companies | October | -7.3% | +8.3% | -0.5% |

December is my sum of weights times price moves, before costs.

**Two things the page must say.**
- **The record starts after the worst stretch.** The earlier months of 2026 were worked out later. The rule used until now, run back, fell 41% from September 2024 to March 2026.
- **The selling rule changes with the next list.** Holdings now stay while they are among the best 90, not 40. In a replay that halves the trading and falls 37.5% instead of 41%. It was chosen knowing those years, so treat its history as a guide to behaviour, not a promise.

"Replay" below means the new rule run back with each date's index members and 0.3% on each purchase and sale: Total Market since November 2021, Nifty 500 since 2010.

## The items, best first

**1. Does anything need doing?**
- *Now:* Total Market: no, 0 of 20 meet a selling rule. Nearest: SIGMAADV, 4.5% above its line; CUPID, 7%. SHYAMMETL is lowest placed, 57 of 90. Nifty 1000: two fail (RAYMOND, FILATEX). Smaller: three (RATNAVEER, RAYMOND, SPECTRUM).
- *Normal:* of names failing three sessions before a list, 82% left; of those passing, 8%. Inside the best 40, 3%.
- *Do:* nothing between lists. Put no new money into a failing name.
- *Method:* `current_holdings.py`: place among passing stocks, distance to the 200-day average, distance to 20% below the 52-week high.
- *Form:* one sentence, then the holdings table with "room before a sale". *Changes:* daily.

**2. How am I doing, and how much of it really happened?**
- *Now:* live, 30 September to 24 December: +7.1% against +7.2%. Worked out later, January to September: +44.4% against -7.7%.
- *Normal:* the old rule beat the index in 58% of months, so level after three is ordinary.
- *Do:* judge the live part only.
- *Method:* multiply months in `record_total_market.json`, split by `origin`; add December. January to August was restated from +38.7% to +44.2%.
- *Form:* two numbers and one line chart, the worked-out part dashed. *Changes:* daily.

**3. How far down am I, and is that usual?**
- *Now:* 1.1% below the high of 18 December.
- *Normal:* over 10% down on 39% of days since 2010. Seven falls of 20% or more; the middle one took 239 sessions, about a year, to recover. A 2% down day comes about 17 times a year.
- *Do:* decide today what fall you can sit through. If 40% is too much, invest less now, not at the bottom.
- *Method:* close over highest close so far.
- *Form:* one number, small "below the high" chart. *Changes:* daily.

**4. When is the next list, and what will change?**
- *Now:* ranked at Wednesday 30 December's close, bought at Thursday 31 December's. Ranked on the 24th: Total Market, no trades. Nifty 1000: sell RAYMOND, FILATEX; buy SAILIFE, SETL. Smaller: sell its three; buy STYLEBAAZA, FINEORG, APLLTD.
- *Normal:* four changes a month, usually 3 to 7, sometimes none.
- *Do:* keep that hour free. Trading a week late cost 0.4 to 2.6 points a year.
- *Method:* the rule on the latest ranking file.
- *Form:* a date line; on list evening it turns into item 5. *Changes:* daily.

**5. The order sheet**
- *Now (Nifty 1000, as if ranked on the 24th, Rs 10 lakh):* sell RAYMOND Rs 45,000 and FILATEX Rs 40,400; buy two at Rs 42,700 each from that money. The rule's exact 5% would mean trimming all 18 others by about 1.4%. Not worth it at this size.
- *Normal:* a new name moves +0.4% on average between list and purchase; one in twenty rises over 5%.
- *Do:* enter your amount, get share counts, sell first.
- *Method:* target weight less present weight, times amount, over price.
- *Form:* table: stock, sell or buy, shares, rupees, reason in words. *Changes:* monthly.

**6. Can I get out?**
- *Now:* RATNAVEER, in the smaller portfolio, closed at its lower limit on 22, 23 and 24 December, down 42%; trading shrank from Rs 156 crore to Rs 7 crore a day. In Total Market, MBAPL trades Rs 9.7 crore on a usual day. SIGMAADV has been delivery-only since 11 December and closed stuck at its lower limit on 17 days this year.
- *Normal:* it has happened before. PASHUPATI, bought 2 November by the smaller portfolio, was stuck on 13 of 20 sessions, including the day it was due to be sold.
- *Do:* skip or halve a name whose day is too small. At 2% of a day's trading, Total Market fits about Rs 4 crore, the smaller one about Rs 1.3 crore. Read the smaller portfolio's results as partly not obtainable.
- *Method:* middle value of 20 sessions; stuck = close equals the day's low, down about 5% or more.
- *Form:* order sheet column, "x% of a usual day", and a red "stuck" mark. *Changes:* daily.

**7. Which holdings made the money?**
- *Now:* 16 of 20 are above purchase price: CUPID +220%, SANSERA +142%, LAURUSLABS +110%. Since 1 December SAILIFE added 1.2 points; SHYAMMETL took 0.4. Over 2026, five names of 91 made 57% of the points.
- *Normal:* 46% of closed holdings made money: average gain 32%, average loss 12%. The best tenth made 94% of all points.
- *Do:* do not sell because a gain looks large. Selling at +30% cut the yearly return by 3.3 points in one replay and added 1.5 in the other: no case for it.
- *Method:* published purchase prices; weight times move.
- *Form:* bars sorted by points added. *Changes:* daily.

**8. Am I making one bet?**
- *Now:* 84% is in small and micro companies, which are 16% of the market by value; it was 35% in January. Healthcare 23%, autos 16%, capital goods 13%.
- *Normal:* the leading industry changes within months; capital goods was at the 40% limit from May to July.
- *Do:* count these with your other shares and funds.
- *Method:* present weights by `Industry` and `Indices`, beside the market's.
- *Form:* two short bar rows, yours and the market's. *Changes:* monthly.

**9. How long must I give it?**
- *Now:* three live months. Too short to judge.
- *Normal (Nifty 500 replay, 2010 to November 2026):*

| Held | Ahead of index | Worst gap |
|---|---|---|
| 1 month | 61% | -13 points |
| 12 months | 77% | -22 |
| 24 months | 88% | -34 |
| 36 months | 95% | -15 |

- *Do:* do not start with money needed within three years.
- *Method:* rolling windows, which overlap, so few are independent. The old rule gave 78% at 12 months and 86% at 36.
- *Form:* this table. *Changes:* monthly.

**10. Is this stock's bad month unusual?**
- *Now:* since 1 December: SHYAMMETL -9.5%, SIGMAADV -7.5%, CUPID -6.1%.
- *Normal:* one holding in five loses 8% or more in a month; one in twelve loses 15%.
- *Do:* nothing on its own, and do not buy more to lower your average.
- *Method:* 1,200 holding-months.
- *Form:* a dot on a grey "usual range" bar in each row. *Changes:* daily.

**11. What does following it cost?**
- *Normal:* about half the portfolio's value is traded each month, both sides counted. In the Total Market replay costs took 2.2 points a year and tax about 5 more (20% plus cess on gains within a year).
- *Do:* compare the after-tax line with an index fund, not the headline.
- *Method:* `rule2.py`; tax by April-March year. Rate: KPMG budget table, February 2026, seen only in a search summary.
- *Form:* three numbers: before, after costs, after tax. *Changes:* monthly.

**12. Do two portfolios spread my risk?**
- *Now:* Total Market and Nifty 1000 share 14 of 20 names and move together (0.90 out of 1). Total Market and smaller share none (0.63), but the smaller one is the hardest to trade.
- *Normal:* 13 shared in November; no longer history.
- *Do:* of the first two, pick one.
- *Form:* small grid. *Changes:* monthly.

## What leads, by day

- **Ordinary day:** 1, 2, 3. Ten seconds, then close it.
- **List evening:** 5, with reasons, then 6.
- **Trading day:** 5 with tick boxes, price against list price, stuck marks.
- **Down 10%:** 3 on top. It happened 12 times since 2010; a year later 8 were higher, against 80% from any day. Neither a warning nor a bargain.
- **Down 25%:** 3 and 9. Five times; a year later +24%, +16%, +102%, +54%, +3%. Say plainly that the Total Market version was 12% lower a year after January 2025.

## The first three

1, 2 and 3. They answer what people act on badly: "should I sell this?", "is it working?", "should I quit?"

## What I would leave out

- **The score to decimals.** Place and room before a sale say it.
- **Target prices and forecasts.** The rule has none.
- **Risk ratios on three live months.** Meaningless.
- **Best month (+18.8%, April).** Worked out later.
- **"Win rate" alone.** 46% looks bad; the size of gains is the point.
- **The day's gain in rupees, large and coloured.** It invites trading.
- **Portfolio records side by side without start dates.** November's index is +11.4% in one, +9.7% in another.

## Not checked

- `facts.md` leaves one point open: does a holding below its 50-day average count as "passing"? I assume it may stay. If not, SIGMAADV and SHYAMMETL are sales. Ask before building item 1.
- By my ranks the 1 December list passed over ICIL (16th) and INDHOTEL (18th) for SHYAMMETL (22nd) and KOTAKBANK (23rd). Unexplained.
- November's record implies costs of about 0.15% a side, not 0.3%.
- Replays ignore dividends, use today's industry labels and assume closes could be traded.
- No replay exists for the smaller portfolio: past membership is not held.
- No company news: I do not know why RATNAVEER fell.
