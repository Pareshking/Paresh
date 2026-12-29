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

