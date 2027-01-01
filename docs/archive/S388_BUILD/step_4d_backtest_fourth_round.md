# Backtest, fourth round (S392 and the open points), 1 January 2027, 01:20 IST

It stands on `claude/amazing-hopper-kwcpmz` at 5c53fb19 (S389 and S393 in it) and needs `claude/vibrant-shannon-i0iq0d` (349fdb7e, in it too). Nothing pushed, no workflow started.
**Patch:** `backtest_page_and_engine_1_jan.patch.gz` in this folder, the 34 files of the last patch. `zcat | git apply` on a clean checkout of your branch at **f8fd0f7e** went through and gave the same 34 files, byte for byte.

## Weak points first
1. **The site has no file of the days at a price limit yet** (`own_test_tables.parquet`), and no job writes it. Without it every share was dealt in at once, and nothing said so: the live rules then make 28.6% a year instead of 27.2%. Found tonight in my own first reading. Now such a test does not run and says "The prices are not loaded". **Before the switch somebody must write this file every night.** S389's nightly limits could be its source; I did not build that.
2. **Tonight's figures stand on a price file I put together here**: the one file to 24 December and the nightly long file for 28 to 31 December, all 5,217 closes equal to NSE's daily packs. When the real one file is published, `scripts/build_backtest_page_figures.py` must run again (2.5 minutes; the studies before it about 40).
3. **31 December cost the rules 1.35% while the index rose 0.9%.** Nearly all of it is one share: Cupid fell 23% on the 30th and 32.2% on the 31st, to its day's low; NSE names no split or bonus. It is a futures share without a fixed price limit, so the test does not count it as stuck. The page's sales of 31 December are not in the test: a run ends before its last day's orders.
4. **One rule differs from today's page on purpose.** "Sold when far below its highest price ever", set alone or nearer than the buying rule, sells such a share always. Today's page keeps it while it still passes the buying rules. The site's one-year high already works as mine does. With 25% below, waiting off: 28.8% against 28.5% a year since 1999; 25.6% against 24.8% since 2010.
5. **"30 shares by the 200-day average" (Recommendation) buys at 5% each, not at a thirtieth**, as its practice book and today's page do. An equal part would be another set. The page says it in the set's line.
6. **Memory was read with a server of 275 MB at rest.** The live one holds about 500 MB more. My sums for it, not a reading: about 1,460 MB with the night's figures, about 2,080 without.
7. The whole suite: 7,492 passed, 6 failed, 6 errors. None is from this round:
   - `test_doc_references`: an F-number stands twice, only where your branch and vibrant-shannon meet.
   - Six in `test_nse_prices`: NSE's closes are not on this machine.
   - Five of S389 (`index_weights` two, `other_prices`, `price_limits`, `share_counts`): each passes alone. In one process with `tests/test_s311_research_7_dec.py` they fail, because a research script it loads turns warnings off. Shown for `price_limits`; the other four ask for the same warning. Both sides are on your branch.

## 1. S392
**a. Four sets beside the eight, twelve now.** Settings from `rule_settings.py`; both programs run on the same prices, waiting off, to 30 November 2026. Largest difference on any day: under 0.000000000001 for each.

| Set | In Configuration | A year since 1999, both programs | Since 2010, both |
|---|---|---|---|
| 30 shares by the 200-day average | Recommendation | 28.14% | 24.71% |
| Close to the one-year high | Near-high 90% | 25.49% | 20.26% |
| Until December 2026, last week left out | Skip 5 days | 26.58% | 21.65% |
| From January 2027, last week left out | Loose exits + skip 5 days | 28.43% | 24.24% |

With waiting on, to 31 December, all four read "Cannot tell" on five buying days; none is clearly better before 2010 and since. Each carries "Chosen after seeing these same years".
**b. The highest price ever**: for keeping too, and its years of prices (3 unless set, 0 to 30). Four mixes gave the same result as today's program since 1999 and since 2010. The page's sentence: "A share first traded after August 1997, when our prices begin, is held to this at once; an older one passes until it has enough years of prices." Before, my page left young shares out; that was not today's way.
**c. Averages of 2 to 4 days, and keeping nearer than 3%** (from 0.5%): the engine stands them; four mixes equal today's program in both spans.
**d. Several indices ranked together: not built. What it takes:**
- The engine asks one list who is a member on a day. It would ask each chosen list and take a share that stands in any of them; the ranking after that needs no change.
- Prices are held for one list's shares at a time. The mix needs those of all its lists, so more memory; not measured.
- The start is the latest of the lists' starts: with Midcap 150 that is April 2016, so most mixes are short.
- "4% of the list" and the sale place need the size of the mix on each day, as the lists overlap.
- The page: the list setting becomes a choice of several, in the address too. No verdict exists for any mix.

## 2. Sentences that follow the reader's numbers
- Three settings named the 20 shares of the live rules: the equal part, how far a winner may grow (at 10 shares it is 25%, the page said 15%), and whether the three ways to split the money differ at all. They now count from the reader's own mix.
- "Like a momentum index" said 20 shares and every month; it holds 30 and looks every half-year. Mended.
- A tried change over months of the reader's own got the verdict of the whole time. Now his months come first, and the whole time is named as such.
- A test holds all twelve sets, each with five variations, against what the engine runs.

**Head words for an untried mix, for the user** (nothing changed). "Higher, on paper" is all a hurried reader keeps, and it sounds like a finding.

| Now | Proposed |
|---|---|
| Higher, on paper. | **Higher in this one run.** |
| Lower, on paper. | **Lower in this one run.** |
| About the same, on paper. | **About the same in this one run.** |
| any of the three, under five years | **Too short to say.** |

The doubt then stands in the head itself. What it gives up: "on paper" there; it stays at the foot of the same sheet.

## 3. Rounded once
Every figure goes out with four decimals. The error came to one in twenty, not one in forty (two decimals sent, one shown). Same prices before and after: 155 of 10,989 numbers read changed, some only by more digits shown. No verdict changed. "Of the others, 35 of 155 stayed ahead" stays by the shown figure: 0.0 is not ahead. Two tests: one on the sum itself, one on the file (14 groups of figures).

## 4. Memory and waiting (S393's branch merged in for the reading)
A test now takes its turn at the site's gate, says "The site is busy; it starts as soon as there is room", hears Stop meanwhile, and lets its prices go when room is short. A result already made waits for nobody.

| Own test, two in a row | Result after | Highest memory |
|---|---|---|
| Alone | 10 and 8 s | 915 MB |
| Beside two readers, nothing made at night | 27 s, and over 100 s | 1,576 MB |
| Beside two readers, with the night's figures | 13 and 10 s | **957 MB** |

The 100 seconds were the Dashboard ranking two lists itself, then other pages in the line. With the night's figures no test waited.

## 5. To 31 December, read once whole
2026 is a whole year now: rules +29.6%, Nifty 500 −1.0%, rules until December +21.9%. The rules since July 1999: 27.1% a year, 23.0% after tax; the index 13.1% and 12.5%. The last three years: 10.0% against 6.8%. December: +0.7% against −3.1%. "So far" is gone from 2026, one part year is left (1999), and the index was better in 7 of 27 whole years. Mended: "one of them part years". The figures of the own test and of the page are the same for the live rules and the four new sets.
Not read again word by word: the parts whose words did not change since the last round (Configuration, the trades); there only the numbers moved.
