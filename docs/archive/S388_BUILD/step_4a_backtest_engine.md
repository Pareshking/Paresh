# 4A, the Backtest engine and its figures (31 Dec, 20:10 IST)

Worktree `scratchpad/build3`, branch `s388-backtest`, pushed nowhere. Data and proofs: `scratchpad/b3data` (`b3/`).

## Weak points first
1. **`two-years` goes wrong with December's prices:** "Two years, the same answer. 2026: 31.4%. The twelve months to December 2026: +31.4%". At a
   year's end both are the same year, and 2025 (-14.5% against +6.7%) is gone. It must keep 2025 beside 2026.
2. **The record's own November bundles are on R2 and I have no key.** Replayed instead: 27 bundles of the rehearsal (December of all ten systems and practice
   books, the 750 for every month of 2026, Nano from October): same to the last bit before and after. CI replays the real ones on the pull request.
3. **Four figures of the drawing are null** (`left_out`): with dividends (daily packs miss most of 2011-2018), the index fund (no job keeps one), the
   old rules on the 750 against chance (Portfolio's count), the 2,003 sets of 24 December (not run here). Places: "Other yardsticks", `luck-1`, `tries-2`.
4. **Tax:** today's page taxes before costs (22.8% a year), drawing and this engine after costs (23.2%). Not settled.
5. **Three readings the user has not seen:** "dearer for shares little traded" (least traded quarter twice, the next 1.5 times), "more in the strongest"
   (in step with the score), "a new high, a rest, up again" (`panel.rested`).
6. "The next day's open" cannot run: opens since 2008 come with January's build. It says so.
7. Suite: 7,100 pass (before a last move of one file; the 933 tests that read the code ran again after it); 1 fails since before me (an F-number twice in `DATA_CORRECTNESS.md`), 6 need a download.

## Proved
- **Nothing old moved:** no existing program changed (new files, two docs rows, one list in a test). 22 runs of `run_backtest` (default and eight other
  settings, from 1999 and 2010, one file and two) equal to the last bit. New engine with waiting off = old within 3e-14.
- **Locked shares:** nothing dealt at a limit, the account adds up, off = today (tests). Default: 35 purchases and 25 sales waited, 22 purchases for
  money. Tax follows the later day. **Two spellings of a sector** joined only in this engine: default unchanged, no live book reads it.
- **Independent count** (the study's simulator on this price file): 27.199 against 27.201%, all 1,465 purchases the same share and day. All
  165 changes on five days: the leads differ by 0.08 points on average, at most 1.6 (reasons in `b3/py/why*.py`); 164 verdicts are the same, one stands on the
  line (RSI at least 70 and not up 10% in a month: worse here, cannot tell there). No second count: whole shares, settings outside the 165, December.
- **The counting:** fed with the drawing's own lines it gives the drawing's 66 counts, but for rounding.

## The 65 settings (all run, each with a test that reads its rule again from prices)
- **There already, 17:** list, from, to, shares, months, buyhigh, buyavg, place, keephigh, keepavg, sector, cost, large, skip, ever, grow, early.
- **Other name or in part, 10:** review (`rebal_freq`), even (`weight_reset_months`), maxshare (`stock_cap`), mintrade (`liquidity_floor_cr`), divide
  (`score_method`), fail (`stop_value`), fill (`fill_rule_from`), taxs, taxl, exempt (fixed in `after_tax`).
- **Lacked, built, 38:** locked, rsi, rsidays, cross, rise, twice, base, half, wild, dayjump, monthjump, stretch, traded, sectors, value, stop, trail,
  buybacks, nogain, hold, dbl, rsikeep, halves, wait, day, start, daily, next, filter, fidx, favg, rough, parts, amount, left, idle, charges, thin.
- Eight ready sets (`settings.PRESETS`). All 165 changes and 7 sets: five days, two costs, 1,730 runs.

## Against the drawing, to 30 November 2026
| | drawn | now | why |
|---|---|---|---|
| a year / after tax / fall | 27.1 / 23.2 / -67.1 | 27.2 / 23.2 / -67.1 | price file: 3 of 1,465 purchases (Whirlpool sold Feb, not Jul 2015), Blow Plast -1.3, not -4.0% |
| from 2010 anew / after tax | 23.5 / 19.9 | 23.6 / 20.1 | same |
| five days / rules until December | 26.7 / 24.0 | 26.8 / 23.9 | same |
| fall after tax | -70.6 | -71.5 | tax paid at the first review after 31 March, there at the first order |
| pass / worse / cannot tell | 0 / 33 / 132 | 0 / 32 / 133 | "sell below the 50-day average" only |
| luck, middle and best | 16.1 / 21.9 | 16.4 / 23.0 | other draws (simulator 16.2) |
| random sales ahead of us | 3 of 500 | 7 of 500 | other draws |
| our alarm rang | Apr 25 to Aug 26 | May 25 to Jul 26 | its five days now wait at limits |
| strongest 8 / 5 sectors | -1.2 / +0.7 | +0.8 / +2.4 | joined names |
| trail 10 / 15% | -10.7 / -4.4 | -12.2 / -5.0 | stops watched while an order waits |
| Dashboard: back at its high | 30 Nov 2026 | not yet, 0.1% short | price file |
| Dashboard: months needed; best three | 76; 97% | 74; 95% | the site's standard deviation; price file |

All others key by key: `b3/out/cmp_nov2.txt`. Switch of the one file off: 27.2 / 23.2 / -66.6, from 2010 23.5 / 20.0.
**To 30 December** (`b3/out/page_dec.json`): 27.2 / 23.2 / -67.1; index 13.0 (13.2); last three years 10.5 against 6.5% (12.0, 10.7); no verdict
changes; the 750 list back at its high on 1 December, 66 months needed.
**Sentences:** to 30 November none loses its claim, 42 places change figures (`b3/out/slots.txt`). To 30 December 72 (`slots_dec.txt`): beside
`two-years`, `alarm` (lead "about nil" becomes 2.6 points), `spells` (six), `years-h` (2026 counted whole, 31 December missing), `yard-1` (fund figures still November's).
**Whole shares, after tax, since 1999 / 2010 / five years:** ₹50,000 22.7 / 19.2 / 16.9; ₹1 lakh 23.3 / 20.3 / 17.7; in parts 23.2 / 20.1 / 17.3.

## Speed and memory here, others working beside it
| one test | from 1999 (aim 20 s) | from 2010 (12 s) |
|---|---|---|
| prices, lists, sectors, once a list | 1.9 | 1.8 |
| first test | 5.3 | 3.2 |
| other shares or months | 0.6-0.8 | 0.5 |
| new scores (last days skipped) | 3.6 | 2.3 |
| ₹1 lakh, whole shares | 1.3 | 1.4 |
| every rule daily | 7.1 | 5.6 |

Counting is 0.1-0.2 s of it. Peak of the process 870 MB, daily rules 1,210, two lists held 1,320 (guard 1,800): keep one list.

## For the page's builder
- **File:** `data/backtest_page.json`, 548 KB, to November. The drawing's keys plus `about`, `codes`, `own`, `sizes`, `on_past_prices` (Dashboard),
  `expect` (never recomputed), `left_out`.
- **One test:** `p = files.panel("nifty_500")`, `t = settings.read("1~shares_30~stop_15")` (`CannotRun` holds the sentence), `results.own_run(p, t,
  files.level("nifty_500"), beat=f)`; `f(part)` moves the bar, may raise to stop; `Missing` = a file not at hand. `after_a_sale`: by rule, the sold
  share, those bought instead, the index, 21, 42 and 63 sessions on. The panel follows the price file's switch.
- **January's jobs, none changed:** `build_own_test_tables.py` (0.48 MB, 199,223 locked days, state of the fill day) with `nse_long_prices.yml`; without
  it `waits.known` is false. Sundays in `backtest_reference.yml`: `run_backtest_page_studies.py` (34 min, resumes), `build_backtest_page_figures.py` (2).
- **Merge plan:** all part 5; the table's script before the job line of part 3. Engine, figures and docs rows are separate commits.
