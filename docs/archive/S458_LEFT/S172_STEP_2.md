# S172, step 2: the jobs stop committing their data (plan, 2 January 2027)

A plan; nothing is built. Read from the code at `61473a54` and 60 days of `main`.

**Advice.** All of step 2 is not worth it now: no page gets faster, and the pack's files add only about 17 MB a year to git. One data commit a day takes away as many commits (85 of 100) and keeps history, tests and clones. Build that after the new pages open.

## 1. Who commits what

873 commits in 60 days: **507 by the jobs (8.5 a day)**, 366 by people. 15 workflows use `scripts/commit_and_push.sh`. "Pack" is `app_pack.FILES`, 36 files.

| Workflow | Commits | How often | Files in the pack | Read by pages, not in the pack | Pages, old and new |
|---|---|---|---|---|---|
| `daily_sync` | 142 | weeknights, often twice | index lists, benchmarks, total market, highs, market caps, trading days, memberships, classification, corporate actions (20) | former members' prices, `weekly_fill_nano`, classification changes | every page |
| `nse_reference_sync` | 59 | daily | none | `data/reference/nse/`: names, holidays, notices, weights, founders | most new pages; old Actions, stock page |
| `screener_sync` | 58 | nightly | corporate actions | company ids | every page |
| `results_calendar` | 53 | nightly | results calendar (2) | results days, results told, profit parts | Dashboard, Actions, Watchlist, stock, Indices |
| `fii_dii` | 41 | weekday evenings | flows, DII | none | Dashboard, Market |
| `nse_long_prices` | 39 | nightly | breadth, qualified now, signal tests | price limits, share changes, gold, highest close, index funds | Dashboard, Market, most new pages |
| `nsdl_fpi` | 37 | twice a weekday | NSDL daily | none | Dashboard, Market |
| `nse_indices` | 34 | nightly | recent indices | index history, fear index and bonds | Dashboard, Indices, Sectors, Backtest, most new pages |
| `monthly_track_record` | 11 | 1st to 5th | book exposure | records, `record_books`, price notes | Portfolio, Actions, Dashboard |
| `backtest_reference` | 10 | Sunday | backtest reference | rule on past prices | Backtest, Dashboard, Guide |
| `momentum_health` | 10 | 2nd to 6th | four files | Nifty 1000's file, strong by size | Dashboard, Market |
| `screener_earnings` | 6 | Saturday | earnings | quarters, company tables | Indices, stock, most new pages |
| `nse_prices_backfill`, `nse_classification`, a weekly sync now gone | 3, 1, 3 | by hand, monthly, gone | none | price actions, classification | most new pages |

About 30 files the new pages read are not in the pack: they come from git even today. The night job that makes the new pages ready (`app_pack.yml`) commits nothing. Pages are from the code's file lists; none was opened.

## 2. The order, one pull request each

**Step 0, before any job stops:**

- One list of moved files: for these no page looks at git's copy, and the pack is built on R2's last copy.
- Each job puts its file on a shelf of its own in R2; `app_pack.yml` stays the one writer of the pack. (Its queue keeps only the newest waiting run.)
- The files of a job that are not in a pack join one, and their readers ask the pack. Large tables get a second pack.
- The same zip on the public `data-latest` release, which needs no keys.
- One script, "bring the files", first in every job, in CI, the rehearsal and the catch-up. A missing file stops it, red.
- A moved file leaves git and enters `.gitignore` in the same pull request (`daily_sync` adds all of `data/`).
- Old packs go after 30 days, month ends kept (the user's yes is needed: `docs/PENDING_DELETIONS.md`).

| | Job | Why here | First |
|---|---|---|---|
| 1 | `backtest_reference` | Weekly, counted anew, no other job reads it | Step 0; last week's "rule on past prices" is brought, as the script keeps parts of it |
| 2 | `nse_long_prices`, its three pack files | Counted anew each night; no other job reads them | One clean Sunday of 1 |
| 3 | `results_calendar` | The source gives it whole each night | `screener_earnings` brings it |
| 4 | `momentum_health` | Counted anew, but 2 reads it | 2 brings it |
| 5 | `screener_earnings` | Made from what R2 holds | The second pack; `results_calendar` brings its tables |
| 6 | `nse_indices` | `daily_sync` reads it | `daily_sync` brings it |
| 7 | `nsdl_fpi` | Own history; the source can be asked again | The script refuses to begin a new history |
| 8 | `fii_dii`, price limits and share changes of `nse_long_prices` | Own history; **the flows' source shows only the latest day, so a lost day is lost for good** | The same, and a dated copy each month |
| 9 | `daily_sync`, `screener_sync` | Every page and every rank hangs on them | A month without a fault in 1 to 8; the user's word on section 5's last line |

**Tried against itself** (the pack's own code, a made-up R2): jobs 1 and 2 do not commit, then the flows job runs.

- Today's code, old copy left in git: the pack goes **back** to the old evening; the run is green.
- Today's code, file out of git: nothing is published, for all 36 files; the run is red.
- Server started anew, old copy left in git: the page shows the old copy, as a fresh clone looks newer than the pack.
- With step 0's rules: right, also when a pack run in between is lost. So the order holds only after step 0.

## 3. When R2 is silent

| | Today | After step 2, nothing else done |
|---|---|---|
| Server already running | Keeps the pack it holds | The same |
| Fresh server, empty disk | Git's files, the same figures; the foot line names the backup copy | No file |
| Clone or CI, no keys | Git's files, no note | No file |

"No file" is often a wrong figure, not an error: breadth counts the past on today's members; without the corporate actions a split reads as a fall in the ranks. Only the log tells. Several loaders also ask for git's file before they ask the pack.

**What should stand in:** the last pack on the server's disk (today not read again after a restart), then the release's zip, with the foot line. If neither answers, the page says so and shows no ranks.

## 4. What would break

| What | What happens |
|---|---|
| Tests | At least 56 test files read a committed data file by name, 40 of them one that would move: stored figures, checks of the real lists, pages drawn from real files, the pack's own tests. About 72 more go through a loader (may overlap). 18 check the jobs' commit steps |
| CI without keys, clones, the rehearsal | All read `data/` in the checkout; they need the release's zip first, as the closes file does today |
| Users of `commit_and_push.sh` | The script stays for what remains in git |
| Catch-up, freshness (`src/core/datasets.py`) | Read the checkout. A moved file is "missing": its job is started again, then an issue opens. With `in_git=False` nobody watches it |
| Failure alert | Goes by runs; fine if a failed put ends red |
| Repository backup | Holds git's history. Moved files would have theirs in R2 only, where the backup lies too |
| Jobs after jobs | None starts on a commit, but the next one reads the earlier one's file from git |
| S457's `backtest_page.yml` (joins 6 January) | Commits `data/backtest_page.json` about monthly and checks it against the old one in git. Let it join as it is |
| GitHub's timed jobs | May be switched off after 60 days without activity (`schedule_watchdog.yml`): one more reason for some commits |

**The two retired ledgers.** The code retires one: Combined (`track_record_combined.json`, October to December 2026; old Portfolio still reads it). I found no second. The nearest is the list over ₹2,000 Cr: its three months stand in `track_record_nano.json`, which Ultra Nano Cap goes on writing. Both stay in git; no job should write Combined's again.

## 5. What stays in git for good

- **The records**, shadow records and `record_books`: evidence, only added to, each change with a public date.
- **Tables kept by hand**: index groups, corrections, notices, price notes.
- **Names, symbols, holidays, classification**: small, and a change should be seen.
- **Corporate actions and memberships**, I advise: they hold people's verdicts, and the ranks hang on them. That leaves 69 more commits in 60 days.

## 6. The way back

The commit step stays in each workflow behind the list of moved files. To return: bring the files, take the job's off the list and out of `.gitignore`, commit; the next run commits again. Git's history lacks only the days between. Rehearse it once with job 1.

## 7. What it gains

- **Commits in 60 days:** 507 to 77, or to about 145 if corporate actions and memberships stay. With one commit a day: about 75.
- **Size:** the jobs added 18.4 MB to git in 60 days, the 36 pack files only 2.8 of it (two price tables outside it: 6.7). People added 52. On R2 the pack takes about 2 GB a year while every copy is kept; with the other 30 files, 12 GB, over the free 10.
- **The running site:** a data commit does not restart it. The server pulls, and at the next visit drops the figures it held: all for 309 of the 507, a part for 198. A new pack drops the same, so step 2 saves only the pull and the reload of code.

**The smaller step, and my advice:**

1. Now, cheap: one commit per run (the results calendar makes up to four), and the small new files in `cache_scope.SMALL_FILES`, each after a look at who reads it: then they drop only a part.
2. After the opening, January's freeze and S457: step 0, but the files stay in git: all jobs put to R2, and **one job commits the day's files once, early in the morning**. The freeze still commits at once. With R2 silent, a fresh server shows that morning's figures.
3. After a month, the user decides whether the last commit goes too. I would keep it. The user asked for no commits at all, so this needs their yes.

**Not checked:** the whole clone's size; how many tests fail without `data/` (the suite was not run); the bucket's size today.
