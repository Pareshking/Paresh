# S457: the monthly job for the Backtest page's figures (2 January 2027)

`data/backtest_page.json` holds every figure of the new Backtest page that needs no reader's own test. Dashboard, Guide and Portfolio read it too, and a reader's own test ends on
its last day. It was made by hand, last on 2 January, and ends on 31 December 2026. The job `.github/workflows/backtest_page.yml` takes this over. **It has been started nowhere.**

## 1. When it runs

Every Sunday at 06:37 UTC (12:07 in India) it asks: has a month closed that the file lacks? Three Sundays of four it has not, and the run ends after the installation, about a minute.
The first Sunday after a month's last session is the 6th at the latest. First work: **Sunday 31 January 2027, for January** (last session 29 January).

It follows Saturday's full build of NSE's long price file, with its checks, by a day. It waits for no other job and none waits for it. When it has written a new file it starts the app pack, whose
second part makes the figures of Dashboard, Guide and Portfolio again.

## 2. What it needs

| Input | Made by | There on a Sunday |
|---|---|---|
| NSE's long price file and the traded value beside it (2008 on) | `nse_long_prices.yml`, each night and in full on Saturday; on the release | yes |
| The table of days at a price limit (`own_test_tables.parquet`) | the same job, its last step, **which may fail without turning it red** | look on 31 January: see 4 |
| Prices and traded value before 2010 | `nse_early_prices.yml`, by hand only | fixed |
| Closes of the Nifty 500 and 50 (`data/benchmarks.csv`) | `daily_sync.yml`, each night | yes |
| Closes of the other indices (`data/nse_indices_*`) | `nse_indices.yml`, each evening | yes |
| The Nifty 500 with dividends (`data/reference/nse/index_total_return.csv`) | `nse_reference_sync.yml`, each morning | yes |
| The lists of members and the sectors (`data/membership_history.json`, `data/indices/`, `data/nse_tv_classification*.csv`) | `daily_sync.yml` | yes |
| The lists and sectors before 2010, names of companies | files in the repository, by hand | fixed |

No key is needed: the price files come from the public release, the rest from the checkout. No rank, record or book is read or written; the only file written is `data/backtest_page.json`.

@@MEASURED@@

## 3. What it refuses

`scripts/backtest_page_month.py` is asked three times. A refusal writes its reason on the run's page, ends the run red (the failure alert opens an issue) and leaves the file on `main` alone:
the page keeps its older month and prints it. The next Sunday tries again by itself. The catch-up does not start it: what was refused after 25 minutes would be refused every three hours.

| Asked | Refused |
|---|---|
| Before counting | an input that ends before the month's last session, cannot be read, or has closes for fewer than nine in ten of the usual shares on the last day; a price file held back by Saturday's own checks |
| After counting: is it whole | a part missing, a list shorter, a figure gone, a file cut off, a last day that is not the month's last session, a month left out, years that are not what their months make, an index month that is not what the closes say, a file the page's own reader cannot read |
| After counting: does the past stand | a closed month that moved by more than 0.005 points, unless a price was corrected. The file now says with which prices it was counted (`about.inputs`: a few numbers for each share and year, 30 KB, not sent to readers), so the run can name the shares that were corrected and the first year this touches. Refused all the same: figures that moved before that year; a year that moved by more than 5 points, or all years together by more than 0.3 a year; lists, sectors or index closes of the past that are others too |

The last row can be accepted by a person: start the job by hand with the reason in `accept`. Nothing else can.

@@REHEARSED@@

## 4. Before 31 January, and the first run

1. **The file counted once more before then** (`again`: yes, or by hand). The file of 2 January does not say with which prices it was counted. If one past month moves in January, the first run could not
   tell why and would refuse. @@AGAIN@@
2. A trial on GitHub, on any day: start the job by hand with `again` yes and `trial` yes. It counts and checks on GitHub's machine and changes nothing; the new file hangs on the run's page for 14 days.

On 31 January, look for:

- the run is green and took under 75 minutes; its page has the table "Before / Now" with 331 months and January's three figures;
- January of the Nifty 500 is the month's change that Market shows;
- "Every month to 31 December 2026 is as it was", or the names of the shares that were corrected: each should be known from that month's price findings;
- the open page says "29 January 2027", 2027 is called "January" and not a whole year, the tab "One year" still opens; a test of one's own ends on 29 January;
- Dashboard, Guide and Portfolio open without a wait, a quarter of an hour later.

If it stopped for the days at a price limit, the night's last step failed: start `own_test_tables.yml` with `publish` yes, then this job.

## 5. How to go back

- One month back: put the file's earlier commit in its place (`git checkout <commit> -- data/backtest_page.json`) in a pull request. Nothing else hangs on it. The next Sunday would count the month again: turn the
  job off first if its figures were the reason.
- The job off: Actions, "Backtest page figures (monthly)", Disable workflow. The page then stays at its last month, as before S457. From the 7th of the second month after it, the catch-up opens an issue for the late file.
- All of it: take the workflow, its line in `scheduled_failure_alert.yml` and its two entries in `src/core/datasets.py` out again. `about.inputs` in the file is read by nothing else.
