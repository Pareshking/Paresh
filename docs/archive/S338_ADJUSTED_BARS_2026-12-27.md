# Adjusted open, high, low and volume, 1997 to date (S338, 27 Dec 2026)

Owner, 27 Dec 2026: "Is NSE long file have Open, Close, Low, High etc saved? If not we should have it"; "create entire series of
adjusted prices we already using". It did not: the published file held closes and traded value.

## The files (release `data-latest`)

| File | Rows | Size | Written by |
|---|---|---|---|
| `nse_long_ohlcv.parquet`, 2008 to date | 4,460,603; 1,481 stocks | 87 MB | `nse_long_prices.yml`, every build |
| `nse_early_ohlcv.parquet`, Aug 1997 to 2009 | 1,993,494; 903 stocks | 35 MB | `nse_early_prices.yml`, when its folder changes |

One row a stock and session, sorted by stock. The columns are in the head of `src/loaders/nse_ohlcv.py`. **Reader:** another site of the owner's, from the release each morning. No page of this app loads them.

**Two files, not one.** Every split of today moves the prices of 1999. One file would rewrite two million old rows on every
such night, and the years before 2010 have their own job. `nse_ohlcv.join(early, long, repeats)` makes one table, on today's
basis, as the Backtest joins its closes; `repeats` is in `nse_long_report.json` under `ohlcv`.

## Rules

- **Close**: the site's own, the same 32-bit number. Open, high and low get the same operations in the same order.
- **Volume** is divided by splits, bonuses and consolidations only. A demerger, a rights issue or a large dividend moves the price and gives nobody
  more old shares. From 2010 the kind comes from the verdict that applied the action (`nse_adjusted.share_factors`).
- **Hand corrections** (`notes.json`) name it: `share_factor` when shares were multiplied, nothing otherwise. Kirloskar Brothers (15 for 20) and
  Asian Hotels (1 for 2) lost shares and gave out a new company: 1.3333 and 2, not their price factors. A bonus in another kind
  of share (Pantaloon, Gujarat NRE, Jain Irrigation, Sundaram-Clayton) counts nothing.
- **Kwality's bonus of 2010** went to public holders only. It counts whole: the shares that trade are the public's.
- **Consolidations at a rename** (Paisalo, Signet, Nandan): old volume is divided by ten.
- **Before 2010** the action's words decide; `share_factors.csv` names the sixteen where they do not, and the build stops on a new one.
- **A day only BSE dealt**: BSE's own open, high, low and volume, `exchange` BSE. Volume there is BSE's.
- **`value`** is the rupees traded that day on `exchange`, as printed, never adjusted. R2's rows of 2010 to 2019 carry it x 1e5; those days are
  divided back by the rule of `src/loaders/nse_value.py`.
- **Zeros** printed for open, high or low are blank. Nothing else is touched.

## What was checked

| Check | Result |
|---|---|
| Close equal to the site's | All 4,673,888 cells from 2008 (55 repeated names included) and all 1,987,035 before 2010 |
| Joined closes against the Backtest's join | 6,408,603 cells; 3,482 differ, by one unit of 32-bit rounding (2 in 10 million), all in columns of renamed stocks |
| Rupees traded against the site's own `nse_long_value.parquet` | Equal on all 4,455,890 NSE rows from 2008; the middle row of every year, 1997 to 2026, is 1.00 of close x volume |
| Our pack against NSE's CM bhavcopy, 4,702 sessions | High, low, volume equal on 8,492,499 rows; close on all but one T0 row |
| CM bhavcopy against NSE's full bhavcopy (public mirror, 3,991 sessions, Jun 2010 on) | Open, high, low, close, volume all equal on 7,454,991 of 7,454,994 rows. Two are blank in the mirror; one volume differs (WTICAB, 19 Feb 2024) |
| BSE's own bars, 2008 on (3.94 million rows, closes within 2%) | High within 3% on 98.0%, low 98.2%, open 94.3% |
| BSE's own bars before 2010 (1.71 million rows) | 92.2%, 92.7%, 81.7% |
| Share step against dated share counts | 207 of 264 share events with a count from filings or yearly tables within 500 days agree to 10%. Most others are a new issue in the same window |
| Median volume 20 sessions before and after | Splits and bonuses: 0.80 adjusted, 2.16 as traded (ordinary days 0.97). Consolidations: 1.41 and 0.14 |

**The share counts found two actions the words did not tell.** Ballarpur, 31 Mar 2008: each share became five and two were bought back,
so three were left. REI Agro, 25 Nov 2008: the demerger cut the capital to 60%. Only volume changed.

## Faults in the data

- NSE's T0 rows: 240 of 271 have the close outside their own high and low, as they carry EQ's close. None is used: EQ is there on every such day.
- 526 rows of 1998 to 2003 have no open, 524 of them no high or low: NSE printed 0. They are blank.
- No used row has a high under its open or close, or a low over them.
- When a stock traded in two series on a day, volume is that of the series the close comes from, not of both.

## Not checked

The GitHub build with opens from R2: this container cannot read R2. R2's rows carry `open` by both writers' code. No adjusted volume
from another source was found that is right for every split: Yahoo's agrees across 80 of 147 share events of 1997 to 2006, and in the rest
its volume mostly misses the split or takes it twice while its price does not.
