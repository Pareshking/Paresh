# Watchlist (market-data engineer, 29 Dec 2026; prices to Thu 24 Dec)

**First five seconds:** each share of mine, up or down since I last looked, beside the market; and one line: "1 of 8 needs a look: Ratnaveer".
**Does not belong:** buy, sell, hold, "alert"; profit and loss (needs what they paid; a split breaks it: 1 Bosch became 20 on 23 Dec); news guesses; a combined score for "my list".
**When something is missing:** say it on the share's own row, never drop the row: "7 codes typed, 6 found, 1 needs you". Late prices: "Prices to Thursday 24 Dec; Monday's are not in yet."

## Items, best first

**1. "How are mine doing, and is it them or the market?"**
| 17 to 24 Dec | week | 1 month | rank |
|---|---|---|---|
| Sai Life | +4.3% | +24.4% | 4 of 750 |
| Tata cars (TMPV) | -1.7% | -3.6% | 652 of 750 |
| HDFC Bank | -2.0% | +5.1% | 128 of 750 |
| ITC | -2.6% | -1.5% | 262 of 750 |
| Raymond | -3.3% | -10.0% | 58 of 405 smaller |
| Tata trucks (TMCV) | -4.4% | -11.6% | 427 of 750 |
| Suzlon | -8.6% | -13.6% | 748 of 750 |
| Ratnaveer | -42.4% | -26.5% | 90 of 405 smaller |
| *Nifty Total Market* | *-1.5%* | *-0.4%* | |

- Normal: half of all shares move less than 2.9% in a week; one in ten moves more than 8.3% (last 50 weeks). So Suzlon and Ratnaveer are unusual; the rest is an ordinary week.
- Misleads: price only, no dividends. ITC: -27.1% in 12 months, but Rs 14.50 of dividends brings it to about -23.5%.
- Show: one row per share with a bar beside the market's line; touch opens the share's page.
- Sure 95. `rankings/*`, `recent_adjusted_close`, `total_market_daily.csv`.

**2. "I typed TATAMOTORS and nothing came."**
- The code ended after 23 Oct 2025. The company split on 14 Oct 2025: the old share became **TMPV** (cars), and holders got a second share, **TMCV** (trucks, first traded 12 Nov 2025), which now carries the name Tata Motors Ltd. Old close, 13 Oct 2025: Rs 660.75. Today 249.75 + 401.10 = **650.85, or -1.5%**. TMPV alone, as printed: -62%.
- Normal: about 12 codes a year change among the companies we follow (7 in 2026). For a list of ten that is roughly one every six to eight years.
- Misleads: sending the reader quietly to TMPV hides half of what he owns.
- Show: "TATAMOTORS is now two shares. Which do you follow? [Both] [Cars] [Trucks]". Keep the typed code until he answers.
- Sure 90. One for one is inferred from equal share counts (3.68 billion each) and the split-day price (400 + 260.75), not from a notice. Raw prices, `share_counts`.

**3. "Ratnaveer is down 42%. Could I even have sold?"**
- 22 Dec -20%, 23 Dec -20%, 24 Dec -10%. On the last two days high, low and close were the same: the price was at the day's permitted limit from first trade to last. Value traded fell from Rs 156 crore to 7.
- Normal: rare. A price locked up or down all day came on 1 in 900 share-days this year. Since 2021 there were 151 cases of a second locked day in a row (5% or more down): the next day was locked again in 47%, and lower in 77% (today's ranked shares only, so those that died are missing).
- Misleads: Rs 296.45 is not a price a seller could count on. We hold no reason for the fall.
- Show: a small mark on the price, "stuck at its limit, 2 days". Touch: the three days.
- Sure 95 on the lock, 70 on the odds (own count).

**4. "Did something change since I last looked?"**
- 17 to 24 Dec: ITC slipped under its 200-day average on 24 Dec (0.4% under; on a simple average it is still above, so "at the line"). Ratnaveer went under its 50-day average. Trucks rose above both on 18 Dec and fell back on the 21st. Sai Life: new 52-week high. Raymond has been in the exchange's delivery-only group (series BE) since 11 Dec. HDFC Bank, Suzlon, Tata cars: nothing.
- **Usual week, list of ten:** 2 shares change side of their 50-day average (0 to 4), 1 of the 200-day, 2 have a day of 5% or more. Flag all that and 4 of 10 are flagged every week, so nobody reads it.
- Better: flag only the rare: a day of 10%, a locked price, in or out of the model's best 90, results, a split, a code change. Leaving out results (four a year per share, bunched), that is about one flag every two weeks; 64% of weeks have none, and "Nothing unusual" is then the right answer.
- Misleads: on a second device, or after clearing the browser, "since you looked" has no start. Say "in the last week" then.
- Show: "Since Thu 17 Dec" at the top. Touch changes it to a week or a month.
- Sure 90. Own count, 750 shares, 50 weeks.

**5. "Is anything due?"**
- HDFC Bank: results Saturday 16 January 2027. The other seven have **no date announced yet**; that is normal in December (last quarter's were 29 Oct to 13 Nov for those we hold). No split, bonus or dividend date is listed for them. Check of the site's list: 30 December.
- Normal: for ten shares, about one dividend date in five weeks, one split, bonus, rights or split-off in two years.
- Misleads: an empty line may mean "not announced" or "not read". Print the day the calendar was read.
- Show: next date per share, else "none announced as of 28 Dec".
- Sure 85. `board_meetings.csv`, `corporate_actions_log.json`.

**6. "It fell from its peak. How far?"**
- Suzlon: our all-time-high list says 84.70, so -63%. Our own long price file has Rs 417.43 (8 Jan 2008, adjusted): **-93%**. 36 of 750 peaks in the list are too low by over 1%.
- Show the 52-week high; use "all-time" only after taking the higher of both files.
- Sure 90.

**7. "My rank moved from 236 to 262. Bad?"**
- ITC, one week. No: a rank moves 36 places in a usual week, 77 in four weeks; one in ten moves over 115 in a week. Unusual only: nothing here. Of the eight, one is in the site's 20: Sai Life.
- Ranks of 750 and of 405 cannot be set in one column without their list's name.
- Sure 95.

## What the reader typed
Say beside the box: "Kept in this browser only. We do not see it. Clearing the browser removes it." Give "Copy my list" and "Paste a list". A link that carries the list would show it to whoever gets the link: say so before making one. Some browsers erase such storage after about a week without a visit: from memory, **test it**. Never delete an unknown code; store the code *and* the day it was typed, so a later rename can be followed.

## Asked, not answerable
What did I gain? Why did Ratnaveer fall? Can I sell today? (no prices within the day). When is ITC's result?

## Tried and dropped
Flag every average crossing (noise). One number for the whole list (Ratnaveer rules it).

## Not checked
The rename count covers index members only. Ratnaveer is not in the long file, so its history before Sept 2023 or its rights issue (25 Aug 2026) has one source.
