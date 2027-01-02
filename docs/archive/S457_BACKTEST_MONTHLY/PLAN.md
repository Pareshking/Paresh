# S457: the monthly job for the Backtest page's figures (2 January 2027)

`data/backtest_page.json` holds every figure of the new Backtest page that needs no reader's own test. Dashboard, Guide and Portfolio read it too, and a reader's own test ends on
its last day. It was made by hand, last on 2 January, and ends on 31 December 2026. The job `.github/workflows/backtest_page.yml` takes this over. **It has been started nowhere.**

## 1. When it runs

Every Sunday at 06:37 UTC (12:07 in India) it asks: has a month closed that the file lacks? Three Sundays of four it has not, and the run ends after the installation, about a minute.
The first Sunday after a month's last session is the 6th at the latest. First work: **Sunday 31 January 2027, for January** (last session 29 January).

It follows Saturday's full build of NSE's long price file, with its checks, by a day. It waits for no other job. The app pack follows it, as it follows every job that writes a file a page reads;
its second part makes the figures of Dashboard, Guide and Portfolio again.

## 2. What it needs

| Input | Made by | There on a Sunday |
|---|---|---|
| NSE's long price file and the traded value beside it (2008 on) | `nse_long_prices.yml`, each night and in full on Saturday; on the release | yes |
| The table of days at a price limit (`own_test_tables.parquet`) | the same job, its last step but one, **which may fail without turning it red** | look on 31 January: see 5 |
| Prices and traded value before 2010 | `nse_early_prices.yml`, by hand only | fixed |
| Closes of the Nifty 500 and 50 (`data/benchmarks.csv`) | `daily_sync.yml`, each night | yes |
| Closes of the other indices (`data/nse_indices_*`) | `nse_indices.yml`, each evening | yes |
| The Nifty 500 with dividends (`data/reference/nse/index_total_return.csv`) | `nse_reference_sync.yml`, each morning | yes |
| The lists of members and the sectors (`data/membership_history.json`, `data/indices/`, `data/nse_tv_classification*.csv`) | `daily_sync.yml` | yes |
| The lists and sectors before 2010, names of companies | files in the repository, by hand | fixed |

No key is needed: the price files come from the public release, the rest from the checkout. No rank, record or book is read or written; the only file written is `data/backtest_page.json`.

Time and memory, measured on 2 January 2027 with other work on the same machine:

| Step | By the clock | Of the processor | Most memory |
|---|---|---|---|
| Changes: 1,770 runs | 18 to 32 min | 12 min | 1.1 GB |
| Random picks: 2,500 runs, beside it | 20 to 37 min | 15 min | 1.0 GB |
| The figures | 3 to 5 min | 3 min | 1.6 GB |
| The check | 6 s | 3 s | 0.9 GB |

GitHub's machine has 16 GB and four processors. Expect 25 minutes; the job gives up after 75.

## 3. What it refuses

`scripts/backtest_page_month.py` is asked three times. A refusal writes its reason on the run's page, ends the run red (the failure alert opens an issue) and leaves the file on `main` alone:
the page keeps its older month and prints it. The next Sunday tries again by itself. The catch-up does not start it: what was refused after 25 minutes would be refused every three hours.

| Asked | Refused |
|---|---|
| Before counting | an input that ends before the month's last session, cannot be read, or has closes for fewer than nine in ten of the usual shares on the last day; a price file held back by Saturday's own checks |
| After counting: is it whole | a part missing, a list shorter, a figure gone, three years after tax that do not begin on a month's end (section 4), a file cut off, a last day that is not the month's last session, a month left out, years that are not what their months make, an index month that is not what the closes say, a file the page's own reader cannot read |
| After counting: does the past stand | a closed month that moved by more than 0.005 points, unless a price was corrected. The file now says with which prices it was counted (`about.inputs`: a few numbers for each share and year, 70 KB, not sent to readers), so the run can name the shares that were corrected and the first year this touches. Refused all the same: figures that moved before that year; a year that moved by more than 5 points, or all years together by more than 0.3 a year; lists, sectors or index closes of the past that are others too |

The last row can be accepted by a person: start the job by hand with the reason in `accept`. Nothing else can.

## 4. The rehearsal, 2 January 2027, in copies

**Today's files, with 1 January 2027 in them, counted to December.** None of 330 months moved against the file on `main`, and all 1,467 purchases are the same.
New in it is with which prices it was counted. Three other figures differ, since the program was corrected on 2 January after the file was made (S434, S448): what luck can make in three years is
14 points a year and not 15, the changes that set more than one rule are 70 and not 60 (the page counts these by itself), and the cash left over in small sums is up to half a point less.

**January made up.** 19 sessions were added, to 29 January (prices, traded value, limits, indices, lists), and the job's steps were run by hand in their order, with the clock at 31 January 12:07.
The numbers of January mean nothing; what matters is what else moved:

| | Before | Now |
|---|---|---|
| Last day | 31 December 2026 | 29 January 2027 |
| Months | 330 | 331 |
| Earlier months that moved | | 0 |
| Purchases | 1,467 | 1,469 |
| Size, KB | 776 | 778 |

Asked again for 7 February, the job finds nothing to do; on 28 February it finds February.

**What the rehearsal found on the page.** The line "the last three years, after tax" began on its first Friday, and the page draws it only when it begins on the month's last session. 29 December 2023 was a
Friday; 31 January 2024 is a Wednesday. From January on the picture would have been gone, with two lines of text in its place. The builder now begins on the month's last session, December's file
stays the same to the last figure, and the check refuses a file that begins elsewhere. Five tests of the page named December's own figures and would have turned red with January's file: they
now read the month from the file. All tests of the new pages pass with either file.

**Faults, each tried on real files:**

| Fault | What the run says |
|---|---|
| Every price file a month old | "NSE’s long price file: the last day is 1 January 2027, before the month’s last session, 29 January 2027." and the same for the traded value and the days at a price limit |
| Only the days at a price limit a month old | "The table of days at a price limit: the last day is 1 January 2027, before the month’s last session, 29 January 2027." |
| A price file cut off | "NSE’s long price file: could not be read (ArrowInvalid)." |
| The new file cut off | "backtest_page.json could not be read: it is missing or cut off (JSONDecodeError)." |
| The new file readable, with fewer purchases | "The new file is shorter than the one it would replace: buys has 1,000 rows, before 1,467." |
| 2015 another year, no price another | "The past moved. 2 of the 330 months before are others now, the first in July 2015; the year that moved most is 2015, the rule: 8.0% before, 9.7% now. (…) It is refused because no price of a share on the list before was corrected." |

Each ends with "The page keeps the file it has."

**A real correction.** The file of 1 January against today's count, whose prices were corrected for 61 shares on 2 January: 8 months moved, 2015 from 8.0% to 9.7%. With the old prices known, the run names
the shares, says "Corrected prices explain it" and goes on. Without them it refuses.

## 5. Before 31 January, and the first run

1. **The file counted once more before then: done.** The first file of 2 January did not say with which prices it was counted; if one past month had moved in January, the first run could not have
   told why and would have refused. The recount of the rehearsal goes in with this job, unchanged. Counted again on the joined code of 6 January's group it is the same in every figure; only the day, the
   seconds and the mark of the program differ.
2. A trial on GitHub, on any day: start the job by hand with `again` yes and `trial` yes. It counts and checks on GitHub's machine and changes nothing; the new file hangs on the run's page for 14 days.

On 31 January, look for:

- the run is green and took under 75 minutes; its page has the table "Before / Now" with 331 months and January's three figures;
- January of the Nifty 500 is the month's change that Market shows;
- "Every month to 31 December 2026 is as it was", or the names of the shares that were corrected: each should be known from that month's price findings;
- the open page says "29 January 2027", 2027 is called "January" and not a whole year, the tab "One year" still opens; a test of one's own ends on 29 January;
- with "After tax" on, the first picture still has its enlarged last three years, from the end of January 2024;
- Dashboard, Guide and Portfolio open without a wait, a quarter of an hour later.

If it stopped for the days at a price limit, the night's last step but one failed: start `own_test_tables.yml` with `publish` yes, then this job.

## 6. How to go back

- One month back: put the file's earlier commit in its place (`git checkout <commit> -- data/backtest_page.json`) in a pull request. Nothing else hangs on it. The next Sunday would count the month again: turn the
  job off first if its figures were the reason.
- The job off: Actions, "Backtest page figures (monthly)", Disable workflow. The page then stays at its last month, as before S457. From the 7th of the second month after it, the catch-up opens an issue for the late file.
- All of it: take the workflow, its line in `scheduled_failure_alert.yml` and in `app_pack.yml` and its two entries in `src/core/datasets.py` out again. `about.inputs` in the file is read by nothing else.
