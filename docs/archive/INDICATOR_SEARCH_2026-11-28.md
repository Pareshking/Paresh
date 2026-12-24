# Indicator search on the monthly momentum book (S243, 28 Nov 2026)

Owner, 28 Nov 2026: "check other indicators with our monthly rebalancing portfolio ... test individual indicators,
combinations ... understand each indicator, their usage, strength, weakness ... index or universe strength or
anything". Read-only research; no live rule changed. Follows `RS_SUPERTREND_2026-11-28.md` (same day).
Scripts: `scripts/research/indicator_screen.py` (Level A), `overextension_gate.py` (Level B),
`rs_daily_exit.py` (daily exit, combinations, power). Long file of 27 Nov 2026 (release `data-latest`).

## Why two levels, and what was already tried

Earlier studies tried about 2,900 settings (`RISK_OVERLAYS_2026-11-19.md`: 13 passed, all one idea, and the best of
2010-17 ranked 2,578th in 2018-26; `MOMENTUM_ABC_2026-11-20.md`: residual momentum, skip-recent, vol targeting,
breadth). Running every indicator and combination through the engine would find "winners" by chance. So:

- **Level A** (cheap, broad): at each month-end, among the 60 best-ranked names that pass the book's gates (the pool
  the book picks from), does the indicator rank next month's returns? Rank correlation per month, its t over 183
  months (Apr 2011 - Sep 2026), each indicator's direction written down first. Bar: t >= 3.0 (27 tried) and t >= 1.5
  in each half. Three random columns as a placebo (largest |t| 1.73).
- **Level B** (engine, only for what comes close): a gate in `run_backtest`, with a random gate blocking the same
  share of buys as the null.

## Level A: 27 indicators, 0 pass

| Group | Indicators (direction) | Best t | Read |
|---|---|---|---|
| Trend / RS | RS vs its 50D EMA, 6-month RS, MACD, EMA slope, distance to 52W high, new-high days (+) | 1.6 | Nothing. RS vs its EMA points the WRONG way (t -2.3): within the pool, names furthest above their RS average do worse next month |
| Overextension | Bollinger %B, RSI(14), close over 50D / 200D EMA, last month's return (higher = worse) | **3.17** (%B; 2010-17 3.2, 2018-26 1.5) | The only family with the same sign in every form: RSI 2.3, close/50D EMA 2.2 |
| Smoothness | Efficiency ratio, trend R², Clenow slope x R², frog-in-the-pan (+) | 1.4 | Nothing |
| Risk | Volatility, downside vol, beta, idio vol, worst fall, vol ratio (lower = better) | 1.5 | Nothing |
| Volume (traded value) | Value surge, up-day value share, Amihud, size proxy | 0.6 | Nothing |
| Industry | Industry 3M return, stock vs industry 6M (+) | 1.5 | Industry 3M: 2010-17 only |
| Reference | **The composite score itself** | **0.9** | Inside the top 60, our own rank order does not predict next month |

## Level B: the overextension gate in the engine

Baseline 18.81% a year (record rules, Nifty 500 as it stood, Jan 2010 - Nov 2026, monthly reset, 30 bps).

| Gate (mode) | Blocks of new buys | Run | 2010-17 | 2018-26 | Worst fall | Null p90 | Verdict |
|---|---|---|---|---|---|---|---|
| %B > 1 blocked (entry) | 16% | +2.47 | +4.01 | +1.15 | -38.4% | +2.09 | passes |
| %B > 1 blocked (both) | | +1.48 | +3.29 | -0.04 | -36.2% | | fails 2018-26 |
| RSI > 70 blocked (entry) | 47% | +2.01 | +1.30 | +2.63 | -35.6% | +2.37 | inside the null |
| RSI > 70 blocked (both) | | +0.49 | +0.11 | +0.79 | -32.7% | | fails |
| %B top fifth blocked (entry) | 60% | +3.70 | +4.09 | +3.36 | -35.4% | +2.44 | passes |
| %B top fifth blocked (both) | | +3.23 | +5.12 | +1.65 | -38.1% | | passes |

The null is wide: a random gate blocking 60% of buys ranged up to +5.84 pts (mean +0.37), because picking lower
inside a pool whose order carries no information costs nothing.

## Follow-ups (owner approved or asked, same day)

**Daily exit on an RS flip (approved):** fails badly. Supertrend(10,3) on RS flipped in 76% of holding-months, the
book sat 41% of its days in cash, and the names sold rose +1.28% on average by the month's end. Against a replay
without exits: Supertrend (10,3) / (14,3) / (20,3) -14.5 / -14.6 / -14.9 pts a year; RS below its 50D EMA -9.9.
Cash at 0% in the replay; at 6.5% about 2.7 pts would come back, not 10-15.

**Combinations, once (asked):** they do not add up, which is the clearest sign of noise.

| Cell | Run | 2010-17 | 2018-26 |
|---|---|---|---|
| Skip 5 alone | +4.25 | +5.92 | +2.86 |
| Skip 5 + RS above 50D EMA | +3.87 | +6.66 | +1.55 |
| Skip 5 + %B top fifth blocked | **+1.41** | +2.54 | +0.46 |
| Skip 5 + %B > 1 blocked | +5.40 | +8.94 | +2.45 |

Two rules that each add 3.7-4.3 pts give +1.4 together; a near-identical pair gives +5.4.

**Forward power:** years of a shadow record needed to see each in-sample gain at t = 2 (monthly difference against
the baseline): skip 5 ~6, %B > 1 ~10, RS above 50D EMA ~11, %B top fifth ~15. A 12-month review cannot confirm
any of them; it can only check behaviour (TRACK_RECORD.md sections 9-11 already say so).

## What this says

1. Price-based indicators re-describe the same price history the score already uses; 27 of them added nothing the
   score does not have.
2. The one recurring signal is **short-term overextension** (skip 5 and %B are the same mechanism: do not buy
   into a fresh spike). It is already recorded forward as the skip-5 shadow.
3. The ranking adds nothing inside the top 60: the book's edge is the pool (the gates and the top group), not the
   order. Gains are more likely from information prices do not hold (earnings, quality, ownership), from the
   universe chosen, and from costs and tax.
4. We hold no history for fundamentals: `screener_quarters.csv` has 13 quarters (Sep 2023 - Sep 2026) with no
   announcement dates; FII flows are market-wide. An earnings test from 2010 needs dated quarterly results.

Not checked: OHLC versions (ADX, Stochastic, true ATR; the long file has closes only); the Nifty 750 or smaller
universes; the six-monthly reset default; tax; cash at 6.5% in the daily-exit replay.

## Round 2 (owner, 28 Nov 2026): skip 5 + Bollinger, no 1M window, 3M > 0, and market states

Scripts: `combos_factorial.py` (16-book factorial, neighbours, null), `regime_audit.py` (states, months, years),
`midbreadth_lowvol.py`. The 1-month window carries 10% of the score (weights .10/.30/.30/.20/.10 on 1/3/6/9/12 months).

**Factorial main effects, pts a year** (mean of the 8 books with the rule minus the 8 without):

| Rule | Nifty 500 2010-26 | 2010-17 | 2018-26 | Total Market 2022-26 |
|---|---|---|---|---|
| S skip 5 | +2.46 | +3.99 | +1.20 | +2.93 |
| B no new buy above the upper Bollinger band | +1.88 | +2.77 | +1.12 | +1.72 |
| W no 1-month window | +0.01 | +0.65 | -0.51 | +2.13 |
| R 3-month return > 0 at entry (blocks 1.6% of buys) | +0.21 | -0.18 | +0.52 | +0.56 |

Books: baseline 18.81%; skip 5 23.06%; skip 5 + B 23.91% (worst fall -35.8% vs -38.7%); skip 5 + B + R 23.97%.
(Rerun 28 Nov after the population-SD fix; the first run, on the sample SD, had S +2.74, B +1.99 and skip 5 + B
24.21%. Same verdicts.)

**Shadow candidate, skip 5 + B, against skip 5 alone (the shadow already recorded):** B adds +0.84 pts a year, but
+2.52 in 2010-17 and **-0.55 in 2018-26**: it fails the halves rule fixed first. Above the null (random 7.8% of buys
blocked on top of skip 5: mean -0.98, p90 -0.23). Neighbours +0.88 (%B 0.9), +0.93 (1.1), +0.62 (skip 3), +1.24
(skip 7). (First run: +1.15, +3.02 / -0.40.) By year, B over skip 5 is ahead in 2010-15 (+6.2, +0.8, -3.7, +4.8, +10.6, +9.0) and in 3 of the 11 years
2016-26.

**Market states** (read at the signal close; 204 signals: trend bull 130 / bear 40 / sideways 34; breadth high 82 /
mid 64 / low 58; volatility low 151 / high 53):
- Indicators: 297 state cells; |t| >= 2 in 12% of real cells against 6% of 220 placebo cells; t >= 3 in 10 real, 1
  placebo. Passing (t >= 3, both halves of the state's months positive): low volatility in mid breadth (three forms
  of one idea, 61 months) and Bollinger %B in low-volatility months (t 3.5, 132 months). Our composite predicts
  inside the pool in no state.
- Engine, low-volatility in mid breadth (no new buy in the most volatile fifth): +0.32 alone (2010-17 +0.00), inside
  the null (p90 +0.76); +1.02 on skip 5 and +0.61 on skip 5 + B, both failing 2010-17. Not a rule.
- The books: B and skip 5 earn their gain in **bull trend, high breadth and calm months** (B main effect +0.19 pts a
  month, t 2.8, in bull trend; +0.06 in bear, +0.02 sideways). Neither turns harmful in another state, so switching
  them on and off by state would change little. W and R do nothing in any state.
- Years: skip 5 + B ahead of the baseline in 12 of 17 years; its large gains are the strong years (2010 +9.8, 2013
  +12.0, 2014 +26.3, 2015 +15.2, 2017 +13.4, 2021 +14.6, 2023 +10.6); behind in 2012 (-5.4), 2018 (-0.7), 2020 (-0.3),
  2022 (-2.0), 2026 to date (-4.0). (Rerun; the first run read 13 of 17.)

## Round 3 (owner, 28 Nov 2026): exits, chosen from the book's own history

Scripts: `exit_diagnostics.py`, `exit_rules.py`, `exit_grid.py`, `verify_exit.py`.

**What the history shows (before any rule was picked):**
- The book's falls of 15% or more are its own, not the market's: in 7 of 8 it fell 6-13 pts more than the Nifty 500
  over the same days; only Mar 2020 matched. The fall from Jul 2024 (-38.7%, not recovered) is the deepest, against
  -10.1% for the index; Jan 2025 alone -17.2% vs -3.6%.
- Month-end sales are about neutral: 1,581 sales, the sold stock against the kept ones +0.35 pts mean / -0.12 median
  over a month, +0.93 / -0.09 over three. Only "below 80% of the 52-week high" sales were clearly right (20, -4 pts).
- Inside a month a holding down 10 / 15 / 20% then beat the other holdings to the month's end (+0.3 to +0.6 mean,
  60-65% rose). Daily stops at -15% (from the fill / trailing) cost 2.0 / 2.8 pts a year, worst fall 3 pts shallower.
- Holdings kept at rank 21-40 did as well as ranks 1-20 the next month (+0.17 pts, t 0.4).

**Rules (entry unchanged: above the 50D EMA, within 20% of the high, top 20):** exit below the 200D EMA alone +0.96;
keep while in the top 90 alone +1.20 (2018-26 -1.74); **both +5.58 (2010-17 +5.05, 2018-26 +6.06), worst fall -36.8%
vs -38.7%, turnover 22.6% a month vs 40.2%**; on skip 5 +4.49 (27.55% a year; 2010-17 +1.69). Industry cap 30% +0.88
(skip 5 -0.25); 25% and "within 30% of the high" nothing.

**Neighbours** (exit EMA 100-200 x keep within top 60-120), baseline: every cell +3.2 to +5.8 pts a year and positive
in both halves; 6 of 9 meet the full rule fixed first (needed 7): the three that miss have a worst fall 1-2 pts deeper.
On skip 5: +0.6 to +4.5, 2 of 9 meet it (2010-17 small). Year by year (EMA 200 + top 90): ahead in 13 of 17 years
(baseline), 12 of 17 (skip 5). Nifty Total Market 2022-26: +1.35 to +4.61 (baseline), +1.78 to +3.99 (skip 5).

**Checks of the code:**
- Every logged decision against the rule recomputed from raw closes: the loose-exit run 0 of 4,864 disagree; the
  baseline 22 of 5,611, all new buys ranked 21-28 in months when one industry held its 8-name cap (Healthcare
  May 2020, Financial Services 2019 and 2023; "Other", the unlabelled leavers, Mar 2011): the cap, as designed.
- A second book written from scratch (scores from `rank_history.snapshots`, gates computed separately, no industry
  cap): today's exits 17.83%; EMA 200 alone +2.08; top 90 alone +1.62; **both +5.96 (2010-17 +5.17, 2018-26 +6.67)**.
  The pattern, including the extra gain from loosening both, is the engine's. Both use the same long file, so a
  fault in the prices would reach both.

Not checked: tax (half the turnover should cut it), industry concentration of the longer-held book, the six-monthly
reset default, and whether "Other" as one capped industry distorts 2010-12.

## Round 4 (owner, 28 Nov 2026): every Backtest universe, 20 / 25 / 30 holdings

`scripts/research/exit_universes.py`. Each universe from its first point-in-time list (Nifty 50, 100, 500 Jan 2010;
Midcap 150, Smallcap 250 May 2016; Microcap 250 Nov 2021; Total Market Jan 2022), all ever-members priced. Halves
split at each window's middle date. "Today" = 50D EMA, keep within 2x the holdings.

| Universe | Today's rules, a year (20 / 25 / 30) | Loose exits, change (20 / 25 / 30) | Skip 5, change | Loose + skip 5, change |
|---|---|---|---|---|
| Nifty 50 | 4.5 / 3.9 / 3.6% | +2.5 / +2.0 / +2.5 | 0.0 / -0.2 / +0.1 | +2.8 / +2.2 / +2.8 |
| Nifty 100 | 10.0 / 10.1 / 9.6% | +2.4 / +2.8 / +2.4 (worst fall 5-6 pts deeper) | -1.2 / -0.5 / -0.2 | +1.9 / +1.0 / +2.0 |
| Nifty 500 | 18.8 / 20.0 / 20.8% | +5.6 / +3.1 / +2.3 (band x4.5: +5.1, +4.2) | +4.3 / +2.0 / +0.9 | +8.7 / +7.2 / +4.4 |
| Midcap 150 | 18.6 / 18.9 / 18.4% | +1.2 / +0.3 / +1.6 | +1.6 / +0.9 / -0.8 | +1.6 / +0.9 / +1.9 |
| Smallcap 250 | 22.7 / 23.7 / 20.9% | +4.0 / +0.4 / +4.2 | -0.2 / -3.1 / +0.8 | +4.0 / +0.5 / +3.2 |
| Microcap 250 (5 years) | 28.4 / 29.0 / 26.6% | +0.1 / +5.1 / +6.4 | -0.9 / -4.6 / +1.1 | +2.9 / +2.0 / +5.3 |
| Total Market (5 years) | 12.0 / 12.7 / 13.4% | +1.8 / +2.8 / +2.3 | +4.9 / +1.3 / +1.2 | +8.8 / +6.3 / +5.3 |

Over the 21 universe x holdings cells:

| Book | Ahead in a year | Ahead in both halves | Worst fall no deeper | Median change | Turnover |
|---|---|---|---|---|---|
| Loose exits (keep within 90) | **21 / 21** | 13 / 21 | 10 / 21 | +2.44 pts | -14 pts a month |
| Loose exits, band 4.5x the holdings | 20 / 21 | 12 / 21 | 10 / 21 | +2.44 | -16 |
| Skip 5 | 11 / 21 | 5 / 21 | 4 / 21 | **+0.09** | +0.6 |
| Loose exits + skip 5 | **21 / 21** | 14 / 21 | 13 / 21 | +2.84 | -14 |

Against the bar fixed first (ahead in two thirds of the cells, and in both halves on every 2010 / 2016 universe):
the first part holds (21 of 21); the second does not (11 of 15: Midcap 150 at 20 and 25 holdings lost the first
half, Nifty 100 at 30 and Smallcap 250 at 25 the second).

Read: the loose exits are the most general change found today: higher in every universe and size, a third less
trading, but no reliable cut in the worst fall. **Skip 5 is not general**: its gain is the Nifty 500's and Total
Market's at 20 holdings; on the other universes and sizes the median is +0.1 pts. On the Nifty 500 the number of
holdings matters little once exits are loose (24.4 / 25.1 / 25.0% at 20 / 25 / 30 with the band scaled), so 30
names buy diversification at about the same return. Large caps (Nifty 50, 100) earn little from this momentum
rule under any exit (4-12% a year against the Nifty 500 index's 10%).

Rerun after the population-SD fix (Bollinger bands now as Bollinger defines them): %B > 1 entry block +2.60 pts
(was +2.47; 2018-26 +1.34), still above its null; Level A unchanged (%B t 3.18; 0 of 27 pass). A placebo drawn
afresh each month reached |t| 2.78, so a t under 3 is within chance here.

## Round 5 (owner, 29 Nov 2026: "Whatever is not checked, do it")

Scripts: `loose_exit_checks.py` (bars fixed in its docstring before running), `rs_daily_exit_cash.py`. Nifty 500 as
it stood, Jan 2010 - Nov 2026, 20 holdings.

| Check | Bar fixed first | Result | Verdict |
|---|---|---|---|
| Six-monthly reset (the record's rule; earlier rounds used the monthly one) | Loose ahead of today's exits in the run and both halves | Loose +5.34 pts a year (2010-17 +5.28, 2018-26 +5.43), max drawdown 2.8 pts shallower; loose + skip 5 +8.24; skip 5 +3.51 (2018-26 +1.35) | Pass |
| Tax (share-lot replay: short term 20.8%, long term 13% above Rs 1.25 lakh, today's rates every year) | Lead after tax at least the lead before tax minus 0.5 pts | Loose keeps its lead: six-monthly +5.31 before, +5.27 tax paid each year, +5.14 sold at the end (monthly +5.55 / +5.40 / +5.26). Skip 5 loses 0.5-0.7 pts of its lead to tax (more short-term gains); loose + skip 5 loses 0.3-0.8 | Loose pass; skip 5 fail; loose + skip 5 pass on the six-monthly reset, fail on the monthly |
| Industry concentration | Flag if loose's largest industry averages 5 pts heavier than today's | Largest industry 27.3% (today) vs 27.3% (loose); top three 58.0% vs 57.5%; 9.4 vs 9.6 industries | No flag: holding longer does not concentrate the book |
| "Other" (no industry in the map) as one capped industry | Loose's lead with no industry cap within 1.5 pts of with it, and positive in 2010-12 both ways | With the cap +5.58 (2010-12 +6.60); with none +5.09 (2010-12 +6.51); "Other" averaged 24% of the book in 2010-12 in both | Pass: the cap on "Other" does not make the result |
| Daily RS exit with cash at 6.5% (was 0%) | +0.5 pts in the run and both halves, max drawdown no deeper | Supertrend (10,3) / (14,3) / (20,3) on RS -11.8 / -11.9 / -12.2 pts a year; RS below its 50D EMA -8.5. Max drawdown -25% to -34% against -37% | Fail: cash at 6.5% gives back 2-3 pts, not 10 |

Tax paid in money terms is higher on the loose book (Rs 403 lakh against Rs 253 lakh on Rs 1 crore over 17 years,
six-monthly) because it earns more; as a share of the return it is lower, so the lead survives. The tax replay runs
0.3-0.4 pts a year above the engine before tax (its cost is charged on the replayed trades), the same for every
book, so the leads are comparable.

The Backtest on the live site (29 Nov, after #725): a Nifty Smallcap 250 run is measured against its own index
(23.3% a year against 14.4%, the Nifty 500 second), 15 s, no errors.

Still not checked, and why:
- OHLC indicators (ADX, Stochastic, true ATR): done in round 6.
- Fundamentals: still no dated quarterly history before Sep 2023.

## Round 6 (owner, 30 Nov 2026: the OHLC screen accepted): 0 of 6 pass

Script: `scripts/research/ohlc_indicator_screen.py`, on the tag `archive/ccr-225af36f-uukjt8` and not on main (directions and bar fixed in its docstring before running).
Same screen as Level A: monthly rank correlation with the next month's return inside the book's pool (top 60 of the
stocks passing the record's buy rules, Nifty 500 as it stood), Jul 2010 - Nov 2026 (183 months), 20 placebos.
Bar: t >= 3 over the run and t >= 1.5 in each half.

Data. NSE's raw rows come from the release's `nse_raw_pack.parquet` (every long-file build writes it), so R2 and a
workflow were not needed. The highs and lows take the long file's own adjustment: each day's factor is the long
file's close over NSE's raw close for the same company that day, after the same rename join (273 renames). Redoing
the adjustment for highs and lows would risk a second answer for splits, demergers and the notes.json corrections.
1,533 symbols, 4.62 million high/low cells. 9,468 closes have no NSE row (BSE-filled) and so no high or low. 0.19% of
days have a range above 25%, 388 above 50%; those looked at are real (Yes Bank 6 Mar 2020) or an ex-date quirk (Adani
Enterprises 3 Jun 2015), too few to move a monthly rank correlation. Checked only against NSE's own rows and the
price bands; no second source for highs and lows.

| Indicator (direction fixed first) | t | 2010-17 | 2018-26 | Good third minus bad, %/mo | Verdict |
|---|---|---|---|---|---|
| Stochastic %K(14), high = worse | 3.23 | 3.53 | 1.36 | +0.58 | fail (2018-26) |
| Parkinson volatility, 21 sessions, high = worse | 1.84 | 0.97 | 1.58 | -0.38 | fail |
| ATR(14) / close, high = worse | 1.55 | 0.94 | 1.23 | -0.46 | fail |
| ADX(14), high = better | -0.40 | 0.75 | -1.09 | -0.19 | fail |
| Close location in the day's range, 20-session mean, high = better | -0.95 | -1.18 | -0.24 | -0.50 | fail |
| +DI minus -DI (14), high = better | -1.65 | -1.57 | -0.88 | -0.32 | fail |

Placebos: largest |t| 1.85, none at 2 or above.

What it adds: nothing new. Stochastic %K is the overextension signal again: at month ends its rank across stocks
correlates 0.88 (median; 10th percentile 0.80, 197 months, all stocks with data) with Bollinger %B, which Level A
already found (t 3.17) and which is weaker in 2018-26 in both. Trend strength (ADX, DI spread) does not add to a book
already chosen for trend; the volatility measures from the day's range point the same way as the close-only
volatility of Level A and do not reach the bar. No change to any rule or shadow.
