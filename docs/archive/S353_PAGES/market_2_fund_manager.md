# The Market page, seen by a fund manager

Prices to 24 December 2026. Work in progress: items are added as each is checked.

**Independence, stated plainly.** I was told not to read other people's questions before finishing. The data expert's items are numbered, not lettered,
so my search for "question O" failed and the command printed that whole file. I have seen its 15 questions and answers. I did not open the data
scientist's or the strategist's lists. My topics below come from the task I was given (selling in a bad week, loss and wait by starting date, risk now, crowding,
new money, what to check) and every figure is computed by me; still, do not count agreement with the data expert as a second independent vote.

## A. If I had to sell in a bad week, could I?

1. **Question.** "When everything falls, can I get out, or will there be no buyer?"
2. **Today (24 Dec 2026).** Easy. Over the last 21 sessions no large or middle-sized company closed stuck at its lower daily limit; among the small ones about 1 in 1,250 did on a usual day. Worst day of 2026: 1.2% of small and 3.2% of the tiny group; none of the large.
   (Stuck = closed at the lowest price the exchange allows that day, on the day's low: sellers waiting, no buyer. Limits of 5%, 10% and 20%.)
3. **Normal, by size, since April 2016:**

| Company size (Nifty lists of the date) | Stuck on a usual day | On 23 March 2020, the worst day | Worst day since 2021 | Stuck 3 sessions or more in a row | Middle loss while stuck |
|---|---|---|---|---|---|
| Large (100) | 0.05% | 5% | 3% | 11 times, 3 companies | -23% |
| Middle (150) | 0.13% | 15% | 3% | 40 times, 19 companies | -23% |
| Small (250) | 0.41% | 26% | 5% | 264 times, 87 companies | -18% |
| Tiny (250, from Oct 2021) | 0.32% | not held | 8% | 68 times, 37 companies | -14% |

   In plain terms: own ten small companies for a year and, on the ten-year average, one of them locks you in for three sessions or more. It has become rarer: 54, 58 and 88 such spells among small companies in 2018, 2019 and 2020; 6, 7, 5 and 4 in 2023 to 2026. The longest: 51 sessions (Cox & Kings, 2019, -93%), 30 (Future Retail, 2022, -77%), 28 (Vakrangee, 2018, -76%), and among the largest hundred 23 sessions (Adani Total Gas, 2023, -81%).
   **What people get wrong:** the market as a whole did not shut, even in March 2020; single companies do. The danger is one name, not the index.
4. **Does not tell.** Shares with futures have no fixed limit, so large companies look easier partly by rule. A limit close can still have some trading. Companies outside the 750 are worse and are not in the table.
5. **Show.** One sentence plus this table folded; the daily count only when it passes 2% of the 500. Changes daily, matters a few times a decade.
6. **Sure: 85.** `raw_daily_2010_on` (invented holiday sessions removed), dated Nifty lists. The count depends on price rounding; the ten longest spells were read one by one and are known cases.

## B. Is it getting harder to sell, slowly?

1. **Question.** "How much money changes hands in the companies I own, against what it was?"
2. **Today (21 sessions to 24 Dec 2026).** The middle large company trades Rs 298 crore a day, middle-sized Rs 101 crore, small Rs 48 crore, tiny Rs 18 crore. Against the 2024 peak: 33% less for large, 38% less for middle-sized, 21% less for small, 24% less for tiny.
3. **Normal.** In a crash week trading does not vanish. In the week to 18 March 2020 (index -18.7%) the middle large company traded 1.5 times its earlier average and the middle small one 0.74 times, which is what a small one does in any usual week. **The door narrows later, in the dull months.** From its busiest month to its quietest in the next two years, the middle small company's trading fell 81% (Jan 2018 to July 2019: Rs 11.9 crore to 2.3 crore a day), 66% (June 2021 to July 2022) and 54% (Aug 2024 to Dec 2025). Large companies: -34%, -58%, -55%.
4. **Does not tell.** Three cycles only. In rupees, so inflation and higher prices lift later figures. The other exchange is left out.
5. **Show.** Four lines by size (21-session average), today against its own peak of two years. Changes slowly: monthly.
6. **Sure: 90.** `traded_value_2008_on`, dated Nifty lists (middle and small from April 2016, tiny from Oct 2021).

## C. If I had started then, how bad did it get, and how long did I wait?

1. **Question.** "I put my money in on some day. How far under can I be, and for how long?"
2. **Today.** Someone who put a sum in the Nifty 500 at its last high (Sept 2024) was once 18% down and is still 2% down after 27 months. Someone who put in the same amount every month:

| Paying in every month for | Result now (over money paid in, no dividends) | Usual result | How often such a stretch ended in loss | Worst ever |
|---|---|---|---|---|
| 1 year | +3.7% | +6.2% | 27% | -44% (Oct 2008) |
| 3 years | +6.3% | +24.2% | 11% | -36% (Nov 2008) |
| 5 years | +25.4% | +42.8% | 4% | -14% (March 2020) |
| 10 years | +86.6% | +94.3% | never | +18% (March 2020) |

   So the last three years were poor for a patient monthly saver: only 18% of such stretches since 1999 were worse. It feels like failure; it is inside the usual range.
3. **Normal, one sum on any month end since June 1999 (271 starts to Dec 2021).** The usual starter was 15% below cost at some point; 41% were once 20% or more down; 28% were 30% or more down; only 8% never saw a loss. The last day under cost came 22 months after the start in the middle case, more than 3 years after for 31%, more than 5 years for 6%.
   By start:

| Started at the end of | Worst loss | Last under cost after | Now |
|---|---|---|---|
| Feb 2000 (technology peak) | -63% | 56 months | 15.9 times |
| Dec 2007 | -63% | 76 months | 4.4 times |
| Dec 2017 | -34% | 33 months | 2.5 times |
| Jan 2020 | -37% | 9 months | 2.4 times |
| Oct 2021 | -14% | 18 months | 1.6 times |
| Sept 2024 | -18% | 27 months, still under | 0.98 times |

4. **Does not tell.** Month-end closes, no dividends (about 1.2% a year), no costs or tax. 271 starts share the same four or five great falls: this is a handful of separate histories, inside one long rise.
5. **Show.** A line: every starting month across, worst loss under it, months waited above it; the reader picks his own month. Changes monthly.
6. **Sure: 92.** `nifty500_nifty50_1999_on` (index levels before 2012 not checked against the exchange).

## D. And if I owned ordinary shares, not the index?

1. **Question.** "The index came back. Did the usual company?"
2. **Today.** Of the companies in the Nifty 500 on 1 Jan 2025, 61% are below their price of that day; middle result -7%. Of those of 1 Jan 2024: 48%, +2%. Of those of 1 Oct 2024: 66%, -17%.
3. **Normal (one start each quarter, Jan 2010 to now; the list of the day; companies that vanished keep their last trade).**

| Held for | Middle company | Share of companies below the buying price | Fell by half or more | Middle company's deepest loss on the way | Index's deepest loss on the way |
|---|---|---|---|---|---|
| 1 year | -0.5% | 51% | 2% | -19% | -8% |
| 3 years | +34% | 32% | 10% | -28% | -12% |
| 5 years | +47% | 33% | 16% | -44% | -14% |

   The middle case of all starts. Bad starts are far worse: from Jan 2018 the middle company was down 63% at its low, against 34% for the index, and 66% of companies were still under after three years. **After five years a third of ordinary companies are still below cost, whichever year you began** (best start 5%, worst 67%).
4. **Does not tell.** 64 overlapping starts, about three separate five-year stretches. No dividends. A company taken over at a good price is frozen at that price.
5. **Show.** One line for the index and one for the middle company from a start the reader chooses. Changes monthly.
6. **Sure: 88.** `adjusted_close_2008_on`, dated Nifty 500 members.

## E. It has halved. Is it cheap now, or is it broken?

1. **Question.** "This share is half its old price. Will it come back?"
2. **Today.** 17% of the Nifty 500 trade at half their three-year high or less (usual day: 14%).
3. **Normal.** Since 2010 a member halved from its three-year high 1,057 times (800 companies). It was back at the old high within one year in 10% of cases, within three years in 35%, within five in 48%. Three years on, 45% were lower still, 41% had halved again at some point, and only 35% had beaten the index over those three years (middle company +14%, index +53%).
   This is the commonest mistake I have seen: adding to a fallen share because the old price is remembered. The old price is not information.
4. **Does not tell.** The cases bunch in four falls of the market (2010-13, 2018-20, 2022, 2025-26), so they are not 1,057 separate lessons. An average says nothing about one company. The index held no such cases: it has always come back so far.
5. **Show.** One sentence: "Of ten shares that halved, about four were back in three years." Reference fact; refresh yearly. The count today: monthly.
6. **Sure: 85.** As D.

## F. It is down 15%. Should I get out before it gets worse?

1. **Question.** "It has already fallen a lot. Is this the start of something worse?"
2. **Today.** The Nifty 500 is 3.4% below its best close ever (26 Sept 2024). It was last down 15% on 14 Feb 2025; it fell 4% more and took 22 months from that day without a new high so far.
3. **Normal.** Since June 1999 the index has closed 15% below its high for the first time in **10 separate falls**:
   - In 8 of the 10 the rest of the fall was 0% to 21%; the index was higher a year later in 7 of those 8.
   - In 2 of the 10 (March 2000 and Jan 2008) it lost **another** 62% and 56%, and took 58 and 76 months to make a new high.
   So at the moment it hurts, the odds favour waiting and the rare case is ruinous. Nobody can tell the two apart on the day. The honest use is before the fall: own no more than you could hold through the bad two in ten.
   And the days people miss: of the 20 best days since 2000, 18 came while the index was over 10% below its high, and 11 fell within ten sessions of one of the 20 worst. Without the 10 best days the money grew 9 times instead of 20. (Missing the 10 worst gives 51 times: true as well, and just as impossible to do.)
4. **Does not tell.** Ten cases. Five of them, all mild within a year, are since 2010. An investor who needs the money inside three years has no such comfort.
5. **Show.** Ten small lines from the day of "-15%", two of them red. A sentence on usual days; brought to the first screen only when the index is 10% or more down. Changes a few times a decade.
6. **Sure: 88.** `nifty500_nifty50_1999_on`; closes before 2012 unverified against the exchange.

## G. How risky is it today, beside other times?

1. **Question.** "Is this a calm market or a dangerous one?"
2. **Today.** Ordinary. Over the past three months the index swung at a yearly rate of 13.9%; the middle since 1999 is 16.2%, since 2010 today is exactly the middle. 2026 had 8 days of a 2% fall or more (usual year: 7 or 8) and a worst day of -3.2%. The year's deepest fall was 14.8%; the usual year's is 14.6%.
3. **Normal.** In 22 of the 26 years from 2000 to 2025 the index fell 10% or more at some point **inside the year**; 16 of those 22 years still ended higher. 7 years had a fall of 20% or more. One company: in an ordinary year 9% to 25% of the 500 have at least one day of -10% or worse; 43% in 2015, 75% in 2020, 14% this year.
4. **Does not tell.** Calm is not safety: 2017 had no 2% fall at all, and 2018 followed. A calm index can hide rough single shares.
5. **Show.** One bar per year, the deepest fall inside it, this year marked. That is the best cure for alarm I know. Changes monthly at most.
6. **Sure: 92.** `nifty500_nifty50_1999_on`, `adjusted_close_2008_on`.

