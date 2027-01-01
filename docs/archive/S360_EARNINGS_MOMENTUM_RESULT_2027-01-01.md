# S360: the test of earnings momentum (1 January 2027)

**Written in two steps.** Part 1 was committed before any return of the test was read; part 2 came after. [The plan](S360_EARNINGS_MOMENTUM_PLAN_2026-12-29.md), section C, fixed the pass rule on 29 December 2026; it is not changed here. Code: `scripts/research/earnings_momentum.py`.

## 1. What is counted, exactly (fixed before the run)

**The pass rule.** The filter passes only if all three hold: (a) its return a year after costs is above the live rule's in 2010-2018 **and** in 2019-2026; (b) it beats at least 950 of 1,000 random filters of the same size; (c) its worst calendar year is no more than two points below the live rule's worst. Anything else is "no improvement".

| Point | Definition |
|---|---|
| The live rule | "Sell later" with the January 2027 settings, as the Backtest page opens: Nifty 500, 20 shares, kept to place 90 and above the 200-day average, within 20% of the 52-week high, 0.3% a round trip, in the site's own engine (`run_backtest`) |
| The list | Nifty 500, members of each date, those that left included (`data/membership_history.json`) |
| The day of each rank | The second-last session of each month, bought at the last session's close, as the live rule does; the list is that of the first day of the month held. First rank 30 December 2009, last month November 2026 |
| A result's day | The first announcement on NSE that tells the quarter's result. Quarters from December 2018: `data/results_told.csv`. Before: NSE's announcements, read by `results_told.told`, without bare "Outcome of Board Meeting" and without words that say a result WILL be published (type "Publish Audited Results", common to 2012). Told at 15:30 or later, or on a day without trading: the next session |
| The move | The share's rise from the close two sessions before the result's session to the close of the session after it (three days' moves: the day before, the day, the day after, as Brandt and others), less the Nifty 500's rise between the same two closes |
| Known in time | Only when the close of the session after the result is on or before the day of the rank. Until then the quarter before counts |
| The latest result | That of the newest quarter told. Out once the rank's day is past the sixth month end after the quarter's end |
| Two tellings of one quarter | The first counts (the company alone before the group, a corrected filing after): later ones change nothing |
| The half that is dropped | All members with a counting move, sorted by it; the lower half, rounded down, leaves the list for that month: **neither bought nor kept**. Equal moves: by ticker. The live rule then runs on what is left |
| No result, or too old | The share keeps its place. The same when a close is missing: the first close may be at most five sessions old, the second must be of the result's session or the one after |
| Tickers, mergers | One company under all its tickers (NSE's renames and the issuer's part of the ISIN). A company that was taken over ends with its last price; its result is never given to the buyer. Splits, bonuses, rights, demergers: the prices are adjusted |
| Random filters | 1,000. Each gives every company's result a random number in place of its move; all else is the same: the same shares can be dropped, the same number each month, and a draw lasts until the next result, so a random filter trades no more often for being random |
| Its place (b) | Counted on the return of 2019-2026, the stretch that decides. That of 2010-2018 and of all years is told beside it |
| The two stretches | One run from January 2010, cut at the close of 31 December 2018 |
| Worst year | Calendar years 2010 to 2026, the last to 30 November |

**Looked at, without a pass mark:** the filter on buying only; the move to the close of the result's own session; a random half drawn afresh each month; the filter within the Nifty 100 alone and within the other 400 alone; five days of review; after tax; the other lists; how often shares change hands; how far the move and the live rank say the same; the next month of the stronger half against the weaker.

**For how many members is a result known?** (counted before the run; 101,601 member-months)

| | 2010 | 2011 | each year 2012-18 | each year 2019-26 | 2010-18 | 2019-26 |
|---|---|---|---|---|---|---|
| Of 100 members | 65 | 99 | 100 | 98 to 99 | 95.9 | 99.0 |

To October 2010 the exchange's list held the results of about 60 of 100 members; from December 2010 nearly all. Enough for the test. Most often without one: MCX, Abbott India, Bayer CropScience and Nestlé India, which told NSE little or nothing for years; they keep their places.

## 2. The result (PART: figures in, text and last checks to come)

**No improvement: it does not pass.** % a year after costs, Nifty 500. Live rule 20.6 in 2010-18 and 29.4 in 2019-26 (24.6 over all, its known figure); weaker half dropped 22.5 and **26.5** (24.4).
(a) fails: ahead in the first stretch, behind in the second. (b) fails: beats 903 of 1,000 in 2019-26, where 950 were asked (848 in 2010-18, 957 over all years). (c) holds: worst year -10.6 against -15.7, both 2018.

**Said openly:** "dropped" was read, before the run, as neither bought nor kept. The same halves kept from buying only, looked at and not the test: 21.7 and 34.3 (27.4). That form would have met all three lines on the site's own day.
In 2010-18 it beats only 298 of 1,000 random halves, and over five review days its lead is 1.3 a year, not 2.8. The verdict is not changed for it.
