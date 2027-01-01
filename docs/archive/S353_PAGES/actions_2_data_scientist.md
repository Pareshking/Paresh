# Actions page: what in a plan is information and what is noise (data scientist)

Written as checked. Code in `code/` (ap.py, an1.py, an2.py, near.py, an4.py).

**How close my ranks come.** Rebuilt from the closes, against the ranks held in the ranking file: today, 1 and 3 months ago the middle difference is 0 places, 6 months ago 1 place; 95% of shares within 2 places; the best 20 and the best 90 are the same names at all four dates (the held older ranks use today's list of members). So the panel below is the site's ranking, run back: Total Market from November 2021 (61 checks), Nifty 500 from January 2010 (203 checks), members of each date.

"Line" = the new selling rule: below the 200-day average, more than 20% under the one-year high, or past place 90 among those that pass. "Inside" = none of the three. "Ahead" and "behind" are against the average member of the same list in the same month. The unit is the month (never the share or the day). t is the average divided by its own margin of error; under 2 means chance can do it. I made about 60 comparisons for this list, so two or three should pass 2 by luck; I trust only what shows in both lists.

---

## 1. "Does what the plan sells do worse than what it buys?"

**Answer today.** No, not in the month after. This is the first thing a reader will assume and the numbers do not support it.

| Next month, ahead (+) or behind (-) the average member | Total Market, 61 checks | Nifty 500, 203 checks |
|---|---|---|
| Bought | -0.6 | +1.1 |
| Kept | +0.9 | +1.0 |
| Sold | +1.0 | +0.5 |
| **Bought minus sold** | **-1.7** (t -1.8; ahead in 39% of months) | **+0.6** (t 0.8; ahead in 47%) |

Over three months, counted in separate quarters: +0.6 and +1.2 points on average, both within chance. In 2026's real trades (old rule) the bought beat the sold by 2.0 points a month, in 5 of 11 months (t = 1.0): April, May, July, August and November made it, the other six went the other way, October hardest (-8.3).
**What is normal.** All three groups are strong shares, so all three tend to be a little above average. The result comes from standing among strong shares month after month, not from a single swap.
**Does not tell.** That the swaps are useless: January's list left alone made +8% in 2026 where the rules made about +55%. One swap is noise, all of them together were not.
**How to show.** One sentence under the plan on the check evening: "What leaves has not done worse in the next month than what comes. The rule keeps the list among the strongest; it does not predict the single share." Yearly.
**Sure: 88.** Files: closes, membership, trades.csv.

## 2. "My share is past the line. Will it fall?"

**Answer today.** Nothing of the kind. Over 61 months 50% of all shares past the line rose in the next month, against 54% of those inside (the same two figures on the Nifty 500 over 203). On average the past-line shares *gained* 1.1% in the month, the inside ones 1.8%. The gap of 0.8 points is real over many months (t = 2.3 and 3.5) and tiny for one share: a single share ends the month about 10 points above or below the average.
**What is normal.** Being past the line is the usual state: 88% of the 750 are there today.
**Does not tell.** Whether the company is sound, dear or cheap; whether *you* should sell. It says one thing: these rules would not hold it in *this* list of 20.
**How to show.** Never red, never "sell". Words: "These rules would not keep it", with the reason and the 50% / 54% once beside the reader's table. Every day.
**Sure: 93.** Files: closes, membership.

## 3. "I put in my own shares and nearly all are past the line. Is my portfolio bad?"

**Answer today.** It is ordinary. Drawn at random from the 750 at the close of 24 December:

| Shares held | Inside the line, middle (90% of draws) | None inside | Pass both buying filters |
|---|---|---|---|
| 5 | 0 (0 to 2) | 53% | 1 (0 to 3) |
| 10 | 1 (0 to 3) | 26% | 3 (1 to 5) |
| 20 | 2 (0 to 5) | 8% | 6 (3 to 9) |

It is the same for large, mid and small companies (of the Nifty 50, five are inside). Six or more of 20 inside is more than chance gives.
**What is normal.** The share inside hardly changes with the market (12% of members at most checks, 17% at the top), because the place rule keeps it near 90. What changes is the *reason*: today 57% of members are more than 20% under their high; the usual figure is 47%, and nine checks in ten lay between 12% and 73%. So in a weak market a whole portfolio fails together, for a reason that is the market's.
**Does not tell.** Whether the reader's shares will do well. Eight more of 20 inside has been worth about 0.3 points a month, against a swing of over 2 points for any such list.
**How to show.** After the reader's own table, one line: "2 of your 20 would stay. Twenty drawn at random: 0 to 5." Computed daily from three counts; nothing about the reader needs to be stored.
**Sure: 95.** Files: closes, membership list of today.

## 4. "How near is near the line?"

**Answer today.** Places are far coarser than they look. A share between place 60 and 120 moves **13 places in one session** (middle case; one in five moves 27); in 5 sessions 26, in 20 sessions 48. A share in the best 20 moves two. So place 85 or 95 on the evening before is the same thing. How often a held share was sold at the check, by where it stood before (60 checks, new rule):

| Where a held share stood | 20 sessions before | 10 | 5 | 1 |
|---|---|---|---|---|
| Place 1 to 30 | 18% | 7% | 3% | 0% |
| Place 31 to 60 | 39% | 24% | 15% | 3% |
| Place 61 to 90 | 55% | 53% | 42% | 25% |
| Within 5 points of the "20% under the high" line | 55% | 45% | 44% | 19% |
| Already past the place line | 75% | 84% | 80% | 94% |
| Already past the high line | 64% | 80% | 74% | 90% |

**What is normal.** Twenty sessions out, nothing is safe and nothing is lost: a quarter to a third of the shares past the line then still stayed in the end (31 cases).
**Today** (24 December, three sessions before the check): 13 of the 20 at places 1 to 30; Kotak Bank, Gland, PVR Inox, Welspun, Allied Blenders and Shyam Metalics at 31 to 57; Sigma at 49 but 16.2% under its high, the only one near a line. None past it.
**Does not tell.** This is one share at a time; how often a whole list held is counted by the fund manager. Rows with few cases: past the line 20 sessions out (31).
**How to show.** Three words instead of a place: "safe so far / open / past the line for now", with the share of past cases beside it, and the wording getting firmer as the check nears. No countdown of single places. Ordinary evenings.
**Sure: 88.** Files: closes, membership.

## 5. "Is something special about 90, or about 20%?"

**Answer today.** No. The lines are marks on a slope.
- **Place.** Shares at 71 to 90 did *not* do better than those at 91 to 110 in the next month (-0.5 points in both lists; t = -1.1 and -2.4). Running the whole rule with the line at 75, 90, 105, 120 or 150 gives nearly the same yearly result on the Nifty 500 (22.0 to 25.6%), and 22 to 28% on the Total Market, with 90 near the bottom there. Much tighter (40, 60) was worse in both.
- **High.** Shares 18 to 20% under their high did 0.2 to 0.3 points better than those 20 to 22% under: chance (t = 0.9, 1.0). But the slope is real: within 10% of the high +0.4 to +0.6 a month, 30 to 40% under -0.7 to -0.8, more than 40% under -1.0.
**What is normal.** A rule needs some line; any sensible one does the same work and saves argument.
**Does not tell.** That another number should be taken. The 120 looks best on one list and not on the other: that is what noise looks like.
**How to show.** A short bar from "at the high" to "far below" with the line drawn on it, so the reader sees distance, not a verdict. One sentence in the explanation of the rules.
**Sure: 88.** My run; the yearly figures are for comparing lines only, not for print. Files: closes, membership.

## 6. "It is out for one of three reasons. Which one matters?"

**Answer today.** Only the fall from the high has carried information.

| All members, next month against the average | Total Market | Nifty 500 |
|---|---|---|
| More than 20% under the high | -0.6 (t -3.7) | -0.7 (t -4.5) |
| Below the 200-day average only | -0.2 (t -0.8) | -0.3 (t -1.4) |
| Past place 90 only | +0.3 (t 1.6) | +0.2 (t 2.0) |
| Inside | +0.6 (t 2.3) | +0.6 (t 3.3) |

Held shares sold for their place even did well afterwards: +1.4 points in the next month in both lists (t = 2.1 and 2.7).
**What is normal.** Of 320 sales under the new rule on the Total Market, 193 were for the place, 122 for the fall from the high, four for the 200-day average.
**Does not tell.** Even the first line means 0.6 points a month: small beside a single share's 10.
**How to show.** Give the reason in words, and not all in one colour: "overtaken by stronger shares" is housekeeping, "more than 20% under its high" is a statement about the share. On the plan and in the reader's own table.
**Sure: 88.** The two lists overlap since 2021. Files: closes, membership.

## 7. "Only one change this month, or ten: is something wrong?"

**Answer today.** The number of changes says nothing about what follows. Usual under the new rule: 5 of 20 (nine months in ten: up to 8; most: 11). Months after many changes were no better or worse than after few: correlation +0.24 on the Total Market, -0.06 on the Nifty 500; neither lasts across both.
**For 30 December.** From the table in item 4, about one sale is to be expected, none and two being just as ordinary. December checks have been among the smallest (3 changes).
**Does not tell.** Few changes are not a sign of calm, many not a sign of trouble.
**How to show.** Beside the count: "5 is usual, 2 to 8 normal." Check evening and after.
**Sure: 87.** Files: closes, membership.

## 8. "I sold it, and now the rules buy it back, dearer. Is that a fault?"

**Answer today.** It is the price of the rule, and it was common under the old one. In 2026 ten of 92 shares were bought more than once, 14 repurchases in all, **every one at a higher price** than the sale before, 24% higher on average (Laurus Labs sold at 930 in February, bought at 1,388 in June, now 2,916).
**What is normal.** Under the old rule 13 to 15% of sold shares were back within three checks; under the new one 3 to 4%. (Dearer is nearly built in: a share must have risen to come back.)
**Does not tell.** What the same money earned in between.
**How to show.** On the plan, a small note at any returning share: "sold on ..., at ...". Check evening.
**Sure: 92.** Files: trades.csv; my runs.

## 9. "The day after: my new share has fallen at once. Mistake?"

**Answer today.** The first week says little about the rest. Of new purchases that lost over 5% in the first five sessions (one in five to seven), 19% ended in profit on the Total Market and 28% on the Nifty 500, against 47% and 51% of the others. But that is the loss already taken: *from then on* they gained 10.5% on average against 10.2% on the Nifty 500 (844 purchases), and 0.8% against 5.7% on the Total Market (325, only 64 with a bad start). First month against the rest: correlation 0.06 and 0.07.
**What is normal.** More purchases end in a loss than in a gain (42 to 48% win); the few large gains pay for them.
**Does not tell.** The two lists disagree on what comes after; the smaller sample may hold something.
**How to show.** A sentence on the evening after: "Fewer than half of the purchases end in profit. The first week has not told which." No daily gain-and-loss alarm on new shares.
**Sure: 75.** Files: closes, membership.

## 10. "It has doubled. Or it has just fallen 10%. Should that change anything?"

**Answer today.** I looked at every kept share by its gain since purchase, its last month, how long it was held and its place. None of the four told the next month in the same direction in both lists. Shares up 50 to 100% did best on the Total Market (+3.8) and worst on the Nifty 500 (-0.2); those that had lost over 10% last month: 0.0 and +1.4.
**What is normal.** The rules look at none of the reader's purchase price, and rightly: the market does not know it.
**Does not tell.** Tax and the size a single share has grown to are the reader's matter; the rule caps a share at 15%.
**How to show.** Leave gain since purchase out of the reasons on the plan. It may stand in the holdings table, not beside "stays" or "leaves".
**Sure: 80.** Files: closes, membership.

## 11. "The list is decided at one close, the trade is at the next. Does the day matter?"

**Answer today.** On the Total Market a little. Between the two closes the shares to be bought rose by 0.9 points more than those to be sold (59 checks, t = 2.9), most of it because the sold ones slipped (-0.6). On five changes that is about 0.2% of the portfolio a month. On the Nifty 500 it is 0.2 points, within chance.
**What is normal.** The record already pays this, since it trades at the second close; a reader who trades then gets the same. Later buying, by up to ten sessions, has not cost more (Portfolio list, item 10).
**Does not tell.** Prices during the day; there are only closes.
**How to show.** Both prices on the evening after: close when decided, close when traded, in the plan's own table. Evening after.
**Sure: 78.** Files: closes, membership.

## 12. "Is this month a good or bad one for changing the list?"

**Answer today.** The calendar says nothing about results. Average lead by the month in which the list was made differs no more than shuffled months do (probability 0.51 and 0.57). The number of changes does have a slight calendar: most at the end of February (8 and 5), fewest in September and December (3 to 4).
**Does not tell.** Seventeen years give 17 Decembers.
**How to show.** Not at all. If asked: one line in the explanations.
**Sure: 85.** Files: closes, membership.

---

## What a reader would ask and our data cannot answer
- At what price could I have traded during the day, and could I at all (locked at the day's limit, too few shares on offer)? The files hold closes and traded value, not orders.
- What does the swap cost me in tax, against keeping it?
- My shares are not in the 750: what do the rules say? Only for those with a year of prices in our files.
- Is there news behind the fall? No news in the files, only announced board meetings.

## Ideas that failed, or are not ripe
- **Lists made in January, April, July and October look better.** Bought beat sold by 4.3 points over the next three months on the Nifty 500 (old rule, 67 separate quarters, t = 3.7; also +5.5 on the Total Market), while lists made in the other months were behind. These are the middles of the results seasons. But I found it by cutting the data twelve ways, and have no reason why February's list should be bad. Not for the page; worth a proper test, set down beforehand, by whoever owns the rules.
- **"New purchases need time":** on the Total Market they trailed the kept ones by 1.6 points in the first month (t = -2.2); on the Nifty 500 not at all.
- **"The last places on the list (16 to 20) are weaker than the next (21 to 25)":** +1.9 on one list, -0.1 on the other. Noise. It also means the last names are interchangeable.
- **"Large plans come before bad months":** no.
- **A single "certainty" figure for the plan:** the shares' chances hang together in a market fall; multiplying them would fool the reader.

## What I did not check
- How often a whole list held from an ordinary evening to the check (left to the fund manager), and trades that could not be done.
- The Nifty 1000 and smaller-company lists: no member history to run the checks on.
- Sales because a share left its index: they are not in the "sold" rows above, as such a share is no longer ranked.
- The 200-day average as a plain instead of an exponentially weighted average (I took the weighted one, as the 50-day filter in the ranking file is); it decides few sales either way.
- Whether the new rule was chosen on these same years; if so, its past looks better than its future will.
- The three sessions after 24 December.
