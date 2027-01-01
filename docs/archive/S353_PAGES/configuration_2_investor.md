# Configuration (private investor). Counts are of the ranking at the close of 24 December 2026

"The 20" = the twenty best-placed shares that pass the filters on that day (above the 50-day average, within 20% of the one-year high, at most 8 from one sector). It is a fresh list, not the paper list: 8 of the paper list's 20 are not in it, because holdings are kept.

**First five seconds:** "You are looking at **the site's own settings**" or "**your settings**, and 3 of the 20 differ". A way back in one touch. And: "Nothing you choose here changes the site's lists, its record, or anyone else's page."

## Items, best first

**1. "What happens if I change how much each window counts?"** Today 1, 3, 6, 9, 12 months count 10, 30, 30, 20, 10.

| Choice | Of the 20, differ today | Median of 25 weeks | ITC's place | HDFC Bank's |
|---|---|---|---|---|
| Today's | 0 | 0 | 262 | 128 |
| All equal | 3 | 2 | 347 | 155 |
| Only 3 months | 6 | not counted | 102 | 30 |
| Only 6 months | 5 | 5 | 253 | 161 |
| Only 12 months | 8 | 9.5 | 676 | 518 |
| Only 1 month | 12 | 14 | 360 | 95 |

Moving any weights by 5 points: 1 differs, at most 3 (1,000 random tries).
Normal: with no setting touched, 5 of the 20 change in a week and 10 in a month. So fine tuning does less than waiting a week.
Misleads: ITC at 102 has not become better; the question changed. Show: three named choices (site's, all equal, 12 months only), own weights folded; each touch says at once "3 of the 20 differ" and names them. Sure 95. `rankings/`, `recent_adjusted_close`

**2. "Which list should I look at?"** The choice that changes most. Against the 750: the 1,000 changes 3 of the 20; the 500 largest 6; all 1,155 together 8; the 100 largest 18; the 50 largest 19; smaller companies all 20.
Normal: the same share has another place in each: HDFC Bank 128 of 750, 160 of 1,000, 192 of 1,155.
Misleads: smaller companies can lock. On 24 December 3 of the 405 were stuck at their lowest price, none of the 750. Show: one line per list: how many shares, what it changes, "can be hard to sell". Sure 95.

**3. "Which settings give the best result?"** I would ask this, and it is the trap. 165 single changes were tested from 1999. The rules gave 26.7% a year (average of five review days); 25 changes beat it, the best with 29.2%. **None passed in both halves**; 33 were worse, 132 cannot be told apart from today's rules.
The proof I would show: the ten changes that looked best up to 2010 were ahead by 3.3 points a year; since 2010 the same ten were **behind by 2.5**, and only 3 of them ahead.
Our own weights are not proven best either: all equal gives 26.7% too.
Show: beside each changed setting "tested: cannot be told apart" or "worse", never a sorted list of results. Sure 90. `bt_step2/data/5_sets_tries_luck.json`

**4. "Which rules do anything at all?"** Changing the 20 today: no 50-day average 0; no one-year-high rule 0; neither 0; no sector limit 0 (at 25%: 1); at least Rs 10 crore traded a day 0; at least Rs 50 crore 5; company value over Rs 25,000 crore 7.
Normal: in 25 weeks "neither filter" changed 0 in the usual week and 5 at most, as the best-placed shares pass anyway.
Misleads: "0 today" is not "never matters"; they work after a fall, and they decide sales. Show: the count beside each rule, live; rules at 0 folded. Sure 90.

**5. "How many shares, and when is one sold?"** (Backtest only.) 5 shares: 16.4% a year, deepest fall 81%: worse. 10 to 40 shares: 24.2 to 26.7%, cannot be told apart. Sold below place 20 or 30: worse, and 126 or 99 purchases a year; at 90 about 53.
Today: sold below place 40, 4 of the paper 20 would go; below 60 or 90, none (before the three filters' own sales: also none).
Misleads: purchases are my work and my tax. Show: a slider with purchases a year first, return second. Sure 90.

**6. "Does it pretend I could always sell?"** Locked shares: wait (default) 27.1% a year; "trade anyway" 28.6%. **That choice adds 1.5 points nobody could have earned.** Ratnaveer on 23 and 24 December is the case.
Show: keep "wait"; if "trade anyway" stays, print "not possible in real life" in the result itself. Costs matter less: 0.1% gives 27.5%, 1% gives 25.9%. Sure 90. `6_settings.json`

**7. "Did it save? Will I know next week that these are mine?"** The settings live in this browser. The danger is mine: I come back in ten days, read "ITC 102nd" and think the site says so.
Show: a strip on every page that shows a place: "Your settings: 3 months only. [Site's settings]". Ask before "reset", with "undo". Sure 75: how it is stored is not in the files.

## Which settings a reader needs
Needed: the list; three weight choices. For the Backtest: number of shares, place of sale, costs, least money traded a day (someone with much money needs it).
Only invites luck-hunting: single percentage points of weight, the 50-day length, the exact distance from the high, RSI, stops, "leave out the wildest". Fold them, with the count of tries (165, none passed) above.

**Does not belong:** returns beside the ranking choices; "recommended", "aggressive" or "safe" as names; rules for selling next to the reader's own shares; a "best settings" button.
**Missing, late, wrong:** weights that do not add to 100: say "adds to 90; we count in proportion", do not block. All zero: keep the last good one. Fewer than 20 pass: "only 14 pass; the rest stays in cash". A share too young for a window (17 of 750 lack at least one): "counted on 3 of 5 windows". Prices older than the settings: the date.
**Asked, not answered:** which setting is right for *me*? What will these settings earn next year?
**Failed:** looking for one filter that matters today: none does. A count "of holdings" under each weight: it depends on when one started.
**Not checked:** counts leave out the monthly review and kept holdings; the 25 weeks use today's 750 members; test results are the study's, for the Nifty 500, not the 750.
