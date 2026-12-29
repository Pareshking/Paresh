# Watchlist (teacher)

Prices to 24 December 2026. "The week" = close of 17 December to close of 24 December. TATAMOTORS is read as TMPV (item 5).

**First five seconds:** one sentence, then the shares. "Six of your seven fell this week. One needs a look: Ratnaveer, down 42%. Nothing else crossed a line."
**Does not belong:** a score for the whole list, "buy/sell/hold", red or green labels on a share, the whole Market page, advice to replace a share by one from the 20.
**When something is missing, late or wrong:** say it in the share's own row, never drop the row. "Prices are of Thursday 24 December; Monday's and Tuesday's have not come." "Ratnaveer: not in the 750, so no place there."

## 1. "How are mine doing?"
**Today**

| Share | Close, Rs | Week | 1 month | 12 months | Place in the 750 |
|---|---|---|---|---|---|
| Sai Life Sciences | 2,250.60 | +4.3% | +24% | +150% | 4 |
| HDFC Bank | 859.80 | -2.0% | +5% | -14% | 128 |
| ITC | 296.50 | -2.6% | -1% | -27% | 262 |
| Tata Motors PV | 249.75 | -1.7% | -4% | -30% | 652 |
| Suzlon | 31.00 | -8.6% | -14% | -42% | 748 |
| Raymond | 1,084.80 | -3.3% | -10% | +152% | not in the 750 |
| Ratnaveer | 296.45 | **-42.4%** | -26% | +93% | not in the 750 |

Beside it: Nifty Total Market -1.5% for the week; the middle share of the 750 -1.6%.
**Normal:** the middle share moves 2.5% in a week, up or down. So five of the seven had an ordinary week.
**Misleads:** the average of the seven is -8.0%; without Ratnaveer it is -2.3%. Do not print an average. Returns leave out dividends: ITC paid Rs 14.50 in the year, so its -27.1% was about -23.5%.
**Show:** one row a share, worst week first. Touch: opens that share's page. No sum of money.
**Sure 96.** rankings, adjusted closes, `total_market_daily.csv`.

## 2. "Did something change since I last looked?"
**Today:** one share changed, in three ways. Ratnaveer moved over 10%; it is now below its 50-day average (was 27% above, now 27% under); it is 42% under its high (it stood at the high on 17 December). Raymond was already more than 20% under its high (20.1%, now 22.7%): not news.
**Normal, for ten shares of the 750 in one week** (105 weeks to 24 December 2026):

| What happens | Of ten shares |
|---|---|
| moves 50 places or more in the list | 3 to 4 |
| moves 5% or more | 2 to 3 |
| crosses its 50-day average | about 2 |
| crosses its 200-day average | about 1 |
| crosses the line 20% under its high | about 1 |
| moves 10% or more | 0 or 1 |

If all six are "news", the page shouts every week. Keep three: 10% moves, the 200-day average, the 20% line. Together they touch **about two of ten** in a usual week. This is a good size of message.
**Misleads:** a change of place looks like a fact about the share, but 3 to 4 of ten move 50 places in any week. Print it small, never as an alert.
**Show:** "Since 17 December: 1 of 7 changed", then the share and what changed. Touch: a line of closes with the last visit marked. The other six fold into "6 unchanged". The date of the last visit is kept in the browser; a first visit says "Compared with a week ago".
**Sure 90** (members of today used for all weeks, so failures are a little under-counted).

## 3. "Could I even sell it?"
**Today:** on 23 and 24 December Ratnaveer had one price all day, the lowest allowed (-20%, then -10%). Buyers were nearly gone: Rs 7 crore traded on the 24th; a middle day before was Rs 114 crore. The printed price is not a price many could sell at.
**Normal:** rare. Among the 750, 40 share-days in 247 sessions, 16 shares. Among the 405 smaller companies, 133 share-days, 21 shares; three on 24 December.
**Misleads:** we do not know why it fell. Say so; do not guess. No "sell".
**Show:** a small tag in the row, "Locked at the day's lowest price, 2 days". Touch: two sentences on what a price limit is. Raymond's tag: "Delivery only since 11 December" (bought shares cannot be sold the same day).
**Sure 88:** high = low = close in the raw file; the limit itself is not in our data.

## 4. "Is anything due?"
**Today:** only HDFC Bank has given a results date: **Saturday 16 January 2027**. Last year for the same quarter: Raymond 27 January, ITC 29 January, Ratnaveer 31 January, Sai Life, Suzlon and Tata Motors PV 5 February. For the model's own list, 30 December is a check day; it changes nothing in the reader's shares.
**Normal:** of ten shares, about 2 report by 25 January, then 2 to 3 a week until 15 February; almost none in the other weeks of the quarter.
**Misleads:** last year's date is not this year's. Print "last year 29 January", not "expected".
**Show:** one line per share with a date; the rest "not announced yet". Touch: last four results dates.
**Sure 90.** `board_meetings.csv`, `results_filings.parquet`.

## 5. "I typed TATAMOTORS. Why is it not found?"
**Today:** the company was split in two on 14 October 2025. The old code became **TMPV** (cars, Rs 249.75). The trucks trade as **TMCV** (Rs 401.10), and this company is the one now named "Tata Motors Limited". A holder of the old share needs both rows.
**Normal:** the long price file knows 54 old codes of companies still in it. In a year 35 of the 750 had a split, bonus, rights issue or split-off.
**Misleads:** choosing for the reader. TMPV alone shows -30% in a year and hides half of what he owns.
**Show:** "TATAMOTORS is now two shares. Add: [cars] [trucks] [both]". An unknown code stays in the list with "We do not know this code", never vanishes.
**Sure 95.**

## 6. "Would the model hold my shares?"
**Today:** one of the seven is in its main 20: Sai Life Sciences. Raymond and Ratnaveer are in its smaller lists, and those lost 18% and 33% on them since 1 December. HDFC Bank passes both buying tests but is 128th.
**Misleads:** this reads as "sell the rest". So: "Not in the 20. This is a fact about our list, not about your share."
**Show:** a small dot "in the 20" and nothing on the others. Touch: which test it passes.
**Sure 97.**

## 7. "Who can see my list?"
**Answer:** "Only this browser on this phone. We do not receive it. If you clear the browser or change phones, it is gone." Offer "Copy my list" (plain codes he can send to himself) and "Paste a list".
**Misleads:** a link that carries the list in its address shows it to anyone who gets the link; say so beside it. Private windows forget at once.
**Sure 80:** the brief says "this browser only"; I did not test any code.

**We cannot answer:** why Ratnaveer fell; what the reader earned (no buying price, dividends or tax); news. Do not ask for the buying price at first: it makes a loss personal and must be protected.
**Tried and failed:** an average for the list (one share made 6 of the 8 points); "at a new high" as news (Sai Life closed at one on 7 of the last 20 days); rank change as an alert (always on).
**Not checked:** how lists of ten that real people hold behave (they hold bigger or more troubled names than a random ten); why Raymond moved to delivery-only trading.
