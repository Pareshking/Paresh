# Backtest, seen by the quant (31 December 2026)
Seen at 390 and 1440, both sets; 11 changes, the 8 ready sets, "Not tested." (10 shares, place 40). Scripts: `x_bt_quant/`.

## 1. What misleads
| | Where, now | The hurried reader | Better |
|---|---|---|---|
| **1 must** | Tool, all 165 changes: "Deepest fall 66%, the rule 67%"; also "Gain and pain by number of shares", 20 shares | "This change falls less." Two ways of counting: the change is the average of **five** buying days (`make.py.txt` line 91), the rule our **one** day. On the same five days the rule is **65.9** (67.1, 61.6, 64.1, 66.4, 70.4). 24 answers (12 months, for one) say 66 against 67: truly 66 and 66, 13 of them a little deeper | "66% the rule 66%, average of five buying days". The 20-share bar: 66. `approved.json` B13 has 67 there. Ready sets are right: one day on both sides |
| **2 must** | Luck: "About ten thousand is how many we have tried on past prices. So compare 27.1% a year with the luckiest of 1,000 random picks, 21.9%, not with the usual one." | "27 beats 22, so not luck." The "so" is wrong: 1,000 is not ten thousand, and a rule swings further from the index than a random pick. The note below it says the opposite | "About ten thousand is how many we have tried on past prices. The luckiest of 1,000 random picks made 21.9% a year; the luckiest of so many rules can make more." |
| 3 better | Ready set Low-volatility momentum: "31.2% is our own day alone; on it the rule made 27.1% ... 23.8% here"; "₹17.2 crore, with the rule ₹7.2 crore" | "Twice the money." Our day was a lucky one | "31.2% is our own day, a lucky one: over five days about 27.6%, the rule 26.7%." (worked out from the set's two leads) |
| 4 better | "Picked on this same history" · "put together on the years since 2010" · "chosen knowing both periods" | Which? | Keep the first (fixed by the owner). Last one: "The rule was put together on the years since 2010 and kept when both were known" |

## 2. What is missing
1. **How much room luck leaves.** "Far more room" is said at the falls and in every answer, never how much. Whole years drawn again by chance (20,000 times, rule and index together): the rule **15% to 41%** a year in 90 of 100, its lead **7 to 21 points**. Print "Luck leaves room for 15% to 41%." Goes for it: the old words.
2. **How small a gain the test can see.** Said deep in a fold, without a size. Before 2010 a lead under 3 points reached 90 of 100 in 2 of 28 changes, from 3 points in 4 of 8; since 2010 under 1 point in 8 of 42, from 1 point in 5 of 7. Place: "What are reshuffled pasts". Goes for it: the second telling of "90 or more" there.

## 3. What I would take away
In the tool, the text "Inside / Outside the striped band ..." (four sentences). It sets an average of five days against single days and argues with the odds: "bought above the 200-day" lies inside, yet is ahead in 98 of 100 since 2010; 40 shares lies outside, yet nothing is clear. Keep the ruler, with "both the average of five buying days".

## 4. One new idea: the luckiest of many useless rules
**Learns:** what the number of tries does to 27.1%. **File:** `b6_months.json` (329 monthly leads). Rules worth nothing, but swinging against the index as ours does, since July 1999:

| Truly different tries | 1 | 100 | 1,000 | 10,000 |
|---|---|---|---|---|
| The luckiest, % a year | 13 | 22 | 24 to 25 | **27** |

"Were our ten thousand tries all different and worth nothing, the luckiest would have made about 27% a year, as much as the rule. Ours are much alike, so luck had less room; how much less, nobody knows."
**True?** Two ways agree: the formula for the best of N, and turning the sign of whole years by chance (200,000 rules). Weak point: how many are truly different. Our eight sets count as about two. In the ten years opened last, one useless rule in 20 to 40 leads by as much as ours did. For the statistician first.

## 5. Told differently
- **Swapping for the best 20.** Actions: "gave no clear answer: ahead on one set of shares, behind on the other." Backtest: "Sell past place 20: Worse", 2 and 0 of 100, 22.0% against 26.7%. Name the list on both (Total Market, Nifty 500).
- **Longest waits since 2010, Nifty 500.** Dashboard: "the same rule took 31 and 24 months." Backtest: 21, 25 and 27. By month ends I get 21, 25 and 32; the Backtest counts weeks. One way for both, or say which.
- **Weak markets since 2010.** Dashboard: "After other months they had no lead." Backtest: "1.1 against 0.6 points", "too small to tell". Different measures, opposite message.
- Same everywhere: cost (Guide "about 2 points"), cash in 2008 and 2020, the selling lines.

## Counted again
Right: the three pairs; 25.3 and 13.6; 24, 1.5 and 264 times; 203 of 329, 19 of 36; 26.7; 48 of 100, −0.8, +51, −14. Wrong: only the fall in 1. Tried and dropped: "from March 2000 to 2009 hardly ahead of all shares held equally" (21.3 and 19.9): true, but the worst start of all.
**Not checked:** prices, tax, costs; the 165 changes were not run again.

## 6. Vote
**Not yet:** mend 1 and 2 (one figure, one sentence); then ready, without me.
