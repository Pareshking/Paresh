# Which market beliefs survive a longer history

Market historian, prices to 24 December 2026. Series for pictures: `figures.json`. Plan, written first: `plan.md`. Code: `code/`.

**Method.** To 2009: the 500 most traded shares of each day (99% of all trading in the file up to 2004). From 2010: the Nifty 500 of each day. Gone companies are included and keep their last price. Index = Nifty 500, without dividends. Three periods, always apart: **A** 1998/99-2009, the fair test; **B** 2010 to mid-2018; **C** mid-2018 to now. "Average" = the 200-day average.

**How much I tried.** 35 ideas (9 dropped ones, 26 new), 75 tests, 207 results counting each period. 48 of the tests claim something about *what comes next*. "Luck x48" below is the chance of luck multiplied by 48; under 0.05 passes.

## 1. The dropped ideas

| Idea | Verdict | Evidence |
|---|---|---|
| **Days most like today** | **Dead for good** | The 20 most similar month-ends forecast *worse* than "the usual average" in 2004-09 and in 2010-26, at 3 and at 12 months. Right direction 61% of the time; always saying "up" was right 63% |
| **Under 20% of shares above average** | **Useful as a caution** | 12 finished cases. Since 2010 the index was higher a year later in 8 of 8. Before 2010 in 2 of 4: it lost 39% after April 2000 and 43% after March 2008. After the first signal it fell a further 8% in the middle case. It marks fear, not the low |
| **After a month of +10%** | **True but useless** (3 months); dead (12) | 23 cases: +7.9% in three months against +3.5%. Same direction in A, B and C, but luck is 1 in 9 before any allowance. After a year: 6% against 23% in A, the reverse since |
| **Month of the year** | **Dead for good** | The 12 months of 1999-2009 say nothing about the same months since (link 0.12). November-April +1.29% a month, May-October +1.27% |
| **First close above the average after six months below** | **Dead as good news. The opposite stands** | 4,693 cases. Over six months these shares did *worse* than the average share: 7 points in A, 4 in B, 3 in C (luck x48 = 0.01). See new insight 6 |
| **Calm shares do better** | **Dead** as a higher return; **the strongest caution of all** | Calm less jumpy, a month: -1.0, +1.2, 0.0 points. But the risk differs by 3 times: new insight 1 |
| **Last month's losers bounce** | **Dead** | -0.8, -0.6, +0.4 points a month |
| **Three-year losers come back** | **Dead** | +0.2, -1.2, +0.1 points a month |
| **One sector crowds the top 50** | **Cannot be known** | 20 of 50 in one sector happened twice since 1998: healthcare 2020, financials 2025. Both times the 50 went on to *beat* the index. The famous case, early 2000, is invisible here: more than half of those 50 companies have no sector label |

## 2. New insights, best first

### 1. A share that jumps around is a bigger risk, not a bigger chance
**Print:** *"Of the calmest fifth of shares, 6 in 100 lost 30% or more in a year. Of the jumpiest fifth, 28 did. The chance of a 30% gain was the same: 27 in 100."* (since 2010)
- **Figures:** A: 13 against 28 lost; 42 against 38 gained. Jumpy was the riskier in 27 of 28 starting years, *including 2007 and 2008*, where the round-one fact about beaten-down shares failed. Same among the more and the less traded shares, and without shares that had a freak day. Middle result a year later since 2010: +12% against -1%.
- **Be honest:** jumpy shares doubled more often (8 in 100 against 3 or 4).
- **How sure:** very. **Today:** jumpy means swings above 42% a year. 7 of 20 in the Total Market list, 10 of 20 in the Nifty 1000 list.
- **Helps avoid:** paying for excitement; sizing a jumpy share like a calm one.

### 2. When the index has recovered, most shares have not
**Print:** *"In May 2014 the index was back at its 2008 peak. Only 1 share in 3 was; the middle one was still 44% lower."*
- **Figures:** the index has fallen 10% or more from a record 16 times since 1999 and has recovered 15 times. On the day it was back, usually 40% of the shares were; under half in 10 of 15 (5 of 8 in A, 5 of 7 since). Now: index 3% below its September 2024 record, 34% of shares above that day's price, middle share 16% below.
- **How sure:** plain history. **Helps understand:** "the market is back, why am I not?"

### 3. The market's best days come beside its worst
**Print:** *"Miss the 10 best days since 1999 and Rs 1 became 14 instead of 30. Miss the 10 worst and it became 78. But 11 of the 20 best days came within two weeks of one of the 20 worst."*
- **Figures:** by chance it would be 1 in 20. 18 of the 20 best came with the index already over 10% below its record. Miss both sets: Rs 37. Same picture in both halves.
- **How sure:** plain history. **Helps avoid:** the popular "never miss the best days" figure (nobody could miss only those), and leaving after a crash.

### 4. Twenty shares are close to one bet in a bad month
**Print:** *"In the 44 months since 1999 when the Nifty 500 fell 5% or more, about 17 of every 20 shares fell with it. Among the 20 strongest it was also 17, and never fewer than 11."*
- **Figures:** A 17, B 17, C 17. Shares move nearly twice as alike in falling months as in rising ones (0.31 against 0.18). About 60% of what a list of the 20 strongest does in a month is what all shares did.
- **In longer falls** the 50 strongest fell *more* than the index in 11 of 16 (6 of 8, then 5 of 8). In 2000-01: -85% against -68%.
- **How sure:** very. **Helps avoid:** thinking 20 names protect you from the market. They protect you from one bad company.

### 5. Two shares make the year
**Print:** *"Held for a year, the 20 strongest shares beat the index in 20 of 27 years. Without their best two, in 11."*
- **Figures:** the best two added about 12 points in the usual year. Beat the index 7 of 10, 7 of 8, 6 of 9; without them 4, 3, 4. Random twenties: 57% of years, 30% without.
- **Note:** my own ranking, no costs, no changes during the year; not the site's rule. Taking away the best always hurts; the point is how much hangs on two.
- **How sure:** plain history. **Helps avoid:** selling the runaway winner because it has "done enough".

### 6. Crossing the 200-day average is not a fresh start
**Print:** *"Shares that closed above their 200-day average for the first time in six months did worse than the average share over the next six months: 41 in 100 beat the index, against 46 for any share."*
- **Figures:** 5 points behind; also no better than shares still below the line. Passes in all three periods.
- **How sure:** sure over six months, not over a year. **Helps avoid:** reading a crossed line as "the turn".

### 7. The fear index tells you how big, not which way, and it did not warn
**Print:** *"The fear index is 12.7. It means option prices expect the Nifty 50 to end the next month within about 3.7% of today, up or down. Since 2010 such ranges held about 3 times in 4."*
- **Figures:** 74% in both halves. It was higher than what followed on 80% of days. On the eve of the last eight falls of 10% or more it stood between 12 and 17; its usual level is 16.
- **High fear** (top fifth) was followed by better months (+3.8% against +0.7%), but on the *first* day of a fearful spell the next month was ordinary (+1.0%), and after 28 February 2020 it was -24%. True but useless.
- **How sure:** sure on the range. No data before 2010.

### 8. Last year's best sector is a coin toss
**Print:** *"In 28 years the year's best sector led again twice, no more than chance. It finished in the better half 14 times."*
- **Figures:** 1 of 11 in A, 1 of 17 since; in the exchange's own sector indices, 0 of 14. The best two of last year, metals and financials, are 8% and 4% down this year (average member).
- **The worst** stayed in the lower half in 23 of 28 years, but only 8 of 14 in the exchange's indices. **Unproven: do not print.** Best size group: led again 13 of 28 (chance 9), not firm either.
- **How sure:** very on "best is no guide".

### 9. The day you invest hardly matters; being invested does
**Print:** *"Buying every year since 2000 on the year's worst possible day still earned 11.8% a year; on the best possible day, 14.5%; a little every month, 13.3%."*
- **Figures:** monthly instalments on the 1st, 5th, 10th, 15th or 20th trading day: 13.2 to 13.3% a year. One sum beat 12 monthly parts in 68% of starts (69% in A, 68% since); when the index fell over the year, the parts did better in 79%. Waiting cash is given no interest.
- **How sure:** sure; 26 separate years. **Helps avoid:** waiting for a dip; fretting about the date.

### 10. Long falls contain big rises
**Print:** *"In 2000-01 and again in 2008-09 the index rose by 12% to 28% four times before it reached its real low."*
- **Figures:** the short falls of 2006, 2015-16 and 2020 had none. After first falling 10%, the index had already seen its low in 6 of 26 cases; the usual further fall was 5.5%, the worst 60%. A month later it was up in 77%, ordinary 62%: not firm.
- **How sure:** only two long falls. **Helps avoid:** "it is up 15%, so it is over".

### 11. Big days come in bunches
**Print:** *"After a day of 3% or more, up or down, another came within two weeks 73% of the time. On ordinary days: 17%."*
- **Figures:** 77 v 35, 38 v 5, 57 v 9 per 100: each period passes alone. The strict sum just misses (luck x48 = 0.11). It says nothing about direction: after a 3% fall the next day was up half the time (52%).

### 12. In most years the index beats most shares
**Print:** *"The index beat the middle share in 19 of 28 years. In 2013, 2019, 2022 and 2025 it rose while most shares fell."*
- **Figures:** 7 of 11, 5 of 8, 7 of 9. In the usual year 44% of shares beat it. 2026: index -1%, middle share -9%.

### 13. A share 20% below its high is ordinary
**Print:** *"On a usual day since 2010 the middle share is 18% below its one-year high, and nearly half are down 20% or more."*
- **Figures:** 27% in A. Today 21% and 52%: worse than usual, not rare. What *is* unusual is that it happens with the index so near its own high (1 such day in 7). **Use beside** the round-one fact, which sounds more alarming.

### 14. A split or bonus comes after the rise, not before it
**Print:** *"In the six months before a split or bonus, shares beat the average by 16 points. In the six months after, 47 in 100 beat the middle share."*
- **Figures:** 420 cases since 2008. After: -4.9 points to mid-2018, -0.6 since. So: no gain; a loss is not proven. No test before 2008.

### 15. Rs 20 a share is not cheap
**Print:** *"Of shares priced under Rs 50, 25 in 100 lost 30% or more in the next year; of those above Rs 1,000, 7 did."*
- **Figures:** 2008-16: 25 v 7; since: 24 v 8. 30% gains were equally common (32 v 33); doubling was commoner among the cheap-looking (10 v 4). Mostly insight 1 again: such shares are jumpier.

### 16. Budget day is loud, and soon forgotten
**Print:** *"On Budget day the market moves about twice as much as usual. A month later it had gone the same way in 11 of 27 years."*
- **Figures:** 3.0 times to 2009, 1.6 since. By custom the next is 1 February. Dates from Wikipedia ("Union budget of India", read 28 December 2026); ten of the day-moves agree with press tables.

### 17. In a fall, sectors keep their character
**Print:** *"In all 12 market falls we can measure, property shares fell more than the average share. Consumer goods fell less in 14 of 16."*
- **Figures:** the order repeats more than chance (link 0.16, luck under 1 in 300). Healthcare: 12 of 16, but it then trailed the average share in the year after the low in 13 of 16, by 18 points. Shelter has a price. Labels are today's.

### 18. The right sector is a small part of the answer
**Print:** *"A share's sector explains about a sixth of why it beat or trailed other shares in a year. The rest is the company."*
- **Figures:** 19%, 16%, 14% beyond luck. Even in the year's best sector 1 share in 6 lost money.

## 3. Beliefs that got a clear "no" (short lines for a "myths" box)

| Belief | Answer |
|---|---|
| A calm market is a warning | No. A 10% fall within three months followed 15% of calm days and 25% of the others; within a year 38% and 45%. Falls do begin in calm, but calm is the usual state near a peak |
| A record high is a bad time | No sign. A year later the index was up after 72% of record days, 77% of others: too close to call |
| A flat two years is a coiled spring | Up a year later in nearly every case, but only 9 separate ones and the size is within luck (0.44) |
| A narrow market near its record is a warning | Weaker after three months (-7%), but 8 of 9 cases are since 2018, none before 2010. Luck x48 = 0.28. **Still not proven** |
| Leaders of the last rise lead the next | No. Links of 0.01, 0.13, -0.04, 0.07, -0.14 over five big falls |

## 4. Best on the page
1, 2 and 4 belong beside the reader's own list; 3 and 9 answer "should I get out?" and "when do I put money in?"; 7 can carry a daily figure. None says what the market will do next.

## 5. What looks wrong in the data
- **Fear index file:** zero for open, high and low on 12 February and 30 March 2021; the close lies outside the day's range on 3 days; 2 March 2024 (a short special session) is missing. I used closes only.
- **Old price file:** 82 one-day moves above +60% or below -45%, 70 of them in 1998-2001 (Jaysynth Dyestuff, D S Kulkarni, IFB, Premier Auto and others), mostly shares of a few rupees. I could not tell misprints from real moves. They do not change insight 1. ERAINFRA is 5 times out against the newer file; RELMEDIA 29%, WELSPUNLIV 16%, PEL 12%.
- **22 companies** stand under an old name in the old file and a new one in the later file, and 55 columns of the later file are twins. The map is in `code/base.py`.
- **Sector labels are today's:** 40 to 60% of shares before 2006 have one. PVP Ventures reads "Realty"; in 2000 it was in the technology boom. Alembic reads "Realty" too.
- **Wikipedia** gives 22 July 2024 for that year's Budget; I used 23 July.

## 6. Not checked
No outside price source. The index before 2012 is unofficial. No dividends, costs or tax. Nobody has yet repeated my numbers.
