# Backtest, fifth round (S388, S392, S395), 1 January 2027

**Patch:** `backtest_page_and_engine_1_jan_b.patch.gz` in this folder, 37 files, ten of them shared with the branch. `zcat … | git apply` goes through on `s392-backtest-again` and on the building branch at 7567f769, before and after the other branch is merged. It takes the place of `..._1_jan.patch.gz`.

## What must be there before it runs
1. The commits of `s392-backtest-again` (25602c57, fd29eec0, af9138a8): the patch goes in without them, but the page's own test asks the server through the frame's new place (fd29eec0), and Guide and Dashboard take the fall from the page's file (af9138a8).
2. `claude/vibrant-shannon-i0iq0d` (349fdb7e): the engine reads its price rules, the single price file and the dividends' index. Merged with this branch, F100 and F101 stand twice in `DATA_FINDINGS.md`: the other branch's two need new numbers (`test_doc_references` says so).
3. `nse_early_prices.yml` once after that merge, then `nse_long_prices.yml`: they publish the single price file and the file of days at a price limit.
4. `UMIYA_ONE_PRICE_FILE=1` in the app's secrets. Without it a reader's own test counts on the two old files and the page on the new one.
5. The figures made again on the published file (`run_backtest_page_studies.py` about 35 minutes, `build_backtest_page_figures.py` 2).

## Weak points first
1. **The nightly step has not run on GitHub.** Here it gave the test's file byte for byte, from the inputs the job has on its disk, but the last four days of those were put together by hand.
2. **The early file on the release today is of another making than the single price file** (8,397 daily moves differ). The step sees that and writes nothing; it works once point 3 above is done.
3. **"67.1%" holds for deals at closes.** Daily prices cannot show who found a buyer during the day.
4. The memory was read here, with a server of 60 to 400 MB at rest; the live one holds about 500 MB more. The case without the night's figures is higher than last time: 1,688 MB (1,576), and one test waited 72 s.
5. Two "not here yet" are left on the page: the rules with dividends, and an index fund after its fee; a third in a fold, the 2,003 sets of 24 December.
6. Only chromium. Safari's and Firefox's engines run on GitHub, which cannot see a patch.

## 1. Two falls since July 1999: 63.9% and 67.1%
Same high (7 March 2000), same low (17 September 2001), both daily closes, both before tax, same costs. Told the same, both programs say 63.8955%.

| | a fall of | step |
|---|---|---|
| the site's engine, two price files, every share can always be sold | 63.90% | |
| the single price file (Tata Sponge Iron and GHCL bought at other month ends) | 64.43% | 0.54 |
| a share that closed at its limit waits (S349) | 67.14% | 2.71 |
| (it waits only when stuck all day) | 64.55% | |
| (by month ends alone, waiting) | 58.89% | |

- **The 2.7 points are one evening.** Six sales were due at the close of 31 March 2000, and all six shares closed at their lower limit of 8%: GTL, Satyam, DSQ Software, Punjab Communications, Avaya GlobalConnect, Moser Baer. The page sells them on 3 to 7 April, 8 to 28% lower. GTL alone is 3.1 points of the growth, Satyam 1.6. BSE's own day table, asked today, shows GTL and Satyam at their lower limit on the same days.
- Demergers, payouts, tax, costs and the day of buying: no difference.
- **Right for "how far did it fall": 67.1%.** The rule deals at closes, and at those closes there were only sellers. It is also what the user chose (28 December) and approved for the live record (S390). Whoever sold during 31 March, while the six still traded, had about 64.5%.
- **Now:** Guide and Dashboard take the figure from the Backtest page's file as soon as it is there (without it the 63.9% stays, as on today's Backtest page), and all three pages say in words what the waiting makes of it. Nothing on today's site changed; `BACKTEST_RECORD.md` explains the two.

## 2. The nightly file (S395)
- A step of `nse_long_prices.yml`, last, after the job's own commit: may fail alone, ten minutes at most, only when the night's closes and day bars went out. 19 s and 2.7 GB here. To the release and to R2 (`prices/own_test_tables`, newest two kept), where the page's loader looks.
- It stops, and the last file stays, when the two files before 2008 are of two makings, when it ends before the closes, or when it tells over 1% fewer days at a limit than the published one. Four tests.

## 3. The page on the newest state
- The theme's test found one name the theme lacks, in a rule nothing used any more: out. The page asks the server through a part any page can bring (`beside` in its figures module), so the frame no longer names Backtest.
- "How the older rule did on our own 750" was "not here yet": now from the Sunday job's file, as on Portfolio (61 of 100 lists; 2025: −27.9%).
- "The Guide's 37%" was typed; it follows the figures now. Figures built again: every one the same but for what is new above.
- Two faults found by the whole test run, both the page's own: its figures program turned the single price file on for every test that ran after it, and the nightly step's options could not be read by the test that compares them with the program. Both mended, the first with a test.
- The unused block for the Dashboard is out of the figures file (S389's Sunday job took its place).

## 4. Memory of an own test
| Three tests in a row | Result after | Highest memory |
|---|---|---|
| Alone (two tests) | 8 and 7 s | 925 MB |
| Beside two readers, nothing made at night | 19, 72 and 22 s | 1,688 MB |
| Beside two readers, with the night's figures | 13, 10 and 11 s | **955 MB** |

## 5. Found on the building branch, mended there
**The nightly job left out four pages.** Since `share_changes.csv` is there, Guide, Screener, Sectors and Indices read it without naming it, and the job rightly refuses such a page; the stock page had the same gap. All five name it now, with a test. On the branch as it is now all ten were made in one run: 1.9 MB, 4 minutes, two at a time.

## Checks
- `newlook_check.mjs`: no fault for backtest, dashboard and guide. Pictures at 390 and 1,280 px, light and dark, each looked at from top to bottom: nothing to mend.
- Whole suite on both branches with the page on top: 7,725 passed, one failed (F100 and F101 twice, the other branch's), six of `test_nse_prices.py` could not run (NSE's closes are not on this machine; GitHub fetches them). `ruff check .` clean.
- Head words: none changed. No part of the page removed.
