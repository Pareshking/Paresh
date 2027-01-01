# The Portfolio page: 15 questions, from the strategist

Main case: the portfolio picked from the Total Market. Closes to 24 December 2026. All returns are prices only (no dividends on any side); the portfolio is after cost (0.3% for a purchase and its later sale together) unless a line says "before cost". **Corrected 29 December:** my replays first charged that cost twice; every replay figure below is redone at 0.15% each way.
Notes and all outputs: `working_notes.md` here. Scripts `s1` to `s16`, `eng.py`, `replay.py`.

**Two kinds of figure are used, never mixed in one number:**
- **Record**: the site's own files. January to September 2026 worked out afterwards, October and November as they happened, December running.
- **Replay**: my own rebuild of the ranking and the rules from the price file and the dated index lists (score: 1, 3, 6, 9, 12 months at 10, 30, 30, 20, 10%). It matches the ranking file of 24 December (correlation 0.999), 18 of the 20 names bought on 1 December, and the 2026 record (+54% against +51%, 1 January to 1 December). It lets us look before 2026. It is not the site's record and must be labelled so.

---

## 1. "The record starts in January 2026. What happened just before?"
- **Answer.** The year before was one of the worst for this method. Replay, calendar 2025: old rule **-26%**, new rule -22 to -25% (by weighting), Nifty 500 +6%; behind in 9 of 12 months. Over 2025 and 2026 together (to 1 December): +6 to +16% by rule and weighting (Nifty 500 +8%). So the +50% of 2026 comes straight after a deep hole.
- **Normal.** NSE's own momentum indices also fell in 2025 (Nifty500 Momentum 50 -7.9%, Smallcap 250 Momentum Quality 100 -12.2%), but much less. Of random lists of 20 from the stocks passing the filters in 2025, practically all did better (middle -5%).
- **Does not tell.** Whether 2027 looks like 2025 or 2026.
- **Show.** One sentence beside the record's headline, then yearly bars 2022 to 2026 against the index, worked-out years in a lighter tone. Changes once a year.
- **Sure: 80.** Prices, membership history, replay (`s6`, `s7`, `s11`). The site's own engine should be run for 2022 to 2025 before anything is printed.

## 2. "What will be sold and bought at the next check?"
- **Answer (24 December closes, three sessions before the 30 December list).** Under the new rule: **nothing is sold, so nothing is bought**. All 20 stand within the first 58 of the 210 stocks that pass (the line is 90), each would have to fall 14% or more to touch its 200-day average (either kind of average), none is more than 16.3% below its one-year high (line 20%).
  Under the old rule four would go: Sigma Advanced and Shyam Metalics (just below their 50-day average), Welspun Living (45th; line 40), Allied Blenders (51st).
- **Nearest the exit.** A fall of 4.5% sells Sigma Advanced, 7.2% sells Cupid, 11.6% Shyam Metalics, 12.4% Welspun Living (at their present highs). First in the queue for an empty seat: Navin Fluorine, Glenmark, Akums, Force Motors, Rubicon.
- **Normal.** The record sold 4 to 14 at each of 11 checks, about 8. In the replay the new rule sells about 5 a month; a check with no sale came in 5 of 190 months (Nifty 500 list) and never in 58 (Total Market).
- **Does not tell.** Three more sessions can change it; the list is fixed only at the 30 December close.
- **Show.** Table of the 20 with one bar each: room left before the nearest selling line, shortest first. Daily.
- **Sure: 90** on today's standing. Ranking file, long prices (`s3_check`).

## 3. "What am I really holding, compared with the market?"
- **Answer (24 December).** Almost nothing the index holds: 96% of the money sits differently from the Total Market.

| | Portfolio | Total Market | Stocks passing the filters (count) |
|---|---|---|---|
| Healthcare | 22.7% | 8.1% | 21% |
| Autos and parts | 16.0 | 7.3 | 12 |
| Capital goods | 13.1 | 7.0 | 16 |
| Textiles | 10.1 | 0.4 | 4 |
| Consumer goods (FMCG) | 9.7 | 5.3 | 4 |
| Financials | 9.3 | 30.5 | 13 |
| IT, oil, metals, telecom, power, construction, durables, realty and the like | 0 | about 32 | about 12 |
| Small and micro companies (NSE lists, 1 December) | 85 | 15 | |

- **Normal.** The healthcare tilt is where strength is now (21% of all passing stocks), not a choice. The small-company tilt is normal for it since April.
- **Does not tell.** Industry labels hide things: Shyam Metalics makes steel but counts as capital goods.
- **Show.** Paired bars, portfolio against index, sorted by the gap; one line for size. After each check; drifts little between.
- **Sure: 90.** Index weights are my estimate (market value less promoters' share; 4 of 750 without a promoter figure). `s1`, `s12`.

## 4. "When does it do well, and when does it fall behind? Which is it now?"
- **Answer.** Replay on the Nifty 500, new rule, 191 separate months since December 2010: ahead by 0.9 points in an average month, in 57% of months.

| State when the list is made | Months | Average lead | Months ahead |
|---|---|---|---|
| Under 40% of stocks above their 200-day average | 53 | -0.3 | 42% |
| 40 to 60% | 65 | +1.0 | 60% |
| Over 60% | 73 | +1.8 | 66% |
| **The month itself:** index up over 3% | 65 | about 0 | 52% |
| index down over 3% | 35 | -0.1 | 49% |
| in between | 91 | +1.6 to +2.4 | 58 to 71% |

  It earns its lead in ordinary months of a broad market, lags sharp rebounds, and gives no shelter in sharp falls. **Now: 39% of the Nifty 500 above the 200-day average, just inside the weak group.**
- **Normal.** The 2026 record fits only partly: behind in July (-4.2), October (-3.5), November (-2.9, a month the index rose 11%).
- **Does not tell.** The weak state came in only 18 separate spells (ahead in 7), and in 2026 it once came just before a strong run. A tendency, not a signal; no switch was tested.
- **Show.** The small table, today's row marked. Monthly.
- **Sure: 70** (difference between weak and broad market about 2 points a month). `s9`, `s16`, breadth file.

## 5. "Has it beaten the right thing?"
- **Answer.** Depends on the part of the record and the yardstick (all from the last close of the period before):

| | Portfolio | Nifty 500 | Total Market | Momentum 50 | Smallcap 250 | Microcap 250 |
|---|---|---|---|---|---|---|
| Worked out afterwards, 31 Dec-30 Sep | **+44.4%** | -7.5 | -6.6 | +0.4 | +6.7 | +16.4 |
| As it happened, 30 Sep-24 Dec | **+7.0%** | +7.2 | +6.6 | +4.7 | +0.4 | -6.2 |
| Both together | +54.5% | -0.9 | -0.5 | +5.1 | +7.1 | +9.2 |

  **As it happened, it has only kept pace with the broad market**, though it beat the kind of shares it holds. Its best lead over the Total Market was on 12 October; it lost 12% of it by 25 November and is 4.4% short now.
- **Normal.** The Nifty 500 moves least like it (44% of its daily swings); Total Market Momentum Quality 50 (68%), Momentum 50 (65%) and Smallcap 250 (59%) move more like it. Fair set: Total Market for "was it worth it", Momentum 50 for "was the rule better than a bought index", its own size mix for "was it only small companies" (+5.8% since 1 January).
- **Does not tell.** Three months cannot show skill in either direction.
- **Show.** Two-row table, worked-out and as-it-happened never joined without saying so; line chart with a visible break at 30 September. Daily.
- **Sure: 95** on figures. `daily_value.csv` agrees with the record in every month (`s13`).

## 6. "Could this be luck?"
- **Answer.** Not by the measure of 2026, and not proof either. 4,000 random lists of 20, drawn each month from the stocks that passed the same filters, same dates, before cost: middle +10.8%, best twentieth above +25.7%, the portfolio **+57.0%**: none reached it. For 1 October to 24 December alone: +7.9% against +1.6%, better than 96% of them. Holding each stock's equal in size and industry gives +12.5%.
- **Normal.** Year by year (replay, new rule): on the Nifty 500 above the middle random list in 13 of 16 years; on the Total Market in only 2 of 5 (2023 and 2026), and at the very bottom in 2025.
- **Does not tell.** We do not know whether the rules were chosen with 2026 already in view; if so this test flatters them.
- **Show.** One strip of dots: the random lists, the portfolio marked, one strip per year. Yearly, 2026 monthly.
- **Sure: 80.** `s11`, `s15`.

## 7. "Is it twenty shares, or just a few winners?"
- **Answer.** A few. 92 different shares were held in 2026. Of +57 points before cost, five made 60%: Sterlite Technologies 10.6, Cupid 8.5, Sansera 6.0, Ather 4.7, Laurus Labs 4.7. 45 of the 92 added anything. Had the average share stood in place of the best one: +45%; the best three: +30%; five: +22%; **ten: +4%**.
- **Normal.** 42% of the 86 closed trades gained; average gain +34%, average loss -11%. The method lives on few large winners, so missing one trade changes a follower's result a lot.
- **Does not tell.** Which of today's 20 will be next.
- **Show.** Bars of points added, best and worst five, and "all others". Monthly.
- **Sure: 90.** `trades.csv` with prices (`s14`). Random lists also lean on few shares; I did not measure how much.

## 8. "How long could I be behind, and by how much?"
- **Answer.** Years. Replay, new rule, below its own best lead over the Nifty 500: on the Total Market list **31 months** (February 2024 to September 2026) and 18 months before that; on the Nifty 500 list 25 months (2018 to 2020), and 29 months from July 2024, still running on 1 December. Worst 12 months: 27 to 29 points behind. Ahead in 13 of 16 calendar years; in 77% of 12-month spans on the Nifty 500 list, 54% on the Total Market list.
- **Normal.** This is the price of the method; the index itself fell 32% in the same 16 years, the portfolio 31% (month-end figures; daily ones are deeper).
- **Does not tell.** Spans overlap: 16 years hold only three or four truly separate stretches behind.
- **Show.** One line: portfolio divided by index since 2011, the stretches behind shaded, the live part marked. Monthly.
- **Sure: 75.** `s6`, `s16`.

## 9. "The selling rule changes on 30 December. What did the old one do, what will the new one change?"
- **Answer.** Old rule, 2026: 86 sales in 11 checks, 52 of them for closing below the 50-day average, middle holding time 58 days. **54 of the 86 would have been kept that day by the new rule.** In the next month the sold shares made +0.5% on average, their replacements +2.5%, the average share +0.9%; but replacements won in only 5 of 11 months. Sold too early: Laurus Labs and Ather on 1 February (up 213% and 245% since; both bought again later). Sold in time: RR Kabel (-38% since 1 October).
- **The change (replay).** Fewer sales (about 64 a year for 106), middle holding time 91 days for 59. Yearly growth on the Total Market list 2022 to November 2026: 19 to 20% for 15 to 16%, index 10%. On the Nifty 500 list since December 2010: 22 to 24% for 19.5%, index 10.5%. **But in 2026 the old rule did better: +54% against +41%** (weights reset to 5%; both higher with drifting weights), and the new rule won in only 10 of 16 years.
- **Does not tell.** The gain over 16 years is not beyond chance (about 1.3 standard errors). A change of rule also starts a new record: results from January belong to a different portfolio.
- **Show.** Two short columns "sells when" old and new, and a mark on every chart at 31 December. Once.
- **Sure: 85** on 2026, 70 on the long comparison. `s5`, `s6`, `s14`.

## 10. "Am I paying too much for these companies?"
- **Answer.** They are dear. The portfolio is priced at **64 times** a year's profit; the Total Market at 22. Middle holding 88, middle company of the index 31.5. In twelve months the middle holding's price rose 102%, its yearly profit 35%: so more than half of the rise is a higher price for the same rupee of profit.
  Dearest: Cupid 322, Sai Life 127, Laurus Labs 118. Cheapest: Kotak Bank 24, Shyam Metalics 26, PVR Inox 26. Ather made a loss over the year.
- **Normal.** Nifty500 Momentum 50 stands at 27.8, so this goes far beyond what a momentum index carries. A price-ranked list is expected to be dearer than the index.
- **Does not tell.** Whether the price is wrong: the rule never looks at profit. How dear its earlier lists were is not known (not computed).
- **Show.** Sentence plus a row of dots, 20 holdings with the index marked. Daily price, quarterly profit.
- **Sure: 85.** Results to September 2026, earnings per share adjusted for later splits; my index figure of 22.4 agrees with the exchange's 22.2 (`s10`).

## 11. "Are the companies themselves doing well?"
- **Answer.** Yes, better than most. September quarter against a year earlier, middle holding: profit **+58%** (index middle company +20%), sales +33% (+20%). Profit rose at 17 of 20 (73% in the index). Four quarters: profit +35% against +18%; random lists of 20 give 5 to 34%. Weak spots: Greaves Cotton made a loss of Rs 30 crore in the group as a whole (a small profit, Rs 0.21 a share, for its own shareholders), Anand Rathi and Shreeji Shipping earned less, Allied Blenders' yearly profit is down 15%.
- **Next.** December results come mid-January to mid-February. Only Kotak Mahindra Bank has a date so far (23 January); the check of 28 January falls in the middle of the season.
- **Does not tell.** The rule does not use results, and the growth is already in the price (item 10).
- **Show.** Table column per holding: profit up or down, next results date. Quarterly, dates daily.
- **Sure: 85.** Several percentages rest on tiny bases (Welspun Living, Sigma): use the middle company only. Results are held for 14 of 20 in the Nifty 1000 portfolio and **none** of the smaller one.

## 12. "Does its character change, or do I know what I get?"
- **Answer.** It changed completely within the year. Financials 40% on 1 January, 0% on 1 April; healthcare 5 then 30%; capital goods 40% from May to July (the rule's limit), 14% now. Large and mid-sized companies 65% on 1 January, 10% on 2 November, 15% on 1 December. Since April at least half the money has been in other industries than the index.
- **Normal.** It follows strength with a delay of months. In January it was lenders (Shriram Finance, Federal Bank, Canara Bank) and metals (Hindalco, Vedanta, National Aluminium); in June makers of electrical equipment (Thermax, TD Power, GVT&D) and telecom suppliers.
- **Does not tell.** The industry's share of the result: equal-weighted industries alone gave +9.6% of the +57%.
- **Show.** Stacked monthly columns, five largest industries and "others", index as the last column. Monthly.
- **Sure: 95.** `industry_and_size_weights.csv`, `s12`.

## 13. "What happens to it when the market falls?"
- **Answer.** It falls about as much. Deepest fall in the 2026 record: **-13.4%** (29 January to 23 March, regained 22 April); Total Market -14.9%, Momentum 50 -14.1%. On the 15 days the market lost over 1.5% it lost more: -2.6% against -2.1% on average. In 20 months since 2010 when the Nifty 500 lost over 5%: -8.4% against -8.1% (replay).
- **Normal.** It swings more than the market (22% a year against 15%), and in the replay it once fell 32% while the Nifty 500's own deepest fall was 18% (Total Market list, 2022 to 2026). March 2026 is a mild case, not the worst one.
- **Does not tell.** The rule holds no cash and acts only once a month, so a fast fall is taken in full.
- **Show.** "Below its best value" line, portfolio and market; the longer-run worst beside it in words. Daily.
- **Sure: 90** for 2026, 70 for before. `s13`, `s15`, `s16`.

## 14. "There are three portfolios. Are they three different bets?"
- **Answer.** Two. The Nifty 1000 one shares **14 of 20** shares with this one; the smaller-companies one shares none with this one and 5 with the Nifty 1000.
  Since their start, to 24 December: Nifty 1000 +7.1% from 2 November (Nifty 500 +6.4, Momentum 50 +6.2; this portfolio over the same days +12.0). Smaller companies **-7.9%** from 1 October (Nifty 500 +8.3, but Microcap 250 -5.0): poor against either yardstick, and much poorer against the wrong one.
- **Normal.** For the smaller one use the Microcap 250; the Nifty 500 in its record is not its market. Its shares trade a middle Rs 20 crore a day (13 of 20 with figures), against Rs 83 crore here.
- **Does not tell.** Two and three months say nothing about skill. "All combined" has a book but no results file, so I give none.
- **Show.** One small table: portfolio, start, result, its own yardstick, shares in common. Daily.
- **Sure: 90.** `s1`, `s16`; December comes from the holdings file, before cost, and leaves out the move of 1 December (Nifty 500 -0.6% that day) for the two others.

## 15. "What changes in January, and when will the record mean something?"
- **Answer.** 31 December: first purchases under the new rule (none, as things stand) and the record's first full year, of which nine months worked out afterwards. A full year as it happened exists on **30 September 2027**; a full year under the new selling rule at the **end of December 2027**. Next lists: 28 January, 25 February, 30 March.
  Weights change too: every list up to 2 November was set back to 5% each; since 1 December holdings keep their drifted weight (now 4.1 to 6.5%, limit 15%), so winners will count for more.
- **Second practice portfolio.** It can answer what the record cannot: the same months, two rules side by side. Most useful would be the **old selling rule kept running on paper** beside the new one: the only clean test of the change. I do not know what is planned for it.
- **Normal.** To tell a lead of the replay's size (0.9 points a month, swinging about 4) from chance takes five to seven years of months.
- **Show.** A short "what is next" list with dates; a bar showing months as they happened out of twelve. Monthly.
- **Sure: 85.** `facts.md`, `rebalance_lines.csv`.

---

## Asked, but our data cannot answer
- After tax: no tax in any file. All closed trades were held under a year (longest 215 days).
- With dividends: not on the portfolio's side, and the index closes leave them out too.
- What a real follower would get: price moved by his own order, missed fills, shares stuck at their daily limit.
- How much it overlaps with NSE's momentum indices: we hold their closes, not their members.
- The real record before January 2026: only my replay.
- Profits of the smaller companies; results of "all combined".

## Ideas that failed
- Lead after a good or bad year: 4 years after a losing one were all ahead, but four cases are nothing.
- Sold against bought shares as proof for or against the old rule: 11 dates, replacements won 5; no verdict.
- "New rule would have kept the winners": the 54 shares it would have kept made +0.3% the month after, no better than those sold.
- One best yardstick by daily fit: the best explains only 68%; no index is its twin.
- A size explanation of 2026: the size mix gives only +5.8% of the +57%.

## Not checked
- The replay before 2026 against the site's own engine; dead companies' last prices; 2010 to 2016 membership details.
- (Since checked on the Actions round: the 15% weight limit was reached 4 times in 191 checks; it changes nothing here.)
- The kind of 200-day average the rule uses (both give the same answer on 24 December).
- Which shares lead the queue if a seat opens after the 40% industry limit (no industry is near it).
- Price to profit of the portfolio's earlier lists.
- Net profit for owners against total profit for each holding (Greaves differs in sign; I used earnings per share for prices).
