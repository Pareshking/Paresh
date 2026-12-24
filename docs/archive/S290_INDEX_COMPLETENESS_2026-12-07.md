# S290: stock prices, index levels and index membership, how complete (7 Dec 2026)

Owner, 7 Dec 2026: "check Backtest stock, index all the history, do we have full history or not ... may be we
don't have full universe of indices". This file covers the two index parts: the index **levels** the pages read,
and the index **membership** lists the universes are built from. Part 3 covers the stock prices: the holes in
the long file and the two-year closes, and the fill the owner approved the same day (S276).

Read only. NSE's daily all-indices file is
`https://nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv`. It was fetched for 48 dates on
7 Dec 2026, 02:2x to 02:4x UTC, with the `src/core/http_headers.py` NSE headers and 1 s between requests. Two
dates answered 404 (12 and 13 Mar 2015); the other 46 answered 200. The session calendar is the index of NSE's
long price file: 4,688 sessions, 1 Jan 2008 to 4 Dec 2026. Scratch outputs are in the session scratchpad
(`s290_idx/`).

## Summary

| Dataset | Span | Holes found | Faults confirmed by NSE's file | Not checked |
|---|---|---|---|---|
| `data/benchmarks.csv` (Nifty 50, Nifty 500) | 7 Jun 1999 to 4 Dec 2026, 6,842 rows | 0 sessions missing from 2008 | none | Before 2008 there is no session calendar. Two 5-day gaps (16-21 Mar 2000, 2-7 Nov 2005) |
| `data/benchmark_indices.csv` (11 series) | 21 Feb 2012 (Nifty 50, 200) to 4 Dec 2026 | 4: Nifty 50 and 200 on 12 Mar 2015; Microcap 250 on 25 May and 18 Jun 2021 | none. NSE has no level on any of them | none |
| `data/nse_total_market.csv` | 14 Oct 2021 to 4 Dec 2026, 1,275 rows | 0 | none | none |
| NSE store, app copy (`nse_indices_history.parquet` + `nse_indices_recent.csv`, 147 keys) | 21 Feb 2012 to 4 Dec 2026 | 73, on 15 dates | **0 holes are ours.** Two other faults: (a) 9 renamed series not joined, so they start late; (b) High Beta 50 at half its level for 14 sessions in Jul 2014, from NSE's own file | Sector and strategy moves over 10% (not second-sourced) |
| `data/membership_history.json` (8 indices) | 1 Jan 2010 (50, Next 50, 500) to 5 Dec 2026 | No period without a list after each index's start. No review month without a change that NSE's notice does not also show | **1:** Nifty 500 lacks HEGRAPHITE, 27 Nov to 4 Dec 2026 | Midcap 150, Smallcap 250, Microcap 250 and Total Market have no outside list before 2026 (`nse_index_rebuild/PROTOCOL.md:64`) |
| Member prices in `nse_long_close.parquet` | 238,403 member-month cells, 1,484 stocks | 36 cells (19 stock-days) with no close on a month-end signal day; **9 after the S276 fill** (Part 3) | none new. 5 are S276 (known). The 9 left: 6 traded on neither exchange, 3 refused by the fill's rule | none |
| `data/nanocap_membership.json` (> ₹2,000 Cr) | 4 month-ends, 31 Aug to 30 Nov 2026 | none | not an NSE list | its own rule, not audited here |

## Part 1: index levels

### Who reads what

- **Backtest:**
  - the Nifty 500 from `benchmarks.csv`: `src/ui/views/backtest_view.py:1503`, through `src/loaders/price_loader.py:26-41` and `src/loaders/benchmark_store.py:30,77`;
  - the Nifty 50 for its universe: `backtest_view.py:1201`;
  - each universe's own index, the Total Market and the Nifty200 Momentum 30 from the NSE store: `backtest_view.py:1178-1185`, `src/ui/indices_data.py:26,41`, and `src/engine/backtest_page.py:39-49` (`UNIVERSE_INDEX`, `TOTAL_MARKET_FROM`, `MOMENTUM_INDEX`).
- **Market:**
  - `market_view.py:204-205` reads `benchmarks.csv`;
  - `market_questions_view.py:128` reads `nse_total_market.csv`, through `src/loaders/total_market.py:15-31`;
  - `market_questions_view.py:148,157,169-173` read `benchmark_indices.csv`;
  - the regime joins the Nifty 500 to the Total Market (`price_loader.py:54`).
- **Dashboard:** `dashboard_home_view.py:1497-1498` (every `benchmark_indices` series), `:1528-1529` (`benchmarks.csv`) and `:2376-2404` (the NSE store).
- **Indices:** `indices_view.py:842` reads the NSE store, `src/loaders/nse_indices.py:372` (`read_compact`).

### benchmarks.csv

- **Coverage.** Sources: NSE 3,653 rows, Kaggle 3,186, SS 3. From 1 Jan 2008 there is no missing session and no row on a non-session.
- **Moves over 10%.** All are Kaggle rows except 2020.

| Date | Nifty 50 | Nifty 500 | Second source (fetched 7 Dec 2026) |
|---|---|---|---|
| 17 May 2004 | -12.24% (1582.40 to 1388.75) | -12.09% | stableinvestor.com/2021/03/biggest-nifty-1-day-falls.html: -193.65, -12.24%. Equal |
| 21 Jan 2008 | -8.70% (5705.30 to 5208.80) | -10.16% | same page: -496.5, -8.70%. Equal |
| 24 Oct 2008 | -12.20% (2943.15 to 2584.00) | -10.95% | same page: -359.15, -12.20%. Equal |
| 18 May 2009 | +17.74% (3671.65 to 4323.15) | +16.22% | dnaindia.com/business/report-10-year-high-top-single-day-gain-at-sensex-2791282 (article of 21 Sep 2019): Nifty "ended 651.50 points higher than its previous session" on 18 May 2009. Ours is +651.50. Equal |
| 23 Mar 2020 | -12.98% (7610.25) | -12.81% (6243.00) | NSE file 23032020: 7610.25 (-1135.2) and 6243.0 (-917.1). stableinvestor gives -1135.2. Equal |

- **Not confirmed.** The Nifty 500 moves of 2004, 21 Jan 2008, 24 Oct 2008 and 18 May 2009 have no second source found. Yahoo answered 429 and was not asked again. NSE's press release of 18 May 2009 (`nsearchives.nseindia.com/content/press/18052009.htm`) answered 503 and was not asked again.

### NSE store (app copy)

**Coverage.** 147 stock-index keys. 3,664 of the 3,665 sessions in its span have rows; the missing one is 12 Mar 2015. There are 387 derived rows (`derive_missing`, `nse_indices.py:220`).

**Holes, by date (73).**

| Date | Indices | NSE's file |
|---|---|---|
| 12 Mar 2015 | 34 | no file (404, asked again 7 Dec). Known: DATA_CORRECTNESS.md:190 (S168) |
| 29 Jul 2019, 1 Jan 2020 | Nifty100 Alpha 30 | no level |
| 22-30 Jun 2020 (7 sessions) | Nifty100 ESG Sector Leaders | no level. On 22 Jun NSE prints "Nifty100 ESG Sector Leaders - Old" 1794.09, points change 12.30. That is 19 Jun's 1781.79 + 12.30, the same series under another label |
| 18 Feb, 5 May 2021 | Nifty500 Multicap 50:25:25, Nifty Healthcare | no level |
| 25 May, 18 Jun 2021 | the same two, plus Nifty Microcap 250 | no level |
| 8 Nov 2026 (Muhurat, Sunday) | 20 indices first listed in 2026, Nifty Next 100 among them | no level (147 rows, none of the 20) |

- **The NSE check.** All 39 holes outside 12 Mar 2015 were checked against NSE's file of their date: NSE has no level for any of them.
- **Our closes against NSE's.** In the 46 files downloaded, no close of ours differs from NSE's on any index both hold.
- **Readers.** Microcap 250 is a Backtest universe index. Its two holes are NSE's.

**Fault (a): renamed series not joined.** The rename table `data/reference/nse_index_aliases.csv` (`nse_indices.py:37`) lacks these names, so `compact()` (`:321`) drops their earlier rows. In each case NSE's points change on the rename day proves the series is continuous.

| Index | Our first date | Earlier rows in NSE's files | Evidence |
|---|---|---|---|
| Nifty CPSE | 9 Nov 2015 | "CPSE" on 2 Jun 2014, 18 Mar 2015 and 6 Nov 2015. Launch notice `ind_prs13032014` | 6 Nov 2015 close 2072.75; 9 Nov 2060.80 with change -11.95 |
| Nifty50 Shariah, Nifty500 Shariah, Nifty Shariah 25 | 9 Nov 2015 | as "S&P CNX ... Shariah" from at least 16 Nov 2012; "CNX Shariah25" from 2 Jun 2014 | 1810.74 to 1805.37 (-5.37); 2132.74 to 2134.69 (+1.95); 3247.09 to 3243.55 (-3.53) |
| Corporate Group: Mahindra, Aditya Birla, Tata, Tata 25% Cap | 29 Apr 2024 | "Nifty Mahindra Group" etc. from 31 Mar 2016 (26 of the files) | 26 to 29 Apr 2024: 25155.49 + 156.24 = 25311.73; 7575.82 + 101.31 = 7677.13; 18034.74 + 156.86 = 18191.59 (one paisa of rounding); 16243.70 + 134.65 = 16378.35 |
| Nifty100 ESG Sector Leaders | (a hole, above) | "- Old", 22 Jun 2020 | as above |

- **Where it was raised before.** `docs/archive/INDICES_RESEARCH_DATA_2026-11-21.md` §5 says these should be joined; its open item 4 is "Exact seam dates ... Corporate Group renames".
- **Reader.** Only the Indices page: the series start and its charts.

**Fault (b): Nifty High Beta 50, 14 Jul to 1 Aug 2014 (14 sessions), at about half its level.**
- NSE's file of 14 Jul 2014 reads "CNX High Beta ... 933.3, -909.08, -49.34". On 11 Jul it was 1842.37.
- NSE's file of 4 Aug 2014 has 1916.77 with change +27.56. That implies a previous close of 1889.21, against 944.61 in the 1 Aug file.
- Our store holds 933.30 to 944.61 for those days.
- The fault is in NSE's own file and is carried into ours. It is not in DATA_CORRECTNESS §5.
- Reader: the Indices page only.

**Launch against first date.**
- Every index the Backtest, Dashboard and Market read starts on its launch notice or on NSE's first listing. Examples:

| Index | Notice | Our first date |
|---|---|---|
| Microcap 250 | `ind_prs10052021` | 11 May 2021 |
| Total Market | `ind_prs13102021` | 14 Oct 2021 |
| Nifty200 Momentum 30 | `ind_prs25082020` | 25 Aug 2020 |
| Midcap 150, Smallcap 250 | effective 1 Apr 2016 | 1 Apr 2016 |

- On the day before each of those first dates, NSE's file has no row for the index.
- Four other indices start weeks after their notice because NSE listed them late. NSE's files lack them on the dates checked:
  - Consumer Durables, Oil & Gas: 16 and 24 Jan 2020;
  - Financial Services 25/50, Midcap150 Quality 50: 30 Jun and 7 Aug 2020;
  - Housing: 16 Feb and 8 Mar 2022;
  - Nifty500 Healthcare: 26 Jun and 1 Jul 2025.
- The late starts that are ours are the 9 renamed series above.

**Moves over 10% in broad indices.**
- 23 Mar 2020: all broad indices fell 11.6% to 14.9%. This is the same day as in benchmarks.csv.
- 24 Aug 2015: Midcap 50 -10.89% and Smallcap 100 -10.61%. NSE's own points changes (-364.30, -583.45) are consistent. No second source found: DSIJ gives BSE points only; the Sensex fell 5.94% that day.

## Part 2: index membership

### What is held, and from when

The file is `data/membership_history.json`, schema 2. Its `caveats.intervals` is empty.

| Index | List from | Changes | Size against the stated size |
|---|---|---|---|
| Nifty 50 | 1 Jan 2010 | 33 | 50. It is 51 from 1 Apr 2016 to 28 Sep 2017 (Tata Motors DVR) |
| Nifty Next 50 | 1 Jan 2010 | 47 | 50 on every date |
| Nifty 500 | 1 Jan 2010 | 134 | 500. It is 501 from 1 Apr 2016 to 29 Aug 2024 (DVR) |
| Midcap 150 | 1 Apr 2016 (launch) | 39 | 150 on every date |
| Smallcap 250 | 1 Apr 2016 (launch) | 63 | 250; 251 from 27 Nov to 4 Dec 2026 (HEGRAPHITE, demerger) |
| Microcap 250 | 30 Sep 2021 (index launched 10 May 2021) | 37 | 250; 251 or 252 on demerger days in Oct-Nov 2026 |
| Total Market (also the top-level copy) | 29 Oct 2021 (index launched 14 Oct 2021) | 49 | 750. It is 751 to 29 Aug 2024 (DVR), and 751 or 752 on demerger days in 2026 |
| Nifty 1000 | 30 Oct 2026, reconstructed | 0 | 1000 |

**Sizes.**
- Every count off its stated size is either the Tata Motors DVR or an NSE demerger placeholder:
  - the DVR, "an additional security above the nominal size, is a member while NSE counted it" (`docs/MEMBERSHIP_FROM_NOTICES.md:137`); its removal on 30 Aug 2024 cites `ind_prs23082024_1.pdf`;
  - the demerger placeholders are TRIVENIPT, ENNATURE, IGLSPIRITS and HEGRAPHITE.
- No change adds a stock already held or removes one not held.

**Today's lists.**
- Members on 7 Dec equal NSE's committed lists in `data/indices/` for all seven indices. The only exception is NSE's placeholder `DUMMYINXGN`, which the record drops by rule.
- The nightly anchor check (`data/reference/nse/anchor_checks.jsonl`) agreed on 5 Dec for the Total Market, Nifty 500 and Nifty 1000.

**Review months with no change recorded.**
- Ten March or September reviews from 2010 have no change dated between the 10th of the month and the 15th of the next.
- Each one is an NSE no-change review, an index launch, or an effective date outside that window.

| Review | Index | NSE's notice (local copy, `nse_index_rebuild/announcements/txt/`) |
|---|---|---|
| Mar 2012 | Nifty 50, Next 50 | effective 27 Apr 2012 (`ind_prs14032012.txt:8-9`); recorded on 2012-04-27 |
| Sep 2016 | Nifty 50 | `ind_prs12082016.txt` has sections for Next 50 onward, none for Nifty 50 |
| Sep 2021 | Nifty 50 | `ind_prs23082021.txt:884` "No changes are being made in NIFTY 5O" (sic) |
| Mar 2023 | Nifty 50 | `ind_prs17022023_1.txt:669` "No changes are being made in Nifty 50" |
| Sep 2023 | Nifty 50 | `ind_prs17082023.txt:662`, the same words |
| Mar 2026 | Nifty 50 | `ind_prs23022026.txt:13`, the same words |
| Mar 2016 | Midcap 150, Smallcap 250 | launch, 1 Apr 2016 |
| Sep 2021 | Microcap 250 | the list starts 30 Sep 2021 |

These notices are NSE's, but they are also the source the record was rebuilt from. So this confirms the record follows its notices; it is not an outside check.

**Union check (our own data, a lead).**
- On all 91 change dates from Apr 2016, the Nifty 500 equals Nifty 50 + Next 50 + Midcap 150 + Smallcap 250. The Total Market equals the Nifty 500 + Microcap 250.
- The exceptions:
  - the DVR, documented at `PROTOCOL.md:58`;
  - the top-level copy's old tickers HEG and GUJGASLTD;
  - **27 Nov 2026: HEGRAPHITE is in the Smallcap 250 and the Total Market but not in the Nifty 500.**

**Fault: the Nifty 500 is not kept by the nightly sync.**
- What NSE shows. `anchor_checks.jsonl` records NSE's Nifty 500 list on both hosts (niftyindices and nsearchives) with 501 names, HEGRAPHITE included, in six runs from 27 Nov to 3 Dec 2026. The record held 500 (`"agrees": false`).
- Why. `scripts/update_membership_history.py` records only `INDICES_LOCAL` and `RECORDED_INDICES_LOCAL` (`src/core/config.py:158-187`), and the Nifty 500 is in neither.
- How the Nifty 500 has been kept. Its only change after the 30 Sep 2026 freeze, ICICIPRULI to ICICILIFE on 28 Oct, came in PR #493 (commit b15397f, 8 Nov), not from the sync.
- Effect today. Small: HEGRAPHITE was too new to rank. But the Nifty 500 is the Backtest's default universe (`backtest_page.py:29-30`) and the breadth history's (`scripts/build_breadth_history.py:155`). Unless something changes, the March 2027 review will not reach it.

**Member prices.**
- For every index and every month-end signal day from the list's start to Nov 2026, each member was looked up in `/tmp/claude-0/cicache/nse_long_close.parquet`, also under any old or new ticker in `symbol_changes`.
- Every one of the 1,484 members has a column under its recorded ticker; none needed the rename map.
- 36 member-index cells (19 stock-days) have no close on the signal day:

| Stock-days | What it is |
|---|---|
| ATGL, BHEL, IRCTC, NHPC, UNIONBANK on 28 Mar 2025 | Known: S276, DATA_CORRECTNESS.md:203. NSE's PR file omits them |
| DYNAMATECH (31 Jul, 30 Sep 2013); ZODIACLOTH (26 Feb 2010, 30 Nov 2011, 30 Aug, 31 Oct, 31 Dec 2013); FMGOETZE (30 Sep 2013); AUTOAXLES (30 Aug 2011) | One- to eight-session gaps in thinly traded Nifty 500 members. DATA_CORRECTNESS §6 says no month-end close is missing for the Aug 2013 gaps, but ZODIACLOTH's 30 Aug 2013 is one |
| FRETAIL (30 Sep 2022), JPASSOCIAT (30 Aug 2024), RELINFRA (31 Dec 2025, 30 Jan 2026), EMBDL (30 Apr 2026) | Closes only about once a week around those dates (Monday to Monday). This looks like a surveillance stage that allows weekly trading; NSE's surveillance list was not checked |

### Each universe: do we hold the full point-in-time list every month?

| Universe | Answer |
|---|---|
| **Nifty 750** (Total Market) | Yes, every day from 29 Oct 2021, "its first reconstructed snapshot" (`PROTOCOL.md:53`). Reconstructed from NSE press releases to 30 Sep 2026; recorded nightly since (`docs/THREE_SYSTEMS.md:82`). Not held: 14 to 28 Oct 2021, after launch; no Backtest month uses it, as the first month is Nov 2021. Caveat as recorded: "No outside constituent list is available for ... Microcap 250 and Total Market before today" (`PROTOCOL.md:64`) |
| **Nifty 1000** | From 30 Oct 2026 only. Its note reads: "Reconstructed from 2026-10-30 ... until the first list recorded here (2026-11-22) ... that the 250 were the same then is an assumption no published list confirms. The Nov 2026 book ... label that month reconstructed, not recorded." So November is reconstructed and December is recorded. The anchor check agrees with niftyindices on all 11 runs, 23 Nov to 5 Dec. It is not a Backtest universe (`docs/THREE_SYSTEMS.md:165-168`) |
| **> ₹2,000 Cr** | Our own month-end rule, not an NSE index. Lists for 31 Aug, 30 Sep, 30 Oct and 30 Nov 2026 (417, 429, 411 and 426 names; 41, 22, 13 and 6 unclassified). Nothing before Sep 2026, so there is no history to backtest it on |
| **Combined** | The union of the two above on each date (`src/engine/systems.py:11-14`), so from Sep 2026 only |
| **Backtest "History from 2010"** | Default Nifty 500 from Jan 2010 (`backtest_page.py:29-30`). The Nifty 50, Next 50 and 500 lists are held for every day from 1 Jan 2010; the 31 Dec 2009 signal is served by `index_universe.py:51-64`. These are checked against NSE's IndexInclExcl.xls for 2010-2020 (`OPEN_ITEMS.md:14`) and against 16 of 17 Wayback snapshots (DATA_CORRECTNESS §8). After 2020 the Nifty 500 rests on notices and the union check, and is not updated nightly (above). The Nifty 100 is the 50 plus the Next 50 (`index_universe.py:75-80`). Midcap 150 and Smallcap 250 start Apr 2016, their launch. Microcap 250 starts Oct 2021: May to Sep 2021 is not held, though the index was live. Total Market starts Nov 2021. Nifty 200 and Nifty 1000 are not Backtest universes |

**S41, closed but the text still says open.**
- DATA_CORRECTNESS.md:373-374 still reads "open, TODO S41 ... before any backtest month".
- S41 was closed on 7 Oct (`docs/archive/TODO_DONE.md:161`): it does reach the first backtest month, but changes nothing.
- The two renames it asked to add, ASIANHOTEL to ASIANHOTNR and KBL to KIRLOSBROS, are not in `symbol_changes` (checked 7 Dec). Both stocks have prices under their current tickers on every month-end.

## Part 3: stock prices

### The long file (Backtest "History from 2010", 2008 to date)

Measured locally on 7 Dec 2026 on the published `nse_long_close.parquet` (4,688 sessions x 1,533 columns), its raw pack,
BSE's daily table 2008 - 4 Dec 2026 and NSE's full bhavcopy for every weekday from 1 Jan 2008 (4,688 files read; the old
`cm…bhav.csv` to 5 Jul 2024, UDiFF after).

- **Sessions.** The full bhavcopy has no session the raw pack lacks. The raw pack has 73 holiday copies (NSE republishing
  the previous day's file on a holiday), dropped by `na.copied_sessions` as before.
- **Stock-days the PR bundle left out.** 7 in 18 years: ATGL, BHEL, IRCTC, NHPC and UNIONBANK on 28 Mar 2025, and
  CREATIVEYE and NORBTEAEXP on 10 Jan 2022. So nearly every hole in a stock's history is a day NSE did not deal in it in
  any series. Now in `data/nse_prices/full_extra.parquet`; the collector adds such rows each night from 7 Dec.
- **Holes inside a column, by what the BSE fill says about them** (gaps of any length, `bse_fill_gaps.csv`): 3,060 BSE
  did not trade either (a suspension or no trade on both), 1,838 BSE more than 2% off NSE at a junction, 950 no NSE
  close to match, 347 ISIN mismatch, 287 ambiguous BSE match, 286 no BSE price match, 59 partly traded on BSE, 27 no BSE
  file, 22 no common day at a junction; 1,134 filled.
- **The fill (S276, owner: "fill all those holes, Now"):** gaps of 1 - 4 sessions now filled by the BSE rule too. +1,277
  cells in 234 stocks (1,270 BSE, 5 full bhavcopy, 2 unmapped), 0 changed, 0 lost; 1,221 of them 2008 - 2014. Every move
  over 15% into or out of a new cell (12) read: 18 May 2009, the upper-circuit day, and one JBMA day; no hidden action.
- **The Backtest.** The live rule replayed from 2010 on the Nifty 500 and the Nifty 50, on the old and the new file:
  0 of 203 months differ.
- **Members on month-end signal days.** 19 stock-days had no close (Part 2); the fill gives 10 a close. The 9 left:
  ZODIACLOTH 26 Feb 2010, FRETAIL 30 Sep 2022, JPASSOCIAT 30 Aug 2024, RELINFRA 31 Dec 2025 and 30 Jan 2026, EMBDL
  30 Apr 2026 (no trade on BSE either: the four recent ones trade about once a week); DYNAMATECH 31 Jul 2013 (partly traded
  on BSE), DYNAMATECH 30 Sep 2013 and ZODIACLOTH 31 Dec 2013 (2% junction). The ranking reads a member's last close up
  to 5 sessions back (`calendar_momentum.anchor_frame`, `ANCHOR_STALENESS_LIMIT`), and the backtester values a holding
  at its last real print (`backtester.py:1271-1275`), so each is scored on its last trade.

### The two-year closes (`nse/closes_2y`, the live systems' adjustment layer)

- `sync_nse_prices.py --fill-holes` on the published file, its raw pack and the 7 rows: +263 cells (RAJESHEXPO 224, FCONSUMER 34,
  ATGL, BHEL, IRCTC, NHPC, UNIONBANK 1 each), 0 stored closes changed. Runs in `nse_prices_backfill.yml`, after its parity
  step, once merged.

### Not checked (Part 3)

- The audit limits on a CI build (TODO S276: before Sat 12 Dec).
- The parity of the frozen months on the two-year fill: the workflow's parity step gates the publish.
- Whether a 2008 - 2014 BSE close in a 1-session gap is a thin print (BSE's file gives no trade count before 2016).
- Whether NSE's archive answers a GitHub runner (the collector publishes from Pd alone and warns if not).

## What to fix first

1. **Keep the Nifty 500 in the nightly record**, the Backtest's default universe. Either add NSE's `ind_nifty500list.csv` to the recorded lists, or record 27 Nov and 5 Dec (HEGRAPHITE in, then out) with the anchor checks as evidence. Do it before the March 2027 review.
2. **Add the 9 renamed names to `nse_index_aliases.csv`**, each with the points-change evidence above, then rebuild the app copy:
   - CPSE;
   - S&P CNX Nifty Shariah, S&P CNX 500 Shariah, CNX Shariah25;
   - Nifty Mahindra Group, Nifty Aditya Birla Group, Nifty Tata Group, Nifty Tata Group 25% Cap;
   - Nifty100 ESG Sector Leaders - Old.
3. **High Beta 50, Jul 2014.** Add a correction rule with the 14 Jul and 4 Aug 2014 NSE rows as evidence, or drop the 14 sessions. Not a hand edit.

**Done 7 Dec (items 2 and 3, on the branch).** Item 2: 11 rows in `nse_index_aliases.csv` (the 9 series; Nifty50 Shariah and Nifty500 Shariah were renamed twice, on 8 Feb 2013 and 9 Nov 2015), and the collector re-keys the rows already stored under an old name each night, then freezes the app's copy (`--freeze`) so the history file carries the joined series. Item 3: the 14 sessions are kept in the store as NSE printed them and left out of the app's copy (`data/reference/nse_index_withheld.csv`), decided by rule (a correction names, it never sets a price), owner to confirm. The other way, doubling the 14 closes, is supported by 1 Aug alone (4 Aug's change puts that close at 1889.21 = 2 x 944.61 to a paisa); the other 13 days have no second NSE figure, so doubling them would be an inference. Not checked: the re-key on the real store (no R2 access locally; the first nightly's REKEY lines show it); ESG Sector Leaders' 23 - 30 Jun 2020 stays a gap (NSE printed no level).
4. **Correct DATA_CORRECTNESS.** Fix the §8 S41 text and the §6 "no month-end close is missing" claim (ZODIACLOTH, 30 Aug 2013).
5. No fix needed for:
   - the 73 holes, all on days NSE published no level;
   - Microcap 250's 25 May and 18 Jun 2021.

## Not checked

- `benchmarks.csv` before 2008: no session calendar. The 16-21 Mar 2000 and 2-7 Nov 2005 gaps were not checked.
- The Nifty 500 moves of 17 May 2004, 21 Jan 2008, 24 Oct 2008 and 18 May 2009, and the broad moves of 24 Aug 2015: no second source reachable (Yahoo 429; NSE press archive 503; business-standard 403; valueresearchonline 403).
- Sector and strategy moves over 10% in the NSE store, for example PSU Bank +29.6% on 25 Oct 2017.
- Levels on days with no hole. Only the 46 downloaded files were compared, not every session. The full comparison is S168's (DATA_CORRECTNESS.md:190).
- Whether NSE's Nifty 1000 file carried HEGRAPHITE from 27 Nov to 4 Dec. niftyindices showed 1000 names on those days and the record agrees with it.
- NSE's surveillance lists for the 6 member-days no exchange traded (Part 3).
- Membership of Midcap 150, Smallcap 250, Microcap 250 and Total Market before 2026 against any outside list. None is available (`PROTOCOL.md:64`). Wayback is blocked here.
