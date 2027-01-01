# Actions page: the evening of the check, the day after, and the nineteen evenings between

Fund manager, 29 Dec 2026. Prices to 24 Dec. The portfolio of 20 picked from the Total Market is meant throughout.
**How the past was counted.** The site's ranking rebuilt day by day, December 2021 to December 2026 (score as in facts.md, members of each date, at most 8 shares of one industry). **How close:** the 750 ranks of 24 Dec are the same (middle gap 0, best 90 identical); a month ago 99% within 5 places. The 3- and 6-month columns differ by a middle 16 to 18 places (30 or 31 of the best 40 shared); against the ranks written in the trade file the middle gap is 1, the largest 12, all year. Fed with the record's own holdings it picks **229 of the 240** shares the record held in its 12 lists. So it is safe for counting; no figure of return should go on the page from it.
"New rule" = from 30 December: check on the month's second last session, trade on the last. 59 past checks counted with it; about five years, one market.
Scripts a1 to a9 and eng.py here. Days: O = ordinary evening, C = check evening, A = evening after. In each item the heading is point 1.

## 1. Is tonight's list the list? (O)
2. No. In 59 past checks the full list (what leaves and what comes) seen beforehand was exactly the final one: **1 evening before 5 times, 3 before once, 5 before never, 10 before never.**

| Sessions before | Shown sales that happened | Final sales already shown | Shown purchases that happened | Final purchases already shown | Names of 20 that differ |
|---|---|---|---|---|---|
| 1 | 88% | 89% | 76% | 77% | 1.8 |
| 3 | 82% | 77% | 64% | 60% | 2.9 |
| 5 | 82% | 67% | 59% | 49% | 3.4 |
| 10 | 79% | 49% | 45% | 27% | 4.4 |
| 19 | 76% | 15% | 27% | 5% | 5.2 |

   On 24 Dec (three sessions before): **nothing leaves, nothing comes.** On 21 Dec ABDL was past rank 90 and NAVINFLUOR would have come in; the next evening it was undone.
3. **Normal:** a holding's rank moves by 9 places in 3 sessions (middle), by 48 or more one time in ten. An empty list is unusual: three sessions before, no past check looked empty, and only one ended so. The reason now: the strict old rule cleaned the list on 30 November, four weeks ago.
4. **Not told:** which way tonight's list will turn.
5. **Show:** on O the word "not decided", the date it will be, and only what has crossed a line. **No list of purchases before the check evening**: five sessions before, four in ten of the names would be wrong.
6. **Sure:** 90. a6, a9.

## 2. What exactly is done, and with what sums? (C)
2. The shares that stay **are not touched**. What the sold shares bring is split equally among the new ones. On 1 December six went out and brought 28.04% of the money, six came in at 4.67% each. For a holder of (whole shares, rounded down):

| Money | Freed | For each new share | Left over |
|---|---|---|---|
| Rs 1 lakh | 28,040 | 4,673 | 2,066 (7%) |
| Rs 5 lakh | 1,40,200 | 23,367 | 3,940 (3%) |
| Rs 10 lakh | 2,80,400 | 46,733 | 3,719 (1%) |

3. **Normal:** a new share starts at 4.5% (3.2% to 6.1%), not at 5%; 23% of the money moves at a check. No fresh money is needed.
4. **Not told:** whether a broker lets the reader buy with the day's sale money before it arrives.
5. **Show:** a table of orders: out (share, weight), in (share, weight), stays. A box where the reader types their amount turns weights into whole shares, in the browser, and names the remainder. Say "the model does", never "sell".
6. **Sure:** 95 on the rule (all 14 kept weights on 1 Dec match to the fourth digit), 90 on the range. `rebalance_lines.csv`, a4, a6, a8.

## 3. How near is each share to leaving? (O)
2. On 24 Dec none is past a line. Nearest: SIGMAADV, 5% above the "20% below the high" line, rank 50; CUPID 7%; then by rank SHYAMMETL 58, ABDL 52, WELSPUNLIV 45. Sixteen stand within rank 40.
3. **Normal, three sessions before a check, 59 checks:** within rank 40: 2 of 100 left. Rank 41 to 60: 10. Rank 61 to 75: 24. Rank 76 to 90: 37. Less than 5% above a price line: 29. Already past a line: 82.
4. **Not told:** a rate for many shares says little about one.
5. **Show:** one row per share: room to the price line, rank against 90, a mark when past. Sorted by nearness. The six rates as one small table under it, once.
6. **Sure:** 85. a7, `gates.csv`.

## 4. How many will change this month? (O, C)
2. Under the new rule about **5 of 20** (mean 5.2). In 59 checks: none once, 1 or 2 six times, 3 to 5 in 27, 6 to 9 in 23, ten or more twice (most: 11). Under the old rule: 8.8, and never fewer than 3.
3. **Normal:** last 12 months in the count: 2, 5, 4, 4, 7, 3, 6, 6, 3, 0, 2, 5. The record under the old rule: 4 to 14. Of 306 departures, 60% were for rank, 40% for price; leaving the index 3.
4. **Not told:** tomorrow's number.
5. **Show:** one sentence: "Usually 3 to 9 of 20 change; last time 6." Monthly.
6. **Sure:** 85. a5, a6, `trades.csv`.

## 5. A share is past the line tonight. Does the model wait? (O)
2. Yes, it acts only at the check. That is the usual state: on **91% of ordinary evenings at least one of the 20 was past a line**, and **36% of those that crossed were back inside at the check.**
3. **Normal:** waiting (11 sessions in the middle) against selling at the next close made no difference that can be told from chance: -0.15% a case, once the portfolio's own move is taken off. But 13 of 457 fell 15% or more while waiting.
4. **Not told:** a share locked at its limit does not wait for anyone (RATNAVEER, smaller companies: -42% in three sessions to 24 Dec).
5. **Show:** the mark "past the line since (date)", with one sentence on how often that was undone. No alarm colour: nothing is due.
6. **Sure:** 80. a6, a9.

## 6. I am late, or I missed a month. What did that cost? (A, O)
2. **Late:** 1 session -0.10% a month (worse in 39 of 58), 2 sessions -0.12%, 3 -0.09%, 5 and 10 nothing. The record's own year done one session late: +53.8% instead of +54.9%. **Missed one check altogether:** by the next one the average difference was -0.02% of the money, between -3.9% and +3.2%; worse in 29 of 58. Checking only every second month gave 25% a year, every third 20%, each month 22%: no order in it.
3. **Normal:** a month's result swings by many times that. A cost of a day late may exist, but is not proven.
4. **Not told:** several misses in a row in a crash; five years hold one long fall.
5. **Show:** one sentence on A and for the ten sessions after: "Done late or left out once, the past shows no clear cost." It takes pressure from the reader and is true.
6. **Sure:** 80. a5, a9, r5.

## 7. Can the trades be done at that price? (C)
2. Mostly. Of 192 trades of the record this year **3 were locked at the day's limit all day** (SIGMAADV bought 1 Oct; STLTECH, HFCL sold 2 Nov) and 2 more closed at it (THANGAMAYL sold 3 Aug, SIGMAADV bought 1 Dec). On the trade day a share ranged over 4% (middle), and its average price lay 0.6% from the close, more than 2% in 7 of 100. Between the list's close and the trade's close it moved 1.5%, more than 5% in 6 of 100.
3. **Normal:** over five years and the new rule: 1 locked, 3 at the limit in 582. This year was worse: more small companies, more in the restricted segment (SIGMAADV still is).
4. **Not told:** the closing auction. As far as I know the exchange has one since August for shares with futures; 6 of the 20 have futures, in the smaller companies none. For the others the close is an average of the last half hour. To be checked before a word is printed.
5. **Show:** on C, a mark at any share that closed at its limit or is in the restricted segment. On A, "locked: this price could not be had", with the next close beside it.
6. **Sure:** 90 on counts (30 of the 612 five-year trades not found, old names), 50 on the auction. a6, a8, r4.

## 8. What has been done, and how does mine compare? (A)
2. The last one, 1 December: out SGMART, ACUTAAS, SHILPAMED, SKYGOLD, DIACABS, SYRMA; in ABDL, GREAVESCOT, KOTAKBANK, PGIL, SHYAMMETL, SIGMAADV; 14 stayed; cost 0.08% of the money. For 31 December the page can say this from that evening's closes.
3. **Normal:** a reader's price will differ by about half a percent on each trade, both ways; over a check that is about 0.1% of the money.
4. **Not told:** whether the new ones are good: bought beat sold in 5 of the last 11 checks.
5. **Show:** the list as done: price, the day's average price beside it, the rule that applied, how long held and with what result. It stays until the next check evening, folded after a week.
6. **Sure:** 95. `trades.csv`, a8. From 1 January each check is a recorded one.

## 9. What do the rules say about my own shares? (O)
2. Almost always "would leave". On 24 Dec **88% of the 750 shares** fail (62% under the 200-day average, 57% more than 20% below the high, the rest past rank 90). Of the Nifty 50, **45 fail, 22 by price, 23 only by rank**; ETERNAL, KOTAKBANK, BSE, SUNPHARMA and ICICIBANK pass.
3. **Normal:** 88% is also the five-year average. The test asks "is it among the 90 strongest", which most good companies are not on most days.
4. **Not told:** see item 10. A share outside the 750 gets no answer; one listed in the last months a shaky one.
5. **Show:** three separate answers per share (200-day average, distance from the high, rank of 750), not one verdict, and beside them "of all 750 today, 12 in 100 pass all three". Nothing typed leaves the reader's device.
6. **Sure:** 95 on counts. a7.

## 10. What did it mean when a share failed? (O)
2. Little for one share. After failing, it **rose in 50% of next months and 59% of next years.** Average next month: +1.2% for those that failed, +1.9% for those that passed; passed was ahead in 36 of 59 months. Next three months: 10 of 19 separate periods. Next year: 2 of 4.
3. **Normal:** all shares +1.3% a month in these years. The difference is about what chance could do (1.98 where 2 is the usual bar), and it holds for baskets, not for a share.
4. **Not told:** the reader's buying price, tax, reason for holding, what else they own; fifteen shares of one industry pass one by one.
5. **Show:** this sentence directly under the reader's own results, same size: "Of shares that failed, half rose the next month." Yearly.
6. **Sure:** 80. a7.

## 11. When do I have to look again? (O, A)
2. Check **30 Dec**, trades **31 Dec**. 2027: 28/29 Jan, 25/26 Feb, 30/31 Mar, 29/30 Apr, 28/31 May, 29/30 Jun, 29/30 Jul, 30/31 Aug, 29/30 Sep, 27/28 Oct, 29/30 Nov, 30/31 Dec. In between, about 19 sessions with nothing to do.
3. **Normal:** 19 to 23 sessions a month. Of the 20 holdings only KOTAKBANK has a results date on file before the January check (23 Jan); most will announce theirs in the coming weeks.
4. **Not told:** holidays called at short notice.
5. **Show:** on O the page opens with one line: "Nothing is due. Next check: Thu 28 January, trades at the close of Fri 29." Then items 3 and 5, smaller. A calendar file for the reader's phone would serve better than a daily visit.
6. **Sure:** 90 (`holidays.csv`; the first four agree with facts.md).

## 12. Who would come in? (C; not on O)
2. On 24 Dec no place is free. In line stand NAVINFLUOR (rank 8), GLENMARK 9, FORCEMOT 12, AKUMS 13, RUBICON 17, ETERNAL 18: all six rank better than eight of the twenty held.
3. **Normal under the new rule:** a holding is not replaced because something better appears; it must fail first. The old rule had the same principle with a nearer line. Readers will ask why rank 8 is not held; that is why this item exists.
4. **Not told:** that a waiting share is a good one; at 5 sessions before, half the final newcomers were not yet in sight.
5. **Show:** on C with the list; on O at most the sentence on why a high rank is not enough, with no names: a list of names reads as a tip.
6. **Sure:** 85. a9.

---
## A reader would ask, our data cannot answer
- Does my broker give the sale money the same day, and what does it charge per order?
- What price would I have got at the open or in the auction? No opening prices, no order book.
- Tax on these very sales for me.
- Why did the share fall? No reason in any file.
- What happens with a split, merger or suspension between list and trade: the actions file stops on 11 December and has no case here.

## Tried and failed
- Finding a cost of a missed check: none.
- Selling at once when a line is crossed instead of waiting: no gain.
- A better rhythm than monthly: two months beat one, three did worse; chance.
- An evening on which the preview is good enough to show as a list: even one session before, only 5 of 59 were exact.

## Not checked
- Closing auction and settlement rules (from memory, no web).
- Where eleven of 240 names differ from the record (five of them on 1 April; probably shares just listed). My ranks before December 2025 against any held rank.
- The same counts for Nifty 1000 (members on file only since 30 October) and the smaller companies (no member history): there only 100 shares pass, so expect fewer rank sales and more price sales.
- Tax in items 5 and 6. Restricted-segment entry on past trade days.
