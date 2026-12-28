# Vote: data expert

Marks: beautiful / useful / new. "Daily" = I can keep it true every evening.

| Part | Vote | Marks | Where, and why |
|---|---|---|---|
| B1 | IDEA | 2/2/1 | One line under A's headline: "level with the market", underlined in chart colours. Fix "level" as within 1 point |
| B2 | NO | | A already gives these answers |
| B3 | TAKE | 3/3/2 | Replaces A's live chart. Daily; 9.2 points on 25 Nov checked |
| B4 | IDEA | 2/2/1 | Only the change bars, into A's rows. Its room ignores the 90th-place rule |
| B5 | IDEA | 2/2/2 | Beside the four-day fall. Count four-day moves: weeks give 8 a year, A says 13 |
| B6 | TAKE | 2/2/1 | Replaces "Dates ahead". Daily; adds market holiday |
| B7 | NO | | Shows size indices as if they were the list's moves |
| B8 | TAKE | 3/3/3 | Replaces A's dots. Daily; let the scale stretch for the smaller list |
| B9 | TAKE | 2/3/3 | With B8. Recompute yearly |
| B10 | IDEA | 3/2/2 | Mark the live start on A's picture; stop the replay there. Today "-1.6%" (replay) sits near "-1.1%" (live) |
| B11 | NO | | Any starting day picks the answer. See fact 2 |
| B12 | IDEA | 1/2/0 | Turn A's four lines into questions |
| B13 | TAKE | 1/3/1 | Replaces A's paragraph; dates read from the files. Add foreign money and profits |
| C1 | IDEA | 2/2/1 | A band only. Count trading days, not "6 days old" |
| C2 | TAKE | 2/3/1 | Replaces A's two large numbers, which compare three months with four days. Start December at 30 Nov, as A's table does |
| C3 | TAKE | 3/3/2 | Added above the 20 rows. "Expensive?" needs its own date and split-corrected profits |
| C4 | IDEA | 1/2/1 | Trading size on every row, open. Prices belong on Actions |
| C5 | TAKE | 2/3/2 | Replaces A's warning lines; each fact already carries its text |
| C6 | NO | | A's boxes say it |
| C7 | NO | | A's heading says it |
| C8 | IDEA | 2/2/0 | The tag, not the box |
| C9 | NO | | B8 does it better |
| C10 | TAKE | 2/2/3 | Added after "Large companies did the lifting". Daily; code picks the two largest changes |
| C11 | NO | | A says it in one sentence |
| C12 | NO | | B6 does it |
| C13 | IDEA | 2/3/3 | Added, all open: halved shares, how many shares, forgetting the top 20. Drop those shown elsewhere |
| C14 | TAKE | 1/1/0 | Added at the foot |

## 1. New facts
1. `list_is_expensive`: "What am I paying for these 20?" 87 times yearly profit against 31.
2. `middle_company_profit`: "Are companies earning more?" +18%. Nine quarters, no chosen starting day, so it does B11's job honestly. Changes once a season: print the quarter.
3. `fear_index_range`: "How big a move is normal next month?" 3.7% either way. Daily; read "held 7 in 10" from today's level.

## 2. Do not lose
A's 20 rows: least room first, with the nearest of all three rules named. No other design measures room correctly.

## 3. The risk in mixing
The same thing counted two ways on one page: 8 or 13 a year, +2.6% or +3.0%, 57th or 58th, -1.1% or -1.6%. Avoid it with one table of definitions: each figure computed once, every sentence and picture reading it. If a source is late, that part says so and the rest stays.

**One fault already in A.** "₹32,000 Cr so far in December" uses the depository's dates, one trading day late. It includes ₹10,146 Cr from 30 November. By trading day, 1 to 24 December is **₹20,470 Cr**. Print that, or write "as reported". The 11 months before shift too. For the statistician to rule on.

## 4. An idea none has
**"Three shares made December's gain."** Approved `december_holdings` holds the points each share added: Sai Life 1.18, Laurus 0.77, Pearl Global 0.64. Together 2.59 of the list's 2.62; the other 17 cancel out. Draw 20 steps from 0 to +2.6%. It works daily for all three lists: in the smaller one, one share added 2.2 points and Ratnaveer took away 2.0. Put `two_shares_make_the_year` beside it: this is usual, so leaving out one share can change the result. Steps start at the 1 December purchase; say so.
