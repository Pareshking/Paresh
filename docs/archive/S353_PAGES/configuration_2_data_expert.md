# Configuration (market-data engineer, 29 Dec 2026; prices to Thu 24 Dec)

**First five seconds:** "You are using the site's own settings. Changing anything here changes only what you see, in this browser." And one button: "Back to the site's settings".
**Does not belong:** results beside a slider (turns it into a hunt); "best", "optimal", "recommended for you"; the record; formulas (Guide).
**When something is wrong:** weights that do not add to 100: rescale and say so. A saved setting that no longer exists: use the site's and say which. A browser that saves nothing: "Your choice will be lost when you close this page."

How I counted: I rebuilt the site's score from its description; it gives the same 20, and for most of the 750 exactly the same rank. "Differ" = of today's 20 best that pass the filters, how many would be other shares.

## Items, best first

**1. "Which list should I look at?"** The one setting that matters.
| List | Today's 20 against the 750 |
|---|---|
| Total Market, 750 | the site's first list |
| 1,000 (these 750 and 250 smaller) | 3 of 20 differ |
| Smaller companies, 405 | all 20 differ |
| All 1,155 | 7 differ |
- Misleads: "1,000" sounds much wider; it is the same large companies again. 14 of the 20 shares held now are in both paper lists.
- Show: three large choices with the count under each. Touch: the shares that come in and go out.
- Sure 95. `rankings/*`.

**2. "What do the five weights do?"** Less than people expect.
| Weights 1/3/6/9/12 months | Differ today | Usual, 60 month-ends | Next check, holdings kept |
|---|---|---|---|
| Site 10/30/30/20/10 | 0 | 0 | 0 |
| All equal | 3 | 3 (0-4) | 0 |
| More short 30/30/20/10/10 | 3 | 4 (1-8) | 3 |
| More long 10/10/20/30/30 | 5 | 4 (2-8) | 0 |
| Only 6 months | 5 | 6 (2-11) | 0 |
| Only 12 months | 8 | 10 (5-14) | 2 |
| Only 1 month | 12 | 14 (7-18) | 11 |
| 5 points moved between two | 1-2 | 1 (0-3) | not counted |
- **What is normal:** change nothing and wait: one day later 3 of the 20 differ, a week later 6, a month later 11 (medians). So equal weights change the list about as much as one more day of prices.
- Misleads: a slider in steps of 1% promises a precision that is not there.
- Show: three buttons (Site, More recent, Longer), and "Set my own" folded away. Under each: "3 of 20 would differ today", with names.
- Sure 95. Own rebuild on `adjusted_close_2008_on`, members of each date.

**3. "Can I break something?"**
- No, if this holds, and the page must make it so: the paper lists, their record and the checks always use the site's settings. Only the reader's own ranking moves.
- The danger is the other way: he changes a weight in January, forgets it, and in March reads his own rank as the site's.
- Show: while settings differ, every page with ranks carries one line: "Your own weights" and the site's own rank beside it, with a way back.
- Sure 90 on the need; the working is not checked.

**4. "What are the best settings?"** Nobody can tell from the past.
- I ran 25 settings over 60 months (Nov 2021 to Nov 2026) and cut the time in half. **The best of the first half came 17th of 25 in the second.** The two orders hardly agree (0.10, where 1 is the same order and 0 is chance).
- Same settings, bought on ten different days of the month: 20% to 31% a year. All 25 settings: 15% to 27%. The day of buying, which is luck, moved the result as much as any setting.
- Misleads: any table of settings sorted by return. My figures are a rough private run: use the comparison, do not print the returns.
- Show (Backtest rules only): before a run, one sentence: "The best past setting is mostly luck: in our test the first half's winner came 17th of 25 later." Always run the site's settings beside the reader's.
- Sure 80.

**5. "When is a share sold?"** (Backtest only)
| Sold when it leaves the best | Of the 20 held now, sold | New shares per check | Cost a year* |
|---|---|---|---|
| 20 | 8 | 11 | 2.0% |
| 40 (rule until 1 Dec) | 4 | 8 | 1.5% |
| 60 | 0 | 7 | 1.2% |
| **90 (from 30 Dec)** | **0** | **5** | **1.0%** |
| 130 | 0 | 4 | 0.8% |
- *At 0.3% for a purchase and later sale, 5% a share. Taxes come on top.
- Misleads: 90 was itself chosen after seeing the past. The site's own test found no clear winner between 40 and 90 bought on the same days. Say so.
- Show: four stops, with "about 5 of 20 change each month". This is what the reader feels.
- Sure 85. Counted at 24 Dec prices, not the 30 December result.

**6. "What do the filters do?"** Nearly nothing on most days, and a lot after a fall.
- Today, without "above its 50-day average" and "within 20% of its 52-week high", **0 of 20** would differ. Over 60 months the usual answer is 0, the most 7.
- 210 of 750 pass both now; the usual is 275. On 28 February 2025 only **36** passed: then the filter decides what is held.
- Show: on or off, no fine steps. Under it: "210 of 750 pass today. Fewest: 36, February 2025."
- Sure 90.

**7. "How many shares, what limits, how much trading?"** (Backtest only)
- Least trading: at Rs 10 crore a day 615 of the 750 remain and the 20 are unchanged; at 25 crore 3 differ; at 50 crore 5 differ (middle day of the last 60).
- Limit per sector 40%: not touched today (largest: Healthcare, 6 of 20 = 30%). It would have acted in 11 of 61 months; without it, up to 60% in one sector.
- Number: 10, 20 or 30. Ten carries more of each share's bad day (Ratnaveer lost 42% in three days: 4.2% of a list of ten, 2.1% of one of twenty).
- Show: folded, each with its site value marked.
- Sure 85.

## What a reader really needs
**Two:** which list, and one of three weight choices. Everything else under "Rules for the Backtest", folded.
**Only invites searching for a lucky past:** the sale line in fine steps, the filter distance in percent, the buying day, single-month weights, the number of shares from 5 to 50 by one.

## Asked, not answerable
Which setting suits *me*? (That is advice.) Which will do best next year?

## Tried and dropped
Showing the return of each weight choice: the first half's order did not survive.

## Not checked
How settings are stored, or whether other pages follow them. Tax in the 25 runs. 17 of the 750 have less than 12 months of prices: with "only 12 months" they have no score, and the page must say how many dropped out. The 1,000 list's past members exist only from 30 Oct 2026, so its backtest before that looks at survivors.
