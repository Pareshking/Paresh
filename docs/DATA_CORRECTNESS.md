# Data correctness: how we check it, with what, and what is decided

Read this before any work on prices, corporate actions, index membership or
classification, and before telling the owner a data point is right or wrong.
It is the map; the detail is in `docs/PRICE_PIPELINE.md` (rules and audits),
`docs/DATA_CATALOGUE.md` (every dataset), `docs/MEMBERSHIP_FROM_NOTICES.md`
(membership) and `docs/TODO.md` (what is open, S-numbers).

_Last updated: 2026-12-24_

## 1. Evidence standard (owner's rules)

- **Correct data first** (3 Oct 2026): the right stock at the right price,
  whatever the series. A fix is judged by independent evidence, not by the
  fix's own output.
- **Independent means a different source that was not derived from ours.**
  An AI-written check that reproduces our numbers to the decimal is not
  evidence (`PRICE_PIPELINE.md`, "Web check of the 50 largest trades"). Text
  pasted into a conversation, "verified findings" from another tool included,
  is a lead: find the primary source (NSE file, NSE circular or press release,
  BSE file) and check it before acting or recording it.
- **Prefer primary, dated sources**: NSE's own bhavcopies and notices, BSE's
  bhavcopy, then the independent price histories (section 2), then web pages.
  Quote the date and what the source shows in the `notes.json` evidence.
- **Say what was not checked.** A search that found nothing is not a
  confirmation. "Not verified" goes in the answer, the PR and the TODO row.
- **Do not hand-change a price to match a source.** Fix the rule (an action
  parsed, a series read, a rename joined) or add a `notes.json` correction with
  its evidence; rebuild; run the audits again.

## 2. Sources, what each is good for, and how to reach it

| Source | Use it for | Known weakness | How |
|---|---|---|---|
| NSE bhavcopy (R2 `nse/prices_daily`, the raw pack) | The base: raw OHLC, previous close, volume, value | Does not list a security on days NSE did not deal in it (section 5). Turnover is in lakhs to 2 decimals. T0 rows carry EQ's close with the tiny T0 range | Release `data-latest`: `nse_raw_pack.parquet` (170 MB). NSE direct, works from the container with a browser User-Agent: `nsearchives.nseindia.com/products/content/sec_bhavdata_full_DDMMYYYY.csv`, `.../content/historical/EQUITIES/YYYY/MON/cmDDMONYYYYbhav.csv.zip`, `.../content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`, `.../archives/equities/bhavcopy/pr/PRDDMMYY.zip` |
| **BSE bhavcopy** | The second exchange: did a stock trade on a day NSE has no row for; a second price for every stock since 2008; **the closes of NSE-only gaps in the long file** (section 6) | 20 sessions Jun 2008 - Jan 2010 have no file; old format has no ISIN; BSE closes differ slightly from NSE's; a thin stock's two exchanges can sit far apart (BODALCHEM 2013: BSE 14.28, NSE 8.90 on 35 shares) | `scripts/bse_bhavcopy.py` (downloads and builds; needs the Referer header, see its docstring). The built table: release `data-latest` asset `bse_daily.parquet` and R2 `bse/daily` (protected), refreshed weekly by `bse_daily.yml` |
| NSE Indices press releases | Why an index changed and when (membership, exclusions) | | `nse_index_rebuild/announcements/txt/`, parsed by `scripts/parse_index_notices.py` |
| Yahoo (`reference/yahoo_close`) | Level check, big-move vote | **Stale or flat on many days** (flat Yahoo against a real NSE move is Yahoo's gap: AHLUCONT, HCL-INSYS, FSL, FCL, J&KBANK). On `.NS`, a flat price with zero volume means NSE did not deal that day (it says nothing about BSE) | `query1.finance.yahoo.com/v8/finance/chart/<SYMBOL>.NS?period1=..&period2=..&interval=1d` |
| eod2, Tijori (verified series), SS | Level check and votes; SS has daily OHLCV since 2018, fetched on Fridays, 1,400 stocks a run: the stocks the site ranks every Friday, the rest by turns (S279) | Tijori only where its level matches NSE MarketLens | R2 `reference/*`, `prices/ss` |
| Screener (`prices/screener/max_history`) | The live system's own source; point-by-point audit | Weekly before the latest year, so it cannot confirm a daily move | R2 / release |
| TejHQ, NSE MarketLens | Can show a move is **fake**; never confirm one | TejHQ adjusts only within an ISIN; MarketLens leaves some old splits raw | R2 `reference/*` |
| Web search | Corporate actions and the story behind a move | Snippets are not data; Moneycontrol, Trendlyne and TradingView history need a browser session and are not reachable from the container | WebSearch / WebFetch |

## 2a. Raw versus adjusted: compare like with like

| Series | Adjusted for corporate actions? |
|---|---|
| NSE raw pack (`nse_raw_pack.parquet`), NSE bhavcopies | **No**: prices as traded |
| **BSE bhavcopy** (`bse_daily.parquet`) | **No**: prices as traded |
| **The long file (`nse_long_close.parquet`)** | **Yes** (owner, 3 Oct 2026): every close before an action is scaled back by that action's factor: splits, bonuses, consolidations, demergers, rights issues, dividends of 10% or more; renames joined |
| Yahoo, eod2, Screener, SS | Adjusted, each with its own factors (so levels differ before an action) |
| TejHQ | Adjusted only within an ISIN. MarketLens leaves some old splits raw |

So: never compare BSE or raw NSE closes with the long file level by level. A
long-file close before an action is the raw close times the later factors.
Compare BSE with the raw pack (the gap audit maps stocks that way), or apply the
same factors. A one-day move in the long file equals the raw close / previous
close only on days with no action; on an ex-date it is that move divided by the
factor, so a demerger priced at the ex-date fall reads 1.00 that day (KESORAMIND
read 0.0474 only because it was unadjusted).

**BSE closes in the long file (S38, owner 7 Oct 2026).** NSE-only gaps are filled
with BSE's closes in **raw** space: they go into NSE's raw closes before any
action is confirmed or any factor applied (`src/loaders/bse_fill.py`, called by
`build_nse_long_prices.build`), so every split, bonus, rights, demerger, dividend
and `notes.json` factor reaches a filled day exactly as it reaches NSE's own, and
an action whose ex-date falls inside a gap is confirmed on BSE's move that day.
Never put a BSE close into the adjusted file, and never compare a filled day's
long-file close with BSE's level before an action without the factor.
`bse_fill_cells.csv` holds the raw BSE close of every filled cell.

## 3. The audits and how to run them

Run after every long-file build (`nse_long_prices.yml` does, and publishes
`long_price_audit_latest.zip` on the release; the workflow artifact
`nse-long-prices` holds the file and `audit/`):

| Script | Answers | Reading the output |
|---|---|---|
| `scripts/audit_long_prices.py` | Same level as each reference? Level breaks and which side moved; every move beyond 21% confirmed, fake, disputed or unverified | `levels.csv`, `breaks.csv`, `big_moves.csv`. The limits fail a reference compared on under 90% of the last audited run's stocks or days, and a share that is not a number: no breaks then means not compared, not clean (S264 C10-012) |
| `scripts/audit_against_screener.py` | Screener point by point; lasting level steps voted on by the other references | `screener_*.csv` |
| `scripts/audit_raw_bars.py` | NSE's raw rows: bar arithmetic, large dividends, ISIN lineage, calendar | `bar_integrity_exceptions.csv`, `large_dividends.csv`, `isin_lineage.csv`, `calendar_sync.csv`. ISIN lineage: `isin_history.csv` to June 2021; after it BSE's ISIN either side of the change (from July 2024, the scrip confirmed by NSE's closes within 2%), else the new symbol's ISIN today (`equity_l.csv`, or that of the symbol NSE's list renames it to), judged on the issuer; another issuer fails the limits. An old symbol with no NSE price (a listing's placeholder) has nothing to join. A change up to June 2021 that `isin_history.csv` cannot judge is "no ISIN history" (140 of 324 on 1 Dec 2026, all but 3 before 2011); one after it that no source judges is "after the ISIN history, not judged" (5 of 325 on 10 Dec, all renamed 2021-2023; 13 without BSE's table). The first may not grow; the second is reported and held by no limit, which would hold the Saturday file back on a night BSE's table is missing (S264 C10-015) |
| `scripts/audit_gaps_against_bse.py` | Every stretch of 5+ sessions the file has no price for: NSE-only gap, real suspension, or not checked | `bse_gap_verify.csv` (BSE code found by the fill's rule, `bse_fill.map_code`: ISIN first, price only when no ISIN finds one; another issuer's code is "not checked") |
| build + `scripts/verify_bse_fill.py` | Which gaps were filled from BSE and why the others were not; do the filled days agree with the references | `bse_fill_gaps.csv`, `bse_fill_cells.csv`, `bse_fill_verify.json`, `bse_fill_verify_outliers.csv` |

How fast the build is (7 Oct 2026, TODO S54): the computation takes about 15 s.
What took ~32 of its ~33 minutes was reading each session's corporate-action
file from R2 one at a time. They are now read 16 at a time, and the rows go to
`nse_actions_pack.parquet` on the release with the raw pack, so a build reads
only the days the pack lacks plus the newest 10; `full=yes` reads everything.
Every adjustment is still worked out again from all of them.

Getting a finished run's files into the container: list the run's artifacts,
`download_workflow_run_artifact` returns a short-lived blob URL, `curl` it.
Job logs over ~60k characters come back as a file; slice it with Python.

BSE check by hand (about 20 minutes, 1 GB of raw files in `data_cache/`, which
is not committed):

```
python scripts/bse_bhavcopy.py --mode download --out data_cache/bse_raw --calendar nse_long_close.parquet
python scripts/bse_bhavcopy.py --mode build --raw data_cache/bse_raw --out data_cache/bse_daily.parquet
python scripts/audit_gaps_against_bse.py --long nse_long_close.parquet --pack nse_raw_pack.parquet \
    --bse data_cache/bse_daily.parquet --out audit/
```

The Saturday audit also compares the long file with the **live** Screener store since 1 Jan 2026 (S310 F28; its fixed
copy ends 2 Oct 2026): a lasting step where ours moved (an action our build missed, a wrong notes.json factor) fails
the build; one where Screener moved warns, and the explained ones are named in `audit_limits.SCREENER_LIVE_STEPS`
(JAGRAN, PTC, FMGOETZE: dividends of 10%+ the long file takes out and Screener keeps; VERANDA: a demerger). A check
that compared nothing reports that, not "clean".

## 4. Decisions in force

| Decision | Where |
|---|---|
| **A year is the last 365 days, rolling: never a calendar or financial year, never 252 rows** (owner, 4 Dec 2026: "52 week high is rolling week never a calendar or financial year"; 24 Nov 2026: "Use calendar date everywhere"; "Engine: ranking filter, backtester, breadth, signal tests ... Get it done"; "365-day calendar window everywhere instead of 252 except for calculating sharpe etc which needs it"). Every year window (52-week high and low, the stock page's low and window count, Market's 12M charts) and the window opens on the last session on or before the same date a year back, on every page, in the Screener's within-20%-of-high filter, the Backtest, rank history and breadth's new highs and lows (was the last 252 rows; Market, Indices and Sectors read only the sessions after the date). A business-day year holds about 249 NSE sessions. The record uses it from the 30 Nov 2026 signal (`TRACK_RECORD_CONFIG["high_rule_from"]`, forward-dated): frozen months replay on the 252-row high they were struck under (parity gate passes, fingerprint 4cc739e503d7 kept). Measured 24 Nov: on 23 Nov one stock's flag flips (COHANCE, outside the top 60); no 2026 record month changes; the record's history from 2010 reads 19.26% → 19.23% a year (7 of 201 months differ, at most 0.93 pp). Annualising (x252, sqrt(252) in Sharpe, volatility, Sortino) stays. Net new highs on Market keep their 365-day window. A test fails on any `rolling(252`, `tail(252)`, `iloc[-252:]` or `shift(252)` in `src` | `calendar_momentum.year_window_start`, `backtester._rolling_high_at`, `breadth._rolling_extremes`, `tests/test_calendar_52w_high.py` |
| **Every return window opens on the last session on or before the same date back** (S211; owner, 23 Nov 2026: "Good with your decision"; "Ensure we are doing what entire industry does"). The ranking, the Backtest and the stock page opened on the first session on or after; the Dashboard, Portfolio and Indices on or before. The record uses it from the 30 Dec 2026 signal (the January 2027 book, S245; `TRACK_RECORD_CONFIG["window_rule_from"]`, forward-dated): frozen months replay on the old start (parity gate passes; November and December fingerprints kept). Measured 5 Dec on the long file to 4 Dec: the January book's five window dates are all sessions, so it is the same under either rule; Backtest Jan 2010 on 20.90% → 21.01% a year, Total Market universe 24.55% → 24.29%, after tax 16.93% → 17.00% (23 Nov's measure, on that day's main, read 18.75% → 18.44%; the default run has moved since, so only the 5 Dec pair stands). Annualising stays x252 | `calendar_momentum.calendar_start_positions`, `period_sharpe_at(legacy_start=)`, `backtester.run_backtest(window_rule_from=)`, `tests/test_window_rule_from.py` |
| From the 30 Nov 2026 signal the record uses the six-monthly reset: every holding back to 5% at the March and September rebalances; in between kept holdings keep their drift up to 15% and each new buy is 5% of the account at the last reset, paid from cash (owner, 8 Nov 2026, after TODO S111's four-rule test with a tax estimate). Earlier months keep the monthly reset | `track_record.TRACK_RECORD_CONFIG` `hold_cap`, `buy_size`, `weight_reset_months`; `backtester._fixed_buys`; `docs/TRACK_RECORD.md` |
| A demerger or scheme is priced at the **ex-date fall** (factor = close / previous close), as every demerger here: NEXTMEDIA, ZEEMEDIA, ABIRLANUVO, **KESORAMIND** (10 Mar 2025, 1 UltraTech per 52; x0.0474) | `data/nse_prices/notes.json` |
| Rights issues are priced: the theoretical ex-rights price over the last close, only when the issue is under the market | `nse_adjusted.rights_factor`, `PRICE_PIPELINE.md` |
| Dividends of 10% of the price or more are taken out; smaller ones stay in (as in Screener). Factor C / (C + D) on the ex-date, the holder's return, since 11 Nov 2026 (was (P - D) / P; TODO S122) | `nse_adjusted.LARGE_DIVIDEND` |
| Every NSE equity series is read and ranked, best first: EQ, then BE / RR / IV, BZ, T0, SM / ST, SZ | `nse_adjusted.SERIES_RANK` |
| Market caps from NSE's PR file read EQ, BE / RR / IV, BL / BT, best first; a cap topped up from the committed snapshot keeps its own date and source (S152, 20 Nov 2026) | `mcap_loader._fetch_mcap_from_pr_zip`, `sync_data.carry_forward_gap_fill` |
| A `notes.json` correction needs its evidence and steps aside once an NSE list carries the same action | `nse_prices.uncovered` |
| Renames are followed to the last ticker, even a delisted one (survivorship) | `nse_identity.resolve` |
| Sessions: no session on an unannounced weekend or an NSE holiday; announced special sessions are real | `src/loaders/nse_calendar.py`, `data/reference/nse/` |
| Holdings valued at the last price when a stock stops (takeover, delisting): checked, no change (S27) | TODO S27 |
| The momentum record (Dashboard's momentum tiles, `signal_tests.json`) ranks each month among the members priced and scored at its start; one with no close at the month-end counts at its last close (owner, 11 Dec 2026: "Fix"; S264 C14-012, C05-024). It had ranked among the names priced at the month-END, a look-ahead | `momentum_health.held_return`, `docs/MOMENTUM_HEALTH.md` |
| Reference histories are protected from R2 clean-up | `PROTECTED_DATASETS` |
| NSE-only gaps are filled from BSE's raw closes, only where the same company (ISIN) traded on BSE and both junctions meet within 2% (owner, 7 Oct 2026, S38) | `src/loaders/bse_fill.py`, section 6 |
| A stock's TradingView sector is refreshed weekly for every row (Friday UTC). Each label change, there or in the nightly fill, is kept with its date in `data/nse_tv_classification_changes.csv` (not yet written: the first change starts it), and the record, Portfolio and Backtest replays cap each month under the labels in force at its signal, as index providers keep a point-in-time classification (S264 C10-047, 4 Dec 2026: decided by rule, owner to confirm). Changes made before 4 Dec were not dated, so earlier months keep today's labels | `classify_missing.py --refresh`, `tv_loader.labels_as_of`, `backtest_page.industry_history` |
| NSE's four-level classification for stocks outside NSE's index lists comes from Screener.in's company page (its "Broad Sector / Sector / Broad Industry / Industry" are NSE's macro / sector / industry / basic industry). NSE's own lists win where they name a sector. Checked 24 Nov 2026 on 102 stocks: the Sector agrees with NSE's Nifty Total Market list for 57 of 57 and with the Nifty 1000 list for 92 of 92 (punctuation ignored: Screener writes "Oil, Gas & Consumable Fuels"). The Industry and Basic industry levels have no second source; not checked. The Screener shows it only when it covers 90% of a system's stocks. **From December 2026 the company page names only the two industry levels** (S283: the 3 Dec run found none of 33); the macro and sector are read from the Broad Industry link's market page, whose breadcrumb names them. Checked 5 Dec 2026: 19 of 20 random Nifty 1000 stocks agree with NSE's list (BUILDPRO: NSE "Services", Screener "Consumer Services"), and four stocks re-read give the 24 Nov rows exactly | `scripts/nse_classification.py --validate`, `nse_classification.MIN_COVERAGE` |
| Screener's weekly stretch is filled with NSE's daily closes **by ratio** (owner, 7 Oct 2026, S23): each Screener close kept, the sessions between two of them on NSE's moves from the earlier one; an interval where NSE's move differs from Screener's by more than 2% stays weekly. The 750 first; Nano Cap (now "> ₹2,000 Cr") and Combined too since 13 Oct 2026 with `reference/weekly_fill_nano.parquet` (S57, `PRICE_PIPELINE.md`). Sessions are added only when NSE covers 95% of the sparse stocks (`WEEKLY_FILL_MIN_COVERAGE`). Switch `UMIYA_SCREENER_WEEKLY_FILL` | `price_source.fill_weekly_from_nse`, `PRICE_PIPELINE.md` |
| Frozen track-record months are not rewritten after a restatement; a drift the owner accepts is listed with its stored value and accepted replay, and the parity gate passes only those (owner, 13 Oct 2026: Jan -0.21% and Feb +0.70% 2026 kept, replay +0.00% / +0.80% after S56) | `src/engine/parity_accepted_drift.json`, `parity_audit.compare_monthly_ledger(accepted=)` |
| A stock is measured against a 52-week high only once it has 126 sessions of prices (audit S3; owner reaffirmed 13 Oct 2026). Screener and backtester use the same rule, and so do Market's 52-week highs and lows since 11 Dec 2026 (they asked 151, three fifths of 252; S264 C04-028, decided by rule, owner to confirm). The breadth history's net new highs (`market_questions._hl_flags`: 20 closes, listed 330 days) still count otherwise (open: S264 C05-017) | `config.HIGH_52W_MIN_OBSERVATIONS`, read by `momentum`, `backtester._rolling_high_at` and `breadth.extremes_warmup` |
| Future sessions (Actions' "sessions away", the next check and fill dates) skip NSE's published holidays, not only weekends | `nse_calendar.published_holidays()`, `actions_view.next_rebalance` |
| Sector leadership map: a sector's return is the equal-weighted mean of its stocks' adjusted price returns, not an NSE sector index; its windows are calendar months (1 or 3), last session on or before; breadth counts stocks with a close and an EMA (EMA needs 0.8 x span sessions) | `src/engine/sector_breadth.py` |
| Screener "Big movers" is a rank move of 150 places or more in a month (owner, 13 Oct 2026; 15 caught 630 of 750) | `ranking_view.BIG_MOVE_PLACES` |
| The Backtest / Track Record blend keeps its 8 steps over 2% (Oct 2024 - Jul 2025: 5 weeks where Screener's close is BSE's, 3 demergers priced by a different factor) as they are; not spread across the week (owner, 13 Oct 2026, S58) | `nse_prices.blend_screener`, TODO S58 |
| A demerger is **not** priced from the company's cost-of-acquisition split: that is a tax split by book value, not the market's (STLTECH 42% vs a 75% fall, ABFRL 76% vs 33%); the ex-date fall stays (13 Oct 2026) | TODO S58 |
| A demerger stays priced at the ex-date **close** over the last close, not the ex-date open (owner, 13 Oct 2026: the open was proposed and not adopted) | `nse_adjusted.action_factors` |
| No month is frozen while the freeze's own replay disagrees with a frozen month the owner has not accepted; and the Screener night does not publish a store the three-source vote outvotes on more than 10 stocks over its 45 days (owner, 7 Nov 2026, S92, after October 2026 was struck on a store carrying BSE closes, S89; the 10 set by Claude, owner may change) | `parity_audit.freeze_refusal`, `reconcile.SCREENER_OUTVOTE_LIMIT`, `scripts/check_screener_outvotes.py` |
| Portfolio's "Since inception" headline compounds every frozen month, backfilled included, with no interval and no note (owner, 11 Nov 2026: "Keep as it is", S122); Portfolio shows no note that backfilled months are a reconstruction; the monthly table's Origin column marks each month (owner, 11 Nov 2026: "Remove the notes", after audit Q-H1) | `portfolio_view` `show_reconstruction_note=False`, `docs/archive/AUDIT_2026-11-11.md` |
| While NSE refuses GitHub's runners, a FII/DII day it does not serve is **lost, not fetched from another network** (owner, 6 Dec 2026: "C", S268). `data/fii_dii_flows.csv` keeps a hole for each refused day (NSE serves only the latest); `data/nse_dii.csv` fills its days from NSE's archive workbooks once they answer (it asks again for every missing session from 45 days before the month's first day). The Dashboard's card shows its own date. Another network (the owner's machine, a self-hosted runner) stays the owner's to start | `scripts/collect_fii_dii.py`, `scripts/collect_nse_dii.py`, TODO S268 |
| Breadth and participation history is counted over each date's members, leavers included, never today's members back in time; a signal is shown as tested only if it passes the rule fixed on 20 Nov 2026 (1 pt, the claimed direction, both halves), and a failed one stays on the page marked "Not confirmed" (owner approved mock-up v7, 20 Nov 2026, S150) | `src/engine/pit_breadth.py`, `src/engine/signal_tests.py`, `data/signal_tests.json` |
| **A night's index list that changes more of an index than its bound is held back, not recorded** (S264 C07-037; S295). The bound counts names removed and names added alike; each index's is twice its largest one-date removal on file, rounded up to a whole 5%, never under 20% (the Nifty 500's 30%, 150 names; it was 10% from 8 to 9 Dec 2026, a misreading of the owner's 8 Dec "10% limit", which is the next row). A held-back change keeps the history and today's ranking on the list before it (the committed list is put back), is written under the history's `held_back` key (`data/membership_history.json`, outside the freeze's hash), and is recorded only once a person names NSE's notice for exactly that change in `data/reference/membership_accepted.json`. Every change on file passes | `scripts/update_membership_history.py` |
| **A big one-day step is matched against NSE's announced splits, bonuses and consolidations on that ex-date before the single-ratio table** (S310 L10; the audit's PR 5, approved 23 Dec 2026). A split and a bonus on one day (BOSCHLTD, 1:5 and 3:1, ex 23 Dec: x0.05) matched no single ratio and, for an F&O stock, stayed in the ranking's prices until Screener restated. The factor tried is the product of that day's actions, or one alone; the step counts as the action when it is nearer that factor than no move, and NSE's factor (not the observed step) is what is taken out, so the day's own move stays. Since S311 (24 Dec) a step NSE announced, and whose factor explains it, is flagged from 15%, not 35%, so a 1:2 (-33.3%) or 1:3 (-25%) bonus is covered: on NSE's raw closes of the last two years it finds 8 more real bonuses (TRENT, MOTHERSON, CONCOR, CUB, NBCC, KARURVYSYA, MSUMI, BRIGADE) and nothing else; on Screener's 23 Dec store, already restated, it changes nothing. | `src/engine/corporate_actions.py`, `scripts/check_corporate_actions.py` |
| **The Nifty 1000's list is NSE's file with NSE's due notices applied** (S309 L0; the audit's PR 3, approved 23 Dec 2026). NSE's file lagged its own notice: at 10:06 UTC on 23 Dec niftyindices.com served a file byte-identical to the one committed on 1 Dec, listing HINDWAREAP and not MPIMANIPAL, which `ind_prs03122026_1.pdf` swapped from 11 Dec ("on account scheme of amalgamation of Hindware Home Innovation Ltd. into Hindware Ltd."). Each night the history step applies, in order, every notice in `data/reference/nse/nifty1000_notices.json` that takes effect by the next session ("effective from December 31 (close of December 30)" is due on the 30th's close), writes the list back with NSE's rows as served, and records each name on its notice's date when that is earlier than the night and after the history's last record of the name (11 Dec for these two). A notice the file already carries changes nothing. The Ultra Nano list and band run before the night's download and apply the notices due for their own day; the anchor check records a difference the notices account for exactly as `lags_notices` and warns on any other. The parser read lettered sections ("g) Nifty 1000") as absent, so `ind_prs11122026.pdf` (INDIAGLYCO out, MILKYMIST in, from 31 Dec) was recorded as silent; the ledger is now read again whole when the parser's version changes. Checked: the 30 notices refetched 23 Dec, SHA-256 equal to the ledger's; the fixed parser changes only that notice's reading; on the committed data the step gives 1,000 names on 23 and 30 Dec and no notice warnings. Not checked: HINDWAREAP's last session on BSE; whether NSE's Total Market file carries the 11 Dec notice by the 30 Dec sync (the 750 is not overlaid: its file has kept up with its notices; the 30 Dec night check reads it) | `src/engine/index_notices.py`, `scripts/update_membership_history.py` (`NOTICES`), `scripts/nifty1000_notices.py` (`PARSER`), `scripts/parse_index_notices.py`, `scripts/check_index_anchor.py` |
| **The top of every page names the selected system's stocks the ranking cannot score** (S296; owner, 9 Dec 2026: "If our of what ever universe selected 10% stocks don't have price history we should show it. This is valid for whatever is selected site wide", and option A). A stock counts when it is a member of the selected system (NSE's DUMMY rows aside) and the ranking has no row for it, which is a stock with under 63 sessions of prices. From 10% of the system: an amber band, "Data not available for N of M stocks (X%). They are not ranked until their prices arrive:"; under 10%, a grey line, "N of M stocks have under 3 months of prices, so they are not ranked yet:"; each names five, then "and K more". Neither shows when every member is ranked. On 9 Dec, live: 750 and Nifty 1000 none, > ₹2,000 Cr 32 of 426 (7.5%). A member with 63 sessions or more and no close on the ranking's session is not too new: it is named with its last close, "has no recent close, so it is not ranked: X (last close 10 Dec 2026)" (S309 F23; on 23 Dec the Nifty 1000's one unranked member, HINDWAREAP, amalgamated into Hindware, had read "under 3 months of prices"; decided by rule, owner to confirm) | `src/ui/site_notice.py`, `components.render_header_kpi_bar` |

## 5. Findings already explained: do not investigate these again

| What an audit shows | What it is | Evidence |
|---|---|---|
| Screener refuses (HTTP 429) a fast walk from one address; eight GitHub runners at a 1 s pause are not refused (16 Dec 2026) | A short-window limit per address. 8 threads from one container (~5.9 requests/s) got 429 after 328 requests in 56 s, 4 threads (~3.1/s) after 156 in 50 s; a single request 42 s later was answered, with no Retry-After header. 8 runners (one address each), 199 symbols each at a 1 s pause, about 0.77/s each: all 1,592 answered, no refusal. The owner's friend allowed 8 runners and a 1 s pause (owner, 16 Dec); the owner then dropped the change (16 Dec: "ignore screener improvements"), so the nightly walk is unchanged (`SCREENER_DELAY_S` 1.2 s + up to 0.8 s jitter, one runner) | Run 49822269949 (fetch only, nothing written); the 8-thread fetch matched the store on 77,837 cells (none off by more than 0.01%). Not tested: one address at 0.77/s for a whole 35-minute walk |
| Portfolio's side-by-side table gives a system different figures depending on which system the page is showing (S280, fixed 5 Dec 2026) | The table built the systems it was not showing from every past member's Screener column. Screener stops a leaver on its last listed day, and `former_members.with_former_members` adds only the columns a frame lacks, so the leaver kept its last listed close where the page (current members, then the former-member file) had NSE's next closes | BSE bhavcopy 1 Dec 2026, SttlmPric: PASHUPATI 32.72, BODALCHEM 142.10; the former-member file 32.87, 142.10; the store's last closes 34.60, 141.37 (30 Nov). > ₹2,000 Cr December month so far 1.4038% from the 750's page, 1.2691% on its own (published store of 4 Dec) |
| A REIT (BAGMANE, BIRET, EMBASSY) has no market cap, or one that never changes | NSE's `mcap*.csv` does carry series RR with a cap; our parser dropped RR until S152, and the nightly sync re-dated the snapshot's old value as that day's NSE figure | NSE `PR201126.zip`: BAGMANE RR, 3,400,000,000 units x 105.80 = Rs 359,686,000,000. Snapshot BIRET 218,665,310,172.81 identical 16-19 Nov while NSE's 19 Nov file had 265,595,073,314.75 |
| The screener and the backtester could give one stock two verdicts on the same day | Two implementations of the entry gates. The 50-day EMA: the screener requires 30 prints, the backtester and rank_history required none, so a name with 10 prints passed "above its 50-day EMA" in the replay and failed it on the Screener. The 52-week high: the screener measured it from INTRADAY highs, the engine from adjusted closes | Measured 10 Nov 2026 on the committed frame to 5 Nov: BAGMANE (23 prints), BIRET (23) and ICICILIFE (10) passed the engine's EMA gate and failed the screener's; ICICILIFE because NSE's 23 Oct rename left its column ten days old. **Owner, 10 Nov 2026**: 30 prints is right; the high must be the day close; forward-dated from the 30 Nov signal so the record to date is untouched. Done: `EMA_MIN_PRINTS`/`EMA_WARMUP_FROM` in the backtester, applied at each signal row and in rank_history, registered in `FORWARD_DATED_KEYS`; the screener's high now reads the closes. Fingerprints: Oct and Nov keep 4cc739e503d7, Dec becomes 2c706f297680 |
| The footer called 8 Nov 2026 prices **stale** although they were the freshest we had | NSE held Muhurat trading on Sunday 8 Nov, and `market_time.recent_trading_days` skipped every weekend day, so the session could not be placed and its age read as unknown | NSE's own archive: `BhavCopy_NSE_CM_0_0_0_20261108_F_0000.csv.zip` 200 with 3,551 rows and `PR081126.zip` 200, against 404 for both on Saturday the 7th (checked 9 Nov 2026). Fixed: a weekend day NSE has confirmed counts as a trading day; collectors pass `probe_weekends=True` so the exchange can confirm one in the first place |
| Yahoo level breaks where **ours** moved (408 on 3 Oct, 33 stocks, 5 hold 320) | Yahoo is flat or stale on those days | Ours equals NSE's raw close / previous close to six decimals on those days (none has an action, so adjusted and raw agree); eod2, MarketLens, SS, Tijori, TejHQ side with ours (AHLUCONT: all five 100% within 2%, Yahoo 54%) |
| The long file held back from 28 Nov (S225 (1)): SS days within 2% 97.40% (limit 97.56%), TejHQ breaks 216 (211; ONGC 21 Nov 2022, an NSE-listed Rs 6.75 dividend on the 5% line, flips between builds), renames not joined 17 (16) | Not a fault in a stock already held. SS: TECHM's 1:1 bonus (ex 30 Nov 2026) and CCAVENUE's Re 1 to Rs 10 consolidation (record 13 Oct 2026) are adjusted, the references end 1 Oct, so the whole overlap sat at x0.5 and x10; the other stocks of 21 Nov agree exactly as then (97.753%), and the 85 added with the Nifty 1000 (23 Nov) agree 95.1%. TejHQ: five new breaks, all in added stocks, three on NSE's large dividends (TejHQ adjusts dividends). Renames: POCL and AQYLON, added with the lists. | Screener.in chart, 1 Dec 2026: TECHM 906.95 on 27 Nov, CCAVENUE 149.00 on 9 Oct, ours the same; NSE's action file (TECHM bonus 1:1 ex 30 Nov; CCAVENUE CNSLDATN RE1 TO RS10); large_dividends.csv (MPSLTD Rs 50 6 Nov 2019, XPROINDIA Rs 2.50 28 Jun 2012, MANGLMCEM Rs 6 28 Jul 2011). Rule: the levels audit compares a stock at one clean split ratio over the whole overlap on that ratio, named in `after_reference` (scripts/audit_long_prices.py); limits moved with the evidence (scripts/audit_limits.py). Not checked: MANGLMCEM 18 Jul 2013 (-5.1%) and MPSLTD 22 Nov 2012 (-4.5%) against an action; the 85 added stocks' 95.1% one by one |
| NSE's short dividend forms, INTDIV and SPLDIV (2,900 rows), read as "other" until 1 Dec 2026 (S253) | A dividend of 10%+ filed only so stayed a fall: INEOSSTYRO Rs 105 on 6 Jun 2022 (950.30 -> 847.70). The others of 10%+ were already taken out from NSE's yearly list (ASTERDM, TVTODAY, IDFC, CLNINDIA) or are not in the long file; SETCO 6 Feb 2026 (79% read, price -5%) and PTC 8 Oct 2026 (Rs 23; the yearly list has it on 10 Aug) fail the half-the-payout check and stay unapplied | NSE raw closes (release raw pack, 1 Dec 2026); DSIJ, "This company announced a whopping 1,050 per cent dividend" (INEOS Styrolution, second interim Rs 105). Rule: `nse_bundle._KINDS` dividend pattern; tests in test_nse_bundle.py and test_nse_adjusted.py. BSE's bhavcopy, read 9 Dec 2026: INEOS Styrolution (506222) closed 951.95 on 3 Jun and 848.65 on 6 Jun 2022 (−10.85%; +0.18% with the Rs 105 back); the long file of 9 Dec moves +0.25% that day, the only long-file change (S253 done). Not checked: SETCO's text against a filing; the 5-10% rows (left in the price by rule) |
| One source for a stock's identity, its NSE series and its corporate actions (S258, owner 1 Dec 2026: "Shouldn't it be one copies?") | Renames come from `nse_identity` (NSE's symbolchange, namechange, equity_l, ISIN history; refreshed nightly by `sync_nse_reference.py`), plus notes.json's evidence-backed hand renames; series from `nse_adjusted.SERIES_RANK`/`PRICE_SERIES`; actions from `nse_bundle.classify_purpose`. A reader keeping its own copy is the fault that put REITs and BZ out of step (S257, S258) | Tests in `tests/test_nse_bundle.py` fail on a new hard-coded series list or a drifting hand-rename list. Named exceptions: `extra_universe.SERIES`, `backtester.SAME_COMPANY` |
| `benchmarks.csv` held a 1 Dec 2026 row, Nifty 50 25,898.60 and Nifty 500 24,245.00, source `screener`, written at 11:28 IST while NSE was open (S251); GitHub's history shows the same on **35 trading days, 5 Oct to 1 Dec**, written 12:07-15:35 IST | Fault, fixed by rule. `build_benchmarks.py --update`'s Screener top-up took Screener's moving price as the day's close whenever the daily sync ran in market hours: its 07:30 IST slot, which GitHub started hours late, until it was dropped on 24 Nov (S225 (8)); on 1 Dec a hand dispatch at 11:25 IST (run 46586553605). The catch-up (S248) and the owner's button (S249) can start it in market hours too. Now a Screener row is kept only once its session has settled (`market_time.session_is_complete`, 16:00 IST), and an earlier unsettled one is dropped on the next run (`build_benchmark_indices.py` has had the rule since 20 Nov). Each midday row was replaced by NSE's close the next night; they were −0.92% to +0.47% off it (Nifty 50, median −0.16%). Nothing saved or frozen kept one | Commit times from GitHub's API, 82 commits since 1 Oct (73 with a patch); on main every Oct-Nov row is `nse`. The October freeze (9b83d9c, 3 Nov 06:55 IST) ran after 30 Oct's NSE close came back: its benchmark −0.7983% = 21,895.90 / 22,072.10 − 1 (the midday value would give −0.536%); `backtest_reference.json`, `momentum_health*` and breadth were built from `nse` rows. Run 46600170081 (13:09 IST, 1 Dec) dropped the 1 Dec row and wrote none (afabd27). The live Dashboard and Market read no 1 Dec figure (checked 1 Dec, 12:40 IST); the Portfolio's month to date cuts the benchmark at the prices' date (`model_record._align_benchmark_to_price_as_of`). Not checked: R2's copies |
| The former members' price file lost 11 names on 9 Dec 2026 (392 symbols to 382, PFIZER added) | By rule (#824, S198 (e)): Nano's leavers are taken from its lists from the record's first book on (the 30 Sep list), not from the 31 Aug list before it. The 11 (ARMANFIN, BAJEL, EMSLIMITED, EUROPRATIK, GAJA, HEG, HONDAPOWER, INA, MSPL, NIBE, SILVERTUC) were on the 31 Aug list only; Nano and Combined start 1 Oct 2026, so no replay or book reads them. PFIZER (30 Sep list, now in the 750) joins, as #824 asks | `data/former_member_prices.json` before and after 49f02cb (9 Dec nightly); `nanocap_membership.json`'s lists of 31 Aug - 30 Nov; `record_books.json` holds none of the 11; `sync_former_member_prices.nano_former` |
| Nano Portfolio valued BODALCHEM at ₹158.59 (13 Nov) on 1 Dec; NSE's long file ₹141.37 (30 Nov) (S250) | Fault, fixed by rule: `former_member_prices.parquet` was rebuilt nightly only on membership changes and sat on 13 Nov for 224 of 258 names; the nightly run now also rebuilds when it ends before the newest close. The track-record freeze reads Screener's closes first and had ₹141.37 (checked by rebuilding its frame locally) | Rebuild run locally: BODALCHEM 147.13 (27 Nov), 141.37 (30 Nov), as NSE's long file |
| 240 closes above the high or below the low | All series T0: the close is EQ's, the range is the few T0 trades | None reaches a price the build uses; day moves on those days are ordinary |
| 1,372 average prices outside the range | NSE's turnover in lakhs, 2 decimals (about Rs 1,000), so value / volume is off on small volumes | 68% have 1,000 shares or fewer; some are value 0 on a few shares |
| 2 "fake" and 4 "disputed" big moves | VIVIDHA: Rs 0.20 -> 0.15 -> 0.20 is the Rs 0.05 tick on 74,010 shares. CERA 2008: thin trading, eod2 and MarketLens agree. J&KBANK 2015-02-09 is S22 (open). GOODYEAR / NOVARTIND 20 Apr 2026: reopening after the NSE gap below | NSE raw rows, BSE |
| Nifty Total Market has 751 names from 2026-10-10 (`TRIVENIPT` added, none removed) | Triveni Power Transmission, demerged from TRIVENI: NSE carried it as placeholder `DUMMYTRVN` (our record skips DUMMY names) and keeps the listed company above the 750 until its exclusion notice, as it did for Allcargo Global. Not a sync fault | `ind_prs17072026.pdf` (DUMMYTRVN in Nifty Total Market from 22 Jul 2026); `ind_prs20072026.pdf` (Allcargo Global precedent); NSE list file of 9 Oct: `TRIVENIPT`, series BE, ISIN INE2WKE01011. Not checked: its first trading day (no price rows yet) |
| Nifty Total Market has 752 names from 2026-11-04 (`ENNATURE`, `IGLSPIRITS` added, none removed) | India Glycols demerged its BioPharma and its Spirits and Biofuel undertakings into Ennature Bio Pharma and IGL Spirits. NSE carried them as placeholders `DUMMYINGL1` and `DUMMYINGL2` (our record skips DUMMY names) from 2 Sep 2026; both listed on 4 Nov and stay above the 750 until NSE's exclusion notice, as TRIVENIPT did (excluded 30 Oct, `ind_prs27102026.pdf`). Not a sync fault. Our notice parser read no effective date from this notice ("September 02,2026", no space): fixed 7 Nov, the ledger entry is corrected at its next rebuild | `ind_prs26082026_1.pdf` (issued 26 Aug 2026, SHA-256 `acb7058c…2637`, fetched 7 Nov); NSE `equity_l.csv`: ENNATURE INE2WCT01016 and IGLSPIRITS INE2W6901017, series BE, listed 04-NOV-2026. Not checked: their first prices, NSE's exclusion date |
| Nifty Total Market back to 751 names from 13 Nov 2026 (`IGLSPIRITS` removed); the former-members file then lists it unavailable | IGL Spirits listed 4 Nov 2026 (series BE) and left the index within days, so it has 8 sessions, short of the 60 the file needs. Not a merger, not a fault | Nightly sync `83dabff` (13 Nov): one line removed from `ind_niftytotalmarket_list.csv`; ENNATURE stays. No NSE notice quoted for the exclusion (S135) |
| KICL, MAHSCOOTER, NSIL, PILANIINVS and TVSHLTD have no close on 30 Oct 2026; MAHSCOOTER, PILANIINVS and TVSHLTD none on 28 Oct 2024 (S198 (a)) | Not a download fault: none of them traded on BSE either. All are investment holding companies; the exchanges' special call auction for such companies is a lead for the cause, not checked | BSE bhavcopy (`bse_daily.parquet`, read 6 Dec 2026): 5,007 rows on 30 Oct 2026, none for BSE 533302, 500266, 532256, 539883, 520056, while Vardhman Holdings (500439) traded; on 28 Oct 2024 none for 500266, 539883, 520056 (KICL and NSIL traded). Write-up: `archive/S198_MEASURE_2026-12-06.md`. Not checked: NSE or BSE circulars for either date |
| SUNDARMHLD -> RUBICON on 15/16 Oct 2025 looks like a ticker change on price (684.25 -> 628.20) | Two different companies: RUBICON is Rubicon Research Ltd, newly listed 16 Oct 2025; SUNDARMHLD became TSFINV (TSF Investments) the same day and is already joined to it | NSE `equity_l.csv`: RUBICON, 16-OCT-2025, ISIN INE506V01022; SUNDARMHLD/TSFINV ISIN INE202Z01029, NSE namechange 16-OCT-2025 (S129, `check_symbol_changes.EXPLAINED`) |
| Former-member closes moved -1.5% to +1.6% on 904 cells (7 stocks, Nov 2025 - Nov 2026) in the 14 Nov rebuild | The committed file held **BSE's** close for these names, taken from Screener's store while it carried BSE closes (S89); the published store now carries NSE's. Neither exchange is wrong; the record's basis is NSE | 6, 12, 14 Nov 2025: old = BSE bhavcopy `ClsPric`, new = NSE bhavcopy `ClsPric`, 21 of 21 cells, to the paisa (S135) |
| ACUTAAS 45th of the qualified on the Screener, 44th in the model and Portfolio's ranks-by-month (6 Nov) | The Screener z-scores its 750 members; the model scored its whole frame (1,096 columns incl. stocks that left the index, kept so past holdings can be priced) and applied membership after scoring. Same 239 qualified, same gates, prices within 0.01%; 62 adjacent swaps. Owner (7 Nov): every rank from the Screener. Ranks-by-month now scores members only; the model does from the 30 Nov 2026 signal (frozen months unchanged) | `rank_history.py`, `backtester.MEMBERS_ONLY_SCORING_FROM`; counterfactual over 11 rebalances: 31 Dec 2025 and 31 Aug 2026 books would differ by one name (TODO S95) |
| A long stretch with no rows for a stock | See the next section | |
| January 2026's Nifty 500 return is -3.47% in the track record but -3.32% in momentum health | Different starting points, both by design: the record starts at its inception, the 1 Jan close; momentum health measures each calendar month from the previous month-end, 31 Dec. Same index file | `data/track_record.json`, `data/momentum_health.csv`, `data/benchmarks.csv` (audit, 8 Nov 2026) |
| `track_record.json` and `TRACK_RECORD_CONFIG` name the benchmark `^CRSLDX` (Yahoo's symbol) | A label only: the series is the Nifty 500 from `data/benchmarks.csv` (NSE first) since the 2 Oct 2026 correction. Not renamed because the key is part of every month's settings fingerprint, so a rename would read as a change of rule for the frozen months | `track_record.config_fingerprint` (audit, 8 Nov 2026) |
| "Momentum crash conditions" (Daniel and Moskowitz 2016: Nifty 500's 24-month return below 0 and high 126-session volatility) look like a Dashboard warning | They forecast the long-short momentum FACTOR's bad months on our data (Crash-prone -3.5 pts next month vs +1.3 calm), but not our long-only book's. On the record's configuration backtested from 2010 (19.3% a year vs the Nifty 500's 10.4%), the book's lead over the index in flagged months was +0.25 pts (6 months) vs +0.84 calm; by 5-year blocks the lead vanished in 2010-14 and 2020-24, reversed in 2025-26, and 2015-19 had no flagged month; rank correlations changed sign between blocks. Owner, 8 Nov 2026: not on the Dashboard. The share of the Nifty 500 passing the strategy's gates does hold for the book: after the lowest quarter (27% or less) the book trailed the index by 0.84 pts a month against +1.24 after the rest, and weaker in every block (2010-14, 2015-19, 2020-24, 2025-26) | `scripts/research/crash_state_vs_portfolio.py`, `src/engine/portfolio_history.py` (the record's configuration with its monthly reset before Nov 2026; since 21 Nov 2026 not the Backtest page's default, which applies the six-monthly reset from 2010, decision G); TODO S110. Not checked: a different universe or the live 750 |
| Weekly fill: 3 filled days no reference matches (ITC 6 Jan 2025, SIEMENS 7 Apr 2025, QUESS 15 Apr 2025) | Demerger ex-dates priced at the fall (ours reads 0%); Screener's weekly move agrees | `PRICE_PIPELINE.md`, weekly fill check of 7 Oct 2026 |
| Weekly fill refused PTCIL, SKYGOLD (Oct 2024), SHAILY, MANORAMA (Feb - Mar 2025); the same weeks step 2 - 6% in the Backtest / Track Record blend (S58) | On its weekly stretch (before about 26 Sep 2025) **Screener's close is BSE's close** for 74 of 923 stocks (34 of 34 weekly dates each for these four); SS, Yahoo, eod2 and TejHQ are NSE's. Tijori follows BSE there, so its agreement with Screener is not a second vote. Neither price is wrong: the two exchanges closed 1 - 6% apart those weeks. Screener's close kept; the week stays weekly | BSE's bhavcopy (`bse_daily.parquet`) to the paisa; `reports/followups_s52_s53_2026-10-07.md` (b); rechecked 13 Oct: SS, Yahoo, eod2, TejHQ move with NSE, Tijori and BSE with Screener, on all five weeks |
| KESORAMIND -95% on 10 Mar 2025 | A real demerger, **not** a loss; it was unadjusted until #372 | NSE close 204.72 -> 9.71; Solactive stock-distribution notice; Zerodha demerger note |
| eod2 or MarketLens level breaks where **ours** moved (5 on 3 Oct: BAJAJHIND 2011, NEULANDLAB 2012, ALOKTEXT 2009, JMCPROJECT 2009, SHAREINDIA 2023) | Rights issues: ours applies them, that reference does not (or, SHAREINDIA, took out a real -11%) | NSE's list; each factor equals the theoretical ex-rights price from the terms to four decimals; Yahoo agrees where it has the stock (sweep, 7 Oct) |
| Screener level shifts marked "ours moved" (266 on 3 Oct) | Not a vote: our move was larger than Screener's. Yahoo, eod2, MarketLens, Tijori side with ours on 255; the rest are dividends of 10%+, rights, demergers at the ex-date fall (rules in force), GLOBOFFS 2020 (ours = NSE's raw close) and ANDHRAPAP 2010 (TODO S44) | `reports/dq_sweep_2026-10-07/q1_screener_shift_votes.csv` |
| Demergers where Yahoo's step differs from ours (TRIVENI 2011, ADANIENT 2015 / 2018, GREENPLY 2019, EDELWEISS 2023, CGPOWER 2016) and eod2 / MarketLens do not adjust | Ours prices a demerger at the ex-date fall (section 4); Yahoo values the new company separately | Sweep, 7 Oct |
| The NSE middle source (`data/nse_prices`) moved raw on 14 rights ex-dates since Sep 2024 (HCC -23% on 5 Dec 2025; S56) | Its `actions.parquet` was written before rights rows were kept and had no face value, and `--update` only appended. Fixed 12 Oct 2026: `face_value` is an action column; a rights row takes the yearly list's face value, else today's from `equity_l.csv` when no split since; `sync_nse_prices.py --update` (and `--refresh-actions`) re-reads every action in the span from R2, never dropping one | Offline on the 7 Oct list: 13 of 14 now apply a rights factor equal to the long file's to four decimals (HCC 0.8418, UPL 0.9592 vs 0.9593); CCAVENUE has no NSE close before its ex-date. Terms: NSE's yearly list; Angel One, Chittorgarh, Business Standard (`reports/followups_s52_s53_2026-10-07.md`) |
| J&KBANK -18.1% on 9 Feb 2015 (S22) | A real fall on Q3 results (profit -67%), 8M shares; no action | NSE's raw row; eod2, MarketLens, TejHQ the same; Yahoo flat (stale); Business Standard 7 and 9 Feb 2015 |
| History from 2010 (Nifty 500) far below the Live system for the same months (2026: +17.2% vs +44.4%) | Different universes: History's default index is the Nifty 500, Live scores the 750. Same engine and prices on the 750 give Live's +44.4% exactly; the gap is stocks outside the Nifty 500 (STLTECH, MTARTECH, TDPOWERSYS, SHILPAMED in Apr - Aug 2026) | Moves identical in NSE, Yahoo, eod2, Tijori, SS (TODO S51); choose Nifty Total Market in History to compare like with like |
| Long-file columns under an old ticker (ANDPAPER, KBL, ASIANHOTEL ... 47) with no NSE row of that name | Exact copies of the successor's series, so a membership list naming the old ticker finds a price | Checked equal on every day (sweep, 7 Oct) |
| Sectors' 3M / 6M industry medians differ by up to 5 points from a recount on NSE's closes (13 Oct 2026) | The recount used an earlier anchor (10 Jul). On the app's anchor (first session on or after the same date: 13 Jul, 13 Apr) every industry median equals NSE's to 0.0 pts; per stock the median gap is 0.00 | NSE `closes.parquet` against the Screener export, 12 Oct |
| "Near the 52W high" or "above the 200-day EMA" recomputed from `data/nse_prices/closes.parquet` disagrees with the app on 25 / ~40 stocks | That file is NSE's raw close for checks: a split or bonus (one-day falls of 50 - 90%: ANGELONE, E2E, KOTAKBANK, MCX ...) inflates the old high and the old EMA. The app's adjusted figures are right. Not confirmed against a second adjusted source for the 42 stocks with an action in the last 300 sessions | 13 Oct 2026 check |
| The parity gate's `ledger_parity` showed Jan and Feb 2026 drifting 0.22 / 0.11 pp after S56 | The rights-issue adjustment (#435) changed the replay; the owner keeps the frozen months (decision above). Cause not traced stock by stock (S60) | `parity_accepted_drift.json` |
| The History tab's caption said "no dividends" | Wrong since #370: dividends of 10% or more are taken out of the long file. Corrected in #419 | `nse_adjusted.LARGE_DIVIDEND`, `PRICE_PIPELINE.md` |
| New listings (KISSHT, CMRGREEN, BAGMANE on 12 Oct) are never "near the 52W high" | Under 126 sessions of prices (108, 86, 6): the rule above, not missing data | `HIGH_52W_MIN_OBSERVATIONS` |
| Three universe counts: 754 in the index files, 752 in the footer's price line, 750 ranked (7 Nov) | 754 = NSE's Total Market file: the 750, ENNATURE and IGLSPIRITS (India Glycols' demerger, listed 4 Nov, carried above the 750 until NSE's exclusion notice) and two unlisted placeholders, DUMMYHEG and DUMMYINXGN. 752 = point-in-time membership on 6 Nov (the 750 plus the two demergers), which the price line covers. 750 = those less the two demergers, which have two sessions of prices: a stock is not ranked until it has 63 (`momentum.MIN_OBSERVATIONS`; unscored rows are dropped at `momentum.py:502`). Checked against the files and the code, not a second source | `data/indices/ind_niftytotalmarket_list.csv`, `members_on`, `MIN_OBSERVATIONS` |
| Backtest October 2026 -4.0% vs the record's frozen -4.25% (seen 11 Nov) | S89: the frozen month was struck on BSE closes in the Screener store (SKYGOLD won a near-tie with AETHER); today's replay on NSE-checked closes gives -4.0215%, the Backtest's figure. Owner kept the frozen month, 7 Nov; the drift is accepted | `src/engine/parity_accepted_drift.json`, TODO S89, S126 |
| The momentum book's dividends against the index (S125, 11 Nov 2026) | 2020-25: 0.49% a year for the book vs 0.69% for an equal-weighted book of the Nifty 500's members, a gap of 0.21 pts the price-only figures leave out. Both read low (the actions pack is NSE's daily Bc files only). Not the cap-weighted index | `scripts/research/dividend_gap.py`, `docs/archive/AUDIT_2026-11-11.md` Q-L3 |
| The 9 big one-day moves carrying a human verdict in `data/corporate_actions_log.json` (S132, 15 Nov 2026) | Each was re-checked against BSE's bhavcopy for the sessions around it. The test: an action OPENS at the adjusted level, while a real move opens near the previous close and travels within the session. EMBDL 2017, CCAVENUE 2018, IDEA 2020, ZEEL 2021 and POLICYBZR 2026 are real moves. TMPV 2025 and VEDL 2026 are demergers (each opened at the new level). PATANJALI 2020 is a 100:1 consolidation that Screener already adjusts; the -95% left is a real loss to the old holders. **ALOKINDS 2020 was wrong**: a face-value cut (Rs 10 to Re 1) with the share count unchanged had been neutralised as a 5:1 reverse split. Owner, 15 Nov: changed to `price_move` | BSE bhavcopy downloaded 15 Nov (figures in each verdict note); BSE notices 20200217-50 (Alok: 1,37,73,17,895 shares before and after) and 20200122-42 (Ruchi Soya: 33,41,00,722 to 33,41,007 shares); IRDAI's 23 Sep 2026 consultation paper for POLICYBZR. Not measured: how the ALOKINDS change moves backtests over Sep 2020 to Feb 2021 (it joined the Nifty 500 on 25 Sep 2020, inside the 12-month window of the 19 Feb 2020 relisting) |
| A face-value cut flagged as a split | A face-value change alone moves no price: only a change in the NUMBER of shares does (split, consolidation, bonus). Read the exchange's listing notice for the share count before and after, and do not infer a ratio from the move | ALOKINDS, S132 |
| Breadth readings of the past look stronger on today's members than on the members of the day (S150, 20 Nov 2026) | Survivorship: stocks that fell tend to leave the index, so today's list holds the winners. Nifty 500, weekly since Jun 2016: today's members read 4.5 pts more above the 200D EMA, 5.0 more ahead of the index over a year, a median stock 4.9 pts better. On today's 750 a test said thin breadth was no signal and a participation jump pointed against momentum; on the members of each date thin breadth passes (−0.23 vs +1.16 next-month lead) and the jump is not confirmed (+0.85 vs +0.79) | `nse_long_close.parquet` (build of 16 Nov) with `membership_history.json`; all 500 members priced at every month-end since 2010. Not checked: stocks delisted inside a 12-month window drop out of that window's "ahead of the index" count |
| NSE's all-indices archive (`ind_close_all_DDMMYYYY.csv`, S168), checked on all 3,644 sessions 21 Feb 2012 to 20 Nov 2026 (21 Nov 2026) | Eight faults in NSE's own files, each handled by a rule, none by hand. (1) **Dates printed three ways**: DD-MM-YYYY; DD/MM/YYYY in 59 files, Jun 2014 to Jun 2015 (a first parser dropped all 59 silently); month-first in the files for 6, 10 and 11 Apr 2023 (10 Apr's says 04-10-2023, Nifty 50 17,624.05, which is 10 Apr's close). Rule: every file is checked against the session it was asked for; a month-first date that is the session is the session; anything else refuses the file. (2) **Weekend sessions** (Muhurat, budget days, special Saturdays: 18 between 3 Mar 2012 and 8 Nov 2026) have files; a weekday-only download misses them and every index's next-day points change breaks. The collector asks every calendar day. (3) **12 trading days have no file** (404 on nsearchives and archives, re-asked 21 Nov): 9 Oct 2013, 19 Mar 2014, 15 Dec 2014, 2 Feb, 12 Mar, 13 Mar, 19 May, 8 Jul, 4 Sep, 16 Oct, 1 Dec 2015, 20 Jun 2016. BSE's EQ bhavcopy and NSE's cm bhavcopy both exist for each, so they were sessions. Left as gaps. (4) **Two regenerated files** (7 Jul 2016, 12 Apr 2023) list back-calculated values for indices launched later (Nifty Total Market in 2016; Capital Markets, IPO, EV in 2023). Their live indices are right (Nifty 50 8,337.90 on 7 Jul 2016, continuous with 8 Jul's -14.70). Rule: rows kept as published; `series()` starts each index at its launch (`live_from`: first run of 20 rows with no gap over 10 sessions). Total Market is live from 14 Oct 2021. (5) **Points change not always against the previous session**: 13 Mar 2023's -435.30 is against 9 Mar (17,154.30 - 17,589.60); closes are right. Rule: returns from closes only. (6) **The same row printed twice** (GSEC10, 15 Sep 2014): one copy kept. (7) **A mislabelled row** (8 Feb 2013, High Beta printed as "CNX Alpha Index"): relabelled in `nse_index_corrections.csv`. (8) **Valuation series change basis**: Nifty 50 P/E 40.43 to 33.20 on 31 Mar 2021, P/B 4.31 to 3.45 on 29 Sep 2023, the Nifty 500 the same days with prices flat (the secondary sources' "consolidated earnings Apr 2021, book Sep 2023", now dated on the files). Smaller breaks: P/E 25 Sep 2019 (Nifty Bank 68.2 to 39.4), P/B 23 Sep 2024, a one-day Nifty 500 P/E spike 5 Aug 2019. A P/E or P/B compared across these dates compares two definitions (9) **A file read before NSE finished it** (3 Dec 2026, S269): 146 rows when the nightly run read it at 22:03 IST (run 47151847076), 169 when read again at 02:22 IST on 4 Dec; the 22 missing that the pages read are Nifty Capital Goods, Telecommunications, the Nifty Next 100, the Nifty 1000 and 18 more; in the later file all 22 print open, high and low as "-" (so do 4 indices the first read had). The 125 closes stored from the first read equal the later file's. Rule: every run asks again for the store's last day and for every day from the earliest short session among its last ten (short: it lacks an index the session before listed), and adds only the indices the store lacks (a changed close is still refused); each short session left is a warning. NSE's files for 25 Nov-3 Dec, read at 21:10 UTC on 3 Dec, equal every stored close, so the second read trips no refusal. | Continuity test: NSE's points change equals the close difference on 267,064 adjacent equity-index pairs; after the rules, the only breaks are the 12 missing days, 13 Mar 2023, and g-sec, dividend-points and Bharat Bond series whose points change is defined otherwise. All rename seams continuous except the two leveraged TR indices on 8 Sep 2014, which are a gap in NSE's files (13 Aug to 5 Sep 2014), not a rename. **Second routes:** Nifty 50 and Nifty 500 equal `data/benchmarks.csv` on all 3,644 sessions (largest gap 0.001%), whose rows came by three other collectors (the Kaggle NSE dataset to Oct 2015, SS to Sep 2026, NSE's API from Sep 2024); all publish NSE's figures, so this checks our collection, not NSE. For 11 of the 12 missing days, next session's close minus its points change equals the Kaggle/SS close exactly (22 of 22 values; 12 Mar 2015 cannot be derived, 13 Mar is missing too): a fill rule for every index; owner approved 21 Nov (decision B): `derive_missing` adds 529 rows marked `derived`, listed with evidence in `data/reference/nse_index_missing_sessions.csv`. Also, 21 Nov 2026 (S167 (b)): the nine other indices in `data/benchmark_indices.csv` (Nifty 200, Midcap 150, Smallcap 250, Microcap 250, Total Market, and the five momentum indices) against Screener's index chart, a second collector: 3,974 shared rows, weekly 3 Dec 2021 to 10 Oct 2025 and daily since, the largest gap 0.003% (Nifty200 Momentum 30, 7 Jul 2023); that file now takes NSE's rows and the nightly run repeats the comparison. Both collectors publish NSE's figures, so this checks collection, not NSE. Not checked: the other indices in the store against any second source (niftyindices.com refuses this machine) | `src/loaders/nse_indices.py`, `tests/test_nse_indices.py`, BSE `EQ<DDMMYY>_CSV.ZIP` and NSE `cm<DDMONYYYY>bhav.csv.zip` for the 12 days |
| Nifty High Beta 50 at about half its level, 14 Jul - 1 Aug 2014 (14 sessions); nine indices (CPSE, three Shariah, four Corporate Group, ESG Sector Leaders) starting years late on the Indices page (S290, 7 Dec 2026) | NSE's files, not ours. High Beta: 11 Jul 1842.37, 14 Jul 933.30 (change -909.08), 1 Aug 944.61, 4 Aug 1916.77 with change +27.56, so NSE's own 1 Aug close was 1889.21, twice 944.61 to a paisa. The 14 rows stay in the store as printed and are left out of the app's copy (`data/reference/nse_index_withheld.csv`), decided by rule (a correction names, it never sets a price) and confirmed by the owner on 8 Dec ("A": left out, not doubled). **Filled 10 Dec (S297, owner: "Yes")** from the second source below, close only, in `data/reference/nse_index_replaced.csv` (a row fills only a withheld day; the store keeps NSE's prints); the first index closes we take from a source other than NSE's files. The nine: NSE renamed them ("CPSE" to "Nifty CPSE" on 9 Nov 2015, etc.) and each new name's first points change runs from the old name's last close; joined by 11 alias rows | NSE's files of the dates named; `docs/archive/S290_INDEX_COMPLETENESS_2026-12-07.md`; `tests/test_s290_index_renames.py`; applied 8 Dec by run 47961595108 (76aa01a). **Independent, 10 Dec (S297):** niftyindices.com, the index provider's own history ("Nifty High Beta 50", read through `/BackPage/getHistoricaldatatabletoString`): each of the 14 sessions is twice NSE's printed close to a paisa (14 Jul 1866.59, NSE 933.30; 1 Aug 1889.21, NSE 944.61; 25 and 30 Jul both 1909.10, NSE 954.55 on both days); 11 Jul and 4 Aug equal ours. Every one of our 3,464 High Beta sessions, 19 Nov 2012 to 7 Dec 2026, agrees to ₹0.01. Not checked: P/E, P/B, yield (niftyindices returns none for High Beta in 2014, so they stay empty on the 14 days; NSE's own ratios run on unbroken through the stretch, 13.65 on 11 Jul to 14.16 on 4 Aug, and only its close is halved) |
| `data/nse_total_market.csv`: three closes on wrong dates, 4 Jun 2023 (a Sunday), 4 Oct 2023 (a false −14.9% day and rebound) and 4 Nov 2023 (a Saturday) (S181, 21 Nov 2026) | NSE's own files for 6, 10 and 11 Apr 2023 print the date month-first ("04-10-2023" for 10 Apr; fetched 21 Nov 2026), and `collect_nse_total_market.py` read every date day-first. Fixed in the rule, not by hand: the collector now checks each file's date against the session it asked for (S168's rule, `nse_indices._session_dates`), and `--refetch 2023-06-04 2023-10-04 2023-11-04` rebuilt the three days from NSE's files. Afterwards all 1,259 sessions equal NSE's daily index store; `tests/test_nse_total_market_dates.py` holds it | Independent of our numbers: NSE's raw file, fetched again, and the S168 store built by a different collector |
| The >₹2,000 Cr table published 377 of 411 stocks; the Streamlit log's reconciliation lists 34 "missing" (S215, 23 Nov 2026) | New listings, not lost data: all 34 listed on NSE between 24 Aug and 28 Oct 2026 and had 18 to 62 sessions of prices to 20 Nov, under the 63 a stock needs to be ranked (`momentum.MIN_OBSERVATIONS`, the rule in the "three universe counts" row above). The ₹2,000 Cr list takes them on market cap at once; the ranking takes each as it reaches 63 sessions, HORIZONIND and LALITHAA first (62 on 20 Nov), the 28 Oct listings in late January. None is in the 750, so the app and the nightly job build the same 411. Since S215 the log prints these as `new_listings=` (first price under 63 rows old), not `missing=` | NSE `EQUITY_L.csv` fetched 23 Nov 2026: DATE OF LISTING for all 34 (AONESTEELS, ARCIL, AUGMONT, BONFIG, ELEVATE, ESDS, FUSIONCX, GSPLTRANS, HDFIRE, HEROMOTORS, HORIZONIND, JPL, KANOHAR, KARAMTARA, LALITHAA, LCCPROJECT, LUMINO, MONEYVIEW, MPIMANIPAL, ORIENTCABL, PARASHLTH, PERNIASPOP, PRASOLCHEM, RENTOMOJO, RUNWALENTR, SMT, SSRETAIL, STEAMHOUSE, SYMBIOTEC, TEMPSENS, TONBO, TRIVENIPT, VARMORA, ZETWERK); each one's first price in the ranking frame is its listing day (TRIVENIPT: listed 12 Oct, first price 14 Oct). Not checked: BSE for the TRIVENIPT gap; the NSE long file (no R2 keys in the session) |
| Production logs "Precomputed ranking rejected (price_fingerprint differs)" on every boot, for every system, while the nightly job is green (S210, 22-23 Nov 2026) | Not a price fault: the two sides ranked different copies of the NSE closes. The job restored a 14-hour-old copy from its Actions cache and, being under the 24-hour rule, used it after the closes had been republished at 15:27; production held the new copy. The weekly-stretch fill then differs in a few cells, and the whole-history fingerprint with it. Since S210 a copy is kept only while it is the published revision (R2 pointer SHA-256, or the release's ETag) | `daily_sync` run 45081696293: filled 129,340 prices from a cache restored from run 45006036702 (22 Nov 09:08); on the current closes the same frame fills 129,344 and fingerprints `a627d5e878ff`, not the published `a4dc1e3789d8`; release asset `nse_closes.parquet` updated 22 Nov 15:27 by the backfill run 45038280304 |
| The long file read CCAVENUE +840% on 19 Oct 2026 (13.83 to 130.05) where Screener read -6% (S213, fixed by rule 23 Nov 2026) | A 10:1 consolidation NSE's Bc file worded `CNSLDATNRE1 TO RS10`, with a record date (13 Oct) and no ex-date: the parser read only `CONSOLIDAT`, and every reader dropped an action with no ex-date. Now `CNSLDAT` reads as a consolidation and `nse_bundle.fill_ex_dates` gives a split, consolidation or bonus its record date (T+1: the same day); `action_factors` still confirms it on the price (x9.40 against 10 on 19 Oct). Only CCAVENUE changes in the long file. The live ranking reads Screener, which had it right. `scripts/check_long_against_screener.py` runs nightly in `nse_long_prices.yml` | BSE bhavcopy: scrip 539807, ISIN INE483S01020 to INE483S01038, 13.81 on 12 Oct, 130.03 on 19 Oct; NSE `equity_l.csv`: face value Rs 10; halted on both exchanges 13-16 Oct. `docs/archive/S213_PRICE_TRACE_2026-11-23.md` |
| FMGOETZE -18.3% on 4 Sep 2026 in Screener, -3.0% in the long file (S213) | A Rs 94 interim and special dividend (`INTDVSPDVRS 7.50 & 86.50`): the long file takes out dividends of 10% or more (501.45 / 595.45 = 0.8421), Screener leaves them in | NSE 613.70 to 501.45, BSE 613.65 to 501.40 |
| SWANDEF (and IBULLSLTD) have no rows on most days | They trade once a week, on both exchanges: not a halt, not a download fault | NSE and BSE bhavcopies: both traded SWANDEF on 24 Nov 2025 and neither on 25-28 Nov |
| The two-year NSE closes (`nse/closes_2y`, release `nse_closes.parquet`) end on 5 Nov while the app shows 20 Nov (S213) | Published monthly by design (`monthly_track_record`); they fill only what Screener lacks | On 20 Nov every stock in the 750, the Nifty 1000 and the list (411) had Screener's close, so nothing was filled from the older copy |
| Screener's store carries "twins": `HEG`/`HEGAM` and `ICICIPRULI`/`ICICILIFE` with identical closes (S129 c, explained 24 Nov 2026) | Two renames of one company each, not two companies. Screener's page for the old ticker still answers with the company's id, so `data/screener_company_ids.json` maps both tickers to one id (1301, 1273517); the old one was fetched until the universe dropped it and the store, which never shortens, keeps its dead series (HEG to 29 Sep, ICICIPRULI to 26 Oct). Pages and the ranking read only the current tickers. The one effect: membership files ICICIPRULI out / ICICILIFE in on 28 Oct with no alias (HEG has one), so the backtester saw an exit and a new entry; the alias was added 24 Nov on the owner's go-ahead, and a before/after backtest of both aliases (9 Dec, S129) moves no run, since the long NSE file carries the same closes under both tickers; `check_symbol_changes.py` now reports id twins and renames filed this way | NSE `symbolchange.csv` (fetched 24 Nov 2026): "HEG Advanced Materials Limited,HEG,HEGAM,22-SEP-2026", "ICICI Life Insurance Limited,ICICIPRULI,ICICILIFE,23-OCT-2026". BSE bhavcopies: one ISIN, ticker switches overnight with the previous close carried (INE545A01024 HEG 21 Sep close 247.85, HEGAM 22 Sep prev 247.85; INE726G01019 ICICIPRULI 22 Oct 433.00, ICICILIFE 23 Oct prev 433.00) |
| Nano's SHUKRAPHAR stops at 30 Nov 2026 in Screener's store while SHUKRAMED goes on (S272, fixed by rule 4 Dec 2026; read as SHUKRAMED from 6 Dec 2026, S227) | The S129 twins the other way round: the Nano list read the stock under its old ticker until 6 Dec (`nse_identity.price_tickers`, S227), and on 1 Dec the id map gained the new ticker (2733 for both), so the sync wrote the company under SHUKRAMED. The site ranked and valued it at the 30 Nov close for three sessions; the Screener marked it ⏸ (ranked on its last print). Now `price_source.read_renamed` reads a list-read old ticker's later rows from its new one when NSE records the rename, both are one Screener company and their closes agree (owner, 4 Dec: "Alias now"). HEG and ICICIPRULI are left: no list reads them after their rename **6 Dec 2026, the rename built early** (owner: "let's do it now only"): the list's old ticker is read under the new one in every month, and `read_renamed` splices the old ticker's rows up to its last print, the new ticker's after. One disagreement in the store: volume on 28 Nov 2025, SHUKRAMED 2,176,158 against SHUKRAPHAR 291,105; BSE's bhavcopy reads 291,105, so the old ticker's rows win up to its last print (the closes agree on the common sessions). NSE's own history under SHUKRAMED starts at its listing on 14 Aug 2026 (`equity_l.csv`); the years before are BSE's (524632), through Screener | BSE bhavcopy, SHUKRA MEDTECH (524632, INE551C01044), 30 Nov to 3 Dec: close 99.99, 104.97, 83.98, 85.14; settlement 99.98, 104.97, 83.98, 85.26, Screener's SHUKRAMED figures exactly. NSE `symbolchange.csv`: "Shukra Medtech Limited,SHUKRAPHAR,SHUKRAMED,20-NOV-2026". Store of 3 Dec: 692 common sessions, identical closes. BSE bhavcopy 28 Nov 2025 (`U20251128.csv`), 524632: volume 291,105 |
| `HEGRAPHITE` ("HEG Ltd.") appears in the Nifty Total Market and Smallcap 250 lists with no price before 27 Nov (27 Nov 2026) | HEG's demerged graphite business, a new company and ISIN, listed 27 Nov 2026 in series BE (trade-for-trade, which the loaders keep); it takes the place of NSE's placeholder `DUMMYHEG`, held at zero price until listing. Not a gap: it had no trading before. Too new to rank until it has the history the rules need. `HEGAM` stays the old HEG, renamed | NSE's `ind_niftytotalmarket_list.csv` and `ind_niftysmallcap250list.csv` (sync 2b459c4, 27 Nov): "HEG Ltd.,Capital Goods,HEGRAPHITE,BE,INE0Y9J01020" beside "HEG Advanced Materials Ltd.,Capital Goods,HEGAM,EQ,INE545A01024". Checked 28 Nov: the long NSE file (as of 27 Nov) has one close, ₹557.65 (traded ₹57.4 Cr). NSE's equity list has it as `HEGRAPHITE,HEG Limited,BE,27-NOV-2026`. BSE's 27 Nov bhavcopy (scrip 544896, group T) has a ₹556.33 settlement price (0.2% from NSE's) and a ₹551.00 last trade (1.2%): separate order books on a listing day. HEGAM agrees with BSE's settlement price both days (₹280.99 vs 280.98; ₹285.79 vs 285.80). Its 26 Nov +8.6% is in BSE's file too, so it is a real move. Live pages, 28 Nov 03:2x UTC: HEGRAPHITE's stock page reads "In 750, but too new to rank", with no error and no zero price; HEGAM ranks 123rd of 750. Production log: universe 751, `new_listings=1 (under 63 sessions)`, 750 ranked. Not checked: the Smallcap 250 view of the Screener page |
| TRIVENIPT's prices started on 14 Oct 2026, two sessions after its listing (S213; **fixed by rule 23 Nov 2026, S218**) | Screener's first price is 14 Oct, and the app filled from NSE only after a stock's first Screener price. Now a listing from 12 Oct 2026 on whose Screener history starts within 5 sessions has NSE's first closes chained backwards from Screener's first close (`price_source.extend_new_listings`). Owner: "From now on ... No frozen month changes": the eleven Jun-Sep 2025 listings that start 1-4 sessions late (Screener weekly then) are left as they are | NSE and BSE both traded it on 12 Oct (684.00 / 683.85) and 13 Oct (649.80 / 649.70); bhavcopies of 12-14 Oct 2026 |
| A stock's Screener history runs years before its listing, then stops, then restarts (PIRAMALFIN from 2016, HEXT, ORCHPHARMA, SWANDEF; 10 stocks on the store of 1 Dec 2026; S264 X00-013, 4 Dec 2026) | Screener keeps one company page across a delisting, a merger or an insolvency resolution, so the prints before the gap are another listing's. No ranking window reaches across a year: ranked with and without them, the same 1,202 ranks and Short History flags. Only the stock page's All chart drew them. Fixed by rule after the freeze: prints before a gap of more than 365 days are dropped (`r27_relisting_gap_after_freeze.patch`, decided by rule; the owner kept it 7 Dec, S289 item 42: "A. Keep the gap rule") | NSE's long file: PIRAMALFIN's 247 prints of 2016-2021 equal DHFL's closes to the paisa (median and largest difference 0.0), HEXT's 215 HEXAWARE's, ORCHPHARMA's 148 ORCHIDPHAR's, SWANDEF's 355 RNAVAL's. Not checked: ALGOQUANT, DIACABS, DOLPHIN, EFCIL, ELLEN and VINCOFE, whose earlier prints match no NSE ticker in the long file |
| NSE's two-year closes lack five Nifty Next 50 leavers on 28 Mar 2025 (ATGL, BHEL, IRCTC, NHPC, UNIONBANK) and RAJESHEXPO's and FCONSUMER's BZ days (S276, traced 5 Dec 2026) | Two causes. (1) NSE's file: the PR bundle for 28 Mar 2025 (`Pd280325.csv`), the day the Next 50 changed, leaves out the five leavers and lists the five entrants (BAJAJHFL, CGPOWER, HYUNDAI, INDHOTEL, SWIGGY) twice. NSE's full bhavcopy (`sec_bhavdata_full_28032025.csv`) has each once, with the leavers' closes 602.60, 216.43, 727.50, 82.20 and 126.18, and BSE has them traded. Nothing of ours fills a one-day gap: the next day's holiday copy is dropped (`na.copied_sessions`) and the BSE fill skips gaps under 5 sessions (`bse_fill.MIN_GAP`). (2) Our code: until 2 Dec (#750) the reader kept only EQ, BE and RR, so BZ rows were dropped. The merge that re-reads the last 14 days (`sync_nse_prices.merge_sessions`) sorts with an unstable sort, so on a re-read date it is arbitrary whether the stored blank or NSE's row wins. `rehearse_append` and `verify_r2` compare values only, so a blank against a close is never counted. 260 cells, all BZ: RAJESHEXPO 225 (26 Dec 2025 to 26 Nov 2026, and 1 Dec), FCONSUMER 34 | Measured on copies, not on R2. (1) moves no frozen month (Screener has 28 Mar). In Backtest replays to Mar 2026, ranks after the gates move by at most 3 places and the top 20 and 40 are unchanged. Past breadth on 28 Mar 2025 moves by up to 0.18 pts. (2) moves no rank: neither name is in a universe. (2) fixed by rule, 5 Dec: stored closes win, a blank is filled from the re-read, and both checks count blanks. (1) and the older cells approved by the owner, 7 Dec ("We should and we must fill all those holes, Now"): the collector adds every stock-day Pd leaves out from the same day's full bhavcopy (`nse_bundle.missing_from_pd`, mkt "F"); the past ones are in `data/nse_prices/full_extra.parquet` (`scripts/nse_full_extra.py`), read by the long build and `sync_nse_prices.py --fill-holes`. Every full bhavcopy from 1 Jan 2008 (4,688 files: `cm…bhav.csv` to 5 Jul 2024, UDiFF from 8 Jul 2024) against the raw pack: **7 stock-days in all** (the five of 28 Mar 2025, and CREATIVEYE and NORBTEAEXP on 10 Jan 2022), so nearly every other hole is a day NSE did not deal in the stock in any series. The two-year fill: 263 cells (RAJESHEXPO 224, FCONSUMER 34, the five 1 each), 0 stored closes changed (section 6, "Short gaps") |
| S198 (e) PR 1, the Ultra Nano band folded into Screener's store, measured 8 Dec 2026: the nightly vote outvotes Screener on 28 stocks (limit 10), and the Dashboard's size-list breadth moves by a point | Two faults in the band, neither in today's store, so PR 1 is held (TODO S198). (1) **For at least 37 of the band's 305 added stocks, Screener's close is BSE's**, as on its weekly stretch (S58) and for the former members until 14 Nov (S89); every main-store stock checked reads NSE's (1,115 of 1,115). The band is fetched as the main store is (`screener_loader.fetch_universe`), so the exchange is Screener's choice, not our code's. The record's basis is NSE (S89) and the S92 vote refuses the store, so the band must read NSE's closes before it is folded in. (2) **The band brings 238 sessions (Dec 2016 to Apr 2025, nearly all Mon-Thu) that the main store has no row for**, carrying 378 closes of 47 band stocks. Three readings move: Nifty Midcap 150 now 44% → 43%, Microcap 250 now 41% → 42%, Nano Cap 3 months ago 62% → 61%; the 1000's headline then names one narrowest list, not two. Likely cause, not proven: the EMAs take more steps on the padded dates. The fold must keep the store's own dates. Unchanged: every record figure on all four systems, the 750's ranking, a 12-month Backtest, and the other 21 page URLs. Not checked: 233 of the 305, for want of an NSE close we hold or an ISIN match | BSE bhavcopy (`bse_daily.parquet`, close) against Screener's close, 23 Oct to 4 Dec 2026: 29 of 29 sessions to the paisa for 26 of the outvoted stocks (ALLCARGO, ANDHRSUGAR, ASTEC, DEN, DHAMPURSUG, DOLATALGO, DWARKESH, FINOPB, GTLINFRA, HATHWAY, HGS, JAGRAN, KALAMANDIR, MANALIPETC, MOL, NIITLTD, PFS, PNBGILTS, QUICKHEAL, RUPA, SESHAPAPER, STEELXIND, SUBEXLTD, SURYODAY, TARSONS, VALIANTORG), NSE's from the long file (ALLCARGO 26 Nov: Screener 9.12, BSE 9.12, NSE 9.13); 11 more (BALAJITELE, BLKASHYAP, CENTENKA, DCW, GAYAPROJ, JYOTISTRUC, MTNL, RICOAUTO, SPANDANA, SULA, UNITECH) match BSE and not NSE. `check_screener_outvotes.py`: folded store rc 1, "Screener outvoted on 28 stock(s) (limit 10)"; 8 Dec store rc 0, 2. Page text: 22 URLs on both stores (`number_format_audit.mjs --save`) |
| S198 (e) PR 1 rebuilt, 14 Dec 2026: the 8 Dec faults fixed, and a third found: the January Ultra Nano frame would have kept Screener's weekly stretch whole | (1) and (2) above: the band now goes into the main store on the store's own dates only, and a stock is held out when, over the last 21 days, more than 25% of its sessions with both closes (5 at least) are a paisa or more off NSE's close (`sync_screener.band_check`; NSE's closes as the long file builds them). (3) **New:** `fill_weekly_from_nse` skips a frame's whole weekly fill when NSE covers under 95% of its stocks with a weekly stretch; with the band folded in, NSE covered 234 of the January list's 377 (62%), because `weekly_fill_nano.parquet` held only the Nano list and the Nifty 1000. Fixed by `--with-band` (the band's NSE closes in that file): 375 of 377 (99.5%). A local rebuild with the band also corrects two stocks the committed file holds: FMGOETZE's ₹94 dividend of 4 Sep 2026 left in (the long file takes out dividends of 10% or more, S213 row above), and CCAVENUE's rights issue of 26 Jun 2025. Neither reaches a ranked frame (NSE's own file or Screener's daily closes come first there). Lead closed 14 Dec: the actions pack stores FMGOETZE's ex-date as 9 Apr 2026 (its 2-4 Sep rows were stored before the 27 Sep fix, day and month swapped), and every price build reads it through `nse_bundle.repair_swapped_dates`, which returns 4 Sep; across the pack the repair moves 13,787 rows of 747 stocks, none stored after 27 Sep. The two `scripts/research/` dividend scripts read the pack raw (research only, no page) | Check on 345 judged band stocks: 0 held; main store 1 of 1,240 (HINDWAREAP, 43% of sessions off); the 23 Oct-4 Dec BSE episode, all 37 caught (52-100% of sessions off). Fold of the 13 Dec band store into the 11 Dec main store: +315 stocks, 0 new dates, existing columns identical; vote rc 0, 3 outvoted (HINDWAREAP, SMLMAH, TIL), as the main store alone; `check_corporate_actions --source screener`: 0 new; `check_ranking_frames --store`: rc 0; page A/B, 22 URLs at 412 and 1,400 px: 0 of 44 captures differ. Weekly fill: the ranked 1,266-stock frame identical with the rebuilt file (209,790 filled prices either way). FMGOETZE: rebuilt 0.8421 before 4 Sep, the S213 factor; the action shows in NSE's daily files to 4 Sep. CCAVENUE, week of 20-27 Jun 2025: Screener −10.4%, rebuilt −10.44%, committed −18.2%. Not checked: the rebuild with R2's yearly action list (a local copy, release asset 606606138, was used); BSE's record of FMGOETZE's ex-date; the first real night (15 Dec) |
| Nano's pages bought RATNAVEER on 1 Oct 2026, a name the frozen record never held (it held RPEL), so their October and November read differently from the ledger (S185 phase 2, explained 10 Dec 2026) | Before the 30 Nov 2026 signal a stock is scored against the whole price frame, not the day's members (`MEMBERS_ONLY_SCORING_FROM`). The freeze gives Nano a frame of the Nano list and its former members; the pages gave it the app's whole frame, the 750 too. On that wider field the 30 Sep scores moved and RATNAVEER took RPEL's place at the rank line. Restated prices are not the cause: this row first said so on 10 Dec and was disproved the same day. From 10 Dec the pages hold each stored book as stored (owner: "Pin pages too"), and from the 30 Nov signal scoring is members-only, so the frame's other columns no longer reach a book | Local, committed data cut at 1 Dec, the pages' record run: on the app's whole frame, RATNAVEER (November −1.5299%, October −6.0806%); on the Nano list's columns, RPEL, November −0.018551141286848538 (the value the November bundle holds; the ledger's −1.8551%) and October −6.7156% (the accepted replay). The freeze's path run as the pages run it (`stateful_history`, `history_start`) is unchanged. With the stored books held, the model book ends 0.9155, was 0.9248; the 750, the Nifty 1000 and Combined are identical either way. Not checked: which of the extra columns tips the 30 Sep line; the live pages after the merge (Production QA reads them) |
| The pull request's replay of the 750's and Nano's November 2026 bundles failed on today's code: AKUMS for AVALON and RATNAVEER for RPEL on 1 Oct, November +8.4735% and −1.5299% (CI run 48458088537; S185 phase 2, fixed 10 Dec 2026) | The bundles were built on 1-2 Dec, before S211's on-or-before window (5 Dec, #812), and record no defaults (version 1). They hold no `window_rule_from`, and run_backtest's default, None, applies the window to every signal, the 30 Sep one included: the replay ran a rule the month was never struck under. Fixed in `freeze_bundle.run_kwargs`: a setting added since (`AS_BEFORE_ADDED`: `window_rule_from`, `gap_returns_from`) that a bundle does not record is replayed with a date after the bundle's last session, the code as it ran then; the replay prints the line. Without the fix December's gate would have refused both systems | Local, committed data cut at 1 Dec, the freeze's own path: without the rule, the 750's November 0.08473453006862375 and Nano's −0.015299147532563784, CI's replay values to the last digit; with it, 0.0846809047098196 (AVALON) and −0.018551141286848538 (RPEL), the values the bundles hold. The Nifty 1000, Combined and shadow November bundles passed under today's default. Not checked here: the fix on the real bundles (no R2 locally; the PR's replay step reads them) |
| Combined's record, holding its stored November book, reported "today's prices would pick another book" for 2 Nov 2026 and listed SHUKRAPHAR, not SHUKRAMED (S185 phase 2, fixed 10 Dec 2026) | The stored book keeps the ticker it was struck under (SHUKRAPHAR; renamed SHUKRAMED 20 Nov, S227). `systems.combined_history` merged the 750's and Nano's members, already under today's tickers, but dropped both timelines' ticker changes, so the old ticker was read as another stock. Nano's own timeline carries the change and was never affected | Local measure on the committed data, Combined's record run: without the change, holding the stored books gives `pins_changed` 2026-11-02 and a tradebook under the old ticker (the same equity to 3e-16); with it, no change and the same tradebook. With no stored books the run is identical with or without the change. `tests/test_s185_phase2_pins.py` |
| Rehearsal 1 (S278, 15 Dec 2026) read Nano's December on the 31 Dec Portfolio as +2.8% and Combined's as +2.5%, against the 1 Jan freeze's +3.96% and +2.65%, with 3 of 20 January names different in each | The rehearsal's fault, not the site's: its `night` did not run the daily sync's "Rebuild former-member prices" step, so the names the 30 Dec Ultra Nano list drops (KDDL, KRISHANA, NITINSPIN, ORIENTHOT, RPEL, RPTECH, SETL, TFCILTD and others), which December's book still holds, had no closes after the old file's end, and the pages' record bought another book. The harness now runs the step. **Launch-night risk:** in `daily_sync.yml` the step only warns when it fails, so a failure on 30 Dec leaves the run green, the catch-up does not retry it (the writer ran), and Nano's and Combined's pages read another December and another January list until a later night rebuilds it; only the Nifty 1000 names an unpriced member on its pages (S175). The 30 and 31 Dec night tasks check the file for every leaver's close and re-dispatch the sync once (their step 4b). Making the step fail the run was rejected: the night's chain (`nse_long_prices`, `canonical_parity`, `app_pack`) starts only after a green daily sync | Sandbox through 31 Dec, the pages' record run: before the rebuild Nano +2.8067%, Combined +2.4712%; after it (443 symbols, 559 sessions; restated 0) +3.9552% and +2.6525%, equal to the basis frame and to the freeze, and both January books equal the freeze's. Pages after: Nano "Whole month · Dec +4.0%", Combined "+2.7%". The 30 Dec Actions read the same way: Nano planned "11 sells and 11 buys" against another December (7 of 20 names); after the rebuild, "14 sells and 14 buys", the freeze's January book name for name. Not checked: the step on a real 30 Dec night (the night tasks read it) |
| Rehearsal 1 (S278, 15 Dec 2026): after the 1 Jan freeze, Nano's and Combined's records logged "stored books not held (the stored books of 2026-11 and 2026-12 disagree on the period from 2026-11-02)" and fell back to the replay (S185 phase 2, fixed by rule the same day) | The two months store the same November book under two tickers: the November entry was struck under SHUKRAPHAR, the December freeze wrote the period under SHUKRAMED (renamed 20 Nov, S227). `freeze_bundle.pins` compared the raw tickers, so the copies "disagreed": from the 1 Jan freeze the pages would have stopped holding Nano's and Combined's stored books, and the 1-5 Feb freeze would have refused both systems' January. The comparison now follows the membership's ticker changes (old to new_symbol, as `backtester._resolve_pins` applies them); the copy kept is the first, as stored. The 750's and the Nifty 1000's entries never held a renamed name | Sandbox `s01` (store of 15 Dec, December frozen): before the fix the warning for both systems; after it none. The January books with and without the pins are the same 20 names each, and Nano's Oct/Nov/Dec read −6.7156/−1.8551/+3.9552%, Combined's −3.0237/+5.1031/+2.6525%, both ways: on this data the pages read the same, the harm was the lost protection and the February refusal. Tests in `tests/test_s185_phase2_pins.py` fail without the fix. The gate's `book_moves` now reads both books the same way (`aliases`), checked by a test with SHUKRAPHAR stored and SHUKRAMED today. Not checked: a rename on a real freeze night (the first is Nano's February freeze) |
| Rehearsal 1 (S278, 15 Dec 2026) read the 750's Q1 2026 Max drawdown as −13.7% from 12 Feb, worst day −4.9%, against −13.4% from 29 Jan and −4.3% in the sandbox's runs (the harness's fault; fixed by rule the same day) | My repo-checkout run had no NSE closes file: `data/nse_prices/closes.parquet` is not in git, its local server served no `nse_closes.parquet`, and its cache held none. `nse_prices.basis_frame` then returns no frame, and `model_record` ran the 750's curve on the app's prices and events without a word. Production reads the file from R2, then the release, then its cache, so it fails this way only when all three are missing. The fallback now logs a warning naming the reason | The published asset (to 4 Dec) against the sandbox's closes: 1,251 common symbols, 0 cells differing to 14 Dec; with the file the run reads −13.4% from 29 Jan. Not checked: a production cold start with R2 and the release both down |
| Rehearsal 1 (S278, 15 Dec 2026): a restated close inside a new book's lookback moved the 750's December book (ABDL out, INDHOTEL in) with no stored month drifting, and the freeze struck December on that book (S185 phase 2 gap; option A built, owner to confirm) | The S185 gate compared the new book with the one the last freeze formed only when a month drifted. A restatement before 1 Nov moved ABDL's 12-month return and the book, but no stored month's return, so nothing drifted and nothing compared. The comparison now runs with no drift as well (`_books_formed_then`), and stops the freeze on a move. Found with it: the gate never knew which periods were stored, because `pins()` keys are "YYYY-MM-DD" strings and the tradebook's Period Start is a Timestamp, so `in` was always false and stored periods were compared too. Days are now read the same way on both sides | Sandbox `s01g` (1 Jan, the November bundle cut at 1 Dec), four dry runs: no price moved, freezes ("the 2026-12 book is the one 2026-11's freeze formed (20 names)"); ABDL ×1.5 before 1 Nov, no drift, refused (was frozen); a drift in February with the book unmoved, listed, freezes; both, refused. `tests/test_s185_phase2_pins.py`: 8 fail on the old code, all pass on the new. Main's four ledgers on the same sandbox with no November bundle and no R2 (a rehearsal's case): each says "this rehearsal holds no 2026-11 bundle; not compared", rc 0 (it would have refused all four). A held stock's weight drifts with its closes, so any restated close of a held stock is a moved book: the 750's NSE closes, published copy of 4 Dec against 15 Dec, 0 cells changed or filled. Not checked: the gate on the real November bundles of any system (no R2 here) |
| Launch check (18 Dec 2026): can Screener restating a close during December move a system's December book and stop the 1 Jan freeze? (S185 gate, `freeze_bundle.book_moves`, tolerance 1e-9) | It can, and nothing has yet. From the December book on, a held name keeps its drifted weight, so a restated close of any of the 41 names held in December moves every weight of that book; Screener restates a split or bonus as its own two-decimal values, so even an exact factor leaves a rounding move. The 750's refusal skips every later step that night by design (`monthly_track_record.yml`); a Nano, Combined or 1000 refusal was a warning on a green run, reported only by the 8-hourly scan as a comment on the open warning issue (#816, which already carries a routine R2 warning). Owner, 18 Dec 2026 ("Alert at the end"): such a refusal now fails the run after the 750's commit and the replay, just before the S300 chain step (which then starts nothing, as after any failed run), so the failure alert opens at once and the run's error line names the system; canonical parity, which follows only a green run, is skipped that night (`tests/test_freeze_refusal_alert.py`). Owner, 18 Dec 2026: "0.01 pp": a weight within a hundredth of a percentage point of the one formed then is the same (`freeze_bundle.GATE_WEIGHT_TOL`), and the log gives the largest difference to the digit; a name in or out, or a real correction of more than about 0.2% on one held name, still stops the freeze | The freeze's own store (sha 10b2d269, the ledger's 2026-11 `screener_store_sha256`) against 17 Dec's (release asset of 19:18 UTC), closes 1 Oct 2025 to 1 Dec 2026: 1,182 of 344,516 changed, in 5 names, none held: SPAL ×0.2 (its split, restated between 8 and 14 Dec), HINDWAREAP +4.45% (by 5 Dec), TIL, ASIANENE and DYCL −3.0% to +1.7% (15 Dec). `update_track_record` run dry with the data cut at 1 Dec, for the 750, Nano, Combined and the 1000: the same December books on both stores, largest weight difference 0.0, and the 750's run reproduces the freeze log ("NSE only: 94 names"). The December actions announced by 18 Dec touch held names only by two dividends (LAURUSLABS, PGIL); BOSCHLTD ÷5, CHOICEIN ÷2, KAPSTON and CAMLINFINE simulated, rounded to paise: nothing moved. Control, CUPID ÷2 rounded (a 750 holding): every December weight moved, the largest by 1.27e-6 (ATHERENERG 5.0344% → 5.0343%), and the 750 refused (it printed four decimals, so the two weights read the same); under 0.01 pp it passes, logged as 0.000127 pp. `tests/test_s185_phase2_pins.py`: a 0.0001 pp move passes and is logged, 0.02 pp and a name in or out refuse. Cheapest held name HMAAGRO ₹40.99: a rounding move of at most about 1.2e-5. Not checked: the real November bundles on R2; actions announced after 18 Dec; Screener corrections from 18 to 31 Dec; the NSE long file (every December holding is in Screener's store) |
| APLLTD (Alembic Pharma, about ₹20,000 Cr) is on the Ultra Nano Cap list, which holds stocks outside the Nifty 1000 (seen in rehearsal 1, 15 Dec 2026) | By the rule: NSE's own Nifty 1000 file does not hold it, nor its Nifty 500, Smallcap 250 or Microcap 250. Ultra Nano Cap has no upper cap (owner), so a large stock NSE leaves out is on the list | niftyindices.com/IndexConstituent, read 15 Dec 2026: `ind_nifty1000_list.csv` (1,000 rows), `ind_nifty500list.csv`, `ind_niftysmallcap250list.csv`, `ind_niftymicrocap250_list.csv`, no Alembic in any; our committed Nifty 1000 and Nifty 500 lists equal NSE's symbol for symbol. Not checked: why NSE leaves it out |

## 6. Gaps in the file: NSE-only, or a real suspension

The price audits compare days both sources have, so a stretch NSE has no rows
for is invisible to them. Three tests, in order:

1. **NSE's own previous close on the day the stock returns.** If it equals the
   last close before the gap, nothing traded on NSE in between (a halt or an
   NSE withdrawal). If it differs, check the stock (a relisting re-bases it:
   FORCEMOT 14 Feb 2024).
2. **BSE** (`audit_gaps_against_bse.py`): did it trade there? Yes = an NSE-only
   gap; the stock was alive and the price exists on BSE. No = a real suspension.
3. **Index membership at the time** (`src/engine/index_universe.py`,
   `members_on`; Total Market from Nov 2021, Nifty 500 and Nifty 50 from 2010,
   Smallcap and Midcap from Apr 2016, Microcap from Oct 2021): only a stock that
   was a member during the gap can hurt a backtest.

Result of 3 Oct 2026 (426 gaps of 5+ sessions, 131 stocks): 147 NSE-only gaps
(60 stocks, 4,995 sessions), 79 no BSE trading either (49 stocks), 18 partly,
182 not checked (no NSE close under the current symbol, or no BSE price
match). Only DYNAMATECH and ZODIACLOTH (9 sessions each, Aug 2013, Nifty 500)
overlap index membership. The file, with each gap, is `bse_gap_verify.csv`.

Update 8 Nov 2026 (S35): the build's BSE fill now gives every gap a verdict
(`bse_fill_gaps.csv` in `long_price_audit_latest.zip`): of 411 gaps, 150 are
suspensions BSE shows too and 24 are filled; the other 237 were checked against
every index's point-in-time membership, and only the three Aug 2013 Nifty 500
gaps above overlap (DYNAMATECH twice, ZODIACLOTH). All three end before
30 Aug 2013, the month's last session, so no month-end close is missing.
Corrected 7 Dec 2026 (S290): ZODIACLOTH's 30 Aug 2013 was missing, a 1-session gap the 5-session rule
did not look at. Of the 19 stock-days a Nifty index member had no close on a month-end signal day, the
S276 fill (section 6, "Short gaps") gives 10 a close (the five of 28 Mar 2025, ZODIACLOTH 30 Nov 2011,
30 Aug and 31 Oct 2013, FMGOETZE 30 Sep 2013, AUTOAXLES 30 Aug 2011). The other 9 stay empty by rule:
six BSE did not trade either (ZODIACLOTH 26 Feb 2010, FRETAIL 30 Sep 2022, JPASSOCIAT 30 Aug 2024,
RELINFRA 31 Dec 2025 and 30 Jan 2026, EMBDL 30 Apr 2026), DYNAMATECH 31 Jul 2013 was partly traded on
BSE, and DYNAMATECH 30 Sep 2013 and ZODIACLOTH 31 Dec 2013 fail the 2% junction. The ranking reads a
member's last close up to 5 sessions back (`calendar_momentum.anchor_frame`), so each of the 9 is scored
on its last trade.

**The 26 Oct 2023 - 17 Apr 2026 gap (GOODYEAR, NOVARTIND, KENNAMET, KIRLFER,
GRAUWEIL; FORCEMOT to 14 Feb 2024).** NSE withdrew dealings in securities
under "Permitted to Trade" with effect from 26 Oct 2023 (circular
NSE/CML/58560 of 25 Sep 2023, cited in the NSE Indices press release of
17 Oct 2023, `nse_index_rebuild/announcements/txt/ind_prs17102023.txt`). NSE
Indices excluded FORCEMOT, GOODYEAR and GRAUWEIL from Total Market and
Microcap 250, and KIRLFER from Nifty 500, Smallcap 250, MidSmallcap 400 and
Total Market, effective that day. NSE's three bhavcopy formats have no row for
them in between (checked 2 Jan 2024); BSE traded them throughout (Goodyear
12,215 shares in 930 trades on 2 Jan 2024). So: not a download defect, not a
halt of the company. Force Motors was in Total Market and Microcap 250 (not
Nifty 500 until 30 Sep 2025; Kirloskar Ferrous was the Nifty 500 member). Not
read until 7 Nov 2026: the circular itself and FORCEMOT's return. The circular
(NSE/CML/58560, 25 Sep 2023) lists ten securities withdrawn "w.e.f. October 26,
2023", these six among them. FORCEMOT came back by NSE/CML/60618 of 12 Feb 2024
("Listing of Equity Shares of Force Motors Limited (New Listing)", effective
14 Feb 2024, attached to the company's BSE filing of 13 Feb 2024), the date in
NSE's files. **The other five's return is now found too** (read 10 Nov 2026):
NSE/CML/73797 of 17 April 2026, "Securities of the Companies permitted to
trade and admitted to dealings on the Exchange", notifies "the list of
securities further admitted to dealings on the National Stock Exchange
(Capital Market segment) **with effect from April 20, 2026**" and states
"This circular shall be effective from April 20, 2026". Its annexure of 106
securities carries all five at their own serial numbers: 19 KIRLFER
(INE884B01025, 164,855,383 shares), 28 GRAUWEIL (INE266D01021), 64 KENNAMET
(INE717A01029), 73 GOODYEAR (INE533A01012) and 74 NOVARTIND (INE234A01025),
all in the EQ series. That is NSE's own document and it matches the 20 Apr
2026 resumption in NSE's price files exactly, so the 614-session gap in each
is explained end to end by the exchange's own notices rather than inferred.
Goodyear's governance report for 31 Mar 2026, which gives its NSE symbol as
"NOTLISTED", is consistent: the readmission came three weeks later.

Mid-2013 has 77 one-month NSE-only gaps (MAITHANALL, IOLCP, SAKSOFT, NEXTMEDIA
...): NSE's own bhavcopy for 20 Aug 2013 has no row for them in any series, so
our series filter is not the cause; the reason is not established.

### Filling NSE-only gaps from BSE (owner, 7 Oct 2026: "fill NSE-only gaps from BSE: yes", S38)

`src/loaders/bse_fill.py`, run by `scripts/build_nse_long_prices.py` on NSE's
raw closes before any adjustment (section 2a). For each stretch of 1+ sessions (5+ until 7 Dec 2026, S276)
between two NSE closes of one NSE symbol (a rename seam is two symbols, not a gap):

1. **Same company.** The BSE code with NSE's ISIN for the symbol: near the gap
   first, else from another period (NSE's ISINs are on file for 2011 - 2021 and
   today; BSE's file carries ISINs from July 2024). Only when no ISIN finds a code,
   the gap audit's price match (8 sessions before the gap, 2%). Refused: an
   ambiguous price match, an ISIN that maps to two codes, and a code whose ISIN
   names another issuer (first 9 characters) than any ISIN NSE ever gave the symbol.
2. **Not a suspension.** BSE traded the stock (shares > 0) on at least half the
   gap's sessions that have a BSE file; else refused as a suspension (10% or less)
   or partly traded. Only sessions BSE traded are filled; the rest stay empty.
3. **Junctions.** BSE's close against NSE's on the 3 nearest common days (within
   10 sessions) at each end: median difference over 2% refuses the gap.
4. **NSE's own days are never touched** (an assertion, and a test). Traded value is
   not filled: it is NSE's turnover.

Every filled cell is in `bse_fill_cells.csv` (symbol, date, BSE code, raw BSE
close, shares) and every gap's verdict in `bse_fill_gaps.csv` (both in the build
output and the audit zip); counts in `nse_long_report.json` under `bse_fill`.
`scripts/verify_bse_fill.py` compares the filled days with the references.

Result, local rebuild of 7 Oct 2026 (raw pack of 7 Oct, NSE's yearly action list,
BSE 2008 - 1 Oct 2026; the emulation matches the published file on 99.8% of
cells, the rest are ALLCARGO, HCG and TEXRAIL, whose actions come from the daily
Bc files it lacks): **411 gaps looked at, 24 filled (20 stocks, 3,443 cells),
387 refused**: 150 no BSE trading either, 82 junction over 2%, 58 no NSE close to
match, 37 partly traded, 24 no BSE price match, 18 ISIN mismatch, 9 no common
day at a junction, 9 ambiguous. Filled: GOODYEAR, NOVARTIND, KENNAMET, KIRLFER,
GRAUWEIL (614 sessions each, 26 Oct 2023 - 17 Apr 2026), FORCEMOT (76, to 14 Feb
2024), BESTAGRO (175, Jul 2023 - Apr 2024), KOUTONS (40, 2012), MAITHANALL,
PANAMAPET, SOMANYCERA and nine more of 4 - 12 sessions. The fill changed no
close on a day NSE has (built with and without it: 0 cells differ; the GRAUWEIL
correction below is in both).
Against the references: Tijori (verified) 2,738 filled cells, all within 2%
(median difference 0); Screener 732, all within 2%; Yahoo 439, 16% (flat on those
days, section 5); eod2 and SS have none (NSE-only sources). 2,906 of the 2,948
cells some reference covers (98.6%) are within 2% of at least one; the other 42
are cells only Yahoo covers, flat. 495 cells no reference covers (GRAUWEIL 458,
KOUTONS 32, ITDCEM 5). Tijori and Screener agreeing to the paisa means they took
BSE's price too on days NSE did not trade: they confirm the right BSE security
and day, not BSE's price independently.

**The 3 Oct gap audit's "147 NSE-only gaps" overstated it.** Its price-only match
picked another company's BSE code for 47 of them (MBAPL matched eleven different
codes; BHARATRAS 2008 matched Indian Card Clothing; E2E 2020 matched three codes
though E2E was not on BSE then). With the code found by ISIN, of the 147: 24
filled, 71 junction over 2% (thin stocks whose two exchanges sat apart, mostly
2008 - 2014), 17 ISIN mismatch, 14 no BSE trading, 11 partly traded, 5 ambiguous,
5 no common day. Since 7 Oct the audit uses the same mapping
(`bse_fill.map_code`); on the long file of 7 Oct it finds 97 NSE-only gaps (35 stocks)
where the price-only match found 123 (47), 44 of those 123 on another code
(`reports/followups_s52_s53_2026-10-07.md`).

**GRAUWEIL's 1:1 bonus (record date 10 Apr 2024) fell inside the gap**, so no NSE
list carries it: the filled series fell 49.7% that day, and before the fill the
gap hid it as a 41% loss. A `notes.json` correction (x0.5 before 10 Apr 2024)
with its evidence (BSE bhavcopy, the company's notice as quoted, Screener and
Tijori both applying it). Any action of a filled stock inside a gap needs the same
check, since NSE's lists do not carry it. Checked by hand on 7 Oct for the 24
filled gaps (every day move over 15%): none other is an action; the rest are up
to 20%, BSE circuit days on large volume (KIRLFER 17 May 2024, NOVARTIND 20 Feb
2026, BESTAGRO 1 - 2 Apr 2024). The big-move audit sees the filled days from the
next build on.

### Short gaps, and a reference that carries its close forward (S276, 7 Dec 2026)

Owner, 7 Dec 2026: "We should and we must fill all those holes, Now". `bse_fill.MIN_GAP` went from 5 sessions to
1, so a gap of 1 to 4 sessions is filled by the same four rules as a long one. `audit_gaps_against_bse.py` keeps 5:
it looks for suspensions, and a short gap is filled or refused by the build. Measured locally on the published
long file of 6 Dec, its raw pack and BSE 2008 - 4 Dec 2026:

- **1,277 cells added** (234 stocks): 1,270 from BSE, 5 from the full bhavcopy (section 5, S276), 2 unmapped. **0 cells
  changed, 0 lost.** By year: 2008 - 2014 hold 1,221 (2013: 389); 2015 onwards 56. The most on one day: 18 May 2009 (67),
  the election-result day the market stopped at its upper circuit within a minute, so many stocks printed on one
  exchange only; then four Saturday special sessions of 2012 (7 Jan, 3 Mar, 28 Apr, 8 Sep).
- **No hidden action.** Every move over 15% into or out of a new cell, 12 in all, was read: eleven are 18 May 2009
  (+15% to +20% in, the circuit day; partly back the next session) and one JBMA 3 Jan 2012 (+16% out, +11% across the
  old gap). None is a split, bonus or consolidation.
- **Gaps refused** (all lengths): 3,060 no BSE trading either, 1,838 junction over 2%, 950 no NSE close to match, 347 ISIN
  mismatch, 287 ambiguous BSE match, 286 no BSE price match, 59 partly traded, 27 no BSE file, 22 no common day; 1,134
  filled. A refused gap stays empty.
- **Backtest from 2010** (Nifty 500 and Nifty 50, the live rule, replayed on the old and the new file): 0 of 203 months
  differ, trades and returns identical. The new cells are stocks outside those universes on those days, or days the
  rank does not read.
- **The long-price audit**: breaks unchanged against every reference; Yahoo within 2% 0.8943 to 0.8942 (limit 0.8938).

**Yahoo carries NSE's last close forward on a day NSE did not trade the stock.** The first verify run read 309
outliers (share within 2% 0.924, limit 0.9858). 230 of the 244 cells only Yahoo disagreed on were Yahoo printing
exactly its own previous close while BSE's price, ours, moved more than 2%: Yahoo had no trade that day and repeated
the last one. `verify_bse_fill.py` now drops such a reference reading (it is not a check of the day) and counts it as
`carried_forward` in `bse_fill_verify.json`. Under that rule: the old fill 26 outliers and 0.9911 (was 42 and
0.9858; GRAUWEIL 17 of the 26); the new fill **71 outliers and 0.9813**. The 45 new: 44 checked by Yahoo alone,
2008 - 2014, none by Tijori (the 378 new cells Tijori covers all agree), and SMSPHARMA 4 Oct 2013 by Screener (a
9-share BSE trade at 174.85 between NSE's 168.45 and 165.05). `audit_limits.py` holds 0.9813 and 71, decided by
rule, owner to confirm.

Not checked: the limits on a CI build (the first manual build after the merge, before Sat 12 Dec, TODO S276); the
parity of the frozen months on the two-year fill (the backfill workflow's parity step gates the publish); whether a
2008 - 2014 BSE close in a 1-session gap is the day's last trade or a thin print (BSE's file gives no trade count before
2016).

### Unfilled gaps where NSE's action records may be silent (S293 (c), counted 11 Dec 2026)

CRSP sets adjusted prices to missing across a trading gap "where possible split events are not known" (S289 item
40); we keep them, adjusted only by recorded actions. Our records are NSE's daily corporate-action files (every
session from 2020, 155 of 245 in 2019, 108 of 252 in 2010, 0 to 4 days a year 2011 - 2018) and NSE's yearly list
(2008 to 9 Oct 2026). Counted on `bse_fill_gaps.csv` of the 7 Dec release against the long file to 10 Dec 2026:

- **5+ sessions:** 492 gaps stay unfilled (115 stocks, 9,627 sessions). **256** lie partly outside the daily files
  with no row in the yearly list either, so no record speaks for them (start year: 2013 107, 2017 26, 2018 27, the
  rest 2008 - 2019 and one in 2022). Three were Nifty 500 members then, the Aug 2013 DYNAMATECH and ZODIACLOTH gaps
  above (junction +8.2%, -16.7%, +6.2%). Five junctions move beyond 21%, none a member then: RASOYPR Aug - Nov 2017
  (-33%, -50%), BODALCHEM Mar 2013 (-26%), REIAGROLTD Sep 2017 (-25%), JMTAUTOLTD Apr 2009 (+46%).
- **1+ sessions:** 6,876 unfilled; 3,800 with no record speaking, 55 of them index members then; 176 junctions of 10% or
  more (4 members), the same 5 beyond 21%.
- A silent record is weak evidence: 27 of the 492 have an NSE action row inside, 15 of them while BSE did not trade.

Kept: none of the four member gaps that move 10% or more reads as an action on BSE's bhavcopy, and NSE's yearly list
holds other rows for both stocks in those years (AGMs, dividends) but no bonus or split. DYNAMATECH 13 to 28 Aug 2013,
-16.7%, also a 1:5 bonus's ratio: BSE traded 8 of the 9 sessions and drifts with no one-day step (505242: 599 on
14 Aug, 540.10 on 19 Aug, 580 on 21 Aug, 519 on 28 Aug). JKIL 7 to 11 Aug 2017, -20.0%: neither exchange dealt on
8 - 10 Aug, and BSE's fall went on the next session (532940: 226.95 on 11 Aug, 186.25 on 14 Aug on 11,768 trades).
DYNAMATECH 25 to 29 Jul 2013 (-10.7%) and 31 Oct to 5 Nov 2013 (+12.7%) match no split or bonus ratio, and BSE moved
the same way (647 to 586 on 26 Jul; 505 to 580 by 6 Nov).
Not checked: whether the five large moves are actions; R2's copy; the raw pack.

## 7. How to answer "is this data right?"

1. Find the row in the long file and the raw pack (`nse_raw_pack.parquet` on
   `data-latest`): raw close, previous close, series, volume. A move equal to
   close / previous close is NSE's own.
2. Check the reference vote (`levels.csv`, `big_moves.csv`) and BSE.
3. Check for an action that day (the NSE lists, `corporate_actions_log.json`,
   a web search) and for a rename (`isin_history.csv`).
4. Decide: a source being stale (section 5), a rule to fix, or a `notes.json`
   correction with evidence.
5. Rebuild the long file (workflow `nse_long_prices.yml`, about 37 minutes,
   after merging) and run the audits again; do not report it fixed before.
6. Record it: TODO (S-number), `PRICE_PIPELINE.md`, and this file if the finding
   is a pattern.

## 8. Index membership against NSE's own published lists

`scripts/check_nifty500_against_wayback.py` compares our Nifty 500 timeline
(`data/membership_history.json`) with NSE's published constituent CSV as the
Wayback Machine crawled it: 18 files, 2006 - 2026, from three addresses (listed in
the script). They are primary NSE files, independent of the press releases our
timeline was rebuilt from; `nse_index_rebuild/wayback_check.py` had used Wayback
for the other five index lists (Nifty 50, Next 50, Midcap 150, Smallcap 250,
Microcap 250), not for these. A copy of a file can be gzip-compressed; a DUMMY row
is dropped.

Result of 3 Oct 2026: 16 of the 17 snapshots that fall inside our history (it
starts 2009-12-31) agree on all 500 - 501 names; the 2006 file predates it.
- **2022-05-04**: AARTIIND in the list, GMRAIRPORT in ours. The change is
  effective that day in our timeline and the crawl of that day still shows the
  earlier list; the October 2022 snapshot agrees with us. A boundary-day artefact.
- **2010-01-02**: four names. ASIANHOTEL and KBL are the same companies as our
  ASIANHOTNR and KIRLOSBROS (renames the maps lack; the gap audit shows both
  stop under the old ticker on 23 Feb and 8 Mar 2010); PROVOGUE is the file's
  spelling of our PROVOGE. **ZANDUREALT (Zandu Pharmaceutical Works) is in NSE's
  list where we have 3IINFOTECH (S41, closed 7 Oct 2026).** It affects January and
  February 2010 only (our next change is 24 Feb). It does reach the first backtest month (the Jan 2010
  rebalance ranks on the 31 Dec 2009 list) but changes nothing: Zandu was -14% over 2009 against +87% to
  +473% for the 20 bought, and 3IINFOTECH was never bought (`docs/archive/TODO_DONE.md`, S41). The two
  renames are not in `symbol_changes` (checked 7 Dec 2026) and need not be: both stocks are priced under
  their current tickers on every month-end.

A snapshot's date is the crawl's, not the day a list took effect, so a change
effective on the crawl date can show either way. The other indices have no such
independent file in the rebuild beyond the five above; the two ways to check them
are `nse_index_rebuild/wayback_check.py` and NSE's `IndexInclExcl.xls`.

## 9. Tooling traps met while doing this

- A PR event can name an **earlier** commit's head SHA: check the PR's head and
  the check runs' commit before saying CI is green or merging.
- After a squash merge the old branch has diverged: restart it from `main` and
  push with `--force-with-lease` (it holds only merged history).
- `df.isin` is a DataFrame method: a column called `isin` needs `df["isin"]`.
- BSE and NSE files need a browser User-Agent; BSE also needs the BhavCopy page
  as Referer. An HTML answer means "no file", not an error. Fetchers and checks
  send them (owner, 2 Dec 2026, S264 X00-001: "We must use all the tricks including
  disguise, User Agents etc"); the data-check skill says the same. Every fetcher
  takes them from `src/core/http_headers.py` (one browser User-Agent, one set per
  source family). SS is sent our name. Our own site's two checks send one Chrome 136
  User-Agent of their own (`scripts/_streamlit_nav.py` `QA_USER_AGENT`), not our name.
  Going beyond headers (another network, a CAPTCHA service) is the owner's choice.
- From 3 Dec 2026 16:54 UTC, www.nseindia.in and .com answered 403 to GitHub's runners, on
  pages and API alike (FII/DII, results calendar; S268). It was not #764's User-Agent: the same
  job sent the old one and was refused the same way (run 47183364608). nsearchives was not
  affected. Our Claude sandbox was refused too that day, so it cannot tell the two apart.
- The pack and the long file are not in the repo: `data-latest` release.
- Pandas in this repo is the 3.x line: string columns are not `object`. And
  `concat` with an empty frame makes float columns `object`, after which
  `to_csv(float_format=...)` skips them (S28: 19384.30 written as 19384.3).
  The laptop's pandas 2.3 hides both: test with the version in `requirements.txt`.
- In pandas 3, `idxmax` / `idxmin` **raise** on an all-NA column (pandas 2
  warned and gave NaN). Two price series that share no day (a new listing, a
  stock one source stopped on) give exactly that column; it took the site down
  on 14-15 Oct 2026 (S80). Take them over the columns with a value
  (`dev[dev.columns[dev.notna().any()]].idxmax()`), as `level_drift` now does.
- A corporate action can reach the build twice, once at its date with day and
  month swapped (a Bc row read day first). `repair_swapped_dates` only catches a
  swap far from the file's day; `drop_swapped_twins` lets the yearly list's date
  win. Check a new step against NSE's list before trusting it (ALLCARGO, HCG).
- A local `data_cache/mcap_nse.parquet` is judged fresh by when it was fetched
  (`LastUpdated`, 22 hours), not by the trade date it holds, so a machine that
  fetched on a holiday can show "Market caps are to" the previous session for
  up to a day (seen 26 Nov 2026: 23 Nov locally, 25 Nov live). The site was
  affected too, which this note used to deny (S302, 11 Dec 2026): the live app
  keeps its own `/tmp/data_cache/mcap_nse.parquet`, it survives the app's
  restarts, and it read 9 Dec's caps (`mcap_path` pr_disk_cache) beside a pack
  of 10 Dec's, so the ribbon said "Late: Market caps · 9 Dec". Since S302 a
  newer `AsOf` in the committed snapshot (the pack's copy) sets the cache aside.
  The daily sync fetches with `force_refresh=True` and precompute runs after it
  in the same job, so they were not affected. Move or delete the local file
  before a local number audit.
- **Production can reach NSE's PR archive** (S303 F6, 11 Dec 2026). After S302
  the live start-up facts read `mcap_path` pr_live_zip, `mcap_as_of` 2026-12-10
  (01:20 UTC): the app itself fetched `archives.nseindia.com/archives/equities/
  bhavcopy/pr/PR101226.zip`. Code and docs said production cannot reach NSE
  (`extra_universe_loader.list_market_caps`, corrected). One reading: whether it
  always can, and whether NSE's other hosts answer it, is not known; the loader
  stops at the first refusal (`_NSEBlocked`) and falls back to the snapshot.
- **The pack lags the commit by minutes** (S303 F2, 11 Dec 2026). A data commit
  reaches the app before `app_pack.yml` publishes the pack built from it, and
  `app_pack.resolve` serves whichever pack is held, which the app re-checks
  every 15 minutes. A cache filled in between kept the old pack's files after
  the new pack came: an hour for most loaders, a day for the sector labels.
  Since S303 a replaced pack drops both caches on the next run (the R2 price pointer too); Production
  QA reports, without failing, a market-cap date behind a commit under an hour
  old. The same class in jobs: X00-014 (`APP_PACK_OFF`).


### Eight small caps whose Screener closes stop on 29 Sep 2026 (S81, explained 7 Nov 2026)

BHARATRAS, INDIANHUME, KCP, LANDMARK, RAMKY, SAGCEM, SAKSOFT and SHK left the Nano Cap
list at its 30 Sep 2026 rebuild (`data/nanocap_membership.json`), and the nightly
Screener sync fetches current members only, so their Screener closes end on 29 Sep.
RAMKY rejoined on 30 Oct and its closes resumed. Not a download fault. No record is
affected: Nano Cap's record starts in October 2026, and none has been a Total Market
member since 2022-2025. A stock that leaves and rejoins gets its whole history back
from Screener on rejoining (RAMKY: 744 closes from 2016).


### Three renames refused for a jump that was a 1:10 consolidation (S25, solved 8 Nov 2026)

NANDAN -> NDL (+976%), SIGNET -> SIGIND (+688%) and SEINVEST -> PAISALO (+854%) were
refused by the rename continuity check. NSE's raw files (R2, read by
`scripts/investigate_raw.py` on GitHub) show each was an ISIN change with a 1:10
consolidation, two weeks or more between the old symbol's last session and the new
one's first. NSE's own prev_close on the new symbol's first session states the
consolidated base: NANDAN 2.30 -> NANDANEXIM prev 23.00 (23 Mar 2012, NSE's Bc file
'CONSOLIDATION RE1 TO RS10' with an unparsed ex-date); SEINVEST 10.10 -> SEINV prev
101.00 (17 Oct 2011); SIGNET 6.50 -> SIGIND prev 65.00 (29 Aug 2018). The later symbol
changes the to-do named (SEINV -> PAISALO 2018, NANDANEXIM -> NDL 2013) are
continuous. Fixed in `data/nse_prices/notes.json`: a rename and a x10 correction before
the join for each. A general rule (use the new symbol's first prev_close at a join)
would need prev_close in the join; not done.


### A rights issue priced on a wrong face value (S108, fixed by rule 8 Nov 2026)

The 7 Nov rebuild's audit found INFIBEAM (and CCAVENUE, the same series under the
list's later symbol) stepping -15.7% on 26 Jun 2025 where MarketLens and SS step -7.6%.
NSE's raw rows: 21.20 -> 17.49; the action "Rights 67:267 @ Premium Rs 9/-". NSE's
yearly list gives that one row face value Rs 10; all its other rows since the 2017 split
(Rs 10 -> Re 1) say 1.0. The issue price is face value + premium, so the pipeline read
Rs 19 (x0.979) where the issue was at Rs 10 (x0.894) -- Rs 10 per share, Re 1 face +
Rs 9 premium, as the company's terms were reported (Entrepreneur India, Angel One,
YourStory). A notes.json correction would not do: `uncovered()` skips a correction
when a factor is already applied that day. The rule (`nse_adjusted._settled_face_value`):
a face value changes only through a split or consolidation, so a rights row that
contradicts the stock's latest earlier row, with neither between, takes the earlier
value. `scripts/rights_face_values.py` lists every rights row the rule changes.

The two-year NSE closes (`src/loaders/nse_prices.py`) still applied 0.979, and dropped the 0.8933 correction for the
reason above. Since 24 Dec 2026 (S310 F21) a correction steps aside only when the factor applied within 3 days (or
their product) matches it (|log| < 0.02); otherwise it replaces them. CCAVENUE's closes before 26 Jun 2025 move
x0.912 on that basis; in the long file ABIRLANUVO's before 20 Jan 2016 move x1.092 (applied 0.4271, the whole ex-day
fall; corrected 0.4662, Screener's factor). No ranking window reaches either date; the default backtest is unchanged.


### FII flows: NSDL's FPI daily record (S106, 7 Nov 2026)

Source of record for foreign portfolio flows: NSDL's FPI daily trends
(fpi.nsdl.co.in/web/Reports/Archive.aspx), custodians' reports, a reporting date
covering the previous trading day. NSE and MSEI publish only the latest provisional
day. NSDL refuses this Claude session's connections but answers GitHub's runners;
`scripts/nsdl_fpi.py` runs there (`.github/workflows/nsdl_fpi.yml`) and writes
`data/nsdl_fpi_daily.csv` (equity: stock exchange purchases, sales, net; primary
market net; equity net in Rs crore and US$ million). Backfilled 1 Jan 2016 - 6 Nov
2026, 2,622 reporting days. Checked against an independent source: calendar 2024
sums to Rs 427 Cr and 2023 to Rs 1,71,107 Cr; BDO India (January 2025, citing NSDL)
reports Rs 427 Cr and Rs 1.71 lakh Cr. NSE's provisional figure for a day and
NSDL's for the next reporting date are different measures and are not compared.
The night catch-up's dispatch and a pull request's smoke test ask NSDL again only
from the month of the file's last date; the whole history only when a person gives
the dispatch's `since` (10 Dec 2026: the catch-up's run 48601598341 asked for all
132 months from Jan 2016, and NSDL refused every one: 127 resets, 5 time-outs). A
reset or time-out is asked again twice, 15 s and 45 s later; a finished month that
still fails writes nothing, as before, and the months after it are not asked for.

**November 2026 is a real record, not a fault (checked 7 Dec 2026).** Equity net Rs 1,56,489 Cr, 2.4 times the previous largest month (Dec 2023, Rs 66,135 Cr), and the file's source column changes from `archive` to `latest` on 6 Nov. Reports from early December, citing NSDL, give the same: Nation Press, "FPIs turn net buyers for FY27 after record Rs 1.56 lakh crore Nov"; MENAFN, Rs 10,146 Cr on 1 Dec (ours: 10,146.09). Those reports quote NSDL, so this checks our collection, not NSDL. Not checked: NSDL's own table from this machine (it refuses this session).

- **1 Dec 2026, S261: a stock that left only the Nano list had no prices.** `sync_former_member_prices.py` took leavers from the 750's and the Nifty 1000's histories, never Nano Cap's, so a past month's replay could not buy a stock that was eligible then (STLNETWORK in October, PASHUPATI in November). Found by bisecting the October drift; PASHUPATI's November fall checked on NSE's raw closes and the 3:2 bonus of 13 Nov. Fixed by rule (`nano_former`), not by price.
