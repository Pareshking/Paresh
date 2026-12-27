# Stress test of the live rule: results (S336, 26 Dec 2026)

[The plan](S336_STRESS_PLAN_2026-12-26.md) was written before any run; `scripts/research/stress_test.py` is the code. Live rule from January 2027, Nifty 500, before tax. It chooses nothing. Falls in the shuffled histories are on month ends, so the daily ones are deeper.

**In short:** luck in picking and missed purchases do not explain the result. A fall of half or more is a normal part of it, and the edge is thinner than the headline.

**1 and 2. Shuffled histories** (10,000 each, 12-month blocks, from July 1999)

| Held for | Edge kept | Worst 5%, a year | Middle | Best 5% | Lost money | Behind the index | Fell 50% or more |
|---|---|---|---|---|---|---|---|
| 1 year | all | -28% | 24% | 112% | 21% | 26% | 1% |
| 5 years | all | 0% | 27% | 61% | 5% | 6% | 10% |
| 10 years | all | 8% | 27% | 50% | 1% | 1% | 22% |
| 1 year | half | -32% | 17% | 100% | 27% | 36% | 1% |
| 5 years | half | -5% | 20% | 52% | 10% | 21% | 16% |
| 10 years | half | 2% | 20% | 42% | 4% | 13% | 32% |

From 2010 only: 10 years, all of the edge: 11% / 25% / 41%, a fall of half in 0.5%. That period has no crash like 2000 or 2008, so its low risk is the period's, not the rule's. With 24-month blocks the chance of a fall of half in 10 years is 38%, with 3-month blocks 12%: **that figure depends on the block**; the returns hardly do.

**3. Missed purchases** (40 runs each, from July 1999; 27.2% with none missed)

| Chance a share cannot be bought in a month | Lowest | Middle | Highest | Deepest fall |
|---|---|---|---|---|
| 10% | 26.5% | 27.6% | 29.2% | 59 to 65% |
| 25% | 25.4% | 27.8% | 29.8% | 55 to 66% |

**4 and 5. Costs, and the best shares never bought** (% a year, deepest fall)

| | From July 1999 | From January 2010 |
|---|---|---|
| As on the page | 27.2, 64.7% | 24.6, 33.0% |
| Costs twice, three times | 24.8, 22.3 (falls 69, 73%) | 23.8, 22.9 |
| 1% a round trip | | 22.6 |
| Without the best 5 | 23.7 | 22.4 |
| Without the best 10 | 23.4 | 20.5 |
| Without the best 20 | 20.3 | 17.2 |
| Nifty 500 | 13.2 | 10.8 |

Twenty shares, of several hundred held, carry about half of the lead. It stays ahead without them.

**6. Is it the ranking?** 1999 to 2009, the independent account, the same filters, sales and costs. The live score made 33.1% a year. Another share's score, 100 draws: middle 19.0%, best 26.3%. The live score beat **100 of 100**. The Nifty 500 made 17.4%, so the filters alone added little; the ranking did the work.

**7. Bad years in a row.** March 2000 to September 2001 followed at once by 2008: ₹100 becomes ₹21, and takes 6.6 years to recover at the rule's own rate, 8.7 with half the edge. 2008 in the first year: ₹47, and 3.2 or 4.2 years.

**8. Open payouts.** The shares with unsettled payouts of 1998-2000 never bought before 2002: 27.5% against 27.2%. The open data questions do not carry the result.

## Not checked

- Tax. A monthly book realises most gains within a year, so the lead after tax is smaller.
- A crash worse than those in the data, or a rule that stops working for good: reshuffling the past cannot show either.
- The ranking test after 2009 (the independent account ends there), and the same on the 750.
- Prices moving against the buyer beyond the costs charged; a limit-down day on which nothing can be sold.
- The rule was picked on this same history. "Half the edge" is a guess at what that is worth, not a measurement.
