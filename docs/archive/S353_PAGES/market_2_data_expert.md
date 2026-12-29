# The Market page: what our data can answer (market data expert, 29 December 2026)

Prices to the close of 24 December 2026. "Members of the date" means the companies in the index on that day, those that later failed or left included.
Saved item by item as checked; the final order is by strength. Working files: `s*.py`, `*.csv` in this folder.

---

## A. The index is near its high. Is the usual share too?

1. **Question.** "The market is near its high. Why does my list not look like it?"
2. **Today (24 Dec 2026).** The Nifty 500 (23,664.05) is 3.0% below its best close of the past year. The middle company of the 500 is 20.8% below its own. 52% of the 500 are down 20% or more from their own year high; 26% are down 30% or more.
3. **Normal.** Since 2010 the middle company is usually 18% below its year high (middle half of days: 11% to 23%). The gap between it and the index is usually 12 points; today 17.8, wider on only 11% of days. An index within 5% of its year high while half the companies are down 20%: 7 earlier periods since 2010 (Sept 2012, Feb 2013, June 2018, March 2019, Oct 2020, Aug 2022, Jan 2026). A year after each began the index was higher in 5 of 6 (the seventh is under a year old): no signal either way.
4. **Does not tell.** Seven periods are few. Some fall from a high is normal: a company is at its high on few days. No dividends in either figure.
5. **Show.** One sentence, then a bar of the 500 by fall from high (0-10, 10-20, 20-30, 30+). Changes daily, slowly.
6. **Sure: 93.** List: Nifty 500 members of the date, 2010 on, 500 of 500 priced. `adjusted_close_2008_on`, `index_membership_history`, `nifty500_nifty50_1999_on`.

## B. How many companies are in a rising trend?

1. **Question.** "Is it a few companies or most of the market?"
2. **Today.** 39% of the Nifty 500 are above their 200-day average (Total Market, 750 companies: 38%). It was 49% on 25 Nov and 57% on 24 June.
3. **Normal.** Middle day since 2010: 55%; middle half of days 39% to 75%. So today sits at the bottom of the normal range, lower on 25% of days. It fell below 40% in 11 earlier periods, lasting from 13 sessions to 558 (March 2018 to June 2020). Lowest 2%, highest 97%.
4. **Does not tell.** Not when it turns: a low reading lasted anything from three weeks to two years.
5. **Show.** One number with a small line since 2010 and the normal band shaded. Changes daily; can move 10 points in two weeks (50% on 9 Dec, 39% now).
6. **Sure: 95.** Recomputed from prices and dated members: differs from `breadth_daily` by 0.2 points on average. **Clash:** the file's average gives recent days more weight; the plain 200-day average gives 41.7% today and differs by 3.4 points on average. Name which one the page uses and keep to it. History: 500 from 2010, 750 only from 29 Oct 2021.

## C. How deep and how long do falls last?

1. **Question.** "How long can the market stay below its high?"
2. **Today.** The Nifty 500 made its last record close on 26 Sept 2024 (24,496.90). It is 3.4% below it, 27 months (557 sessions) later, after falling as much as 18.8%. The Nifty 50's record is newer: 2 Jan 2026 (26,328.55), 4.0% above today's 25,280.40.
3. **Normal.** Since June 1999: 16 falls of 10% or more, four of them over 30%. This is the third longest wait for a new high; only those from Feb 2000 (1,209 sessions, down 68%) and Jan 2008 (1,574 sessions, down 64%) were longer. The index was 10% or more below its high on 48% of all days.
   Loss over a holding period, any start day: 1 year 25% of the time (worst -61%), 3 years 10%, 5 years 1.3% (worst -14%), 7 years never (worst +28%).
4. **Does not tell.** 27 years hold only about five separate 5-year stretches, in one long rise. No dividends, so true returns were better; no inflation, so they were also worse.
5. **Show.** Line of "how far below its high" since 1999, with the three longest waits marked; one table row per holding period. Changes daily by little.
6. **Sure: 92.** `nifty500_nifty50_1999_on` (closes before 2012 came from a second-hand source; not checked against the exchange).

## D. How did the usual share do, beside the index?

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

## E. How much of the market is a few giants?

1. **Question.** "If I buy the index, am I really buying ten companies?"
2. **Today.** The ten largest are 22.4% of the value of the Nifty 500 (Rs 95.6 lakh crore of 427 lakh crore); the 50 largest 50.6%; everything below the 100 largest 33.1%.
3. **Normal.** Less top-heavy than almost ever since 2010: only 3% of month ends were lower (lowest 20.8%, Sept 2026; highest 36.6%, July 2013). The ten largest were 33.7% in Jan 2010 and 32.7% in Jan 2020. Companies below the 100 largest have doubled their share, from 17% to 33%. The opposite of the American story many readers have heard.
4. **Does not tell.** This is full company value; the index itself weighs only shares that are free to trade, so its own top-ten weight differs. We do not hold free-float weights.
5. **Show.** One sentence and a line since 2010 (month ends). Changes slowly.
6. **Sure: 90.** Share counts x printed closes, Nifty 500 members of the date, 474 of 500 found in 2010 (the rest 1.4% of trading), 497 today. Matches `market_caps` within 1% for all 497. Can go back to 2010 for the 500 only.
