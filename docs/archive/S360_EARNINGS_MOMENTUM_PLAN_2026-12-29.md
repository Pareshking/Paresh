# S360: earnings momentum, shown first, then tested (29 December 2026)

User, 29 December: "even earnings momentum can helps in filtering good stocks also ... only required is to rank stocks based on latest Quarter (unlike bhavcopy where all stocks have update on same days, results comes in weeks and months each quarter so ranking is tricky and required careful codes)".

**Never tested here.** S317 (24 December) left it out because the profits were not held; since then the last 13 quarters are. Indicators from prices are a closed question: 27 of them in 60 settings, none helped
([BACKTEST_RECORD](../BACKTEST_RECORD.md)). None of 124 rules tried so far beat the live one beyond luck (S336, S337), so expect little until shown otherwise.

**Second version, the same evening, after reading** (user: "there are books, blog, research papers, and so on to understand it fully first"): [research papers](S360_READING_2026-12-29/papers.md), 14 opened;
[books, blogs, index makers, funds](S360_READING_2026-12-29/practice.md), 13 opened, no book itself. The figures below were read again at their source by the coordinator, except those marked (r).

## What the reading says

| Question | Answer | Source |
|---|---|---|
| Is it real? | Yes, in the US until about 2000, mostly in small, hard-to-trade shares | papers §4 (r) |
| Is it still there? | "For large stocks, PEAD have been non-existent since 2006"; two papers of 2025 dispute it (r) | Martineau 2022 |
| Which measure? | The share's move around the result: 6.3% a year, against 5.6% for the change in profit; both together 11.5% (US, bought against sold, before costs) | Brandt and others 2007 |
| Is price momentum the same thing? | Disputed: "price momentum is merely a weak expression of earnings momentum", others find that each adds something | Novy-Marx 2015; papers §3 (r) |
| **India, bought shares only, 2002 to 2010, a month, before costs** | **Price momentum alone 4.58%, earnings alone 3.80%, both together 3.28%.** "Any combination ... also failed to provide a better trading strategy" | Sehgal and Jain 2015, table 1 |
| India after 2017, after costs, or as a filter on a momentum list | Nothing found | both |
| What do funds mean by it? | Mostly analysts' forecasts being raised. We hold none, so our test does not judge theirs | practice §1 (r) |

**What to expect:** a small gain or none. The one Indian study of bought shares speaks against the filter. It used one fixed list of shares and half-yearly changes, so it does not settle our case.

## A. Shown, without any ranking (stock page, Screener)

Needs no test, because it claims nothing about the next month: profit per share of the newest quarter against the same quarter a year before, the three before it, sales beside it, the day it was reported, its place among the shares that have reported, how the price moved against the market around it, and the result's age.
"From loss to profit" in words, never as a percentage; whole group or company alone named on the row. Company totals are never used alone: Ratnaveer's profit rose 60% and its profit per share fell 1%.

## B. The rule for results that come on different days

For the September quarter the 750 reported between day 8 and day 56 after its end: 11% by day 20, half by day 30, 87% by day 40.

**The move around the result avoids most of the trouble:** each move is already measured against the market of its own days, so on any evening all shares' latest results can be ranked together, whoever has reported. That is how Hou, Xue and Zhang do it.

1. **Known that evening:** a result counts from the evening it reached the exchange; after 15:30, from the next session. Never from the quarter's end. A result dated before its quarter ended is a bad record and is dropped.
2. **Figures as first printed,** not as corrected later. *To prove first:* whether the 13 quarters held are the first print or the latest version.
3. **Profit measures:** a new result is placed against **the whole quarter before**, all season long, so its place never depends on who reports later (Martineau does this). *Was: among its own quarter's results, with a switch at 100 reports; no source does that and the switch would move ranks in mid-season.*
4. **It grows old:** out when its quarter ended more than six months ago (Hou, Xue and Zhang). *Was: 135 days, which was wrong: a share that reports on 9 January and then on 30 May is on time both times (the law gives 45 days, 60 for March), and 141 days lie between.* "Late" is said from the day after the legal last day.
5. **A loss a year ago** (50 of 743 in September) has no growth rate: the change in profit per share is measured against the share's price before the result, for everyone; one in a hundred at each end is capped.
6. **New shares, splits, bonuses:** per share, restated. **Whole group against whole group,** or company alone against company alone, never mixed across the year. **One-off gains:** profit before them where the filing gives it, else marked.

## C. The test (plan fixed before any result)

**One main test, named now:** the live rule, with the half of the shares dropped whose move against the market around their latest result was the weaker (from the close two sessions before to the close after; a result after 15:30 counts from the next session). A share without a result keeps its place. Everything else is only looked at, because three measures in four uses would give luck twelve chances.

| Measure | What is held | Can it judge? |
|---|---|---|
| Move around the result (main) | Result days: before 2013, and 2019 on (32 quarters, 18,925 results of today's 750). Days of 2013 to 2018 are wrong in the exchange's list | **Yes,** 2019 on decides, the older stretch supports |
| Change in profit per share over price; that change against the quarter before | 13 quarters, so nine with a year before them | **No,** looked at only. Older quarters: the exchanges' own filings are tried first, before anyone says they cannot be had |
| Looked at beside it | the move as its own list; as a fifth of the score; the move and the change in profit together | No pass mark |

**Before the run:** result days for the members of each date, not only of today's 750, or the filter treats the shares that left differently.

Run in the site's engine with members of each date, the live selling rule, costs, closes. Beside it: 1,000 random filters of the same size; how often shares change hands; the 250 largest and the other 500 apart; how far the move and the live rank say the same thing.
**Passes only if** it is better after costs in both stretches, beats 95 of 100 random filters, and its worst year is no worse than the live rule's by more than two points. Everything is reported, failures too. "No improvement" is the likely answer and is written down as one.

**Alongside, at little cost (suggestion, not decided):** save each result with its place on the evening it comes, from the January season on. That gives a history as first printed, with no share missing. It says nothing for two to three years.

**Found the same evening: the exchange serves the old results.** NSE's list of results answers per company (`/api/integrated-filing-results` for 2025 on, `/api/corporates-financial-results` before) and each entry links the filing. For ITC 107 filings from June 2005; opened: December 2005, 2010, 2014, September 2025, 2026. Each has the hour it reached the exchange, sales, profit and (2014 on) profit per share **as first filed**; corrected filings stand beside the first.
That could lift the two limits above: nine quarters become twenty years, and first print is told from later correction. **Not known yet:** how many companies have it, those that left the exchange above all. About 45,000 files for the 750 since 2010, half a day at one a second, so it waits for the user's yes with the test.
**Faults seen in three companies' files:** Ratnaveer's profit per share for June was first filed as 10.36, corrected to 2.61 on 29 July; face values such as "6567.97"; ITC's sales of September 2026 stand with excise duty, 44% above a year ago, where the net figure rose 4%.

## D. Order

A goes into the stock page's extra round (S359) and its design. B and C start after the freeze read of 5 January, not before S343. **The live ranking changes only with the user's yes, on figures seen first.**
