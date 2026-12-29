# S360: earnings momentum, shown first, then tested (29 December 2026)

User, 29 December: "even earnings momentum can helps in filtering good stocks also ... only required is to rank stocks based on latest Quarter (unlike bhavcopy where all stocks have update on same days, results comes in weeks and months each quarter so ranking is tricky and required careful codes)".

**Never tested here.** S317 (24 December) left it out because the profits were not held; since then the last 13 quarters are. Indicators from prices are a closed question: 27 of them in 60 settings, none helped
([BACKTEST_RECORD](../BACKTEST_RECORD.md)). None of 124 rules tried so far beat the live one beyond luck (S336, S337), so expect little until shown otherwise.

## A. Shown, without any ranking (stock page, Screener)

Needs no test, because it claims nothing about the next month: profit per share of the newest quarter against the same quarter a year before, the three before it, the day it was reported, its place among the shares that have reported, how the price moved on that day. Company totals are never used alone: Ratnaveer's profit rose 60% and its profit per share fell 1%.

## B. The rule for results that come on different days

For the September quarter the 750 reported between day 8 and day 56 after its end: 11% by day 20, half by day 30, 87% by day 40.

1. **Known that evening:** a result counts from the evening it reached the exchange; after 15:30, from the next session. Never from the quarter's end.
2. **Figures as first printed,** not as corrected later.
3. **Compared with its own quarter only:** a share's place is among all shares' results for the same quarter. A share that has not reported keeps its place from the quarter before.
4. **A thin start:** until 100 of the 750 have reported, a new result is placed against the whole quarter before.
5. **It grows old:** after 135 days without a new result there is no place, and the page says "no fresh result".
6. **A loss a year ago** (50 of 743 in September) has no growth rate: the change in profit per share is measured against the share's price instead, for everyone.
7. **New shares, splits, bonuses:** per share, restated. **One-off gains:** profit without other income beside it; far apart, it is marked.

## C. The test (plan fixed before any result)

Three measures: (1) change in profit per share from a year ago, over the price; (2) whether that change is growing; (3) the share's move against the market in the three sessions around the result.

| | What is held | Can it judge? |
|---|---|---|
| Measure 3 | Result days: before 2013, and 2019 on (32 quarters, 18,925 results of today's 750). Days of 2013 to 2018 are wrong in the exchange's list | **Yes,** two separate stretches |
| Measures 1, 2 | 13 quarters, so nine with a year before them | **No,** too short: looked at only. Older quarters: the exchanges' own filings are tried first, before anyone says they cannot be had |

Run in the site's engine with members of each date, the live selling rule, costs, closes: the live rule alone; the live rule among the better half by earnings; earnings alone; a fifth of the score. Beside each: 1,000 random filters of the same size.
**Passes only if** it is better in both stretches, beats 95 of 100 random filters, and its worst year is no worse than the live rule's by more than two points. Everything is reported, failures too. Today's 750 are the members of today: the test takes each date's own.

## D. Order

A goes into the stock page's extra round (S359) and its design. B and C start after the freeze read of 5 January, not before S343. **The live ranking changes only with the user's yes, on figures seen first.**
