# The Actions page: 12 questions, from the strategist

Closes to 24 December 2026. Notes: `actions_notes.md`; scripts `a1` to `a7`, `acts.py`.

**How it was counted.** I put the rules of 30 December on every past check (list at the month's second last close, trades at the next close) with the index members of the time: **Total Market, 60 checks** since December 2021, and **Nifty 500, 191 checks** since January 2011. The two lists overlap, so they are not two independent proofs. This is a replay, not the site's record: no real check has yet run under the new rule.
**How close the rebuilt ranks are.** Against the held ranks 1, 2, 3 and 6 months ago: correlation 0.998, middle difference 2 places among the first 100, 87 or 88 of the best 90 the same. Trap: the held "earlier ranks" are counted among *today's* members. With the members of the time, June and September differ by 8 to 9 places.

Days: **O** ordinary evening, **C** check evening, **A** evening after.

---

## 1. "The page shows a plan tonight. How far can I trust it?" (O)
- **Answer.** As a direction yes, as a list no. Total Market (Nifty 500 in brackets):

| Sessions before the check | Whole plan unchanged | Final sales already shown | Shown sales that then happened | Final purchases already shown | Shown purchases that then happened | Names of the 20 that still change |
|---|---|---|---|---|---|---|
| 20 | 2% (1) | 8% (6) | 74% (59) | 3% (2) | 29% (21) | 5.1 (4.2) |
| 10 | 0% (4) | 52% (46) | 80% (75) | 30% (29) | 47% (48) | 4.2 (3.6) |
| 5 | 0% (5) | 68% (69) | 84% (81) | 49% (49) | 60% (58) | 3.3 (2.8) |
| 1 | **12% (16)** | 89% (87) | 90% (90) | 77% (74) | 77% (77) | 1.7 (1.5) |

- **Normal.** Even on the evening before the check the full plan holds only about one time in seven. A sale shown is fairly firm; a purchase shown a week early is little better than a coin toss. What is missing matters more than what is wrong: ten sessions before, half the final sales are not visible yet.
- **Does not tell.** Which name will change.
- **Show.** No "buy list" on ordinary evenings. Three groups: "inside", "near a line", "outside tonight", with one sentence giving this table's row for today's distance to the check. Daily.
- **Sure: 85.** `a3_settle.py`.

## 2. "What would happen on 30 December, as things stand?" (O, today)
- **Answer.** Three sessions before: **no sale, so no purchase.** Nearest to leaving: Sigma Advanced (4.5% above the 20% line, 50th): about 1 in 4. Cupid, Shyam Metalics, Allied Blenders and Welspun Living: 6 to 8% each. All the rest about 1%. Together: 0.6 sales expected, about an even chance that nothing changes.
- **Normal.** A quiet check is rare: no sale at 1 of 60 (4 of 191). When none was planned three sessions before (7 cases in both lists), none came four times, one twice, two once.
- **Does not tell.** Chances are taken share by share; in a sharp fall they all rise together, so "even chance" is on the kind side.
- **Show.** One sentence, then the 20 sorted by room left. Daily until the 30th, then replaced.
- **Sure: 80.** Ranking file, `a7.py`.

## 3. "My share is still inside. How likely is it to leave at the next check?" (O)
- **Answer.** Three sessions before, both lists together, holdings then inside every line (4,024 cases):

| Place among those that pass | Under 5% room to the 20% line | 5 to 10% | Over 10% |
|---|---|---|---|
| 1 to 40 | 18% left | 8% | **1%** |
| 41 to 60 | 25% | 13% | 6% |
| 61 to 90 | 37% | 27% | 26% |

  Ten sessions before, a place from 61 to 90 is about a coin toss (45 to 48% with over 10% room).
- **Normal.** Two things decide it: place past 60, or little room to the high. The 200-day average hardly ever does (4 of 307 sales; 36 of 782).
- **Does not tell.** What the share does afterwards.
- **Show.** Words, not percentages, per holding: "well inside", "near", "at the edge"; the table on the method page. Daily.
- **Sure: 80.** The cells with little room hold 65 to 130 cases. `a4_hold.py`, `a7.py`.

## 4. "I put my own shares through the rules. Why do nearly all of them leave?" (O, C, A)
- **Answer.** Because the rules keep very few. On 24 December only **92 of the 750** shares of the Total Market would stay (12%): 426 are over 20% below their one-year high, 178 rank past 90, 54 are below the 200-day average. Of the Nifty 50, **five** would stay: Eternal, Kotak Bank, ICICI Bank, Sun Pharma, BSE.
- **Normal.** Always so: 12% stay in the middle check on the Total Market, never under 9%; 18% on the Nifty 500.
- **What the label was worth.** Until the next check, shares inside made +2.0% on average (Nifty 500: +1.7%), shares over 20% below their high +0.7% (+0.4%); inside did better in 66 to 70% of checks. **The ones that "leave" still rose on average.** Leaving means "not among the strongest", not "will fall".
- **Does not tell.** Anything about tax, purchase price, or the reader's reasons. Funds and shares outside the ranking get no answer.
- **Show.** Never the word "sell" beside a reader's own share. "Inside the rules" or "outside: 24% below its high", and above the table: "On a usual day the rules keep about one share in eight." Daily.
- **Sure: 90.** `a7.py`.

## 5. "How many shares change in a usual month, and when many?" (O, C)
- **Answer.** **Five of 20** (Nifty 500: four). Eight checks in ten bring 2 to 8. Most ever: 12 in February 2022; 15 in March 2020 and January 2025 (Nifty 500). The old rule changed about nine.
- **When many.** After a fall: with the index down over 2% in the month, 6.5 sales (15 checks) against 4.4 in quiet months (22). When fewer than 15% of shares pass the filters: 8.4 (5 checks). The reason changes more than the number: in falls it is mostly the 20% line (7 of 10), in rises the rank (4 of 5: others climb past).
- **Normal.** After three checks 7 of 20 names are left, after six 3, after twelve 1.
- **Does not tell.** The link with the market is weak (correlation -0.2); it does not forecast the next number.
- **Show.** Small columns: sales at each past check, tonight's count beside them. Monthly.
- **Sure: 85.** `a3_settle.py`, `a4_hold.py`.

## 6. "I cannot trade tomorrow. Or I missed the month. What does it cost?" (C, A)
- **Answer.** Nothing that can be measured. Yearly growth with trades 1, 2, 3, 6 and 11 sessions after the check: 26, 24, 24, 25, 24% (Total Market); 24, 23, 23, 24, 25% (Nifty 500). One check a year missed at random: middle change about +0.2 points, nine cases in ten between -2 and +2. Acting only at every second check: 31 or 26% against 26% (Nifty 500: 25 or 23% against 24%), depending on which half.
- **Normal.** The choice of month by itself moves the result by several points a year (every third check: 21 to 30%). That is noise, larger than any cost of a delay.
- **Does not tell.** A single delay can cost or gain a lot: see item 8 for one day's move. It is no reason to skip checks either: skipping was not better in a way that can be trusted.
- **Show.** One calm sentence on the check evening and the evening after. Changes rarely.
- **Sure: 75.** `a5_worth.py`, after cost, before tax.

## 7. "Was the exchange worth it? The one I sold went up." (A)
- **Answer.** That is normal: a coin toss each month. Bought against sold until the next check: +0.9 points (Total Market), ahead in 51% of 59 checks; +0.5 points (Nifty 500), ahead in 48% of 187. After six months +1.9 and +2.8 points, ahead in 44 and 54%.
- **Normal.** None of these can be told from chance (at most 1.3 standard errors). Only sales over the 20% line look somewhat more useful on the Total Market (ahead in 64% of 44), not on the Nifty 500 (50% of 106). Sold shares did not fall: +1.6% to the next check, on average.
- **Does not tell.** The exchange keeps the list what it is meant to be; its value is not in single swaps.
- **Show.** Under last month's exchange: both groups' change since, with the long-run count beside it, so that one month is not read as proof. Monthly.
- **Sure: 85.** `a5_worth.py`.

## 8. "At what price is it done, and can it always be done?" (C)
- **Answer.** At the next close, not tonight's. In that one day a share to be traded moves 1.7% either way in the middle case, over 5% in 7% of cases; purchases came 0.35% dearer on average, sales 0.64% better. Of 585 trades checked, the share closed locked at its daily limit against the trade in 5 (4 purchases, 1 sale: TTML, January 2022); Nifty 500: 10 of 1,433.
- **Normal.** So "could not be done" is about 1 trade in 100.
- **Does not tell.** Smaller companies: far thinner trading and tighter limits; not counted here. Nor whether the reader's order moves the price.
- **Show.** On the check evening: tonight's close labelled "for orientation", daily limit per share, a mark for shares in the restricted series. The evening after: done price beside it.
- **Sure: 75.** Limits are read from the day's change (2, 5, 10, 20%), not from a list of limits. 29 of 614 trades found no match in the raw file. `a6_today.py`.

## 9. "Which shares could come in?" (O)
- **Answer.** Only as many as leave, so tonight none. Front of the queue: Navin Fluorine (8th), Glenmark (9th), Akums, Force Motors, Rubicon, Eternal, Cyient, ICIL.
- **Normal.** Five sessions before, 52% of the later purchases stood among the first five of the queue, 69% among the first ten, 88% among the first twenty; ten sessions before 38, 57, 76%; on the last evening 70, 92, 98%.
- **Does not tell.** Being in the queue is not an announcement; most never get a seat.
- **Show.** "First ten in the queue", closed by default, with its hit count. Never above the holdings. Daily.
- **Sure: 85.** `a7.py`.

## 10. "How much money moves, and how is it shared out?" (C, A)
- **Answer.** About **23%** of the portfolio is sold and bought again at a usual check (Nifty 500: 18.5%). On Rs 10 lakh: Rs 2.3 lakh each way, assumed cost about Rs 700. What stays is not touched. The money from the sales is split equally among the newcomers, so each gets about 4.5%, not exactly 5% (1 December: 4.67%).
- **Normal.** The 15% limit was hardly ever reached: 4 trims in 191 checks, none in 60; the largest weight on the Total Market list was 13%.
- **Does not tell.** Tax: in the replay half of all holdings are sold within 3 to 4 months, so nearly all gains are short-term.
- **Show.** On C and A one line: shares out, shares in, percent moved, cost in rupees for a sum the reader enters. Monthly.
- **Sure: 90** on weights. The rule sheet says "new holdings start at 5%": wording and practice differ, please settle. `a3_settle.py`, holdings file.

## 11. "What does the exchange do to the mix?" (C, A)
- **Answer.** Less than people think in one step, everything within a year. A check moves about 15% of the money between industries; the largest single shift is usually 9 to 10 points; the largest industry changes at 15% of checks (Nifty 500: 25%). 39% of newcomers come from an industry that has just lost a share. Company size stays: 66% of the shares sold and 67% of those bought are small or micro companies.
- **Normal.** The 40% limit on one industry turned a share away at 8 of 60 checks. Largest industry on average 32%, today 23% (healthcare).
- **Does not tell.** Whether a shift was good; not tested.
- **Show.** Before and after bars for the three industries that move most, only on C and A.
- **Sure: 85.** `a5_worth.py`.

## 12. "My share fell below its 50-day average. Is it out?" (O; new from this check)
- **Answer.** No longer. Sigma Advanced and Shyam Metalics are both just below theirs tonight and stay; until 1 December they would have gone. But it is a warning worth showing: of holdings inside the lines and below the 50-day average three sessions before a check, 17 to 20% left at that check; of those above it, 4 to 6%.
- **Normal.** A share may not be *bought* below the 50-day average, but it may be *kept*: two lines, easily mixed up. That is why the rules sell about five instead of nine.
- **Does not tell.** Whether waiting is better: over the long replay it was, in 2026 it was not (see the Portfolio list, item 9).
- **Show.** For each holding one bar with three marks (50-day, 200-day, 20% line), the 50-day in a pale tone, "does not sell". A one-time note "What changed on 30 December". Daily.
- **Sure: 85.** `a4_hold.py`, `facts.md`.

---

## Asked, but our data cannot answer
- The price a private order would have got, and the tax on a sale: no purchase prices, no tax file.
- Each share's official daily price limit, or a trading halt announced ahead.
- An index change before the exchange announces it (22 sales in the two replays came from one).
- What a reader's fund or unlisted holding should be compared with.
- How a real check runs under the new rule: the first is 30 December.

## Ideas that failed
- Forecasting how many will change from the market's mood: correlation with the month -0.2, with breadth about 0.
- "Do it at once, delay costs": the counts do not show it. Nor do they show that waiting helps.
- A shorter calendar (every second or third check) as a better rule: the spread between starting months is as large as the gain.
- Judging a check by sold against bought shares: even 187 checks do not separate them.
- A single "certainty score" for the whole plan: it is nearly always wrong somewhere, even on the last evening.

## Not checked
- The Nifty 1000 and smaller-companies portfolios: no dated member lists before October 2026, so no settledness for them. Expect the smaller one to be less settled.
- The replay against the site's own engine for any past check under the new rule.
- Whether plan changes bunch around result days or the days after a sharp fall.
- 131 of 1,564 Nifty 500 trades without a match in the raw file, probably later symbol changes.
- The chances in item 3 separately before and after 2020.
