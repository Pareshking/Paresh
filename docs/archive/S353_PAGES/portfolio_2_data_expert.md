# Portfolio page: what the data expert would put on it

Main case: the portfolio picked from the Total Market. Closes to 24 December 2026. "Recorded" = October and November 2026, kept as they happened; December is still running. "Worked out" = January to September 2026, calculated afterwards from the rules. All results are after the assumed cost, without tax and without dividends.
I rebuilt the whole path from the monthly lists and our price file, so the figures below are my own unless marked "file".

## 1. "How much of this record was written down as it happened?"
2. **Answer.** Two finished months of eleven. Nearly all of the lead comes from the other nine.

| | Portfolio | Nifty Total Market | Nifty500 Momentum 50 |
|---|---|---|---|
| Worked out: 31 Dec 2025 to 30 Sep 2026 | +44.4% | -6.6% | +0.4% |
| Recorded and running: 30 Sep to 24 Dec 2026 | +7.0% | +6.6% | +4.7% |
| Both together | +54.5% | -0.5% | +5.1% |

Recorded months one by one: October -4.3% (market -1.2%), November +8.5% (market +11.1%); December so far +3.0% (market -2.9%).
3. **Normal.** 4,000 random lists of 20 from the same index, passing the same two filters, same number of changes, same cost. Middle result: +7.8% to September, -0.1% since. The portfolio beat all of them to September, and about 97 in 100 since. (The large companies carried the index since October; the typical share fell. So "level with the market" was above most lists of 20.)
4. **Does not tell.** Whether the lead is real. The start day alone decides who is ahead lately (from 1 October instead of 30 September: +7.4% against +7.7%); the rules were settled on 2 October 2026 with January to September already known, and under three months since is one short stretch.
5. **Show.** One line chart with a clear break at 30 September, and the two results side by side as figures. Never +54.5% alone. The running part changes daily, the recorded part monthly.
6. **Sure: 95** on the figures, 85 on the random lists. `record_total_market.json`, `detail/daily_value.csv`, `momentum_and_broad_indices.csv`, `index_membership_history.json`, long price file.

## 2. "Are these the rules I would be following?"
2. **Answer.** Not quite. Three things differ from what made the record:
- **Selling**, from the 30 December list: out of the best 90 (was 40); below the 200-day average (was the 50-day).
- **Weights**, since 1 December: kept shares carry their drifted weight. Until the 2 November list all 20 went back to 5% every month.
- **Buying day**, from 31 December: the last session of the month (was the first session of the next).

52 of the 86 sales so far were triggered by the 50-day average, a line that no longer sells anything (about 15 of them had crossed another line too). Of the 86, at least 19 and at most 60 would not have happened under the new rule (for 41 the rank on the day is not in the files).
3. **Normal.** A record is read as a test of one fixed set of rules. No finished month here was run on all of the present ones.
4. **Does not tell.** What the new rules would have earned: that needs the full ranking of each past month, which we do not hold in these files.
5. **Show.** A dated line on the chart ("selling rule changed") and one sentence beside the record. Changes only when a rule does.
6. **Sure: 90** (19 to 60: 75, checked with two kinds of 200-day average). `facts.md`, `detail/trades.csv`, `detail/rebalance_lines.csv`, long price file.

## 3. "Could I really have got these prices?"
2. **Answer.** Nearly always. The list is known one evening and bought at the next close. Buying and selling one session later still gives +53.8% instead of +54.9% (my rebuild).
Three of 192 orders were close to impossible, because the share traded at a single price all day, stuck at its daily limit:
- SIGMAADV, bought 1 October, stuck at the upper limit.
- HFCL and STLTECH, sold 2 November, stuck at the lower limit. STLTECH was the largest gain of the record (+332%).

Moving these, and SIGMAADV's second purchase (1 December, closed at its upper limit), to the next close costs 0.8 point: +54.1%.
3. **Normal.** 1 or 2 orders in 100 for this portfolio.
4. **Does not tell.** The effect of the reader's own order on a thin share, or of many followers trading at the same close.
5. **Show.** One sentence under the record; a small mark on such a trade in the trade list. Monthly.
6. **Sure: 90.** `detail/trades.csv`, raw daily prices (high, low, close), long price file.

## 4. "Can I check a month myself?"
2. **Answer.** Yes, and it holds. All 312 prices used (each share bought, sold or kept, on each trading day) match the exchange's printed closes: 299 as they stand, 13 after a later split, bonus or split-up (item 14). From the lists and those closes, ten of the eleven months come back to within 0.003 of a point.
**October does not:** recorded -4.25%, rebuilt -4.02%. The recorded figure is the lower one. The cause is known (facts.md): the month was frozen on a price file with some closes of the other exchange in it, and a near-tie fell the other way.
Worked example, November: old list 30 October to 2 November -0.2%, new list 2 to 30 November +8.9%, cost 0.14%, together +8.47%. Recorded: +8.47%.
3. **Normal.** Most published model portfolios give a result, not the parts to redo it.
4. **Does not tell.** Whether the rules are good, only that the sums are right.
5. **Show.** "Check this month": a table with share, weight, price in, price out, and a file to download. Monthly.
6. **Sure: 95.** Files as in 1, `holdings_by_month.json`, raw prices. *Smaller companies:* November matches, October does not (recorded -5.7%, rebuilt -6.7%). *Nifty 1000:* November matches.

## 5. "What exactly does it hold today?"
2. **Answer.** 20 shares, no cash to speak of (0.1%). Rs 1 crore at the start is Rs 1.545 crore.
- Largest: Sai Life Sciences 6.5%, Sansera and Divi's 5.8% each. Smallest: Shyam Metalics 4.1%.
- By sector: healthcare 22.7%, car makers and parts 16.0%, capital goods 13.1%, textiles 10.1%.
- Since the 1 December purchase: +2.6%, 11 of 20 up. Best Sai Life +21.6%, worst Shyam Metalics -9.5%.
- Middle company: worth about Rs 34,000 crore; six of the 20 have futures.
3. **Normal.** Same 23 days: Nifty Total Market -2.4%, Nifty500 Momentum 50 +0.2%. The rule's own limits: 15% a share, 40% a sector.
4. **Does not tell.** What it will hold on 31 December.
5. **Show.** Table: company, sector, weight, bought on, price then, price now, change. Prices daily, names monthly.
6. **Sure: 95.** `detail/holdings_now.csv`, `holdings_december_2026.csv`, long price file. *Nifty 1000:* -1.1% since 1 December. *Smaller companies:* -0.5%, from +46.6% (SETL) to -33.3% (RATNAVEER). *All combined:* no December list in the files.

## 6. "Which shares are close to being sold?"
2. **Answer.** On the 24 December closes, none of the 20 is over a line of the new rule. Under the old rule four would go: Sigma Advanced, Shyam Metalics (both below the 50-day average), Welspun Living and Allied Blenders (outside the best 40).
Closest now: Sigma Advanced, 16.2% below its one-year high; it reaches the 20% line at Rs 904.5, a fall of 4.5%. Then Cupid: line Rs 376, a fall of 7.2%. Every share is at least 15% above its 200-day average.
3. **Normal.** Until now 4 to 14 shares left each month, 8 on average.
4. **Does not tell.** The decision. It is made on the 30 December close only; crossing a line and coming back before then sells nothing.
5. **Show.** Three columns in the holdings table: distance to each line. Daily, marked "as of today, decided on 30 December".
6. **Sure: 85.** `rankings/total_market_750.parquet`, long price file. The rank in `detail/holdings_now.csv` is of 28 December; both keep all 20 inside 90.

## 7. "What do costs take, and what is left out?"
2. **Answer.** The record takes 0.15% of every rupee bought and 0.15% of every rupee sold, so 0.3% for a full round trip. In one year of near-monthly change that was Rs 1.7 lakh on a crore.

| Cost each way | Whole record | Since 30 Sep |
|---|---|---|
| 0.15% (used) | +54.9% | +7.3% |
| 0.3% | +52.6% | +6.9% |
| 0.5% | +49.7% | +6.5% |
| 1.0% | +42.5% | +5.3% |

Left out: tax. All 86 sales came within 215 days of buying, so every gain so far is short-term.
3. **Normal.** The market index beside it pays no cost at all. Since October the lead over it is 0.4 point: a slightly higher cost removes it.
4. **Does not tell.** The reader's own broker's charges, taxes on each trade, or tax on gains.
5. **Show.** One sentence with the cost in words; a small table or a box to put in one's own cost. Monthly.
6. **Sure: 90.** November fits 0.15% each way to three decimals, for all four portfolios that have a November record. My rebuild ends 0.4 point above the file because of October (item 4).

## 8. "How much money does it need, and how much can it take?"
2. **Answer.** *At least:* one Divi's share cost Rs 12,134 on 1 December and stood for 5.6% of the list, so below about Rs 2.2 lakh the list cannot be bought whole. With Rs 5 lakh every weight is right to within 0.7 of a point, with Rs 10 lakh to half a point.
*At most:* Madhya Bharat Agro trades Rs 10 crore on a normal day. Holding its 4.8% takes 1% of that day at about Rs 2.1 crore invested, 10% at Rs 21 crore.
3. **Normal.** The middle purchase of this record was a share trading Rs 112 crore a day; 1 of 106 traded under Rs 10 crore.
4. **Does not tell.** How far the price moves when the order goes in.
5. **Show.** Two sentences: "from about ... to about ...". Monthly, with each new list.
6. **Sure: 80.** The 1% is my yardstick, not a law. `holdings_december_2026.csv`, raw daily values. *Smaller companies:* from Rs 1.1 lakh, but 1% of a day is reached at only Rs 58 lakh (Kabra Extrusion, Spectrum, Oriental Hotels trade about Rs 3 crore a day). *Nifty 1000:* Rs 2.2 lakh to Rs 1.9 crore.

## 9. "Has the record ever been changed?"
2. **Answer.** Yes, before it went live. On 1 and 2 October 2026 January to August was calculated again four times. The result for those eight months went +38.7%, +45.2%, +45.1%, +45.1%, and at last +44.2%. Three changes were about data and adding up (who was in the index at the time, whose closes are used, holding between trading days); the last was a rule (a cap of 40% on one sector). One index figure was corrected too (January: -3.32% to -3.47%). Nothing has been listed as changed since.
3. **Normal.** A record is worth most when a finished month never moves. The spread of the versions, 6.5 points, shows how much such choices matter; the lead over the market in those months is far larger.
4. **Does not tell.** Which other rules were tried before these were chosen.
5. **Show.** A short dated list of changes at the foot of the page. Changes only when something is corrected.
6. **Sure: 90.** `record_total_market.json`, part "rebuilds".

## 10. "Do the four portfolios tell me the same thing?"
2. **Answer.** They are not four separate proofs, and their records do not start together.

| | Starts | Finished months, recorded | Since start | Market, same days | Its own size |
|---|---|---|---|---|---|
| Total Market | 1 Oct (recorded part) | -4.3%, +8.5% | +7.4% | +7.7% | middle company Rs 34,000 crore |
| Nifty 1000 | 2 Nov | +8.2% | +6.9% | +6.2% | Rs 21,000 crore |
| Smaller companies | 1 Oct | -5.7%, -1.9% | about -8% | +7.7% | Rs 5,000 crore; Nifty Microcap 250 -5.0%, Smallcap 250 +1.6% |
| All combined | 1 Oct | none in the files (I get -3.0%, +5.1%) | no December list | | |

Total Market and Nifty 1000 hold 14 of the same 20 shares; Nifty 1000 and Smaller companies share 5.
3. **Normal.** Read each against companies of its own size, over the same days.
4. **Does not tell.** Which rule is best: one to three months cannot.
5. **Show.** One table, start date in the first column. Monthly.
6. **Sure: 85** (smaller companies since start: 75, October does not match). `record_*.json`, `holdings_by_month.json`, `holdings_december_2026.csv`, `momentum_and_broad_indices.csv`.

## 11. "Does it keep its own rules?"
2. **Answer.** In everything I could test, yes. All 106 purchases were above their 50-day average and within 20% of their one-year high the evening before. All 52 sales marked "below the 50-day average" were below it. Always 20 shares; no sector above 40% on a trading day (it stood at exactly 40% in January, February, May, June and July).
3. **Normal.** 100 in 100 is the only good score.
4. **Does not tell.** Whether the 20 were the best ranked: past rankings are not in the files. Eight purchases were ranked 21 to 26, all on 1 January, 1 February and 4 May, when one sector stood at exactly 40%: better-ranked names were most likely skipped for that limit.
5. **Show.** One line under the rules: "checked: 106 of 106 purchases". Monthly.
6. **Sure: 90.** `detail/trades.csv`, `industry_and_size_weights.csv`, long price file.

## 12. "Where did the gain come from?"
2. **Answer.** On Rs 1 crore, 92 different shares earned Rs 56.6 lakh together before costs: 45 gained, 47 lost. Five gave 60% of it: STL Tech 10.5 lakh, Cupid 8.4, Sansera 5.9, Ather 4.7, Laurus Labs 4.6. The largest loss was 1.9 lakh (BBOX).
Since 1 October: Rs 11.5 lakh, led by Sai Life 3.2, Laurus 3.0, Divi's 2.6; STL Tech lost 1.3.
Of the 86 closed trades 36 made money; the middle one lost 3.1%, the average made 7.9%.
3. **Normal.** A few large gains and many small losses is how this kind of rule works. It also means the result hangs on a handful of names.
4. **Does not tell.** Who will be next, or whether there will be one. Four of the five made most of their gain in the worked-out months.
5. **Show.** Bars by share, largest to smallest, with the recorded part in a second shade. Monthly.
6. **Sure: 90.** My rebuild (`c5.py`), `detail/trades.csv`.

## 13. "Are dividends counted?"
2. **Answer.** No, on neither side. While the portfolio held them, its shares went ex-dividend 20 times; that would have added about 0.5% over the year. The Nifty Total Market pays about 1.1% a year.
3. **Normal.** So the comparison flatters the portfolio by a little over half a point a year. Small beside the worked-out lead; larger than the 0.4 point since October (over a quarter it is about 0.2).
4. **Does not tell.** The exact date the money arrives, or tax on it.
5. **Show.** One sentence in the notes. Yearly.
6. **Sure: 75.** Dividend list ends on 11 December. `corporate_actions.parquet`, index history (dividend yield).

## 14. "Why is your buying price not the one on my contract note?"
2. **Answer.** After a split or bonus we restate old prices. Anand Rathi, bought 4 May 2026: we show Rs 1,803.30, the exchange printed Rs 3,606.60 that day; one share has since become two. 13 of the 312 prices differ for this reason, in 5 companies (Anand Rathi, MCX, Tech Mahindra, TD Power, Vedanta). For all 20 shares held now, the last purchase price is the printed one.
3. **Normal.** Every price site does this; few say so.
4. **Does not tell.** For Vedanta, the value of the separate companies its holders received (it was sold on 1 April, the split-up came on 30 April, so the record is not touched).
5. **Show.** A small note on the row, with both prices. Only when it happens.
6. **Sure: 90.** `detail/rebalance_lines.csv`, raw prices.

## 15. "When will there be enough to judge?"
2. **Answer.** Fixed dates, not a feeling:
- **After 31 December 2026:** the record is one year long; three months of it recorded, nine worked out.
- **January 2027:** a second practice portfolio starts. It will show another set of rules on the same days. The first one (30 shares, since 2 November) made +4.9% in November, when the Nifty Total Market made +9.4% on the same days.
- **After 30 September 2027:** first full recorded year.
- **After 31 December 2027:** first full year under the rules in force from 30 December 2026.
3. **Normal.** The portfolio moves about 22% up or down in an ordinary year, the market 15%. With swings of that size one year cannot separate skill from luck unless the gap is very large.
4. **Does not tell.** What any of those dates will show.
5. **Show.** A short timeline under the record: worked out, recorded, new rules. Changes monthly.
6. **Sure: 90** on the dates, 60 on the new practice portfolio (no file yet describes it). `facts.md`, `record_practice.json`, `detail/daily_value.csv`.

# Three short lists

**A reader would ask, our data cannot answer**
- Was the list really published before the buying close? Only November carries a fingerprint of the code and prices, taken on 1 December, after the month. A list saved with its time each month would settle this from 30 December on.
- What would the new rules have earned since January? Needs each past month's full ranking.
- What is left after tax and my broker's charges?
- How did it do in a bad year (2008, 2020, late 2024)? The record starts in January 2026.
- What does "all combined" hold in December, and what is its record?

**Tried and dropped**
- Buying five sessions later: +59.6%, better than on time. Chance, not advice.
- Naming one cost at which the lead disappears: for the whole record it is absurdly high, for the recorded part near zero. A table is more honest.
- Counting how many sales the new rule would have avoided as one number: 41 ranks are missing, so only a range.

**Not checked**
- The index closes against a second source.
- The 50-day and 200-day averages of the ranking against its own code; I used my own.
- Sector names: today's labels, not those of the time (the file says so).
- Random lists for the Nifty 1000 and the smaller companies.
