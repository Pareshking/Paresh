# S360: the test of earnings momentum (1 January 2027)

**Read first (added 3 January 2027).** This tests one measure: how the price moved around the result. It says nothing of SUE, the surprise in the profit itself (the change in a quarter's profit per share from a year before, over how much that change usually varies), which most papers mean by earnings momentum. SUE needs about ten quarters before its first score, and 13 were held. The user, 3 January: "correct one uses SUE scores". It is open as S465.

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

## 2. The result

**No improvement: the filter does not pass.** % a year after costs, Nifty 500:

| | 2010-18 (supports) | 2019-26 (decides) | All years | Worst year | Deepest fall |
|---|---|---|---|---|---|
| Live rule | 20.6 | **29.4** | 24.6 | -15.7 (2018) | -33.0 |
| Weaker half dropped (the test) | 22.5 | **26.5** | 24.4 | -10.6 (2018) | -35.3 |
| Of 1,000 random filters it beats | 848 | **903** | 957 | 912 | |
| Random filters, middle (best 5 of 100 from) | 20.3 (23.7) | 23.0 (27.4) | 21.5 (24.3) | -16.0 | |

| The rule of 29 December | | |
|---|---|---|
| (a) better in both stretches | 2.0 points ahead in the first, **2.9 behind in the second** | **fails** |
| (b) beats 950 of 1,000 | 903 in the stretch that decides | **fails** |
| (c) worst year at most two points worse | five points better | holds |

Neither stretch is beyond luck: the lead a month is +0.13% (t 0.7), then -0.18% (t -0.9).

**Why.** The move does say something: the stronger half of the list beat the weaker by 0.55% in the next month in 2010-18 and 0.44% in 2019-26 (t 4.0 and 3.1; the test of 25 December pointed the same way). But the live rule knows most of it: only 27 of 100 of its holdings stood in the weaker half. Dropping half of the list costs more than that in the years that decide: in 2019-26 a random half takes 6 points a year off, and the move wins back about half of them. In 2010-18 a random half cost almost nothing.

| % a year | Live | Test | Lead | Buying only | Nifty 500 |
|---|---|---|---|---|---|
| 2010 | 35.8 | 40.7 | +4.9 | 35.6 | 14.1 |
| 2011 | -4.3 | -5.1 | -0.8 | -7.8 | -27.2 |
| 2012 | 40.1 | 37.4 | -2.7 | 47.6 | 31.8 |
| 2013 | 3.2 | 3.0 | -0.2 | 1.1 | 3.6 |
| 2014 | 88.3 | 84.0 | -4.3 | 77.7 | 37.8 |
| 2015 | 13.6 | 24.3 | +10.7 | 21.9 | -0.7 |
| 2016 | -5.2 | 0.5 | +5.8 | -2.1 | 3.8 |
| 2017 | 67.6 | 60.1 | -7.4 | 76.6 | 35.9 |
| 2018 | -15.7 | -10.6 | +5.1 | -16.1 | -3.4 |
| 2019 | 23.0 | 19.2 | -3.8 | 23.8 | 7.7 |
| 2020 | 35.1 | 29.0 | -6.1 | 34.0 | 16.7 |
| 2021 | 98.2 | 107.9 | +9.7 | 137.5 | 30.2 |
| 2022 | 17.1 | 13.9 | -3.1 | 20.6 | 3.0 |
| 2023 | 50.8 | 40.8 | -10.0 | 51.0 | 25.8 |
| 2024 | 20.1 | 9.7 | -10.4 | 17.8 | 15.2 |
| 2025 | -14.5 | -6.8 | +7.7 | -7.5 | 6.7 |
| 2026 (to November) | 29.1 | 22.7 | -6.4 | 31.7 | 2.2 |

The test is ahead in 4 of 9 years, then in 2 of 8.

## 3. Looked at, without a pass mark

| % a year after costs | Live | Test | Buying only |
|---|---|---|---|
| After tax too, sold at the end | 20.8 | 20.2 | 23.5 |
| Mean of five days of review: 2010-18 / 2019-26 / all | 21.7 / 27.4 / 24.3 | 25.1 / 24.6 / 24.9 | 22.9 / 28.9 / 25.7 |
| The 750, from November 2021 | 23.8 | 28.5 | 31.7 |
| Midcap 150, from April 2016 | 21.9 | 22.9 | 21.0 |
| Smallcap 250, from April 2016 | 28.9 | 24.5 | 29.2 |
| Microcap 250, from October 2021 | 36.9 | 28.8 | 31.0 |
| Nifty 100, from January 2010 | 12.7 | 12.1 | 12.5 |
| Bought a year; turned over | 49; 233% | 61; 291% | |

Of the five review days the test is ahead on all five in 2010-18 and on one, by 0.1, in 2019-26. The move to the close of the result's own session: 23.2 and 27.5, behind in the second stretch too. The filter within the Nifty 100 alone: 22.6 and 32.7; within the other 400 alone: 20.3 and 28.0. The stronger half dropped instead: 14.9 and 17.1. A random half drawn afresh each month is easier to beat (195 of 200 in 2019-26), for it trades for nothing. The move and the live score agree at 0.31 (1 would be the same order).

**"Buying only", said openly, because it looks better than the test.** The weaker half is not bought, but a holding stays. Part 1 names it as looked at, not as the test; "dropped" was fixed there as neither bought nor kept. On the site's own day it makes 21.7 and 34.3 (27.4 over all years), worst year -16.1, and beats 999 of 1,000 random halves in 2019-26: as the test, it would have met all three lines. Against it:
- in 2010-18 it beats only 298 of 1,000 random halves, so the move added nothing there;
- over five review days its lead is 1.3 a year, not 2.8; in 2019-26 one of the five is behind and one level;
- without 2021 its lead in 2019-26 is 1.9 a year, not 4.8;
- it is behind the live rule on three of the five other lists;
- these years have now been read for it, so they cannot prove it. Only months still to come can. (Its random filters, review days and other lists were counted after its first figure was seen.)

## 4. Checked

- The live rule gives its known 24.6% a year and a fall of 33.0% before the filter is added. The quick account of the random filters equals the site's engine at all 204 month ends, for the live rule and the test. The head figures were counted again from the lists of picks and results alone: the same.
- **No look ahead:** of 98,870 uses none was told, or its move complete, after the rank's close. On four rank days the half was built again from what was known then: the same shares.
- **The days are the right ones:** on the result's session 17.5 of 100 shares moved over 5% against the index in 2010-18 and 19.3 in 2019-26; on sessions two or more before, 3 to 4.
- **Twenty days drawn at random,** ten of each stretch: all right by the announcement's own words. The ten older ones stand at BSE on the same session (one on the Saturday before). Nine of the ten newer have the company's data file on the same day or the next; New India Assurance has none.
- Random halves trade a little more than the real one (329% turned over a year against 291%), worth about 0.1 a year: it does not change the count.

## 5. Not checked

- The 35 of 100 members without a result in 2010 (to October): nobody looked for them elsewhere. Without any: MCX, Abbott India, Bayer CropScience, SpiceJet; Nestlé India to October 2023, Westlife to July 2023, Hotel Leela 2011 to 2016. They keep their places.
- Whether a result was known before NSE had it (another exchange, the press). The session before is inside the measured move.
- Hours of 2010-18 beyond the ten days held against BSE.
- The plan's other looks were not run: the move as a list of its own, as a fifth of the score, the change in profit (13 quarters held), both together. The 250 largest and the other 500 apart became the Nifty 100 and the other 400, which reach back to 2010.
- Random filters for the other lists and review days. Sales at closes where a share was locked at its limit count as made, as on the site's Backtest page.
- The Nifty 500's closes before February 2012 are from an outside dataset.

No rank on the site changes.
