# Actions page: what the data expert would put on it

Main case: the portfolio picked from the Total Market. Closes to 24 December 2026 (25th a holiday). Next check: close of Wednesday 30 December. Trades: close of Thursday 31 December.
**How far my rebuilt ranks can be trusted.** From prices alone, the score in facts.md (weights 0.1, 0.3, 0.3, 0.2, 0.1 for 1, 3, 6, 9, 12 months, extremes cut at three standard deviations):

| Against the held ranks of | Same names in the best 20 | In the best 90 | Usual gap within the best 90 |
|---|---|---|---|
| 24 December | 19 | 87 | 4 places |
| 1 month ago | 17 | 88 | 5 |
| 3 months ago | 18 | 82 | 7 |
| 6 months ago | 16 | 86 | 8 |

It also gives 215 of the 240 names on the twelve real lists of 2026, and 81 of the 86 real sales. Counts "over 59 checks" below are this rebuild, January 2022 to November 2026, under the new selling rule, with the members of each date.

## 1. "Is this list final?" (ordinary evening)
2. **Answer.** No, and the page must say so first. Compared with the list of the check evening, over 59 checks:

| Sessions before the check | A sale shown was still a sale | Final sales already shown | A purchase shown was still bought | Whole list the same |
|---|---|---|---|---|
| 10 | 80 in 100 | 50 | 46 | 0 of 59 |
| 5 | 82 | 69 | 59 | 0 of 59 |
| 3 (where 24 December stands) | 84 | 78 | 67 | 1 of 59 |
| 1 | 89 | 91 | 78 | 9 of 59 |

3. **Normal.** A share shown as leaving mostly leaves. A share shown as coming in is close to a coin toss ten sessions before.
4. **Does not tell.** Which of today's names will change.
5. **Show.** One sentence above the list ("if the check were today"), with the date of the check. Purchases as a short queue, not as a list of names. Daily, on ordinary evenings only.
6. **Sure: 85.** Long price file, `index_membership_history.json`, `eng.py`, `d6.py`.

## 2. "What would the rules do if the check were today?" (ordinary evening)
2. **Answer.** On the 24 December closes: nothing. No share leaves, so none comes in. All 20 are above their 200-day average, within 20% of their one-year high, and inside rank 90 (worst 58; on the site's own later ranking of 28 December, worst 70).
Under the rule that ended with the 1 December list, four would leave: Allied Blenders, Shyam Metalics, Sigma Advanced, Welspun Living.
First in the queue if a place opens: Navin Fluorine (rank 8), Glenmark (9), Akums (14), Force Motors (16).
3. **Normal.** Under the new rule about 5 shares change in a month (8 in 10 months: 3 to 8). A check with no change came once in 59. So "nothing" today is unusual, and may not last to the 30th.
4. **Does not tell.** Whether the four that the old rule would drop will do well or badly.
5. **Show.** A plain sentence "today: 20 stay, 0 leave", then the queue. Daily.
6. **Sure: 90** for today, 80 for the usual number. `rankings/total_market_750.parquet`, `holdings_december_2026.csv`, `detail/README.md`.

## 3. "What does each line rest on?" (all three days, check evening above all)
2. **Answer.** Six inputs, each with its own date. For Sigma Advanced, the share closest to leaving:

| Input | Value | Of which day |
|---|---|---|
| Exchange close | Rs 947.20 | 24 December |
| 200-day average | Rs 690.0 (my own) | 24 December |
| One-year high (closes) | Rs 1,130.60, so the line is Rs 904.50 | 5 October |
| Rank | 50; leaves past 90 | 24 December |
| In the index | yes | member list, last changed 5 December |
| Bought | 1 December at Rs 1,023.60 | plays no part in the rule |

3. **Normal.** Every line of a plan has the same six inputs. In the past 59 checks sales came from: rank (51 in 100), the one-year high (40), the 200-day average (7), leaving the index (2).
4. **Does not tell.** Anything about the company: no result, no news, no debt.
5. **Show.** One row per share; on a tap, this small table with "the line that decided". Fixed on the check evening.
6. **Sure: 90.** Ranking table, long price file, `d6.py`.

## 4. "What can still change it?" (ordinary evening and check evening)
2. **Answer.** Until the check close, everything. After it, the list is fixed; only the price at which it is carried out moves.

| Event | How often, counted | Effect |
|---|---|---|
| Prices | every day | rank and lines |
| A quarterly result between the check close and the trade | 13 of 606 trades; all at the checks of January, April, May, July and October | price only, not the list |
| Bonus, split, rights or split-up in a held share | 7 in 500 share-months | none if prices are restated the same day; a false "sale" if not |
| Ex-dividend on the trade day itself | 1 of 278 trades | small |
| A share leaves the index | 5 of 303 sales | leaves whatever its rank |
| Half-yearly change of the index (last days of March and September) | 34 to 59 names each time | the 30 March 2027 check falls on it |
| A member without a close on the check day | 7 of 59 checks, one share each; never a held or bought one | rank a day old |
| Stuck at the daily limit | item 7 | the trade cannot be done |

3. **Normal.** Nearly all changes come from prices alone.
4. **Does not tell.** Suspensions and sudden index exits: they are announced a few days before, or not at all.
5. **Show.** Not as a table for the reader: one sentence on ordinary evenings, and a mark on the row only when one of these is really due.
6. **Sure: 80.** `results_filings.parquet`, `corporate_actions.parquet` (from October 2024), membership history, long price file.

## 5. "Is anything announced for these shares before the trades?" (now to 31 December)
2. **Answer.** Nothing in our files, for the 20 held and the first ten in the queue: no board meeting, no bonus or split, no index change. No holiday either: 28, 29, 30 and 31 December are all sessions. One thing has already happened: Sigma Advanced has been in the exchange's delivery-only series since 11 December (bought shares must be taken, no same-day resale).
First dates after: **Kotak Mahindra Bank, results, 23 January.** Navin Fluorine (queue), results, 28 January, the next check day itself.
3. **Normal.** December is quiet. January is not: on average 6 of 20 held shares report in the ten sessions before the January check. A year ago, of today's 20, seven had reported before the close of 28 January, one (Gland) that same evening, twelve later.
4. **Does not tell.** Results dates not announced yet: most come a week or two ahead.
5. **Show.** A date mark on the row, only when there is one; "nothing announced" once, above the list. Daily.
6. **Sure: 80.** `board_meetings.csv` (75 meetings from 24 December on, last one 12 February), `corporate_actions_log.json` (checked 28 December), `holidays.csv`. The action list itself stops at 11 December.

## 6. "How close is a line to tipping?" (ordinary evening, check evening)
2. **Answer.** In rupees and places:
- Sigma Advanced leaves with a fall of 4.5% (to Rs 904.5). It fell that much within four sessions in 21 of 100 cases over the past year.
- Cupid: 7.2% (Rs 376). Shyam Metalics: 11.6%. Everyone else over 12%.
- By rank, Allied Blenders swings most: about 11th on 3 December, 90th on 21 December, 53rd on 24 December.

Ranks near the middle are packed: 1% on the close moves Shyam Metalics by 4 to 10 places, 5% by 20 to 48.
3. **Normal.** If every close were off by a mere 0.2%, as between two exchanges, 19 of 100 lists would have at least one other name; at 0.1%, 9 of 100. October 2026 was such a case (facts.md).
4. **Does not tell.** Which way it will tip.
5. **Show.** "Closest to a line" as a short sorted list, distance in percent. Daily. On the check evening: a mark "decided by a hair" where rank 90 or the last place was missed by under a place or two.
6. **Sure: 80.** `rankings/total_market_750.parquet`, `d7.py`, `d9.py`.

## 7. "At what price, and can it be done?" (check evening, evening after)
2. **Answer.** The plan is made on one close and carried out at the next. Between the two a share usually moves 1.8% either way (purchases) or 1.6% (sales); 9 of 100 purchases moved more than 5%.
Trades that could not have been done, stuck at one price all day against the reader: 1 of 575 in the rebuild. In the real record of 2026: 3 of 192 (Sigma Advanced bought 1 October; HFCL and STL Tech sold 2 November). Another 6 of 575 closed at their limit, where a late order waits in a queue.
3. **Normal.** One such trade every few months, more likely in small shares.
4. **Does not tell.** The price an order at 3:25 pm gets: the official close is set by the exchange's own method, not by the last trade.
5. **Show.** On the check evening: close of today, and "the record uses tomorrow's close". On the evening after: both prices beside each other, and a mark on a share that was stuck.
6. **Sure: 85.** Raw daily prices, `detail/trades.csv`, `d7.py`. 31 trades of renamed companies could not be tested.

## 8. "How can I check the plan afterwards?" (evening after)
2. **Answer.** From prices alone, nearly: my rebuild gave 18 of 20 names of a list on average, and 81 of 86 sales. To check it fully a reader needs what the site knew that evening, saved and unchanged: the time, the 750 closes, the member list, the ranks to 90, the lines, the names skipped and why.
Today's files hold none of this for a check evening. Only November carries a fingerprint, taken a month later.
3. **Normal.** A plan nobody can date proves nothing. One saved at 8 pm on 30 December, before the trade close on the 31st, does.
4. **Does not tell.** Whether the plan was good.
5. **Show.** "Saved 30 December, 8:04 pm" with a file to download, and later the same plan with the prices of the 31st filled in. Monthly.
6. **Sure: 90.** `record_*.json`, `detail/rebalance_lines.csv`, `d7.py`.

## 9. "I am a day late, or I missed the month." (check evening, evening after)
2. **Answer.** On average it cost nothing that can be told from chance. All trades one session late: 2.5 points a year less. But three or five sessions late: 0.6 less, ten late: 0.7 more. No order in it.
Skipping one month's changes: over 57 months the shares bought and those sold differed, in the month after, by next to nothing for the portfolio (average 0.03 of a point); in 29 of 57 months skipping was the better luck. One month in five it mattered by 2 points or more, either way.
3. **Normal.** The rule earns or loses over many months; a single change is a small bet.
4. **Does not tell.** What several missed months in a row do, or the cost of a first purchase made mid-month.
5. **Show.** One quiet sentence on the evening after. No countdown, no alarm. Changes yearly.
6. **Sure: 75.** `d9.py`; five years, one market. The size of the base return is not for print (facts.md has the official years).

## 10. "Can I put my own shares through the same rules?" (any day)
2. **Answer.** Yes, for a share that is in the list, and the answer will usually be "would leave". Of the 750 members on 24 December only 93 would be kept:

| If held today | Shares |
|---|---|
| Below the 200-day average | 468 |
| More than 20% below the one-year high | 22 |
| Past rank 90 | 167 |
| Kept | 93 |

What can go wrong with a reader's own list: 1,471 of the 2,676 companies on the exchange's list are in none of our rankings: the page must say "not ranked", not "sell". 17 members have less than a year of prices; their rank uses only 3 or 4 of the 5 periods. After a bonus or split the reader's old share count is wrong. The buying price and tax play no part in the rule.
3. **Normal.** A mark of 12 in 100 kept is what the rule is: it wants the strongest eighth or so. It is no judgement of the company.
4. **Does not tell.** Whether the reader should sell. The page describes a rule.
5. **Show.** One line per share: rank, the three distances, "inside" or "outside the rule". Never "sell". Daily.
6. **Sure: 85.** Ranking tables, `listed_equities.csv`, `d8.py`.

## 11. "How many orders, and for how much?" (check evening)
2. **Answer.** In a usual month about 10 orders (5 out, 5 in), at most 24. Kept shares get no order since December. A new share does not get 5%: the new ones share what the sold ones free. In December that was 4.67% each.
Example: if only Sigma Advanced left, its 4.2% would go to one new share. One share of Navin Fluorine costs Rs 12,005: under about Rs 2.9 lakh in all, not even one can be bought.
3. **Normal.** Cost taken by the record: 0.15% of each order.
4. **Does not tell.** The reader's own amounts and broker's charges.
5. **Show.** Weight per new share, and a box for one's own total that turns weights into whole shares. Monthly.
6. **Sure: 90.** `holdings_december_2026.csv`, `detail/holdings_now.csv`, `d9.py`.

## 12. "Is this the first list under the new rule, and what is different?" (30 December only)
2. **Answer.** Yes. From this list a share may slip to rank 90 (was 40) and is judged by its 200-day average (was 50). In the rebuild that means about 5 changes a month instead of 8.5. Two more changes come together with it: trades now fall on the last session of the month, and since 1 December kept shares keep their weight.
3. **Normal.** The first list under the wider rule starts from 20 shares that passed the stricter one a month ago, so few leave.
4. **Does not tell.** That the new rule is better: facts.md shows it ahead in four of five years and behind in 2026, by 2 to 5 points each time.
5. **Show.** One dated sentence, this month and next; then it moves to the rules page.
6. **Sure: 90.** `facts.md`, `d6.py`.

# Three short lists

**A reader would ask, our data cannot answer**
- Was the plan really saved before the trades? No file shows it yet; from 30 December on it could.
- What is each share's daily limit now? Not in the files; only seen when a share is stuck.
- Will a share be dropped from the index soon, or be suspended?
- What would my own tax be on these sales?
- What is the ranking tonight? The files end on 24 December.

**Tried and dropped**
- The exact history of ranks: 4 to 8 places off within the best 90, good for counts, not for printing.
- One number for "the cost of a day's delay": it changes sign with the number of days. Chance.
- "How sure is tonight's list" as a percentage: a table by days before the check is more honest. No past check had 0 sales shown three sessions before, so today's case has no example.

**Not checked**
- Real closes of the second exchange; the 0.2% is an assumption.
- The exchange's present way of setting the close.
- The index list against its notices after 5 December.
- The order of the queue against the site's own plan for sector limits (healthcare holds 4 of 20 now, so there is room).
- The plans of the Nifty 1000 and the smaller companies: the second would meet stuck shares more often.
- Sector names are today's, not those of each date.
