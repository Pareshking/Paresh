# The Market page, seen by a fund manager

Prices to 24 December 2026. Thirteen items, best first; then the first screen, the monthly check and what to leave out.

**Independence, stated plainly.** I was told not to read other people's questions before finishing. The data expert's items are numbered, not lettered,
so my search for "question O" failed and the command printed that whole file. I have seen its 15 questions and answers. I did not open the data
scientist's or the strategist's lists. My topics below come from the task I was given (selling in a bad week, loss and wait by starting date, risk now, crowding,
new money, what to check) and every figure is computed by me; still, do not count agreement with the data expert as a second independent vote.

## 1. If I had started then, how bad did it get, and how long did I wait?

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

## 2. If I had to sell in a bad week, could I?

1. **Question.** "When everything falls, can I get out, or will there be no buyer?"
2. **Today (24 Dec 2026).** Easy. Over the last 21 sessions no large or middle-sized company closed stuck at its lower daily limit; among the small ones about 1 in 1,250 did on a usual day. Worst day of 2026: 1.2% of small and 3.2% of the micro group; none of the large.
   (Stuck = closed at the lowest price the exchange allows that day, on the day's low: sellers waiting, no buyer. Limits of 5%, 10% and 20%.)
3. **Normal, by size, since April 2016:**

| Company size (Nifty lists of the date) | Stuck on a usual day | On 23 March 2020, the worst day | Worst day since 2021 | Stuck 3 sessions or more in a row | Middle loss while stuck |
|---|---|---|---|---|---|
| Large (100) | 0.05% | 5% | 3% | 11 times, 3 companies | -23% |
| Middle (150) | 0.13% | 15% | 3% | 40 times, 19 companies | -23% |
| Small (250) | 0.41% | 26% | 5% | 264 times, 87 companies | -18% |
| Micro (250, from Oct 2021) | 0.32% | not held | 8% | 68 times, 37 companies | -14% |

   In plain terms: own ten small companies for a year and, on the ten-year average, one of them locks you in for three sessions or more. It has become rarer: 54, 58 and 88 such spells among small companies in 2018, 2019 and 2020; 6, 7, 5 and 4 in 2023 to 2026. The longest: 51 sessions (Cox & Kings, 2019, -93%), 30 (Future Retail, 2022, -77%), 28 (Vakrangee, 2018, -76%), and among the largest hundred 23 sessions (Adani Total Gas, 2023, -81%).
   **What people get wrong:** the market as a whole did not shut, even in March 2020; single companies do. The danger is one name, not the index.
4. **Does not tell.** Shares with futures have no fixed limit, so large companies look easier partly by rule. A limit close can still have some trading. Companies outside the 750 are not in the table and are probably worse; not measured.
5. **Show.** One sentence plus this table folded; the daily count only when it passes 2% of the 500. Changes daily, matters a few times a decade.
6. **Sure: 85.** `raw_daily_2010_on` (invented holiday sessions removed), dated Nifty lists. The count depends on price rounding; the eight longest spells were read one by one and look real (each lost 65% to 93%).

## 3. It is down 15%. Should I get out before it gets worse?

1. **Question.** "It has already fallen a lot. Is this the start of something worse?"
2. **Today.** The Nifty 500 is 3.4% below its best close ever (26 Sept 2024). It was last down 15% on 14 Feb 2025; it fell 4% more and took 22 months from that day without a new high so far.
3. **Normal.** Since June 1999 the index has closed 15% below its high for the first time in **10 separate falls**:
   - In 8 of the 10 the rest of the fall was 0% to 21%; the index was higher a year later in 7 of those 8.
   - In 2 of the 10 (March 2000 and Jan 2008) it lost **another** 62% and 56%, and took 58 and 76 months to make a new high.
   So at the moment it hurts, the odds favour waiting and the rare case is ruinous. Nobody can tell the two apart on the day. The honest use is before the fall: own no more than you could hold through the bad two in ten.
   And the days people miss: of the 20 best days since 2000, 18 came while the index was over 10% below its high, and 11 fell within ten sessions of one of the 20 worst. Without the 10 best days the money grew 9 times instead of 20. (Missing the 10 worst gives 51 times: true as well, and just as impossible to do.)
4. **Does not tell.** Ten cases. The five since 2010 were all higher a year later; the two ruinous ones are both before it. An investor who needs the money inside three years has no such comfort.
5. **Show.** Ten small lines from the day of "-15%", two of them red. A sentence on usual days; brought to the first screen only when the index is 10% or more down. Changes a few times a decade.
6. **Sure: 88.** `nifty500_nifty50_1999_on`; closes before 2012 unverified against the exchange.

## 4. And if I owned ordinary shares, not the index?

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

## 5. How risky is it today, beside other times?

1. **Question.** "Is this a calm market or a dangerous one?"
2. **Today.** Ordinary. Over the past three months the index swung at a yearly rate of 13.9%; the middle since 1999 is 16.2%, since 2010 today is exactly the middle. 2026 had 8 days of a 2% fall or more (usual year since 2000: 7 or 8; since 2010: 5) and a worst day of -3.2%. The year's deepest fall was 14.8%; the usual year's is 14.6%.
3. **Normal.** In 22 of the 26 years from 2000 to 2025 the index fell 10% or more at some point **inside the year**; 16 of those 22 years still ended higher. 7 years had a fall of 20% or more. One company: in an ordinary year 9% to 25% of the 500 have at least one day of -10% or worse; 43% in 2015, 75% in 2020, 14% this year.
4. **Does not tell.** Calm is not safety: 2017 had no 2% fall at all, and 2018 followed. A calm index can hide rough single shares.
5. **Show.** One bar per year, the deepest fall inside it, this year marked. That is the best cure for alarm I know. Changes monthly at most.
6. **Sure: 92.** `nifty500_nifty50_1999_on`, `adjusted_close_2008_on`.

## 6. My monthly savings have gone nowhere for three years. Should I stop?

1. **Question.** "I put in money every month and have almost nothing to show for it."
2. **Today.** Three years of equal monthly payments into the Nifty 500 are 6.3% above the money paid in (24 Dec 2026). At the end of October it was 0.0%, at the end of November 10.5%.
3. **Normal.** The usual three-year result is +24%. It was as poor as now in five earlier spells: 2002-03, 2008-09, 2011-13, Feb 2016, 2019-20. Someone who paid in over the *next* three years ended ahead, in the middle case, after every one of them (+8% to +91%). But it was no better than any other time (middle +26% after poor stretches, +24% overall): **a poor stretch is no reason to stop, and no reason to double either.**
   After the best fifth of stretches the next three years ended in loss 14% of the time, after poor ones 2%. People do the opposite: they stop after poor years and start after good ones.
4. **Does not tell.** Five spells. No dividends. Cash and gold over the same months: see the strategist's item 10.
5. **Show.** One sentence with today's 1, 3, 5 and 10-year result of a monthly payer beside the usual (table in item 1). Monthly.
6. **Sure: 88.** `nifty500_nifty50_1999_on`, month-end closes.

## 7. How many shares do I need so that one mistake does not ruin me?

1. **Question.** "I own five shares. Is that risky?"
2. **Answer (random picks from the Nifty 500 of the day, equal money, held without change, 64 quarterly starts Jan 2010 to Oct 2025):**

| Shares held | Lost 20% or more in a year | Lost 30% or more in a year | Was down 25% at some point in the year | Below cost after three years |
|---|---|---|---|---|
| 1 | 24% | 15% | 35% | 36% |
| 3 | 15% | 7% | 24% | 24% |
| 5 | 12% | 5% | 20% | 19% |
| 10 | 9% | 3% | 17% | 16% |
| 20 | 7% | 2.5% | 15% | 14% |
| 50 | 6% | 2.4% | 14% | 13% |

3. **Normal.** Most of the safety comes by ten shares, nearly all of it by twenty. What is left (about one year in sixteen with a loss of 20%) is the market itself: more names do not remove it, only holding less in shares does.
4. **Does not tell.** Random picks, not a skilled or a careless choice; most people own shares that move together, which is worse than random. No costs, no dividends.
5. **Show.** One curve or this table. Never changes much: refresh yearly. The reader's own count could be marked on it.
6. **Sure: 88.** As item 4; 400 draws for each start.

## 8. It has halved. Is it cheap now, or is it broken?

1. **Question.** "This share is half its old price. Will it come back?"
2. **Today.** 17% of the Nifty 500 trade at half their three-year high or less (usual day: 14%).
3. **Normal.** Since 2010 a member halved from its three-year high 1,057 times (800 companies). It was back at the old high within one year in 10% of cases, within three years in 35%, within five in 48%. Three years on, 45% were lower still, 41% had halved again at some point, and only 35% had beaten the index over those three years (middle company +14%, index +53%).
   This is the commonest mistake I have seen: adding to a fallen share because the old price is remembered. The old price is not information.
4. **Does not tell.** The cases bunch in four falls of the market (2010-13, 2018-20, 2022, 2025-26), so they are not 1,057 separate lessons. An average says nothing about one company. The index held no such cases: it has always come back so far.
5. **Show.** One sentence: "Of ten shares that halved, about four were back in three years." Reference fact; refresh yearly. The count today: monthly.
6. **Sure: 85.** As item 4.

## 9. What does "small company" really cost in a bad stretch?

1. **Question.** "Small companies gave more. What was the price?"
2. **Today.** All three size groups stand 4% to 5% below their highs. Middle-sized last made a high on 13 Aug 2026; small ones not since 23 Sept 2024 (27 months), though up 7.5% in a year. All fell about 15% from January to March 2026, large and small alike.
3. **Normal, since April 2016:**

| | Result | Jan 2018 to March 2020 | Longest wait for a new high | Days spent 20% or more below the high |
|---|---|---|---|---|
| Large (100) | 3.3 times | -31% | 13 months | 2% |
| Middle (150) | 5.3 times | -44% | 35 months | 7% |
| Small (250) | 4.4 times | -61% | 40 months | 26% |

   Small companies fell twice as far as large ones, waited three times as long, and in the end gave less than the middle group. With items 2 and 12: that is also when they were hardest to sell.
4. **Does not tell.** Ten years, one deep fall. Indices drop their failures; an owner does not. No dividends.
5. **Show.** One line per size: how far below its high. Weekly at most.
6. **Sure: 90.** `all_nse_indices_history` + `recent`; the exchange's own index levels.

## 10. Is the market's money crowded into a few names?

1. **Question.** "Is everyone in the same few shares?"
2. **Today.** No, by both trading and gains; the crowd has moved to small companies instead.
   - The ten most traded of the 500 take 17% of its trading (21 sessions); the fifty most traded 44%. Usual since 2010: 23.5% and 58%. Only 8% and 6% of days were lower.
   - Gains of 2026: 197 of 497 companies are up, and 23 of them make half of all the gains. In the narrow years that number was 6 (2018) and 9 (2019); in the broad ones 32 (2017) and 45 (2023). Take away the ten largest gainers and the group's value change falls from -2.0% to -5.2%.
   - The 250 small companies take 23% as much trading as the whole 500 (they are part of it). The middle since May 2016 is 16%; the record, 29.7%, was on 17 Sept 2026; the low, 4%, was April 2020.
3. **Normal.** A narrow market (2018, 2019) meant most people lost while the index held. Today's problem is different: few rise, but the ones that rise are not all giants.
4. **Does not tell.** The small companies' share of trading has climbed for ten years (yearly middle 9% in 2019, 22% in 2024, 24% in 2026), so "record" is partly a trend, not an alarm. Ten-gainers sums use each company's full value, not only shares free to trade.
5. **Show.** One line: small companies' share of all trading since 2016. The "how many names made the gain" figure as a yearly bar. Monthly.
6. **Sure: 85.** `traded_value_2008_on`, share counts x printed closes, dated Nifty lists.

## 11. What is the new money doing: founders, foreigners, new companies?

1. **Question.** "Who is selling to me?"
2. **Today.** Three suppliers of shares, in rupees:

| | 2024 | 2025 | 2026 so far |
|---|---|---|---|
| Founders and controlling owners of the 500, value of the cuts in their stakes (our estimate; increases not taken off) | Rs 1.87 lakh crore | Rs 1.92 lakh crore | Rs 1.40 lakh crore (to Sept) |
| Foreigners on the exchange | sold 1.28 | sold 2.39 | sold 1.97 |
| Foreigners in new issues and placements | bought 1.21 | bought 0.74 | bought 0.94 |
| Domestic institutions | bought 4.41 | bought 6.51 | bought 5.16 (to Nov) |

   **The point:** foreigners sell old shares and buy new ones, and domestic institutions take the other side of both founders and foreigners. In November 2026 the sides swapped for a month: domestic institutions sold Rs 0.57 lakh crore.
   Young companies: those listed under a year are 6% of all trading and 5% of value; under three years 16.5% and 12%.
3. **Normal.** Founders' sales are large in rupees but not against the size of the market: 0.48% of the 500's value in 2024 and 2025, 0.35% in nine months of 2026; 0.91% in 2019 and 0.79% in 2017. So "founders are fleeing" is not in the figures. Biggest sellers in the last four quarters: LIC of India (Rs 32,495 crore, the government), Bharti Airtel (16,809), Adani Ports (8,300).
4. **Does not tell.** Founders' stakes are filed by quarter, so the sum uses the quarter-end price; family reshuffles count as sales. Increases in stakes are left out of the table: we estimate them at Rs 1.12, 0.47 and 1.11 lakh crore, less safely, as mergers are mixed in. The domestic row covers one exchange, the foreign rows both: do not subtract one from the other. "Domestic institutions" hides who inside them acts. Nothing on ordinary people's direct buying.
5. **Show.** One stacked bar a year: who sold, who bought. Quarterly for founders, monthly for the rest.
6. **Sure: 65** for founders (an estimate, not checked against disclosed sales), 88 for the flows. `promoter_holding`, `share_counts_since_1998`, `raw_daily_2010_on`, `foreign_daily_2016_on` (moved back one session), `domestic_2021_on`.

## 12. Is it getting harder to sell, slowly?

1. **Question.** "How much money changes hands in the companies I own, against what it was?"
2. **Today (21 sessions to 24 Dec 2026).** The middle large company trades Rs 298 crore a day, middle-sized Rs 101 crore, small Rs 48 crore, micro Rs 18 crore. Against the 2024 peak: 33% less for large, 38% less for middle-sized, 21% less for small, 24% less for micro.
3. **Normal.** In a crash week trading does not vanish. In the week to 18 March 2020 (index -18.7%) the middle large company traded 1.5 times its earlier average and the middle small one 0.74 times, which is what a small one does in any usual week. **The door narrows later, in the dull months.** From its busiest month to its quietest in the next two years, the middle small company's trading fell 81% (Jan 2018 to July 2019: Rs 11.9 crore to 2.3 crore a day), 66% (June 2021 to July 2022) and 54% (Aug 2024 to Dec 2025). Large companies: -34%, -58%, -55%.
4. **Does not tell.** Three cycles only. In rupees, so inflation and higher prices lift later figures. The other exchange is left out.
5. **Show.** Four lines by size (21-session average), today against its own peak of two years. Changes slowly: monthly.
6. **Sure: 90.** `traded_value_2008_on`, dated Nifty lists (middle and small from April 2016, micro from Oct 2021).

## 13. How often should I look?

1. **Question.** "Am I harming myself by checking every day?"
2. **Answer.** How often a look at the Nifty 500 shows a loss since 1999: daily 44%, weekly 42%, monthly 38%, yearly 25%, every three years 11%, every five years 1%. In 2026, 48% of days were down.
3. **Normal.** A usual day is a move of 0.6%, a usual month 4%, a usual year 17%. Today's direction says next to nothing about tomorrow's (same direction 55% of days since 2010, link 0.04). Foreign buying on a day tells nothing about the next day either (link 0.06), and it swaps sign one day in three.
4. **Does not tell.** Three- and five-year figures come from few separate stretches and one long rise.
5. **Show.** One sentence with seven numbers, near the top of the monthly part. Fixed fact; refresh yearly.
6. **Sure: 93.** `nifty500_nifty50_1999_on`, `foreign_daily_2016_on`.

## 14. (Round two) My share is stuck at its lowest allowed price. What happens next?

The Dashboard names one share of its list as stuck this month (Sigma) and stops there.

1. **Question.** "Nobody is buying my share today. How long does that last, and what comes after?"
2. **Answer.** Usually one day: 66 of 100 stuck shares were no longer stuck at the next close; 17 of 100 stayed stuck for three sessions or more, 7 for five or more. Since 2021 it is milder: 72, 11 and 3.
   When a spell of three sessions or more ended, the next day was a rise of 3% in the middle case. **That relief was not a recovery:** a year later the middle share was 9% lower while the index was 10% higher; 56% were lower, 25% had halved, 36% had beaten the index. Since 2021: -8%, 60%, 17%, 32%.
3. **Normal.** 2,222 spells in 355 companies of the middle, small and micro lists since April 2016; 372 of them (128 companies) lasted three sessions or more. After one or two stuck days the year was only a little poor (+5% against +12%).
4. **Does not tell.** Many spells belong to the same few companies (one count per company: middle result -7%, one in five halved). Nobody could have sold *inside* the spell. We hold no news, so not why.
5. **Show.** One sentence with five squares of 20 (free the next day, stuck three days and more). Reference fact, yearly; which shares are stuck today: daily.
6. **Sure: 82.** `raw_daily_2010_on`, `adjusted_close_2008_on`, dated Nifty lists.

**Recount for the strategist's item 9, on four trading days, as the Dashboard counts:** a fall of 3% or more came 71 separate times since June 1999 (three months or more apart). The index was another 5% lower within three months in 41 of 70 (59%; from any day 45%) and higher a year later in 53 of 69 (77%; any day 75%). A fall of 5% or more: 23 of 40, and 29 of 40. Use these, not the 15 of 21 counted by calendar week. Sure: 90.

**One figure for halved shares.** The Dashboard prints 36 of 100 back within three years; item 8 has 35. Print 36 everywhere.

---

## The first screen: three things, in this order

1. **How far below its high, and how long** (items 1 and 3): "The Nifty 500 is 3.4% below its best close, set 27 months ago." With the line since 1999.
2. **What the usual company did, beside the index** (item 4): "61% of companies are below their price of 1 January 2025; the index is 5% above." Most readers own the usual company.
3. **How a monthly saver stands after 1, 3, 5 and 10 years, beside the usual result** (items 1 and 6). It is the one figure about the reader rather than the market.

When the index is 10% or more below its high, item 3 (ten falls of 15%) and item 2 (can I sell?) move up. Not before: a warning shown every day is read on none.

## What a careful person checks here once a month (ten minutes)

- How far the index and the middle company are below their highs, by size (items 1, 4, 9).
- Own number of companies, and whether one of them is over a tenth of the money (item 7).
- Money traded in the smallest shares owned, against a year ago (item 12): could I be out in a day, taking no more than a tenth of the day's trading?
- Small companies' share of all trading (item 10): is the crowd running to the small ones?
- Any owned company stuck at its limit, or down 50% from its high (items 2, 8). Look at the business, not the old price.
- Every quarter: founders' stake and results of what one owns (item 11).

## What to ignore daily

Whether the index rose or fell; foreign and domestic buying of the day; how many shares rose and fell; the fear index (12.66, lower on only 15% of days since 2010, and a usual day moves it 2.6%); new highs and lows of the day. None of them says anything about tomorrow (item 13).
The share of companies above their 200-day average moves 1.4 points on a usual day and 8.5 in a month: a monthly figure too.

## Popular figures I would leave out

- **Daily foreign and domestic buying as a headline.** Looks like news, says nothing about the next day; our two files even disagree on the sign for December (found by the data expert).
- **A "market mood" score** (fear and greed). It hides what it adds up, and moves people at the wrong moment.
- **Biggest gainers and losers of the day.** An invitation to trade the least sellable shares.
- **Market value against national output, price to profit against 2008.** We hold no output figures, and our price to profit compares only from April 2021.
- **"Best days missed" alone.** Half a truth; it needs the worst days beside it (item 3).

## A reader would ask; our data cannot answer

- What is left after inflation and tax; what a bank deposit gave. (Gold, cash and bonds *can* be shown through funds traded on the exchange: the strategist found this, I had missed it.)
- How much people have borrowed to buy, and how much is bet in futures and options: the first thing I would look at before a fall.
- What ordinary people put in and take out each month; how many stopped their monthly payments.
- How wide the gap between buying and selling price is on a bad day: we hold closing data, not orders.
- Shares pledged by founders as security for loans: often why a share gets stuck at its limit.
- Which shares the exchange has put under special watch.

## Tried, and failed or too weak

- **"Sell at -15%, buy back above the 200-day average."** My test was faulty (it could buy back the next day), so no figure from it is used.
- **"Sell at -15%, buy back at a new high."** Always loses, by plain arithmetic: that proves nothing and is not used.
- **"Trading dries up in the crash week."** False for large and middle-sized companies. The drying up comes in the dull year after.
- **Small companies' share of trading as an alarm.** After its six yearly peaks (Jan 2018, July 2021, Dec 2022, Oct 2023, July 2024, June 2025) the small-company index stood -30%, -4%, +49%, +51%, +5% and +1% a year later. No rule. It also climbs over ten years. Shown as a fact only.
- **"The market is crowded into giants."** Not here, by any of three measures.
- **Industry crowding.** Banks and lenders are 26% of the 500's value (30 Sept 2026), as in 2019; capital goods 8.9% and metals 5.6% are at ten-year records, software 6.1% near its low (15.7% in Dec 2021). Up to 5% of the value of early years has no industry in our list, so I did not make it an item.

## Not checked

- Index levels before 2012 and the fear index against a source outside our files.
- The count of shares stuck at their limit against the exchange's own band list (we hold none): a share that ends the day at exactly -5% by chance is counted. Old names of companies were followed through the name-change list only.
- Founders' sales against the disclosed sales, one by one.
- Companies outside the 750, where selling is hardest.
- The November 2026 domestic selling and foreign buying against an outside source.
- Transfers between small and middle lists inside a stuck spell: a spell is cut in two if the company changes list.

## Compared with the others, once, after mine was finished

**Repeats theirs (same facts, computed separately):** the long wait since Sept 2024 (all three others); the usual company behind the index, 61% down over about a year or two (data expert 2, data scientist 2 and 7); the monthly saver (strategist 10); founders and foreigners (data expert 14 and 6, strategist 6); few giants (data expert 8). Where the subject is the same, use theirs for "today" and mine for "loss and wait by starting date".

**Agrees closely:** companies of Jan 2010 now below their price: 27% in both; shares fallen by half that came back in three years: 35% here, 37% there; middle calendar year's deepest fall 15% (strategist: 15%); small against large in 2026.

**Looks different, both right:**
- *Halved shares today:* 17% here (against the three-year high), 3% with the data scientist (against the year's high). Print one, and name the high.
- *Risk now:* "ordinary" here (three months), "very calm" there (December alone). Say both: ordinary quarter, calm month.
- *Best days beside worst days:* 11 of 20 here (within ten sessions, since 2000), 14 of 20 there (within 30 days, since 1999).
- *After a fall:* mine starts at -15% (10 cases, 2 ruinous), the data scientist's at -10% (16 cases, 4 fell over 20% further). Same message; one is enough.
- *Three-year or 27-month monthly saver:* +6.3% and +4.3%: other starting months, no clash.

**New here:** shares stuck at their limit by size (2), trading fading in the dull years (12), start-by-start loss and wait (1), what followed poor stretches for monthly savers (6), how many shares are enough (7), what small size costs in waiting (9), small companies' share of trading (10), founders' cuts in rupees (11).
