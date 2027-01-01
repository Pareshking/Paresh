# Step 24: the release of Saturday 2 January 2027, step by step

Written 1 January 2027. Four local branches, each one commit on the one before; three pull requests. Everything a reader sees stays as it is until the switch `NEW_LOOK` is moved.
Without parts 3, 4 and 6 of `claude/vibrant-shannon-i0iq0d` (user, 1 January: the price file comes later, with the live ranks, "after I have seen the old and new figures").

## Weak points first

1. **Steps of the night that have never run on GitHub in this form:** those whose first run reads a year of results days and the weekly files. Each comes last in its job and may fail alone; the price file is out before they begin. The days at a price limit (S395) have run there, without publishing (section 5).
2. **The new Backtest page's figures do not follow the prices by themselves.** They end on 31 December and say so. Nothing counts them again until the command in section 5 is run (37 minutes); a job for it is not built.
3. **GitHub starts its jobs five to seven hours late.** The Saturday build of the long price file is set for 09:00 IST and began at 15:00 to 16:00 on the last two Saturdays. So the new code works in the jobs only from about 15:00 on Saturday, unless they are started by hand. The times below are of real runs.
4. **Going back:** GitHub's "Revert" button stops on conflicts once one night has passed. Section 4 has the steps by hand.
5. Only Chrome's engine was used here. Firefox and Safari's engine run on GitHub with each pull request that touches the pages (`newlook_browsers.yml`).

## 1. The branches

| | Commit | What | Readers see |
|---|---|---|---|
| `r1` | 00efecb6 | `claude/codebase-forensic-audit-mwytwp` (8e1998bb): the two launch nights, written up. Documents only | nothing |
| `r2` | 66fffb29 | Parts 1 and 2 of `claude/vibrant-shannon-i0iq0d` (349fdb7e): small fixes of tables and alarms; the index with its dividends beside the index without | Backtest: 12.0% a year for the Nifty 500 with dividends, beside 10.8%. Stock page: splits and bonuses named to the last session |
| `r3` | a04f7924 | The new pages of `claude/amazing-hopper-kwcpmz` (a5ae73ef) and the nightly files they read. Without its one-time and try workflows; `newlook_browsers.yml` runs on pull requests | nothing: `NEW_LOOK` is off |
| `r4` | this commit | The new Backtest page and the engine of a reader's own test; part 5; /configuration leads to its new places (S366) | nothing; today's Backtest and Portfolio read long trade lists quicker |

**Three pull requests: `r2` (with `r1` in it), `r3`, `r4`.** `r1` alone would cost a run and prove nothing. `r3` and `r4` could be one: the same is shipped and one run less (about 10 minutes of V1, 4 of Production QA), but one fault then takes back both. Recommended: three.

**To renew `r3` when `claude/amazing-hopper-kwcpmz` has moved:** put `tools/release/renew_r3.sh.txt`, `resolve_r3.py.txt` and `tidy_r3.py.txt` in one folder without their `.txt`; in a clean worktree `bash renew_r3.sh`. It prints the one command that carries `r4` on. Then the tests again.

## 2. What was proved here

| | r2 | r3 | r4 |
|---|---|---|---|
| All tests (`pytest tests -n 2`), `ruff check .` | 6,760 passed, 1 skipped; clean | V1 green on the state before (run 53100583719, d0b2cee8); on this one: the pull request's own run | V1 green on the state before (run 53123287210, 47a4f604); on this one: the pull request's own run. Here 1,009 tests of the new pages and the documents, on this state |
| Ranks on the closes of 31 December against main's: 750, 1,000, 466 (Nano) and 1,216 (Combined) names, 48 columns, order | equal | equal | equal |
| Dry run of the record (`update_track_record.py`): 750 | 10 months match, 1 accepted, 0 drift, as on main | the same | the same |
| Nifty 1000; Nano and Combined; "Recommendation" | 1 match; 1 and 1 accepted each; 1 match | the same | the same |
| January's books, all systems and shadow books, the pages' own books | equal to the last bit | equal | equal |
| The same on a made-up session of 1 January (December finished) | equal | equal | equal |

- **On the renewed state** (the building branch at 0a85f747, 1 January, 16:20 IST) both proofs of `r3` and `r4` were made again and are equal. What came after it (Dashboard, Portfolio, Market and the stock page: words, pictures and one rounding) is read by no rank, record or book; the proofs were not made a third time.
- **Every page opened on `r4`,** 390 and 1,280 px. Switch on: the twelve pages and `/configuration`, every fold, no fault but one, the picture of the falls on Portfolio ("z0 is not defined"), mended since and looked at again: no fault. Switch off: today's twelve pages and Configuration, no exception, no error of a script, nothing wider than the screen (`tools/release/oldpages.js.txt`).
- Main has moved by one commit since (6ad9abab, NSE's own lists of 1 January). It touches no file of the chain; the proofs are against 48aafc5f.
- "Equal" is to the last bit, name by name, column by column, made with each branch's own code from the published price files (`tools/release/ranks.sh.txt`, `record.sh.txt`, `cmp_ranks.py.txt`, `cmp_rec.py.txt`). The check can fail: with the whole of `vibrant-shannon` joined, 76 of the 750 ranks move, by up to 48 places, and 147 of the 1,000.
- Not touched by the chain, compared file by file with main: `nse_adjusted.py`, `nse_prices.py`, `nse_bundle.py`, `bse_fill.py`, `notes.json`, `backtester.py`, `calendar_momentum.py`, `early_history.py`, `pipeline.py`, `build_nse_long_prices.py`, `nse_early_prices.yml`, `nse_index_rebuild/`. Of part 6 one piece came, needed by part 5: the list of dated rule changes in `track_record.py` (18 lines, the same rules for every month).
- **The Dashboard's empty band is gone** (`r2`, `static/dash_charts.js`). Streamlit sizes a frame by its document's scrollHeight, which is never less than the frame, so a frame drawn in a narrower moment stayed tall. Made again here: 412 px, 340 px and back left 39 px under the book by industry (the very figure of the two red runs), 59 under the months, 65 under the size lists, and a turned phone 303. Now 0 or 1 everywhere, and a reading still moves nothing. The audit is unchanged and still sees a real fault: with 60 px put under every drawing it names all six charts.
- **The speed work of part 6 is not needed.** The new page's engine asks only for functions main has.
- **The night's build of the long price file ran through to its report** on local copies of the published files with `r4`'s code: 245 s, 9.4 GB; closes, traded value and the list of BSE days are byte for byte what main's code makes from the same inputs. After it, on its own output: price limits (5 s), gold, closes beside, index funds, and the days at a price limit (28 s here, 43 s on a busy machine, 3.6 GB). A new test holds the build to its report (`test_s388_long_build_to_its_report.py`), which the crash of part 3 (#914) would have failed.

## 3. Saturday, in order (times in IST)

Before anything: December is locked (the run of 1 January, 23:50, is green; `data/track_record.json` has 2026-12), and no job that writes to main is running: `gh run list -R Pareshking/Paresh --status in_progress`.

| # | Step | Command or click | Green looks like | Takes |
|---|---|---|---|---|
| 1 | Save for the way back | `git rev-parse origin/main` into a note, again before each merge | three commit numbers | 1 min |
| 2 | Put the chain on main as it then is | note the commits of `r2`, `r3`, `r4`; `git fetch origin main`; `git rebase --onto origin/main 48aafc5f r2`; `git rebase --onto r2 <r2 as noted> r3`; `git rebase --onto r3 <r3 as noted> r4` | no conflict (no job writes a file the chain changes: compared with every job commit since 18 December) | 2 min |
| 3 | PR 1 = `r2`: open, wait, merge | squash, own title and text, `expectedHeadSha` | V1 Full Validation, Lint, Canonical parity, R2 Focused, Membership rebuild | 8 to 10 min |
| 4 | Read main after it | `gh run list --branch main --limit 8` | V1 Production QA green | 4 to 5 min |
| 5 | Index with dividends, founders, index weights | `gh workflow run nse_reference_sync.yml` after step 7, once for both merges | "chore(data)" commit; `index_total_return.csv` ends on the last session | 1 to 3 min |
| 6 | PR 2 = `r3`: after PR 1 is in: `git rebase --onto origin/main r2 r3`, open, wait, merge | as 3 | as 3, and "New pages in three browsers" (up to 40 min; not required) | 10 min |
| 7 | Read main after it | as 4 | QA reads today's look by itself (the switch is off) | 5 min |
| 8 | PR 3 = `r4`: after PR 2 is in: `git rebase --onto origin/main <r3 as it was before its last rebase> r4`, open, wait, merge | as 3 | as 3 | 10 min |
| 9 | Read main after it | as 4 | as 4 | 5 min |
| 10 | **The file of a reader's own test, at once after PR 3** (before 11:35) | `gh workflow run own_test_tables.yml -f publish=yes` | its log, step "The days at a price limit": one line like "own_test_tables.parquet: 212,0.. rows, 0.48 MB; locks about 200,100, prices 3,9.., days of trading 8,070, through 01 Jan 2027"; then the step "Publish the table, only when asked" green with "R2 PUBLICATION VERIFIED"; `own_test_tables.parquet` on the release `data-latest`. It writes this one file and nothing else. Red: start it again; until it is there, a reader's own test says "This cannot run now. Not here yet: the days a share stood at its price limit", and all else on the page stands | 4 min (the trial took 3 min 51 s) |
| 11 | The night's files, once | the runs of the next table | | 25 min |
| 12 | The user alone sees the new pages | he sets `NEW_LOOK = "owner"` in the app's secrets and opens the site with his key | every page opens; seconds and memory from the site's own figures, peak under 2,300 MB | |
| 13 | Everybody | `NEW_LOOK = "on"`, on his word | `gh workflow run v1-production-qa.yml`: green on the new look | 5 min |

The red that came and went in V1's part "app (links)", "412 segbar frame taller than its drawing" (runs 53095073223 and 53097058940), is cured at its root in `r2`: a chart's frame could only grow (see section 2). If it comes again, it is real.

Steps 1 to 10 take about an hour and a half; planned for 03:05 to 08:10, when no job of the night or of Saturday runs. If a check is red, stop: the next one rests on it.

### What runs after the merges, and what to look at in each

Left alone, each comes at its own hour, late as GitHub is: on the new code from about 15:00 IST on Saturday. Started by hand in this order they are done in half an hour, and the user can look at whole pages in the morning.

| Run, its usual real start | After | Why | Last runs | Needs | Look at | Until then readers see |
|---|---|---|---|---|---|---|
| `nse_reference_sync.yml`, 14:35 | r3 | The index with dividends stops on 24 December; more than seven days behind it is not shown | 54 to 146 s | nothing | no line "were not updated"; `index_total_return.csv` ends on 1 January; `index_weights.csv` has December | Backtest says the comparison with dividends is not shown |
| `nse_long_prices.yml` (by hand: `nightly` = yes), 15:00 to 16:00, every session read anew, 21 min | r4 | The daily history of Market and Sectors, which every merge of code puts out of date; price limits, gold, closes beside, highest close, index funds, and the file of days at a price limit | 358 to 543 s, and about 2 min more | R2 keys; `nse_early_close`, `_full`, `_raw`, `bse_daily`, `nse_raw_pack` on the release (all there) | the step "The days at a price limit": about 200,100 locks, "through 01 Jan 2027"; `own_test_tables.parquet` on the release; the commit "price limits, numbers of shares and gold" | today's Market and Sectors take some seconds longer, as after any merge; a reader's own test on the new Backtest does not run and says what is missing |
| `screener_earnings.yml`, 16:35 | r3 | The week's results, then the company tables | 40 to 61 s, and about 3 min more | R2 keys | its last four steps: they may turn the run red, after the earnings are in | nothing |
| `momentum_health.yml`, 13:20 to 21:20 on the 2nd | r3 | The strongest shares inside each size | 53 to 68 s, and 1 min | nothing | `data/strong_by_size.csv` | "not here yet" on the new Market |
| `nse_indices.yml`, 00:20 | r3 | Fear index, bonds, overnight money | 59 to 77 s | R2 keys | `fear_bonds_cash.csv` ends on the last session | the day before's |
| `results_calendar.yml`, 01:40 | r3 | Results days of a year ago, the hour a result became known | 31 to 40 s, and up to 2 min | nothing | `data/results_days.csv`; HERO's row keeps both the result and the dividend | "not here yet" on two new pages |
| `backtest_reference.yml`, Sunday 16:20 to 17:20 | the long file | The rule on past prices, for Guide, Dashboard, Portfolio, Actions | 89 to 212 s, and 3 min | R2 keys | `data/rule_on_past_prices.json` with `record_rule` | "not here yet" on those pages |
| `app_pack.yml`, after each of them by itself | r3 | Its second job, `night`, makes the new pages' figures | pack 36 to 65 s; `night` up to 30 min, never run on main | R2 keys | ten pages and their seconds in its log; the pack's own job stays green whatever `night` does | a first visit takes some seconds longer |
| `repository_backup.yml`, Sunday evening | r3 | The weekly copy to R2 | new | R2 keys | "the new copy is poorer" must not stand there | nothing |

Not needed now: `nse_early_prices.yml` and BSE's new table on R2. Both belong to part 3.

**What was tried today without writing anything public:** every row above that reads only local files (section 2). Not tried: the steps' own uploads, the requests to the exchange, R2.

## 4. The way back

The tables are account B's ([#914, 1 January](https://github.com/Pareshking/Paresh/issues/914#issuecomment-8273337704)); checked here: that the chain holds none of the one-time workflows, and that `r4` comes out without a conflict after a night.

1. **Any fault in a new page:** `NEW_LOOK` = `off`, or the line taken out. Seconds; nothing else to do.
2. **`r4` out:** `git revert <its merge>`. No job writes a file it changed. The file of days at a price limit stays on R2 and the release, unread.
3. **`r3` out** (only when shared code breaks today's site; `r4` first): wait until no job that writes to main runs; `git revert --no-commit <merge>`; `git rm --ignore-unmatch` these twenty-one: in `data/` `at_limit.csv`, `at_limit_history.parquet`, `at_limit_study.json`, `price_limits.json`, `share_changes.csv`, `gold.csv`, `fear_bonds_cash.csv`, `results_told.csv`, `results_day_study.json`, `strong_by_size.csv`, `closes_beside.csv`, `highest_close.json`, `index_funds.json`, `results_days.csv`, `rule_on_past_prices.json`; in `data/reference/nse/` `founders.csv`, `index_weights.csv`, `owner_kinds.csv`, `results_filed.parquet`; in `data/reference/` `screener_companies.csv`, `screener_companies_read.json`. Then `git checkout <merge> -- scripts/collect_results_calendar.py` (without it a result and a dividend on one day show as "Dividend" only), all tests, a pull request. Keep a copy of `index_weights.csv`: a month-end that passes without its job is lost.
4. **`r2` out** (`r3` and `r4` first): `git revert`; the one conflict is `index_total_return.csv`: `git rm` it, `git revert --continue`. Keep the `bse/daily` line of `scripts/r2_retention.py`, or the next Sunday deletes two of the three copies of BSE's table.

No price, rank or track record is wrong after any of these: the chain changes none.

## 5. The Backtest page (S402, S395, S401)

**Today's live page against the new one.** Both on today's two price files, the Nifty 500 list, the rules from January 2027, before tax.

| | Today's page | New page, every share dealt in at once | New page, as built: a share at its price limit waits |
|---|---|---|---|
| **July 1999 to November 2026,** % a year | 28.6 | 28.6 | **27.2** |
| Nifty 500 | 13.2 | 13.2 | 13.2 |
| Deepest fall | 63.9% (7 Mar 2000 to 17 Sep 2001) | 63.9% | **66.0%** |
| Back at that high | 13 Dec 2004 | 13 Dec 2004 | 28 Dec 2004 |
| ₹100 became | 99,831 | 99,831 | 73,817 |
| Shares sold; won; middle days held | 1,445; 48%; 94 | 1,444; 48%; 94 | 1,443; 48%; 94 |
| Whole years ahead of the index | 20 of 26 | 20 of 26 | 20 of 26 |
| **January 2010 to November 2026,** % a year | 24.6 | 24.5 | **23.4** |
| After tax; Nifty 500 before tax | 20.8; 10.8 | 20.7; 10.8 | 19.8; 10.8 |
| Deepest fall | 33.0% | 33.0% | 33.0% |
| **To 31 December 2026, as the new page prints it** | its table ends in November | | |
| Since July 1999, rules from January | | 28.6 | **27.2**; after tax 23.1 |
| Rules until December; deepest fall | | | 23.9; 65.3% |
| Nifty 500; after tax; deepest fall | | | 13.1; 12.5; 68.0% |
| Since 2010, later part of the long run; begun anew | | | 23.2; 23.4 |
| The last three years; Nifty 500 | | | 10.0; 6.8 |
| Average of five buying days; its deepest fall | | | 26.7; 66.2% |

- **The whole difference is the waiting** (S349, the user's choice of 28 and 31 December). With it turned off the new engine gives today's figure to the rupee since 1999. Since 2010 it is 0.1 lower (24.54 against 24.63): the new page also reads 2009 from the early file (on the long file alone 24.60; the last 0.03 was not looked for).
- **Odds** (S386: about 60, 61 to 65, 65 to 69, 68 to 75 in 100 for 1, 3, 5, 10 years): today's page has none. They rest on a judgement of the lead and stay as written on 31 December. Made again from the two files' months with the same program: 60, 64, 69, 75, as before; that was before the last mend of the engine, which moves the return by 0.04 points a year, and was not repeated.
- **The last mend moved little:** 27.13 to 27.17% a year, the fall 66.6 to 66.0%, after tax 23.05 to 23.08, since 2010 23.30 to 23.23; rules until December 23.94 to 23.92 and 65.5 to 65.3%. Of the 165 changes none passes, as before. All studies were run again.
- **For part 3, later: two files against the single file,** both before that mend, to 31 December: 27.13 and 27.14% a year; after tax 23.05 and 23.04; since 2010 23.30 and 23.41; deepest fall 66.6 and 67.1%; dealt in at once 28.57 and 28.51, fall 63.9 and 64.4%; rules until December 23.94 and 23.87; 1,446 and 1,448 purchases. No head word of the page changes.
- **What only the published file can settle:** nothing in this table: the closes are the published ones of 31 December. A later correction of an old price moves these figures; the page then names an older date than the price file.

**The days at a price limit (S395) can be made from today's files.** `scripts/build_own_test_tables.py` joins the two files as the Backtest joins them, and reads each day's high, low and printed close from the early file before 2008 and from the night's raw rows since (BSE's on the 4,715 days whose close came from BSE). 200,049 days of 1,920 shares; 99.3% are the same as from the single file, the rest mostly July to December 2001, where the single file has another source. The page's own figures do not need it; until it is there, a reader's own test says which file is missing.
**Tried on GitHub on 1 January** (run 53118723832, nothing published): the long file built by itself in 3 min 6 s, the table in 17 s, all in 3 min 51 s; 200,049 locks through 31 December, and the file is the one made here to the last byte (sha256 78f6b82c...). Not tried: the two commands that publish it.
It is made in two ways: by every build of the long price file, as its last step, and alone by `own_test_tables.yml`, by hand, which puts this one file on the release and on R2 (`prices/own_test_tables`) and nothing else. That run uses the night's own commands (a test holds the two together) and stops when its closes are not the very ones the site reads.

**Beside its drawing** (S401), every fold opened, 390 and 1,280 px: the same parts in the same order, heights 37,681 and 23,742 px (drawing 37,702 and 23,742). One thing had drifted and is mended, with a test: in "The lead, by the year of the start" the bar of 2026 (30.6 points) grew out of its picture, whose top was typed as 18. `newlook_check.mjs`: 102 folds, no fault. A reader's own test, run in the browser, gives the page's own figure (sold below the 50-day average: 25.1% a year, 24.2% over five buying days, fall 65.5%, in both places).
Still "not here yet" on the page: the rules with dividends; an index fund after its fee; luck of the 2,003 sets of 24 December; the older rules on our own 750 until the Sunday job has run.

**A reader's own test beside two open pages,** read on this machine while three other jobs used it (`tools/release/memtest.sh.txt`; a fresh server, no figures of the night):

| | First test | The next two | Highest memory |
|---|---|---|---|
| Nothing else open | 9 to 11 s | 1 to 2 s | 903 MB |
| Dashboard and Screener stand, then the test | 46 s, most of it waiting for the site to finish those pages | 1.3 s | 1,147 MB |
| All three asked for in the same second, the worst case | 19 s | 54 and 23 s, waiting for the two pages | **1,524 MB** |
| With the night's figures (read on 1 January, step 16) | 13 s | 10 to 11 s | 955 MB |

**Two readers press Apply in the same second** (two browsers, a fresh server, 1 January, on a machine with four times more work than processors; `tools/release/two.js.txt`): the first runs at once; the second reads "One test runs at a time. Yours is next. One reader is ahead, about 30 seconds", and his begins by itself when the first is through.

| Asked for together | First answer | Second answer | Highest memory |
|---|---|---|---|
| Two usual tests | 31 s | 31.7 s | 850 MB |
| *On a server that holds 500 MB more from the start, as the live one does:* | | | |
| A slow test (stop 5%, the next share at once: 2,762 trades) and a usual one; a third reader opens the Dashboard 1.5 s later | 134 s | 208 s; the Dashboard after 146 s | 1,743 MB |
| Dashboard, Screener and a test in the same second, two more tests after them | 28 s | | 1,622 MB |
| The Dashboard alone, without the night's figures | | | 1,605 MB |

**The highest is 1,743 MB; the limit is 2,300.** Before two mends of this afternoon the same two cases took up to 2,265 and 2,114: a test that waited for a page looked only once, or not at all, whether the page needs the room; it looks every half second now and lets its prices (600 MB) go. And with "RSI" and "the next share at once" the prices were not freed at all (new with account B's faster engine, never out). Each has a test.

What makes it so (`src/newlook/own_test.py`, `src/engine/compute_gate.py`): one thread for the whole site works the line (`_work`), each test takes the site's one-at-a-time gate (`turn`), a waiting test makes room above 1,300 MB (`_make_room`), and above 1,800 MB the prices go after a test; a seventh reader is told to try again in a minute (`WAITING`), and who closes the page loses his place after 12 seconds (`GONE_S`). So memory does not add up with readers.
**What to know:** while a test runs, a page that has to be worked out waits for it: a few seconds for a usual test, up to three minutes for a review every day (33 s for a stop with "the next share at once"; 378 before account B's mend). With the night's figures (`app_pack.yml`, job `night`) pages are not worked out at a visit. So that job should be green once before the switch is on for everybody.

**A second count, by account B with a program of its own** (#914, 1 January; written from the rules, without our code; the page's readings of the rules taken over after the first comparison; its first figure before that, dealt in at once, was 29.5%):

| | This page, to 31 December | Account B |
|---|---|---|
| Rules from January: a year, deepest fall; after tax | 27.17%, 66.0%; 23.08% | 27.08%, 65.8%; 23.17% |
| Every share dealt in at once | 28.57%, 63.9% | 28.45%, 63.8% |
| Rules until December; after tax | 23.92%, 65.3%; 19.55% | 24.16%, 65.3%; 19.90% |
| Nifty 500 | 13.07%, 68.0% | 13.07%, 68.0% |

It found four things first, all mended in `r4`: a waiting purchase was lost when its share came free while its money was still in a stuck sale (now it waits for the money too, until the next review: 27.13% and 66.6% before); the words on dividends since 1999; the words "an equal part" for more than 20 shares (**the engine is right and does what today's live Backtest does:** at a return to equal parts each share gets one part in as many as pass, at most 5%; the form now says so. Held to 3.3% always, 30 shares would give 28.2% a year and a fall of 56.6%, against 27.2% and 60.9%); "67.1%" in two documents. One reading has no written rule: the place of a share counts both lines of Tata Motors, 0.36 points a year through one trade (RECLTD, June 2023). It stays, and stands in `BACKTEST_RECORD.md`.

Its second look (1 January, afternoon) found four more, mended too: two more settings that took minutes with "the next share at once"; 682 shares "bought in all" where 681 were (one was chosen and never bought); a share sold by a stop and bought again with what still waited of its own purchase (NIITLTD, August 2015): the 17 of the 165 changes that sell between reviews were run again, none moves by more than 0.03 points a year, no verdict changes, and the page's own rules have no such sale; "usually about 6 seconds" over tests of a minute or two. On the first day of 42 of the 61 waits the share also traded at other prices; the page says so, by count.

**Why the fall of 2000 to 2001 is deeper here: one week.** The ratio of the two lines (waiting over dealt in at once) is 0.997 on 31 March 2000, 0.933 on 7 April, 0.942 at the low of 17 September 2001. Six sales, 22% of the account, were due on 31 March. Close in Rs, its change, Rs crore dealt in; "floor": closed at the lowest price allowed, "all day": stood there from the first trade.

| Share, part of the account | 31 March | 3 April | 4 April | 5 April | 6 April | 7 April | Sold |
|---|---|---|---|---|---|---|---|
| GTL, 8.6% | 2,261.05, −8.0%, floor (224) | 2,080.20, −8.0%, floor (239) | 1,913.80, −8.0%, all day (8.3) | 1,760.70, −8.0%, all day (4.5) | 1,662.65, −5.6% (89) | | 4 sessions later, −26.5% |
| Satyam, 4.6% | 4,507.85, −8.0%, floor (412) | 4,147.25, −8.0%, floor (99) | 3,815.50, −8.0%, all day (4.3) | 3,510.30, −8.0%, floor (229) | 3,325.65, −5.3% (437) | | 4, −26.2% |
| DSQ Software, 3.2% | 1,667.70, −8.0%, floor (277) | 1,534.30, −8.0%, floor (124) | 1,411.60, −8.0%, all day (1.8) | 1,298.70, −8.0%, floor (29) | 1,194.80, −8.0%, floor (7.6) | 1,290.40, +8.0% (63) | 5, −22.6% |
| Punjab Communications, 2.1% | 119.75, −8.0%, floor (0.44) | 110.20, −8.0%, floor (0.09) | 101.40, −8.0%, all day (0.03) | 93.30, −8.0%, floor (0.17) | 86.20, −7.6% (0.23) | | 4, −28.0% |
| Moser Baer, 1.9% | 308.00, −8.0%, floor (3.3) | 284.30, −7.7% (9.3) | | | | | 1, −7.7% |
| Avaya GlobalConnect, 1.8% | 163.75, −8.0%, floor (0.45) | 150.65, −8.0%, floor (0.20) | 138.60, −8.0%, all day (0.04) | 127.55, −8.0%, floor (0.23) | 120.25, −5.7% (0.37) | | 4, −26.6% |

Purchases that waited in that fall: Reliance (31 March to 6 April 2000: free on the 3rd, its money on the 6th), Elgi Equipments (31 May to 1 June), Balaji Distilleries (31 August to 4 September), Aban (31 July to 1 August 2001); four more waited for the money of the six. No other sale waited.

| What counts as locked | A year | Deepest fall |
|---|---|---|
| The page: every close at the limit, however much was dealt in before | 27.17% | 66.02% |
| One day's wait at most in that week | 27.33% | 64.81% |
| Only days that stood at the limit all day | 27.84% | 63.99% |
| Sales wait, purchases never | 27.78% | 65.67% |
| Purchases wait, sales never | 27.98% | 64.02% |
| As the page, but 31 March 2000 alone is free | 27.45% | 63.91% |
| Nothing ever waits | 28.57% | 63.90% |

The page's rule is the strict one; it now says so beside the figures ("It counts however much was dealt in before"), with the all-day reading's 27.8% and 64%.

**Counting the figures again** (after a mended price, or to carry them to a later month): a folder with `nse_early_close`, `nse_early_value`, `nse_long_close`, `nse_long_value` and `own_test_tables.parquet` from the release, its name in `BACKTEST_PAGE_FILES`; then `python scripts/run_backtest_page_studies.py changes studies/changes.jsonl`, `... luck studies/luck.jsonl` (about 18 minutes each, side by side), `python scripts/build_backtest_page_figures.py --studies studies --out data/backtest_page.json` (2 minutes).

**When part 3 comes:** `src/engine/owntest/files.py` (`closes()`) is the one place that names the two files; `scripts/build_own_test_tables.py` reads the same two. The version for the single file is kept in the local branches `part3-later` and `part3-later-page`.

## 6. /configuration (S366)

With the new look on, `/configuration` opens the Screener at "Count the months otherwise", open, with one line above it: "Looking for Configuration?" and links to the rules (Backtest), the lists and files (Data) and the Guide. The menu has no Configuration. Back returns to where the reader was. `/configuration?look=today`, and the switch off, show today's Configuration; nothing of it is removed. Tried at 390 and 1,280 px: no fault, 30 folds; `newlook_production_qa.py` asks for the address too.

## 7. Not checked

- The two commands of `own_test_tables.yml` that publish the table: they are the night's own, and run for the first time on Saturday.
- The chances of S386 with the last mend of the engine (0.04 points a year).
- Anything on R2, GitHub's upload steps, the exchange's answers: nothing was sent or published from here.
- The switch on "owner" on the live site, its speed and its memory there.
- Firefox and Safari's engine on `r4` from this machine (GitHub runs them); the Backtest page on a real phone.
- The long run of a whole Saturday build (every session read from R2): here the night's form ran.
- Whether the page's typed history ("What earlier tests found", 28 November) would read otherwise today: it carries its own date.
