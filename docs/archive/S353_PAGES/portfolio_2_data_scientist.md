# Portfolio page: what the numbers say, and how far to believe them (data scientist)

Finished 29 December 2026. Fifteen items, best first; three short lists at the end. Code in `code/` (eng.py holds the rules).

**To print, use `data/portfolios/facts.md`:** since 29 December it holds the years 2022 to 2026 from the site's own engine (2025: -23% old rule, -21% new, after tax, average of five review days). My yearly figures below (2025: -27%) are a private rebuild at one review day, before tax.

**How I tested.** I rebuilt the ranking from the closes (score weights 10/30/30/20/10 % for 1/3/6/9/12 months, each capped at 3 standard deviations; it matches the ranking file to 0.005 points) and ran the written rules. My months match the published record closely (Jan to Nov 2026: correlation 0.998; +55% to 1 December against the record's +51%). So I can run the *same rules* on other lists, other days and other years. All figures marked "my run" come from that, after the 0.3% cost, with the index members of each date. They are not the site's record.

Costs: the site's daily file takes 0.15% of every rupee bought and 0.15% of every rupee sold, i.e. 0.3% for a purchase and its sale (seen on the day after each switch). My runs use the same.
"Worked out" = January to September 2026, calculated afterwards. "Recorded" = October and November, written down as they happened. December is running.

---

## 1. "Was there a bad year just before this record starts?"

**Answer today.** Yes, and it is the most important thing the page can say. The record starts on 1 January 2026. In my run the same rules lost **27%** in 2025, while the Nifty 500 gained 6%. Their value peaked on 24 September 2024 and fell **40.4%** to 23 March 2026; on the record's first day it already stood 32.5% under that peak. It was back at the old peak only on 11 September 2026. From the end of 2024 to 1 December 2026, bad and good year together: **+13.8%, Nifty 500 +8.4%**. From the September 2024 peak: +4.6% against -0.6%.
Year by year, my run / Nifty 500: 2022 -6 / +2; 2023 +59 / +25; 2024 +19 / +16; 2025 -27 / +6; 2026 to 1 December +55 / +1.
**What is normal.** The exchange's own momentum index fell too (Nifty500 Momentum 50: -31.8% from September 2024 to April 2025; calendar 2025 -7.9%), but less than a third as far over the year. The record's own deepest fall, 13.4% (23 March 2026), is a third of what these rules have done since September 2024.
**Does not tell.** It is my reconstruction, not the site's; the site should rerun it with its own engine before printing it. It is not a forecast of another such fall.
**How to show.** One line chart from 2021, with the record's start marked, the years before it in a lighter tone and labelled "worked out, not recorded"; one sentence above it. Changes once a year.
**Sure: 88.** The 2025 loss holds on every day of the month I tried as the checking day (see 3). Files: adjusted closes 2008 on, membership history, daily_value.csv.

## 2. "Is this skill or luck?" (random lists of 20)

**Answer today.** In 2026 the names were not luck; over five years, the picking has added little beyond the two filters. I drew 2,000 random lists of 20 from the shares that passed both filters in each month, with as many changes a month as the portfolio and the same cost.

| My run, Total Market | Rule | Random lists, middle (5% to 95%) | Lists the rule beat |
|---|---|---|---|
| 2022 | -6% | +6% (-6 to +20) | 7% |
| 2023 | +59% | +50% (+33 to +69) | 79% |
| 2024 | +19% | +29% (+13 to +46) | 17% |
| 2025 | -27% | -12% (-21 to -2) | 0% |
| 2026 to 1 Dec | +55% | +11% (-1 to +28) | 100% |
| All 61 months, a year | 18.8% | 15.6% (10 to 22) | 80% |

The published record itself (+51% to 1 December) also beats all but a handful. But note 2025: the same test "proves" with the same force that the rule was *worse* than chance. A one-year test measures whether the strongest shares were in favour that year, not whether the rule is good.
**What is normal.** Longer test, the same rules on the Nifty 500's members, 2010 to November 2026 (203 months): 19.9% a year against 15.2% for random lists from the filters (12 to 19) and 10.7% for the index; better than 99% of them. In 12 of 17 years the rule was above the middle random list; in 2023, 2024 and 2025 it was below. So the long evidence is real, the recent evidence mixed.
**Does not tell.** The rules were chosen by people who had seen part of this history; that flatters every past figure.
**How to show.** A strip of random results per year with the portfolio's dot on it: five strips side by side. One sentence: "In 2026 it beat nearly every random list; in 2025 nearly every random list beat it." Yearly, or each month for the current strip.
**Sure: 85.** Files: closes, membership, rankings (to check the score).

## 3. "How much of this was seen while it happened?"

**Answer today.** The whole lead was made in the worked-out months.

| | Portfolio | Nifty 500 | Total Market index | Nifty500 Momentum 50 |
|---|---|---|---|---|
| 1 January to 30 September, worked out | +44.4% | -7.7% | -6.8% | -0.1% |
| 30 September to 24 December, recorded or running | +7.0% | +7.2% | +6.6% | +4.7% |

October -4.3% (index -0.8%) and November +8.5% (index +11.4%) were both behind; December to the 24th is +2.6% against -2.4% for the Total Market.
**What is normal.** Trailing the Nifty 500 by 6.5 points or more over two months happened in 7 of 60 two-month spells of my Total Market run (4 of 30 separate ones). So October and November say nothing bad, and nothing good either.
**Does not tell.** Three months cannot show which half is the true one.
**How to show.** Two figures side by side, never one total alone; on the chart a change of tone at 1 October. The second figure changes daily.
**Another portfolio.** Smaller companies: October -5.7%, November -1.9%, against +0.2% and +11.4%. That is 19 points behind in two months, wider than any two-month gap in my runs of the main rule (worst: 14 points in 203 months). Part of it is the yardstick: the Nifty Microcap 250 fell 6.4% from 1 October to 2 November and rose 4.0% to 1 December. Nifty 1000: one recorded month, 1.5 points behind.
**Sure: 97.** Files: record_*.json, daily_value.csv.

## 4. "Did a few shares, or a few months, make it all?"

**Answer today.** Largely, but that is how such a rule always earns.
- **Shares** (92 held in the year to 24 December, +54.5%). Without the best one, STL Tech, whose place I give to the average of the others: 44%. Without the best three (STL Tech, Cupid, Sansera): 32%. Without the best five: 25%. Without the best ten: -3%. Only 45 of the 92 added anything.
- **Months.** From 1 April to 1 September the value rose 55.0% (Total Market index +12.3%). All other months together: about zero (-7.9% before, +8.2% after). Without the best 10 of 243 days: 17%.
- **Trades.** 86 closed: 42% made money, +33.7% on average; the rest lost 10.7%; the middle trade lost 3%.
**What is normal.** Much the same in my run since November 2021 (526 trades: 43% made money, +23% and -10%). Taking away the best five names costs 13 to 31 points in the good and flat years (2023: 59% becomes 33%; 2024: 19% becomes -1%). No lottery ticket of one year, then, but the result always hangs on five to ten names nobody can pick out beforehand.
**Does not tell.** Which of today's 20 will be one of them.
**How to show.** Bars, one per share, from most added to most lost; a sentence: "Without its best five shares: +25% instead of +55%." Monthly.
**Sure: 93.** Leaving out is arithmetic after the fact, not a strategy. Files: rebalance_lines.csv, trades.csv, daily_value.csv.

## 5. "What am I really betting on?"

**Answer today.** On smaller companies that have been rising. Not on one industry for long.
- **Size.** Since April, 65 to 90% of the money has been in shares of the small and micro indices (now 85%); in January it was 40%. They brought 54 of the 56 points gained; large and mid-sized companies brought 2.
- **Momentum.** The daily moves follow the Nifty500 Momentum 50 best (it explains 65% of them; the Total Market index 46%). When the market moves 1%, the portfolio moves about 1%.
- **Industry.** The biggest one changes: financials 40% in January, capital goods 40% from May to July, healthcare 30% in November (21% now). Healthcare brought 21 points, telecom 14 from only two shares (STL Tech, HFCL), capital goods 11.
**What is normal.** The size bet does not explain the result: random lists with the same mix of sizes made 14% to 1 December, with the same industries 16%, with both 22%; the portfolio 51%, above at least 99.9% of all three. But the choice of hunting ground mattered: the same rules allowed to buy only Nifty 500 companies made 25% in 2026, not 55% (my run); in 2025 both lost, 21% and 27%.
**Does not tell.** Whether small companies will be in favour next year.
**How to show.** Two rows of stacked bars by month, size and industry, and one plain sentence. Monthly.
**Sure: 85.** Size is by index membership on each date; industries carry today's labels. Files: rebalance_lines.csv, membership, momentum_and_broad_indices.csv, daily_value.csv.

## 6. "When will this record prove anything?"

**Answer today.** Not for about ten years, if the edge is as large as the long history suggests. In my runs the rule beat the Nifty 500 by about 0.8 points a month, but the gap swings by 4 to 5 points from month to month. Telling such an edge from chance (two standard errors) takes 111 to 138 months. The record has 11, of which 2 were recorded live, and those two were behind.
**What is normal.** The 11 months look better than they are: +3.7 points a month on average, just under the usual line (t = 1.96). But nine of them were worked out afterwards, and item 1 shows what the twelve before were like.
**Does not tell.** It assumes the future gap swings as in the past.
**How to show.** One sentence and a thin progress line: "2 recorded months of roughly 120." Monthly. **From January** the record passes one year: print "one year, of which three months recorded" (after December), not "one-year return" alone.
**Second practice portfolio, from January.** I do not know its rules. If they are close to the first one's: the old and the new selling rule differ by about 1.8 points a month either way, and a true difference of 0.3 would need about 12 years to see. Show it as a second way of doing it, never as a race with a winner after some months.
**Sure: 90.** Files: record_total_market.json, my two runs.

## 7. "What if I had started at another time?"

**Answer today.** To 24 December: from 1 January +54.5%, 1 April +67.8%, 1 June +29.3%, 1 August's list +22.0%, 1 September +8.2%, 1 October +7.4% (Total Market index over the same: -0.6, +13.5, +5.5, -0.7, +1.1, +7.7). Whoever came after the summer has roughly the market.
**What is normal.** Longer stretches, the same rules on the Nifty 500, 2010 on (my run):

| Held for | Lost money | Behind the Nifty 500 | Worst | Separate periods |
|---|---|---|---|---|
| 1 year | 21% of starts | 23% | -30% | 16 |
| 3 years | none | 16% | +5% | 5 |
| 5 years | none | none | +20% | 3 |

On the Total Market since November 2021: one year lost money in 40% of starts, behind in 44% (only 5 separate years).
**Does not tell.** Five and three separate periods are not much: "none" is not "never".
**How to show.** Table of starting months (one row per list, grows monthly), and the small table above as "how long people needed".
**Sure: 85 (starts this year 98).** Files: daily_value.csv; my runs.

## 8. "How deep can it fall, and for how long?"

**Answer today.** In the record: 13.4% at worst (peak to 23 March 2026; Total Market index 14.9%). On 24 December it stood 1.1% under its peak of 18 December.
**What is normal.** Much deeper. The same rules on the Nifty 500 fell more than 13.4% ten separate times in 17 years (my run), at worst 37%; one day in three was spent more than 13.4% under an earlier peak; the last such spell lasted 597 trading days. On the Total Market: 40.4% (item 1).
**Does not tell.** A fall in the past is not the limit of the next. The new selling rule sells later, yet its deepest month-end fall in my runs was smaller, not larger (27% against 34% on the Nifty 500, 32% against 38% on the Total Market).
**How to show.** The "below the peak" line under the value line, with the record's worst and the long history's worst as two marks. Daily.
**Sure: 88.** Files: daily_value.csv, closes, membership.

## 9. "Does it matter on which day of the month the list is made?"

**Answer today.** More than anyone would guess. I ran the same rules ten times, checking 0, 2, 4 ... 18 trading days after the month's end. 2026: from **+37% to +67%**, middle +57%. 2025: from -30% to -4%. Since late 2021: from 17% to 29% a year; the site's own day (month's end, 18.8%) is second from the bottom of the ten. Lists made ten trading days apart share only 12 of 20 names.
**What is normal.** This is pure chance: nothing says one day is better by nature. The spread, about 10 points a year, is as large as most of what the rule earns over the index.
**Does not tell.** That moving the day would help. Picking the best day from this table would be fooling ourselves.
**How to show.** A shaded band around the value line, "the same rules on other days of the month", or one sentence with the range. Redone once a year. This is the most honest error bar the page can carry.
**Sure: 87.** Periods end between 27 November and 23 December 2026. Files: closes, membership.

## 10. "What if I buy late, or miss a month?"

**Answer today.** Late is harmless; not following is not. Buying 1, 3, 5 or 10 trading days after the list gave 19.1, 19.6, 21.2 and 23.3% a year since late 2021 against 18.8% on the next day (my run): no cost of waiting, and the differences are the chance of item 9. Skipping a single check in 2026 changed the year by +5 to -11 points; the dear ones were the lists of 1 April (-10.7) and 4 May (-11.4). Buying January's list and never touching it: about +8% instead of +55%.
**What is normal.** Same finding over 61 months: a few days do not matter, whole months do, and nobody knows beforehand which.
**Does not tell.** Single skipped months are eleven cases of one year. Your own price will differ from the close.
**How to show.** One sentence beside the next list's date: "A few days late has not mattered; a missed list has." Yearly.
**Sure: 80.** Files: closes, membership.

## 11. "Twenty shares: am I spread out?"

**Answer today.** On ordinary days yes, in a market fall no. Over the last 120 sessions two of today's 20 moved together no more than any two shares passing the filters (average correlation 0.13; random lists 0.12 to 0.19). The single shares swing about 38% a year, the 20 together 16%. The closest group is the four drug makers Divi's, Gland, Laurus, Sai Life (0.31), a fifth of the money.
But in March 2026 the average correlation jumped to 0.59 and 16 of the 20 fell; in April one of 20 fell. On the 30 days since January when the market lost over 1%, 80% of the shares fell too.
**What is normal.** So it is with any 20 shares: spreading protects against one company's bad news, not against a bad market.
**Does not tell.** Hidden links (one customer, one policy) do not show in prices until they matter.
**How to show.** Row of dots per month: how many of the 20 rose. Monthly.
**Sure: 90.** Files: holdings_december_2026.csv, rebalance_lines.csv, closes.

## 12. "What do its best and worst months have in common?"

**Answer today.** The worst months are the market's. In my Nifty 500 run (203 months), all 20 of the worst months were months in which the index fell (portfolio -10.4%, index -7.2% on average), and 19 of the 20 best were months in which it rose (+11.4% and +5.4%). The rule is no shelter.
Being *ahead of* the market is another matter: it hardly depends on whether the market rises (correlation -0.1) but on whether small companies beat large ones (+0.53) and strong shares beat weak ones (+0.47). In the 20 months with the largest shortfall, small companies trailed large ones by 5.1 points.
**What is normal.** 2026's two best months show both kinds: April (+18.8%, market +10.5%) and August (+14.8%, market flat).
**Does not tell.** All of this is known only when the month is over; last month's gap says nothing about the next (correlation 0.05).
**How to show.** Dots, one per month: market across, portfolio up, the worst and best named. Monthly.
**Sure: 85.** Small minus large only since 2016 (128 months). Files: closes, membership, momentum_factor_monthly.csv, momentum_and_broad_indices.csv.

## 13. "The selling rule changes on 30 December. What does that do?"

**Answer today.** Shares will be held longer. In my runs the new rule trades about half as much (0.49 of the portfolio's value bought and sold a month against 0.89), holds 3.5 months on average against 2.2, and sells winners later (average gain 30% against 23%). Per year since late 2021: 22.1% against 18.8%; on the Nifty 500 since 2010: 24.0% against 19.9%, better in 13 of 17 years. In 2026, with the lists at month's end, it would have been **worse**: 43% against 55%; on the ten checking days of item 9 it was better in six, worse in four, so 2026 does not decide it. Since late 2021 it was ahead on nine of the ten days. If the list were made on 24 December, the old rule would sell four (Allied Blenders, Shyam Metalics, Sigma, Welspun Living), the new one none.
**What is normal.** The gain is 0.28 points a month, twice its own margin of error on the long run (t = 2.3), not on the Total Market alone (t = 1.0). A rule chosen after looking at the past always looks good in it, so expect less.
**Does not tell.** Trades and the record up to now belong to the old rule: figures on winning trades or holding time must start afresh.
**How to show.** One sentence with the date, and a mark on every chart at 31 December. Trade figures "under the old rule" / "under the new rule" in two columns once the new one has 20 closed trades (at the new pace, some time in the spring).
**Sure: 80.** My reading of the two rules, including the 15% limit and drifting weights for the new one. Files: closes, membership, facts.md.

## 14. "Would two or three of these portfolios spread my risk?"

**Answer today.** Hardly, for the first two. Total Market and Nifty 1000 share 14 of 20 names (70% of the money), and today's two lists moved almost as one over the last 120 sessions (correlation 0.89). Smaller companies share none with the first and five with the second (0.65 and 0.78). The three together hold 41 different companies, not 60.
**What is normal.** The rules are the same and the hunting grounds overlap, so this will stay so.
**Does not tell.** The all-combined portfolio has no December list or record in our files; its October and November lists made -3.6% and +6.6% before costs (Nifty 500, same days: +1.8% and +9.0%).
**How to show.** One sentence at the portfolio switch: "14 of its 20 shares are also in ..." Monthly.
**Sure: 93.** Files: holdings_december_2026.csv, holdings_by_month.json, recent closes.

## 15. "How solid are these numbers themselves?"

**Answer today.** Good to a few points, not to the decimal. On 1 October the worked-out months were recalculated four times (index members of the date, other closing prices, a limit per industry). January to August stood at 38.7%, then 45.2%, and is now 44.2%; single months moved by up to 2.9 points. My independent run gives the same months within 0.3 point for eight of eleven and within 1.2 for the rest, and 18 of December's 20 names: the last places on a list turn on tiny differences.
**Costs.** The value takes 0.15% per rupee bought or sold. Over the year 9.7 times the portfolio's value changed hands. At 0.5% each way the result to 24 December falls from 55% to 50%, at 1% to 43%.
**What is normal.** Every worked-out record has such a history; few show it.
**Does not tell.** Real prices paid, tax on the gains, dividends received (left out on both sides).
**How to show.** Round to whole percents in headlines; a short "how this was worked out" note with the four recalculations. Changes only when it happens again.
**Sure: 92.** Files: record_total_market.json (rebuilds), daily_value.csv, rebalance_lines.csv.

---

## What a reader would ask and our data cannot answer
- What would I keep after tax? (Most trades last under a year; no tax or dividends in any file.)
- What price would I really have got in the small companies, and how much money can follow before the price moves?
- Has anyone made this with real money?
- Were these rules tried and changed before October 2026, and how often? The files show recalculations, not the search that led to the rules. This decides how far items 2, 7 and 13 can be believed.
- Do the shares have something in common that is not in their industry label (one theme, one customer)?

## Ideas that failed
- **"Stay out when few shares pass the filters."** On the Nifty 500 the rule trailed by 1.4 points in the fifth of months with the fewest passing (41 months, t = -2.8). On the Total Market it was ahead in such months (+1.2). It was one of about eight things I tried. Not for the page.
- **"A poor year is followed by a good one"** (2025 then 2026): correlation of one year's lead with the next: -0.15 over 17 years. Nothing.
- **"A good month is followed by a good one":** 0.05. Nothing.
- **"Shares sold go on falling":** 21 sessions after the sale the 52 sold for falling below the 50-day average were 0.8 points behind the market, the 31 that lost their rank 1.0 ahead. Neither differs from chance.
- **"Today's list is unusually crowded":** it is not (item 11).
- **"The December list is a success already"** (+2.6% against -2.4%): 0.7% without its two best shares. Too early.

## What I did not check
- The site's own engine on the years before 2026: my run is a rebuild. It misses nothing in the rules I know of, but the choice of December's last two names differs (I get Indo Count and Indian Hotels where the site has Kotak Bank and Shyam Metalics), and I did not find out why.
- Whether industries were labelled differently at the time; the membership lists before 2026 against a second source; single price adjustments in earlier years beyond looking at the largest moves.
- Companies that left the price file altogether: every member of each month had a price, so I expect no gap, but did not trace each.
- Falls and correlations of the Nifty 1000 and smaller-company portfolios over the years: the first has members only since 30 October 2026, the second none.
- Taxes on trades (they alone may take up much of the 0.15%).
