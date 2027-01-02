# The adjusted open, high, low and volume: a job of its own (S338, 3 January 2027)

Owner, 27 Dec 2026: "Is NSE long file have Open, Close, Low, High etc saved? If not we should have it". First built inside the price job on the
branch of the one price file, which joins on 11 January. The user's yes of 3 January: a job of its own after the price job, for the session of
Monday 4 January on. Nothing of the price job changes.

## What runs when

`nse_long_ohlcv.yml` starts when `nse_long_prices.yml` has ended well, and by hand. It checks out the commit the price job ran on, takes the closes that job has just
published, makes them again from the same rows with the same functions, and keeps the day's open, high, low and volume beside each. One close that does
not come out as published, to the last bit, and nothing goes out.

- **Release `data-latest`:** `nse_long_ohlcv.parquet`, then `nse_long_ohlcv_report.json`. `nse_open_pack.parquet` is the job's own store. No R2 copy: no page here reads them.
- **A clock of its own, 05:53 IST, Tuesday to Saturday**, for the evenings nothing follows: a price job the catch-up started (GitHub tells no other job of it), or one that
  put its closes out and ended red. With nothing new it ends in under half a minute, by GitHub's own sha256 of the files.
- **Its own queue.** In the price job's queue a waiting run could push a waiting price job out.

| | Minutes | Why |
|---|---|---|
| First run | about 12 to 16 | every session read once from R2 for its open: 6.5 minutes for 4,780 sessions on Saturday 2 January |
| A normal night | about 6 to 9 | the build: 3 to 7 minutes, most of it the days taken from BSE, as in the price job |
| Nothing new | under 1 | |

These are read from the price job's runs of 1 and 2 January and from the trial below; the job itself has not run on GitHub. It adds nothing to the price job or to what waits for it: the
file is there 6 to 9 minutes after the closes, near 03:45 IST on most nights. Memory: 6.0 GB in the trial, with a lighter reading of BSE's table; about 10 of the machine's 16 GB is expected, as the price job needs.

## The opens

The price job's raw pack (8.7 million rows) has no open. `nse_open_pack.parquet` holds it for every row, about 54 MB in the trial. With each session stands a number made from the
rows its opens were read beside. A session the raw pack gained on Saturday, or whose rows were revised since, has no number or another one, and is read again; the others are not. The one to five sessions newer
than Saturday's pack are read each night anyway, for their rows.

## What the other project may rely on

1. **Ask for `nse_long_ohlcv_report.json` first.** It goes up last. `last_session` is the newest day in the file; `sha256` and `bytes` are the file's. If they do not match the
   file you got, the two were being replaced: ask again after a minute.
2. **One row a stock and session**, by `ticker`, then `date`; from 1 January 2008. `ticker, date, open, high, low, close, volume, value, raw_close, price_factor, share_factor, series, exchange`.
   Prices, volume and value are 32-bit numbers, the two factors 64-bit.
3. **`close` is the site's close**, the same number as in `nse_long_close.parquet` of that `last_session`, for every price of it.
4. **open, high, low** are as adjusted as the close: as printed x `price_factor`. **`volume`** is the shares traded / `share_factor`: splits, bonuses and consolidations only. **`value`** is the rupees traded, never adjusted.
5. **Take the whole file each time.** A new split or a corrected close changes a company's whole past.
6. **1,539 names are 1,483 shares.** 56 are old tickers that the close file repeats. They are not written twice: `repeats` in the report gives the ticker their rows stand under.
7. **`exchange` is BSE** on the 4,713 days NSE has no row for and BSE dealt; the whole bar is BSE's then. Where a share traded in two series on a day, the row is the one the close comes from.
8. Dividends under 10% of the price are not taken out, as in the closes. `faults` counts bars printed wrong; none is mended. Those with a high under the low are named in `high_under_the_low`.
9. Shares one of our indices has ever listed, not the whole exchange.

## When something is missing

| What | What happens |
|---|---|
| The price job fails or publishes nothing | This job does not start, or finds nothing new. The file ends where the closes end |
| `nse_long_hold.json` holds the closes back | The same: nothing new, green, no issue |
| The price job publishes and then ends red | Not started by it; the look at 05:53 IST makes the file |
| R2 does not answer, or lacks a session | Red, an issue, the file before stays. Opens already read are kept, so the next run reads only the rest |
| A session reached R2 in part before the closes were made, and whole after | The rows hold closes nobody published: refused. The next price job takes the whole day, and the run after it passes |
| A rule, a correction or a list changed between the closes and this run | After the price job: no matter, the commit is that job's. By hand or by the clock: refused until the next price job |
| The closes are replaced while the file is made | The closes are downloaded again before the check: refused; the run that follows the newer price job makes it |
| BSE's table or a pack cannot be downloaded | Red, the file before stays |
| A bar has its high under its low | Up to ten go out as printed, named in the report. More, or one on the last session: refused |
| The report cannot be uploaded after the file | Red. The report then tells an older sha256, so the other project waits, and the next look makes both again |

A red run opens an issue by itself (`scheduled_failure_alert.yml`), and the next green one closes it.

## The first run

After the merge, when no price job is running: Actions, "NSE adjusted daily bars (open to volume)", Run workflow, `opens` left at "no". If it stops because the closes were made under other rules (something merged since
Saturday's build), start "NSE long price file" first with `nightly` = yes; this job then follows by itself. If it stops at R2, start it again: what was read is kept.

`opens` = yes reads every open from R2 again. It is needed only if the opens were revised on R2 and nothing else of their rows was.

**The way back:** switch the workflow off, or take the commit out. No other job and no page reads its three files; they can be deleted from the release.

## What was checked, on the real packs

The night of 1 January, with the raw pack of 24 December, the five sessions since, the actions of 1 January and BSE's table of that night. R2 cannot be read here, so its answers came from the packs, and
**the opens were made up**, a point between each day's low and high.

| Check | Result |
|---|---|
| The published closes of 1 January | all 4,683,344 come out to the last bit, old tickers included |
| Against the code of the one-price-file branch, through its own price job | the same file, byte for byte: 4,467,303 rows, 13 columns |
| The Saturday after, the raw pack with the five sessions in it | 5 sessions read for their open, the same bars |
| The same again | no session read for its open |
| High under open or close, low over them, no volume | no row |

The first try was refused, and rightly: 2,053 closes of EVONILE (also under its old ticker) and OLAELEC differed. The list of actions at hand ends 2 October and lacks the face value of two later
rights issues, which R2's has. With the two values given, all agree.

**Not checked:** a run on GitHub; the real opens (both writers of R2's days store them, and the check wants one on 99% of each year's rows); memory with the price job's own reading of BSE's table.

## When the one price file joins (11 January)

Its own steps for this file go out of `claude/a-one-file` (line numbers of `c00dfd19`), and this job stays:

- `.github/workflows/nse_long_prices.yml`: lines 46 to 50 (the note), 234 to 251 (the check), 428 to 434 (the upload), 559 to 564 (the warning), 572 (left out of the artifact).
- `scripts/build_nse_long_prices.py`: lines 20 to 22, 63, `ohlcv_file` (267 to 285), 381 to 383, 447. `detail` stays: the list of price actions reads it.
- `scripts/check_long_publish.py`: `opens()` and its use. `--ohlcv FILE` stays for the years before 2010 (`nse_early_prices.yml`).
- `KEEP_BAR` in `src/loaders/nse_history.py` and its use in `scripts/nse_history_audit.py`: the raw pack then stays without opens. `read_history` keeps its `keep` from here.
- `src/loaders/nse_ohlcv.py`: this version stays; from the branch come back `EARLY_FILE` and `join`, which the years before 2010 use. When `notes.json` names each `share_factor` itself, as there, `SHARE_CORRECTIONS` can go.
- `tests/test_s338_adjusted_bars.py`: this version stays; the branch's tests of the years before 2010 and of `join` go into a file of their own.

Tried on 3 January in a copy: the merge stops in three files of code, `scripts/nse_history_audit.py`, `src/loaders/nse_ohlcv.py` and `tests/test_s338_adjusted_bars.py`. With this version of all three, this
job's tests and the price job's pass, but for one: it fails as long as the steps above are still in `nse_long_prices.yml`, so they cannot be forgotten. `nse_early_prices.yml` was not tried.
