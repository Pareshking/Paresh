# The Market page: patterns in the data, and what is only noise (market data scientist, 29 December 2026)

Prices to the close of 24 December 2026. "The 500" is the Nifty 500 with its members of each date, not today's. Every pattern was tested in two halves of the history.
Disclosure: while listing headings I saw the titles of the data expert's 15 questions (not the answers or figures). Where my subject is the same, the choice is not fully independent; the figures are.

## 1. The market has gone nowhere for a long time. Is that normal?

- **Today:** the Nifty 500 last made a new high on 26 September 2024 (24,496.90). On 24 December 2026 it was 3.4% below that: 27 months (819 days) without a new high. The deepest point was -18.8% on 28 February 2025. The last two years gave 5.6% in all, the last year -0.8%.
- **Normal:** this is the third longest wait for a new high since June 1999. Only the falls that began in 2000 (58 months) and 2008 (76 months) took longer, and both lost about two thirds. All 13 other falls of 10% or more were made good in 2 to 17 months. A two-year gain is usually 29% (13.5% a year); one-year periods ended lower 25% of the time, two-year periods 21%, three-year 11%, five-year 1.3%.
- **So:** what is different is the length, not the depth: a long flat stretch without a deep fall. We have no earlier case like it since 1999.
- **Does not tell:** what comes next (no earlier case). Prices only, no dividends (they add about 1.2% a year). The Nifty 50 did make a high in between, on 2 January 2026, so the sentence must name the index.
- **Show:** one sentence with a line since 2024, and a small table of the longest waits. The day count changes daily, the finding slowly.
- **Sure:** 95. `indices/nifty500_nifty50_1999_on.csv`

## 2. The index is close to its high. Is the usual company?

- **Today:** the Nifty 500 is 3.0% below its highest close of the past year; the middle company of the 500 is 21.0% below its own. 52% of the 500 are 20% or more down. Over three months the index rose 3.2% and the middle company fell 4.9%; only 31% of companies did better than the index.
- **Normal:** when the index was this near its high, the middle company was usually 10% down. It has been 20% or more down on only 114 of 1,857 such days since 2010, in 6 earlier periods (May 2013, late 2013, mid 2018, spring 2019, one day in 2020, autumn 2022). A 31% share beating the index is lower than on 94% of days since 2010; the usual figure is 45%.
- **What came after:** the index was higher a year later in 4 of the 6 (from -23% to +58%). So it describes the present; it does not warn.
- **Same story in a second figure:** the index is 3.4% above its 200-day average, but only 39% of companies are above theirs. An index above its average with fewer than 40% of companies above theirs is seen on 7% of such days since 2010 (218 of 3,031): mostly 2012-13 and 2018-19, 11 sessions in 2026.
- **Both halves:** the gap (18 points; usual 12) is in the widest 7% of days to June 2018 and the widest 13% since.
- **Show:** two bars side by side (index -3%, middle company -21%), with the usual pair behind them. Moves by about a point a day; the picture lasts for months.
- **Sure:** 92. Long price file, dated members, index file. (The data expert has a title on this too.)

## 3. When the index gets back to its old high, do my shares too?

- **Today:** the Nifty 500 is 3.4% below its high of 26 September 2024. Of the companies in it that day, 34% are at or above their own price of that day; the middle one is 16% lower; 47% are down 20% or more, 14% have halved, 3% have doubled.
- **Normal:** in the seven falls of 10% or more since 2015 that ended, on the day the index was whole again only 26% to 56% of companies were back at their own price, about four in ten as a rule (47, 53, 26, 31, 39, 41, 56%). The middle company was still behind in five of the seven.
- **So:** "the market has recovered" has usually been true of the index and untrue of more than half of the companies in it.
- **Both halves:** 47, 53 and 26% in the three that ended by 2018; 31, 39, 41 and 56% in the four since.
- **Does not tell:** seven periods, all after 2015; each company is measured from the day of the index's high, not from its own high. No dividends.
- **Show:** a row of bars, one per fall: share of companies back at their price on the day the index was. Today's bar updates daily; the past ones never change.
- **Sure:** 93. Long price file, members on the day of each high.

## 4. Small companies are up this year. Why are mine not?

- **Today:** from 24 December 2025 to 24 December 2026 the index of small companies (Nifty Smallcap 250) rose 7.4% while the Nifty 50 fell 3.3%. Yet the middle one of those 250 companies fell 11.1%, and 62% of them fell. Twelve more than doubled; without the best tenth the average small company lost 8.5%.
- **Normal:** in ten years of that index its middle company was always behind it, usually by 10 points; 18 points now is about the widest (2017: 19, 2021: 18). 2026 is the only one of the ten in which the index says "small led" and the middle companies say "big led" (Nifty 50 index -3.3%, its middle company +0.8%).
- **Who leads changes often:** small against big by index: +27, -29, -23, +12, +36, -10, +34, +17, -16, +11 points (2017 to 2026). One year says nothing about the next (link -0.05).
- **Both halves:** the middle company lagged in all five years to 2021 and all five since.
- **Does not tell:** ten years only. Companies are those in the list at each start; the index also changed members in the year. No dividends.
- **Show:** two pairs of bars, small and big: the index beside its middle company. Moves weekly. Never write "small companies are up" from the index alone.
- **Sure:** 90. Both index files, long price file, dated members of each list.

## 5. My share has fallen a lot. Do such shares come back?

- **Today:** 52% of the 500 are 20% or more below their highest close of the past year; 27% are 30% or more below; 3% have halved; none is down 70%.
- **Normal (since 2010, members of each month):** the deeper the fall, the rarer the return to that old high.

| Fall from the year's high | Back within 1 year | Within 3 years | Within 5 years | 3 years, to 2016 | 3 years, since 2017 |
|---|---|---|---|---|---|
| 10-20% | 62% | 83% | 88% | 82% | 84% |
| 20-30% | 40% | 72% | 80% | 70% | 73% |
| 30-50% | 24% | 57% | 68% | 53% | 61% |
| 50-70% | 14% | 37% | 49% | 29% | 49% |
| over 70% | 2% | 11% | 19% | 6% | 16% |

- **Both halves:** same order in both; the level is kinder in the second, which was mostly one long rise.
- **Does not tell:** "back" means it touched the old high once. Monthly readings of the same share overlap: the deepest row rests on 227 companies, the next on 623. A company that stopped trading counts as not back.
- **Show:** the table, or five bars; today's mix of falls beside it. The odds hardly change from month to month, the mix changes daily.
- **Sure:** 92. Long price file, dated members.

## 6. How do falls and recoveries usually run?

- **Normal since June 1999 (Nifty 500, from one all-time high to the next):** 29 falls of 5% or more, 16 of 10% or more, 5 of 20% or more, 4 of 30% or more. So about one 5% fall a year, a 10% one every 20 months, and one 10% fall in three grew to 20%.
- **Speed:** a usual 10% fall took 2 months to its low and 5 months back; the way back was the longer one in 10 of 15. In 11 of 15, half or more of the loss was made good within three months of the low (a low is known only afterwards).
- **On the day a fall reached 10%:** the low was usually 5% further down, but more than 20% further in 4 of 16. A year after that day the index was higher in 13 of 16, by 9% as the middle case: no better than after any other day (about 11%).
- **Today's fall:** began 26 September 2024, passed 10% on 13 November 2024, lowest -18.8% on 28 February 2025; two thirds was regained in three months, and the last 3.4% is still missing 22 months after the low.
- **Both halves:** very even: 14 and 15 falls of 5%, 8 and 8 of 10%, 3 and 2 of 20% (to 2012, since 2013). The three cases that were lower a year on are all from 1999-2008.
- **Does not tell:** 16 cases; the two great falls of 2000 and 2008 do not fit "usual". New falls inside an unfinished one are not counted.
- **Show:** one bar per fall, depth down and length across, today's marked. The past never changes.
- **Sure:** 93. `indices/nifty500_nifty50_1999_on.csv`

## 7. If I had bought any company at random, how would I have done?

- **Answer:** worse than the index, most likely. Of the 500 companies of January 2010, 39% have beaten the index since; 27% are below their price of then and 20% have lost more than half. The middle one gained 245%, the index 442%. The best tenth (50 companies) made 63% of the whole gain; because of them the plain average of all 500 (+843%) is above the index.
- **Normal over five years (seven starts, 2010 to 2021):** between 29% and 55% beat the index, more than half only once (start of 2020). 8% to 45% ended lower. The best tenth made 41% to 81% of all the gain.
- **Most recent three years:** 40% beat the index (+24%); the middle company gained 4%, and without the best tenth the average gain is 4% too.
- **Both halves:** the same in starts to 2016 and after, except 2020.
- **Does not tell:** the windows overlap a little; no dividends; a company bought out counts at its last price. It is not proof that nobody can choose well.
- **Show:** one row of 100 dots (39 above the index, 27 below their price), or a table by start year. Changes slowly: monthly is enough.
- **Sure:** 93. Long price file, dated members.

## 8. Will it be rough or calm next month?

- **Answer:** this is the one thing recent prices do say something about. Rough months follow rough months, calm follow calm (link 0.63 since 1999; 0.59 to 2012, 0.48 since). A good month says nothing about the next (0.03).
- **Today:** December has been calm: the usual daily move was 0.44%, against 0.70% since 2013; only 6% of months since 1999 were calmer (December is not over). The last one-day fall of 2% or more was on 8 October, 53 sessions ago; 2026 has had 8 of them (5 is usual since 2010). India VIX, the exchange's gauge of the swings traders expect, is 12.7; it was lower on only 15% of days since 2010 (usual 16.2).
- **Normal since 2013:** after the calmest quarter of months, the next month had a day of -2% or worse 12% of the time; after the roughest quarter, 45%. But the average gain of the next month was no better after calm.
- **Best and worst days live together:** 14 of the 20 best days since 1999 came within 30 days of one of the 20 worst (14 of 20 to 2012, 15 of 20 since, each counted on its own).
- **Does not tell:** direction, or the start of a fall. All eight falls of 10% or more since 2015 began when the past month was among the calmest fifth. Calm is not safety, but far more calm months passed without such a fall than with one.
- **India VIX overstates:** it was above the swings that followed on 78% of days (82% and 74% in the halves), by about 3.4 points.
- **Show:** one sentence ("calm: the usual day this month moved 0.44%") with a line of monthly roughness since 1999. Weekly.
- **Sure:** 90. Index file since 1999, `extra/india_vix_daily.csv`

## 9. How wide is the gap between the best and the worst?

- **Today:** over the past year the best fifth of the 500 gained 57% on average and the worst fifth lost 38%, while the index lost 0.8%. A gap of 95 points.
- **Normal:** 104 points; between 92 and 128 half of the time; never under 64 (30 September 2025), at most 278 (April 2021) since 2011. Even over a single month the gap is 26 points (now 25) and has never been under 16.
- **So:** a flat index hides a wide spread, always. The spread of now is a little narrower than usual; 2025 (79) and 2026 (88) are among the three narrowest years since 2011.
- **Both halves:** 105 and 103.
- **Does not tell:** who will be in the best fifth (see item 13).
- **Show:** a strip with the best fifth, the middle and the worst fifth, the index marked. Weekly is enough.
- **Sure:** 93. Long price file, members at the start of each year.

## 10. Do all shares move together, or does the choice matter?

- **Today:** they move unusually apart. Over the last 21 sessions the average link between two of the 500 was 0.08 (0 = no link, 1 = the same move); the usual figure is 0.19. It was lower on only 7% of days since 2010. Over three months it is 0.19, which is normal.
- **Normal:** they move apart in calm and together in falls. After a month in which the index lost 5% or more the link is 0.26 to 0.30; after a gain of 5% or more it is 0.15. On the 112 days since 2010 when the index fell 2% or more, nine in ten companies fell with it, and never fewer than 65%.
- **So:** owning many shares spreads the risk of one company, not the risk of a market fall.
- **What came after:** nothing usable. After the 24 earlier times the link was this low, the index did about the same as after any other day.
- **Both halves:** 0.18 and 0.19 in usual months, 0.26 and 0.30 in falls; nine in ten on bad days in both.
- **Show:** the sentence "On the market's bad days, nine in ten companies fall" is fixed; the link itself is a thin line, weekly. It does not last: a quarter later it is unrelated to today's figure.
- **Sure:** 90. Long price file, dated members.

## 11. Which well-known market signals fail in our data?

The Nifty 500's average gain in the next month when the signal was on / when it was off. A signal passes only if it points the same way in both halves.

| Signal | First half | Second half | Verdict |
|---|---|---|---|
| Index above its 200-day average | +1.9 / -0.1 | +1.0 / +1.7 | fails: turned round after 2012 |
| 50-day average above the 200-day ("golden cross") | +1.4 / +0.7 | +0.7 / +2.4 | fails: turned round |
| "Sell in May": Nov-Apr / May-Oct months | +1.8 / +1.2 | +0.9 / +1.4 | fails: turned round |
| December is strong (up in) | +5.5 (79% of years) | +1.4 (62%) | fails: now an ordinary month |
| After a day of -2% or worse, the next day | -0.3 / +0.1 | +0.3 / +0.1 | fails: turned round |
| Heavy foreign buying (top quarter) | +3.9 / +0.6 | +0.1 / +1.4 | fails: turned round |
| India VIX very low (bottom quarter) | +1.7 / +0.8 | +0.8 / +1.2 | fails: neither warning nor promise |
| Index far ahead of the middle company | +1.5 / +0.8 | +0.5 / +1.3 | fails |
| India VIX high (top quarter) | +1.8 / +0.7 | +3.0 / +0.5 | same way twice, not proven: 11 separate periods, higher a year on in 8 of 10 |
| Few companies above their 200-day average (bottom quarter, about 39% or less; today 39.2%) | +2.3 / +0.5 | +1.8 / +0.8 | same way twice by months, but by its 8 finished periods the next year gained 6% against 8% on any day: no signal |

- **What the 200-day average does tell:** roughness. The next month was calmer above it in both halves (yearly swing 17% against 22% to 2012; 12% against 15% since).
- **Foreign buying moves with the market, not before it:** link with the same month 0.56, with the next month 0.05 (132 months).
- **Halves:** 1999-2012 and 2013-2026; for VIX, share above average and index against middle company, 2010 to mid 2018 and after; for foreign buying, 2016 to mid 2021 and after.
- **Does not tell:** prices only, no costs. With 100 to 300 months a real but small effect can hide; "fails" means we cannot show it, not that it is impossible.
- **Show:** a short list, "What does not work here", one line each; and a rule for the page: none of these may stand beside a reading as a promise. Yearly.
- **Sure:** 87. Index file since 1999, breadth, foreign flow and VIX files.

## 12. Which figures are worth looking at every day, and which are noise?

How well a figure today foretells itself later (1 = fully, 0 = not at all), since 2010 (foreign buying since 2016):

| Figure | Next day | A week | A month | A quarter |
|---|---|---|---|---|
| Index's move of the day | 0.10 | 0 | 0 | 0 |
| Share of companies up on the day | 0.16 | 0 | 0 | 0 |
| Foreign buying of the day | 0.46 | 0.24 | 0.07 | 0.06 |
| Foreign buying, 21 sessions together | 0.99 | 0.89 | 0.26 | 0.12 |
| Gain of the past month | 0.95 | 0.74 | 0 | 0.05 |
| Share of companies above their 50-day average | 0.97 | 0.83 | 0.42 | 0.11 |
| Share of companies above their 200-day average | 0.99 | 0.96 | 0.82 | 0.55 |
| How far the middle company is below its high | 0.99 | 0.96 | 0.84 | 0.59 |
| India VIX | 0.98 | 0.92 | 0.74 | 0.50 |

- **So:** one day's rises and falls are gone the next day; a line "75% of companies fell on 24 December" is news, not information. The share above the 200-day average, the middle company's distance and the VIX are the slow ones: they can carry the page, and need comparing with last month, not with yesterday.
- **Does not tell:** part of the slow figures' memory is built in, because they average many past days. A figure that lasts is not a figure that foretells prices.
- **Both halves:** the order is the same (month column 0.80 and 0.82 for the 200-day share; 0 and 0 for the day's rises).
- **Show:** not a chart: a rule for the page. Day figures small and grey, slow figures large with "a month ago" beside them.
- **Sure:** 90. All files above.

## 13. Do last year's winners go on winning? Do wild shares stay wild?

- **Answer:** wildness lasts, winning hardly does. Sort the 500 each December. A company's place by how much its price swings is nearly the same a year later (rank link 0.73; 0.63 to 0.78 in every one of 16 years). Of the top fifth by gain, 25% are in the top fifth again a year later; chance alone gives 20%.
- **Small edge, real:** the middle winner did better than the middle loser in 13 of 16 years (6 of 8 to 2018, 7 of 8 since), by about 14 points to 2018 and 17 since. But it beat the index in only 8 of 16.
- **Calm against wild:** in a usual year the middle calm company fell 21-22% at worst, the middle wild one 42% to 2018 and 36% since (calm fell less in all 16 years) and the calm ones also gained more in 12 of 16.
- **This year (to 24 December):** winners of 2025 -9%, losers -16%, calmest -9%, wildest -15% (middle company of each).
- **Does not tell:** 16 yearly tests; no costs, no dividends; not a rule for buying.
- **Show:** two small pairs of bars. Once a year, or a slow monthly figure.
- **Sure:** 88. Long price file, dated members.

## 14. Which businesses are doing well, and does it last?

- **Today:** over the past year the middle company rose in only 2 of 17 sectors: healthcare (+22%) and services (+2%). Construction (-28%), information technology (-26%) and construction materials (-25%) fell most.
- **Normal:** best and worst sector are always far apart: 38 to 114 points, usually about 65; now 50.
- **Does it last?** Barely. Of a year's three best sectors, 0.6 on average are in the top three the next year (chance: 0.5). No year since 2011 kept more than one. The worst three did below average again in 9 of 16 years.
- **Both halves:** link from year to year 0.12 to 2018, 0.28 since: weak, and in 5 of 16 years negative.
- **Does not tell:** today's sector labels are used for the past, and a quarter of the 2010 companies have none; small sectors (under 8 companies) are left out.
- **Show:** a sorted row of 17 bars. Weekly; add one line: "last year's best sectors were rarely this year's best".
- **Sure:** 80. Long price file, dated members, `lists/classification.csv`

## A reader would ask; our data cannot answer

- Why the middle company lags: whether it is profits, price paid for them, or who is selling. Our files show that it lags, not why.
- Whether today's flat stretch is like the 1990s: index levels start in June 1999.
- How shares move within the day, or overnight: no opening prices.
- Whether shares move with interest rates, the rupee, oil or world markets: none held.
- What real people earned: only prices of companies, not when people bought or sold.
- Returns with dividends, for any item here.

## Tried, and failed or too weak

- **Shares moving apart as a sign:** after 24 earlier times of a very low link, the next quarter and year were ordinary.
- **Index near its high with most companies far below, as a warning:** six earlier periods, higher a year on in 4. No signal.
- **"Buy when others fear":** few companies above their average, 8 finished periods, next year 6% against 8% on any day. High VIX looks better (8 of 10 higher a year on) but is not proven.
- **Last year's best sectors, and small against big, as a guide to next year:** no link.
- **The spread of moves on one day:** on 24 December it was among the narrowest 2% of days. It is gone the next day: do not show it.
- **Weekday effects:** nothing that holds in both halves is larger than 0.1% a day.
- **"Middle company of the 450 against the Nifty 50" as the test of small against big:** gives the opposite answer from the size indices in 2026. Use both or neither (item 4).

## Not checked

- Any figure against a source outside our files; India VIX and index levels before 2012 rest on one file.
- Companies that stopped trading keep their last price here; what holders got in the end is not known. The deepest falls may therefore look a little better than they were.
- The two halves are not the only fair cut; other cuts were not tried.
- Costs and taxes, everywhere.
- Prices from 1997 to 2007 by company: no dated member list, so they were not used.
- December 2026 is not finished: its calmness may change in the last sessions.

## Compared with the data expert's list, after mine was finished

- **Agree, computed separately:** 27 months without a new high (third longest); index 3.0% and middle company 21% below the year's high; one-year result -0.8% against -9.1%; 25% of years down; link between shares 0.19 over three months; India VIX too high about 78-80% of the time.
- **Differ by definition, not by fault:** "index near its high, companies far below": 7 periods and 5 of 6 higher a year on there, 6 and 4 of 6 here (near = within 5% there, within 3.5% here). Pick one before printing. Companies that stopped trading are left out there and kept at their last price here (five years: +46.7% and +46%).
- **New here:** what happens to companies when the index has recovered (3), the size index against its own companies (4), the odds of coming back from a fall (5), what lasts and what is noise (12, 13), the list of failed signals (11), the one-month link at 0.08 (10).
- **Suggestion:** use his 1, 4 and 15 or mine 2, 1 and 10, not both; the facts are the same.

# Round two: questions the Dashboard raises (added 29 December 2026)

## 15. The index is near its record and most shares are not. How does that end: do the shares catch up?

- **Answer:** hardly ever. Take the days when the index was within 5% of its year's high and the middle company was 17.5 points or more further down than the index. Six such spells since 2010 have ended (Mar 2013, July 2018, Mar 2019, Nov 2020, Aug 2022, Dec 2025); one is open now, since 20 November 2026 (18.0 points on 24 December).
- **How the six ended (gap back to its usual 12 points):** the middle company had done better than the index in one (Nov 2020: +11.1% against +9.8% in 23 days). In the other five it had done worse, and in four it stood below its price at the start. On the way the index fell 8 to 14% in four of the six. It took from 23 days to 18 months.
- **The trap:** the gap can close with nobody recovering, because a high older than a year drops out of the sum. From July 2018 to January 2020 it closed while the middle company lost 14% and the index gained 6%. So "the middle share is now only 15% below its high" must never be written as a recovery without its price change beside it.
- **Tested:** with 16 points instead of 17.5, seven ended and the companies caught up in two (Sept 2012, Nov 2020): one in each half. Too few cases to call either half proven.
- **Does not tell:** six cases, and two of them (July 2018, Mar 2019) ended on the same day, so five. No dividends. Not a warning about the index: see "Tried".
- **Show:** one sentence and six short pairs of bars (index, middle company, from start to end). The gap itself exists for every day since 2010, so its line can be touched.
- **Sure:** 85. Long price file, dated members, `nifty500_nifty50_1999_on`.

## 16. The index is flat over a year and my share is down 25%. Is it me?

- **Answer:** no, that is ordinary. Over the past year (index -0.8%) 30 of 100 companies lost 20% or more, 16 lost 30% or more and 21 gained 20% or more. The middle half ran from -22% to +15%; the worst tenth lost 35% or more, the best tenth gained 43% or more.
- **Normal in a flat year (index between -5% and +5%):** 31, 20 and 20 of 100; the middle half from -25% to +14%. This year is a usual flat year.
- **Both halves:** 34, 23 and 19 to mid 2018; 30, 17 and 20 since.
- **Does not tell:** 53 monthly readings that overlap, from 13 calendar years. No dividends. Not whether a share is worth keeping.
- **Show:** the reader types or slides his share's change over the year; the page answers, for -25%, "21 in 100 did worse". Can be computed for every day since 2011. Needs no list of his shares.
- **Sure:** 90. Long price file, dated members.

## 17. Large companies did the lifting. Is a lead like that usual, and does it last?

- **Today:** since 1 October (57 sessions) the 50 largest are 11.1 points ahead of the 250 small companies (+12.7% against +1.6%) and 17.7 ahead of the 250 micro companies.
- **Normal:** a lead over the small ones was as wide on only 4% of such stretches since April 2016 (both halves the same). Over the micro ones it is about the widest since May 2021, when our file starts; usually those are 2 points ahead.
- **What came after (lead first above 12 points: June 2018, Apr 2020, Oct 2021, Feb 2025):** three months later the small ones had won back 6 to 9 points in three of the four; in 2018 they lost another 11, and 23 over the year. A year later: two each way. Four cases: no signal.
- **Does not tell:** ten years, one deep fall. Index levels, so they lean on the winners (item 4). No dividends.
- **Show:** one line, large divided by small, daily since April 2016, the four earlier peaks marked. Touch gives the date and the lead.
- **Sure:** 88. Both index files.
