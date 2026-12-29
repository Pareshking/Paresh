# The Market page: what our data can answer (market data expert, 29 December 2026)

Prices to the close of 24 December 2026. "Members of the date" means the companies in the index on that day, those that later failed or left included.
Working files (`s*.py`, `*.csv`) are in this folder. Fifteen questions, best first; then how old each figure is, where files disagree, and three short lists.

---

## 1. The index is near its high. Is the usual share too?

1. **Question.** "The market is near its high. Why does my list not look like it?"
2. **Today (24 Dec 2026).** The Nifty 500 (23,664.05) is 3.0% below its best close of the past year. The middle company of the 500 is 20.8% below its own. 52% of the 500 are down 20% or more from their own year high; 26% are down 30% or more.
3. **Normal.** Since 2010 the middle company is usually 18% below its year high (middle half of days: 11% to 23%). The gap between it and the index is usually 12 points; today 17.8, wider on only 11% of days. An index within 5% of its year high while half the companies are down 20%: 7 earlier periods since 2010 (Sept 2012, Feb 2013, June 2018, March 2019, Oct 2020, Aug 2022, Jan 2026). A year after each began the index was higher in 5 of 6 (the seventh is under a year old): no signal either way.
4. **Does not tell.** Seven periods are few. Some fall from a high is normal: a company is at its high on few days. No dividends in either figure.
5. **Show.** One sentence, then a bar of the 500 by fall from high (0-10, 10-20, 20-30, 30+). Changes daily, slowly.
6. **Sure: 93.** List: Nifty 500 members of the date, 2010 on, 500 of 500 priced. `adjusted_close_2008_on`, `index_membership_history`, `nifty500_nifty50_1999_on`.

## 2. How did the usual share do, beside the index?

1. **Question.** "The index gained. Did most shares?"
2. **Today.** Take the companies that were in the Nifty 500 on the starting day, not today's list:

| To 24 Dec 2026 | Index | Middle company | Lost money | Beat the index |
|---|---|---|---|---|
| 1 year | -0.8% | -9.1% | 61% | 40% |
| 2 years | +5.6% | -6.8% | 61% | 36% |
| 3 years | +24.2% | +4.9% | 46% | 39% |
| 5 years | +61.4% | +46.7% | 30% | 44% |

3. **Normal.** The middle company trailing the index is the usual result: a few large winners carry the average (5 years: average +98%, middle +47%).
   **The list decides the answer.** Using today's 500 instead, the middle company shows +99.6% over 5 years, not +46.7%, and +26.4% over 3 years, not +4.9%: today's list holds the winners that were let in.
4. **Does not tell.** Price only. A few companies that merged or stopped trading have no last price and are left out (2 of 500 at 1 year, 20 of 501 at 5 years).
5. **Show.** This table, one period at a time. Changes slowly; monthly is enough.
6. **Sure: 93.** Nifty 500 members of the starting day, from Jan 2010. `adjusted_close_2008_on`, `index_membership_history`.

## 3. Is the market expensive?

1. **Question.** "Am I paying more than usual for a rupee of profit?"
2. **Today.** Nifty 500: 22.1 times last year's profit, 3.32 times net worth, 1.20% dividends. Total Market 22.2, Nifty 50 20.6, Midcap 150 27.7, Smallcap 250 32.3, Microcap 250 24.1.
3. **Normal (April 2021 to now, the only stretch that compares).** Nifty 500's middle reading is 23.8; it was lower than today on 16% of days (lowest 19.4, June 2022). Nifty 50: middle 22.1, lower on 15%. Smallcap 250 is the exception: middle 29.0, lower on 77% of days. So: large companies cheaper than usual, small ones dearer.
4. **Does not tell.** Five years and nine months, one market cycle. A low ratio can mean profits are about to fall. Loss-making companies distort the small and mid ratios.
5. **Show.** One line per size group: today's mark on its own range since April 2021. Changes slowly; large steps come only with results.
6. **Sure: 88.** `all_nse_indices_history` + `recent`; the exchange's own figures. **Three breaks make longer comparisons false:**
   - Price to profit: rule changed on 31 March 2021 (Nifty 500 43.3 to 35.9 overnight).
   - **Price to net worth: fell overnight on 29 Sept 2023** in every index of large companies (Nifty 50 4.31 to 3.45, Nifty 500 4.16 to 3.48) with prices flat. A chart from 2012 or 2021 makes today look far cheaper than it is ("lower on 5% of days" from 2021; 9% from Oct 2023). Compare only from Oct 2023. *New: not in the traps table.*
   - **Dividend yield: jumped on 9 Oct 2026** in all indices together (Nifty 500 1.04% to 1.31%), and in smaller steps in June 2026 and May 2023. It moves with how the exchange counts, not with companies paying more. Do not chart it as a signal. *New.*

## 4. How deep and how long do falls last?

1. **Question.** "How long can the market stay below its high?"
2. **Today.** The Nifty 500 made its last record close on 26 Sept 2024 (24,496.90). It is 3.4% below it, 27 months (557 sessions) later, after falling as much as 18.8%. The Nifty 50's record is newer: 2 Jan 2026 (26,328.55), 4.0% above today's 25,280.40.
3. **Normal.** Since June 1999: 16 falls of 10% or more, four of them over 30%. This is the third longest wait for a new high; only those from Feb 2000 (1,209 sessions, down 68%) and Jan 2008 (1,574 sessions, down 64%) were longer. The index was 10% or more below its high on 48% of all days.
   Loss over a holding period, any start day: 1 year 25% of the time (worst -61%), 3 years 10%, 5 years 1.3% (worst -14%), 7 years never (worst +28%).
4. **Does not tell.** 27 years hold only about five separate 5-year stretches, in one long rise. No dividends, so true returns were better; no inflation, so they were also worse.
5. **Show.** Line of "how far below its high" since 1999, with the three longest waits marked; one table row per holding period. Changes daily by little.
6. **Sure: 92.** `nifty500_nifty50_1999_on` (closes before 2012 came from a second-hand source; not checked against the exchange).

## 5. How many companies are in a rising trend?

1. **Question.** "Is it a few companies or most of the market?"
2. **Today.** 39% of the Nifty 500 are above their 200-day average (Total Market, 750 companies: 38%). It was 49% on 25 Nov and 57% on 24 June.
3. **Normal.** Middle day since 2010: 55%; middle half of days 39% to 75%. So today sits at the bottom of the normal range, lower on 25% of days. It fell below 40% in 11 earlier periods, lasting from 13 sessions to 558 (March 2018 to June 2020). Lowest 2%, highest 97%.
4. **Does not tell.** Not when it turns: a low reading lasted anything from three weeks to over two years.
5. **Show.** One number with a small line since 2010 and the normal band shaded. Changes daily; can move 10 points in two weeks (50% on 9 Dec, 39% now).
6. **Sure: 95.** Recomputed from prices and dated members: differs from `breadth_daily` by 0.2 points on average. **Clash:** the file's average gives recent days more weight; the plain 200-day average gives 41.7% today and differs by 3.4 points on average. Name which one the page uses and keep to it. History: 500 from 2010, 750 only from 29 Oct 2021.

## 6. Who is buying and who is selling?

1. **Question.** "Are foreigners leaving? Who is on the other side?"
2. **Today.** On the exchange, foreign investors have sold Rs 1.97 lakh crore net in 2026 (to 24 Dec), after Rs 2.39 lakh crore in 2025. But November 2026 alone was a purchase of Rs 1.52 lakh crore, the month the Nifty 50 rose 13.4%. Domestic institutions bought Rs 5.16 lakh crore to November; in that same November they sold Rs 57,114 crore, their first selling month since July 2023.
   **What few notice:** foreigners kept buying new issues all along: Rs 94,014 crore in 2026, 73,928 in 2025 and 1,20,851 in 2024. In 2024 that almost cancelled their selling (net -7,032).
3. **Normal.** Foreigners were net sellers on the exchange in half of all months since 2016 (66 of 132). The market rose in only a third of those months; but the month after shows no pattern (correlation -0.09). Domestic institutions sold in 9 of 71 months. The worst 12 months of foreign selling ended June 2026 (Rs 4.38 lakh crore).
4. **Does not tell.** Not what comes next. Nothing on ordinary people buying shares directly. Domestic daily figures are held since 17 Sept 2026 only; months since 2021. "New issues" also takes in placements to institutions.
5. **Show.** Bars by month: foreign on the exchange, foreign in new issues, domestic. Changes daily, but a day means little.
6. **Sure: 88.** `foreign_daily_2016_on` moved back one session (its date is the reporting day), `domestic_2021_on`. **Clash:** on the same 30 sessions since 6 Nov the exchange's same-evening figure adds up to +Rs 85,752 crore, the depository's to +1,08,050. For December they can even differ in sign. Use the same-evening figure for "today" and the depository for months; never add the two.
   **Two more facts from the check.** The exchange's same-evening file has no row for 8 Nov, 1 Dec and 3 Dec 2026, so any "this month" sum from it is short. On the 16 December sessions both files hold, one says foreigners sold Rs 4,173 crore and the other that they bought 5,361. November 2026 was the largest month of foreign buying since 2016 by far (next: 66,308 in Nov 2020); March 2026 the largest selling month (-1,15,351).

## 7. Are companies' profits growing, and is it most of them?

1. **Question.** "Are businesses doing well, or only share prices?"
2. **Today (quarter to Sept 2026).** 74% of the Nifty 500 earned more than a year earlier. The middle company's profit rose 18.0% and its sales 19.5%. 3.4% made a loss. The middle company still trades at 31 times its last four quarters' profit; 27% of companies are above 50 times, 17% below 15 times, 4% have no profit.
3. **Normal.** The best of the nine quarters we can compare: 61% to 74% of companies grew, the middle growth ran from 8.3% to 18.8%, sales from 9.4% to 19.5%. All three have improved since late 2025.
   Beside item 1: profits are broadly up while half the companies are 20% or more below their year high.
4. **Does not tell.** Nine quarters is too short to call anything "usual". Price changes and inflation are inside the sales figure. Do **not** lead with the total: it swings with one company (+7.5% this quarter, +36.9% a year ago, because of one carmaker's one-off gain).
5. **Show.** "74 of 100 companies earned more" as a sentence, bars by quarter. Changes four times a year; complete about 45 days after a quarter ends.
6. **Sure: 88.** `quarterly_results` (Sept 2023 to Sept 2026, 496 of 500), members at quarter end. The held results stop at 25 Nov 2026. **Clash:** adding up every company's printed profit gives +7.5% for this quarter; `index_earnings_growth` gives +27% to +38% for the same quarter (with or without banks and other income; it uses 494 of 498 companies). Only the middle company agrees: ours +18.0%, the file's 16.5% to 21.2%.

## 8. How much of the market is a few giants?

1. **Question.** "If I buy the index, am I really buying ten companies?"
2. **Today.** The ten largest are 22.4% of the value of the Nifty 500 (Rs 95.6 lakh crore of 427 lakh crore); the 50 largest 50.6%; everything below the 100 largest 33.1%.
3. **Normal.** Less top-heavy than almost ever since 2010: only 3% of month ends were lower (lowest 20.8%, Sept 2026; highest 36.6%, July 2013). The ten largest were 33.7% in Jan 2010 and 32.7% in Jan 2020. Companies below the 100 largest have nearly doubled their share, from 17% to 33%. The opposite of the American story many readers have heard.
4. **Does not tell.** This is full company value; the index itself weighs only shares that are free to trade, so its own top-ten weight differs. We do not hold free-float weights.
5. **Show.** One sentence and a line since 2010 (month ends). Changes slowly.
6. **Sure: 90.** Share counts x printed closes, Nifty 500 members of the date, 474 of 500 found in 2010 (the rest 1.4% of trading), 497 today. Matches `market_caps` within 1% for all 497. Can go back to 2010 for the 500 only.

## 9. What became of the companies people owned years ago?

1. **Question.** "If I buy and never look again, what happens to a list of companies?"
2. **Answer (to 24 Dec 2026).** Of the 500 companies in the Nifty 500 on 4 Jan 2010: 204 are still in it, 108 have no price today under their old code (merged, taken over, closed, removed, a few renamed), and 53 of those 108 had lost 80% or more by their last trade. Of the 392 still trading, 68 are below their 2010 price and 112 are up ten times or more. The middle company made 3.5 times its price (last trade used for those gone); the index made 5.4 times. The average is 9.4 times: a few huge winners carry it.
   The same from Dec 2016: 501 companies, 66 gone, 263 still members, 30 up ten times; middle 2.2 times, index 3.5.
3. **Normal.** Three to eleven of the 2010 class stopped trading in every single year since.
4. **Does not tell.** We do not hold why each stopped (a good takeover and a failure look alike apart from the price), nor dividends. Two starting dates, one long rise.
5. **Show.** One bar of 500 squares: gone, lost money, up to 5 times, 5 to 10, over 10. Changes hardly at all; refresh yearly.
6. **Sure: 78.** Members of the date; prices adjusted for splits and demergers. **"108 gone" is a little too high:** some went on under a new code or a restructured company (Himachal Futuristic is in the file again as HFCL from March 2011; a few others look alike and were not traced one by one). Say "about 100" until each is traced. Today's lists alone cannot answer this: they hold only the survivors.

## 10. How many companies can I really buy and sell?

1. **Question.** "Thousands are listed. How many trade enough for me?"
2. **Today (average of the last 21 sessions).** 2,670 companies traded on the exchange. 1,084 of them (41%) trade under Rs 1 crore a day, 540 under Rs 10 lakh. 631 trade Rs 1 to 10 crore, 671 Rs 10 to 100 crore and 284 above Rs 100 crore. All together about Rs 1,15,000 crore a day; the 50 busiest take 35% of it, the 500 take 79%, the 750 take 86%. The least traded of the 500 does Rs 5.4 crore a day, the middle one Rs 96 crore.
3. **Normal.** Trading in the 500 averages Rs 87,358 crore a day in December (97,858 in November; the record month-long average was 1,33,676 to 1 July 2024). A year's trading equals about 53% of the companies' value; the middle since 2010 is 52% (2020: 92%). So activity is ordinary, not feverish.
4. **Does not tell.** Not whether trading dries up on a bad day. Trades on the other exchange are left out.
5. **Show.** One bar of all 2,670 companies by daily trading. Changes slowly; monthly is enough.
6. **Sure: 90.** `raw_daily_2010_on` (recent values are right; 2010 to 2019 are 1,00,000 times too large), `traded_value_2008_on` for history, `listed_equities`.

## 11. How many shares rose and how many fell on the last day?

1. **Question.** "The index moved one per cent. Was it everything or a few?"
2. **Today (24 Dec 2026).** Nifty 50 down 0.96%. Of the 500, 124 rose and 376 fell. Across every company on the exchange: 986 rose, 1,622 fell.
3. **Normal.** More of the 500 fall than rise on 51% of all days since 2010 (55% in 2026). On days when the Nifty 50 rises, most of the 500 still fall about one time in five (22%); in 2026 it is 29%, level with 2018 and just above 2019 and 2024. Days when over four in five fall come 12 to 38 times a year: 25 so far in 2026, the last on 23 Oct. Days when over four in five rise: 18 in 2026, the last on 4 Nov.
4. **Does not tell.** One day says nothing about the next.
5. **Show.** One bar: rose, unchanged, fell, with the index move beside it. Changes daily.
6. **Sure: 92.** Members of the date, 2010 on, our price file. **Trap:** the raw price file also holds exchange-traded funds (about 340 names), so a plain count from it is wrong: filter by `listed_equities`. That filter knows only today's companies, so the all-exchange count has no clean history; the 500 does.

## 12. Is it wise to buy newly listed companies?

1. **Question.** "New issues are everywhere. How did they do for someone who bought on the first evening?"
2. **Today.** Companies first listed on the exchange since Oct 2024, bought at the first day's close and held to 24 Dec 2026 (at least two months):

| Listed in | First-day trading | Companies | Middle result | Below the first close | Lost half or more |
|---|---|---|---|---|---|
| Oct-Dec 2024 | over Rs 100 crore | 28 | -23% | 64% | 25% |
| 2025 | over Rs 100 crore | 92 | -5% | 52% | 13% |
| 2025 | less | 81 | -28% | 72% | 23% |
| 2026 | over Rs 100 crore | 82 | -2% | 51% | 2% |
| 2026 | less | 297 | -7% | 66% | 5% |

   It is also a record flood: 446 arrivals in 2026, against 176 in 2025 and 40 to 150 in every year from 2015 to 2024.
3. **Normal.** Not known before Oct 2024: we hold no split list before then for these small companies. Two years only.
4. **Does not tell.** Nothing about people who got shares at the issue price; we hold no issue prices. "Arrivals" include companies moving from the small-company board, from the other exchange, and demerged parts, not only new issues; in 2026 only 44 of the 446 had traded here before under the same code, and we do not hold how many came from the other exchange. Companies removed since are missing.
5. **Show.** One sentence and this table by year. Changes monthly.
6. **Sure: 78.** `raw_daily_2010_on` with `corporate_actions` for splits, `listed_equities` for dates. **Trap:** our adjusted price file covers only 359 of the 1,164 arrivals since 2021, those that grew big enough to be tracked, and shows gains (+62% for 2021). That is the winners' list; do not use it here.

## 13. How rough a ride do traders expect?

1. **Question.** "Is the market nervous?"
2. **Today.** The fear index (India VIX) closed at 12.66. It was 27.89 on 30 March 2026.
3. **Normal.** Since July 2010 the middle day is 16.2, middle half 13.7 to 19.7; today is lower than on 85% of days (70% in the last five years). Worst: 83.6 on 24 March 2020. In plain terms: when it stood between 11.5 and 14, the Nifty 50 moved 2.5% over the next month in the middle case, and under 6.0% nine times in ten; when above 25, 5.9% and 11.2%.
4. **Does not tell.** Size of moves, not direction; and it has been higher than what followed 80% of the time (by 2.8 points on average), so it overstates. It covers the Nifty 50 only: it is calm today while half the 500 are down 20%.
5. **Show.** One sentence with the "usual month" in per cent; small line. Changes daily.
6. **Sure: 85.** `india_vix_daily`, 4,077 days; not checked against a second source; closes only. The next-month figures use overlapping days (874 days, roughly 40 separate months).

## 14. Are the founders selling?

1. **Question.** "Do the people who run these companies keep their shares?"
2. **Today (30 Sept 2026 filings).** In the middle Nifty 500 company the controlling owners hold 53.9%. Over a year, 14.7% of the companies saw that stake fall by a point or more; 4.8% saw it rise by as much. Three cuts for each increase.
3. **Normal.** The middle stake was 57.4% in Dec 2016, 55.7% in Dec 2021 and has slipped since. Cuts outnumber increases at every year end since 2016. The heaviest was 2024: 21% cut, 3% raised. Now it is a little calmer.
   Weighted by company value the owners' share is flat at 49% to 51% for ten years: the slide is in the middle and small companies.
4. **Does not tell.** A stake also falls when the company issues new shares, not only when owners sell. Companies with no controlling owner count as zero.
5. **Show.** One sentence and a line of cuts and increases by year. Changes four times a year, about three weeks after the quarter ends.
6. **Sure: 82.** `promoter_holding` (a row appears only when the figure changes, so the last one is carried forward), members of the date, 485 to 500 of 500, from Dec 2015.

## 15. Are all shares moving together, or does choice matter?

1. **Question.** "Does it matter which shares I hold, or does everything move with the market?"
2. **Today.** Two typical companies of the Nifty 500 have moved with a correlation of 0.19 over the past three months. The share of the 500 that rose in a month shows the swings: 9% in March 2026, 95% in April, 20% in September, 81% in November, 29% so far in December.
3. **Normal.** Exactly the middle since 2010 (0.19; middle half 0.16 to 0.24). It jumps in panics: 0.45 on 24 March 2020. In a normal month the best tenth of the 500 beats the worst tenth by about 22 points; December so far 19.
4. **Does not tell.** Nothing about direction. Low togetherness means choice matters more, for better or worse.
5. **Show.** One sentence and a small line. Changes slowly; weekly is enough.
6. **Sure: 87.** Members of the date, 2010 on, our price file.

---

## Added in round two: questions the Dashboard raises

### 16. "Many shares are weak, the fear index is calm. Is that how a fall begins?"
- **Today:** 26 of the Nifty 500 (5.3%) closed at a one-year low, fear index 12.7.
- **Before:** at least 5% at a low with the index at 14 or less: 9 separate earlier periods since 2010. Within six months the Nifty 500 fell 9% or more from that day in 6 of them; from any day, in 34%.
- **But:** move the limits a little and it is 5 of 11, or 2 of 5. Not proven: say "this mix has come before both". Never colour it red.
- **Show:** one sentence under item 5. **Sure:** 75 (90 for the counts). Price file, dated members, `india_vix_daily`.

### 17. "Large companies did the lifting. Which ones?"
- **Today (30 Sept to 24 Dec):** ten companies made 63% of the group's net gain: HDFC Bank 12%, ICICI Bank 11%, TCS 8%, State Bank 6%, Bharti Airtel 6%, then Divi's, Kotak, Eternal, Sun Pharma, Bajaj Finance. 224 of 496 rose.
- **Normal:** in 21 quarters since 2010 with a like gain, the top ten made 46% (middle half 37% to 52%; only three were higher) and 64% of companies rose. So this rise is narrow.
- **Not told:** by full company value the group rose 4.9%, not the index's 7.2%, which counts only shares free to trade: banks weigh even more there. Give shares of the gain, not points.
- **Show:** ten bars, touch for the company's own move. **Sure:** 78. Share counts x printed closes.

### 18. "When will I know more about profits?"
- **Next:** 33 of the 500 have named a date, 18% of the value: TCS and HCL Tech 12 Jan, Infosys 13 Jan, HDFC, ICICI and Axis Banks 16 Jan.
- **Last year's pace, same quarter:** 14% of companies (24% of value) by 20 Jan, 51% (58%) by 31 Jan, 76% by 7 Feb, 99% by 14 Feb. Busiest day 29 Jan: 39 companies.
- **Show:** a filling bar by week. **Sure:** 88. `results_filings`, `board_meetings`.

---

## How old is each figure on a usual evening?

Read from the files' own dates and times; not watched over several evenings.

| Figure | Newest it can be | Where it stands in our copy |
|---|---|---|
| Prices, index levels, price to profit, fear index, share above averages, company values | that day's close, the same evening | 24 Dec |
| Foreign and domestic buying, same-evening figure | that day, about 10:40 pm India time in our copy | 24 Dec |
| Foreign buying, depository figure | one session behind; the file's date is the reporting day | row dated 28 Dec = trading of 24 Dec |
| Domestic institutions, months | after the month ends | November |
| Company results | middle company of the 500 reports 30 days after the quarter (90% within 43 days; 57 for the March quarter) | to 25 Nov; December-quarter results start 7 Jan |
| Founders' stake | middle filing 16 days after the quarter, 90% within 21 | 30 Sept quarter |
| Splits and bonuses | the table stops at 11 Dec; the log was checked 28 Dec | use the log |
| Index members | on the day of change | Total Market 5 Dec, the 500 28 Oct |

## Which list, how far back

| List | True members from | Use |
|---|---|---|
| Nifty 500 | Jan 2010 (all 500 priced) | the default for every "is this normal?" |
| Nifty 50 | Jan 2010 | the headline index |
| Total Market (750) | 29 Oct 2021 | today's figure only: five years hold no deep fall |
| Nifty 1000 | 30 Oct 2026 | no history: never draw a past line |
| Every listed company | today's list only | counts for today; no past |
| Index level of the 500 | June 1999 | falls and holding periods |

## Where two of our files disagree

1. **Foreign buying:** same-evening figure against depository: +85,752 against +1,08,050 crore on the same 30 sessions; opposite signs for December.
2. **Domestic buying, days:** two files differ on the 29 days both hold (-9,373 against -2,938 crore in all; opposite sign on 2 days). One covers this exchange only.
3. **Domestic November:** the days add to -52,993 crore, the month row says -57,114. The two rows count different groups; never build a month from days.
4. **Share above the 200-day average:** two kinds of average, 39.2% or 41.7% for the 500, 37.6% or 40.0% for the 750.
5. **Total profit growth of the 500, Sept quarter:** +7.5% by adding every company, +27% to +38% in the growth file. The middle company agrees.
6. **New arrivals:** 359 in the adjusted price file, 1,164 in the exchange's list since 2021.
7. **They agree:** Nifty 50 and 500 levels in both index files (3,678 days, no difference); Total Market (1,289 days); company values computed from share counts against the held file (497 of 497 within 1%); share above the average recomputed (0.2 points apart).

## A reader would ask; our data cannot answer

- What ordinary people are doing: direct buying, monthly fund savings, new accounts.
- Inflation, oil, deposit rates: none held. (Corrected in round two: gold, cash, bonds and the rupee **can** be shown, from funds in the raw price file and the depository's two currency columns; the strategist found this.)
- Returns with dividends: price indices only.
- India beside other countries, except through a few funds that hold foreign shares.
- Is today's price to profit high against 2008 or 2000? The figure starts in 2012 and compares only from April 2021.
- How much people have borrowed to buy; positions in futures and options.
- How new issues did against their issue price.
- Why a company stopped trading.

## Tried, and failed or too weak

- **"Do companies keep cutting my slice by issuing shares?"** The middle company issues none in any year since 2011; 9% of the 500 added over 1% in 2026 (20% in 2011). True, but dull. One spare line at most.
- **Foreign buying as a warning of the next month:** no pattern (-0.09 over 11 years).
- **"Index near its high, most shares down" as a danger sign:** 7 earlier periods, higher a year later in 5 of 6. No signal.
- **Rises and falls across every listed company since 2010:** the raw file mixes in funds and we lack past lists. Use the 500.
- **Price to net worth and dividend yield as long lines:** broken by counting changes (item 3).

## Not checked

- The fear index, and Nifty 500 levels before 2012, against a second source.
- Why price to net worth fell on 29 Sept 2023 and dividend yield rose on 9 Oct 2026: found in the figures, no exchange notice read.
- Which of the 108 "gone" companies only changed name or form.
- The large November 2026 foreign purchase against a source outside our files; both of our own files show it.
- Splits after 11 Dec 2026 in the new-listings table.
- Whether "usual evening" times hold every evening.
