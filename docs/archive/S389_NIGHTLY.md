# S389: price limits, numbers of shares and other prices, written at night (31 December 2026)

What the files hold is in `docs/DATA_CATALOGUE.md`; this note says how a figure is counted and how far it was checked.

## "Closed at its limit"

- A share's close is the average price of the last half hour. A close exactly at the day's highest or lowest allowed price means every trade of that half hour was there.
- "One price all day": the day's high, low and close are all the limit. A reader who wanted to sell at the lower one hardly could; that is what the pages call stuck.
- **Not in any daily file:** how many orders waited, and whether a small seller still got through. A page may say "closed at its lower limit", not "nobody could sell".
- Shares with futures have no fixed limit and are never counted. New listings and shares under a trading halt have none either.

## Two ways, marked in `at_limit.csv`

- `x`, exact: the limits come from the exchange's file of the evening before. On 30 December 2026 it agreed with the exchange's own list of shares that touched a limit in 278 of 286 cases; the others are 2% limits the list leaves out, and one price.
- `c`, counted: from the close of the day before, the possible limits (2, 5, 10, 20%) and the price step of that date. This is the whole history from April 2016 and any evening the file did not come (asked again for five days).
  Against the exchange's lists of 8 June 2016, 23 March 2020, 11 January 2024 and 30 December 2026: 441 of 449 main-board shares of ₹10 or more were found. Under ₹10 it is weak (95 of 226 on 23 March 2020). Before 2016 it was not tried.
- The day a share trades without its bonus or split is not corrected: its base price is not in the file.

## What became of stuck shares (weekly, `at_limit_study.json`)

All shares of the exchange since April 2016, those gone since included: after a day at one price at the lower limit 27 of 100 were free the next day, 61 of 100 where the price had still moved.
The drawings of 25 December said 32 and 68, counted on 1,155 shares that still trade; the same shares here give 30 and 64. The pages take this file's figures.

## Numbers of shares

- From the exchange's list of securities each evening. It enters most changes in one go at a month's end (29 to 30 December 2026: a fifth of all companies).
- Against the numbers collected by hand: 87.5% within 0.1%, the rest newer. Trusts and companies listed days ago have none.

## Weights

Price times shares times the part the founders do not hold, against the index company's sheet of 31 December 2026: every sector of the Total Market within 0.7 points but consumer services (5.5 against 4.6: one large company's outside
shares are partly not counted by the index), finance 30.8 against 31.4.

## Fear index, bonds, gold

The fear index by the exchange's own history and by its daily index file agree on 156 common days. Gold is a fund's price; a second fund gives the same change since September 2024 within half a point.

# The second part (1 January 2027): past prices, highs, last closes, results days, funds

- **The rule on past prices** is the site's engine run as the Sunday job runs it. Its fall (−36.8%) must equal `backtest_reference.json`'s within 0.1 point, or the file is not written. Fall since July 1999: −63.9%, as in
  `BACKTEST_RECORD.md`. The new Backtest page says −66.0% (the drawings −67.1%): in its own engine an order waits at a price limit (`BACKTEST_RECORD.md`, "Two falls since July 1999").
- Spreads are the population's (S119), so skill from luck takes 75 months, not the 76 of the drawing. Random lists are drawn anew: the rule beat 15, 63, 7, 0 and 100 of 100, where the drawing had 16, 65, 7, 0.2 and 100.
- One day late costs 1.75 points a year (drawing 1.6), measured day by day on the same days.
- **A recovered index:** 15 recoveries since 1999, the usual share of shares back 39 of 100 (drawing 40), 29 to 57 eight times in 10 (31 to 55). May 2014: 39, not the drawing's 33. All 500 members of January 2008 have
  prices here; the drawing took the 500 most traded shares in their place. The same 500 minus the 67 gone by then: 41.
- **Highest close ever:** 934 values and days that could be compared with the count checked by a second script on 31 December (`S353_PAGES/screener_6/mended.md`) are the same, 0 differ. It is called certain for fewer shares than there, 864 of 1,464 against 1,022 of 1,209:
  that count could lean on six other records, a night's job on two. Shares outside the long file have one close a week before the last year; an older high of theirs is not named.
- **Results days:** for October to December 2025, 697 of 716 companies of the Nifty Total Market have the same day in the filings' own times (18 more a day apart). Half had reported by 3 February 2026, three in four by 9 February; the drawing's
  "31 January" was 46 of 100. The exchange lists a day with two matters twice; the calendar kept the first, so 18 of 750 companies had a dividend and no results that day. Mended in `collect_results_calendar.py`, which today's Dashboard reads too.
- **Funds:** the exchange's list names the index of each fund, so nothing is matched by price any more: 225 funds on 77 of 147 indices (drawing: about 65), 9 with one over ₹10 crore on a usual day (drawing: 9).
