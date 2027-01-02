# Data correctness: how we check it, with what, and what is decided

Read this before any work on prices, corporate actions, index membership or
classification, and before telling the owner a data point is right or wrong.
It is the map; the detail is in `docs/PRICE_PIPELINE.md` (rules and audits),
`docs/DATA_CATALOGUE.md` (every dataset), `docs/MEMBERSHIP_FROM_NOTICES.md`
(membership), `docs/DATA_FINDINGS.md` (every explained finding in full: search it,
do not read it whole) and `docs/TODO.md` (what is open, S-numbers).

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
| eod2, source B (verified series), SS | Level check and votes; SS has daily OHLCV since 2018, fetched on Fridays, 1,400 stocks a run: the stocks the site ranks every Friday, the rest by turns (S279) | Source B only where its level matches NSE MarketLens; it carries BSE's close for 1 stock in 6 and does not adjust demergers (S321) | R2 `reference/*`, `prices/ss` |
| Screener (`prices/screener/max_history`) | The live system's own source; point-by-point audit | Weekly before the latest year, so it cannot confirm a daily move | R2 / release |
| TejHQ, NSE MarketLens | Can show a move is **fake**; never confirm one | TejHQ adjusts only within an ISIN; MarketLens leaves some old splits raw | R2 `reference/*` |
| Economic Times company tables (S331, F83) | **Rights, bonuses, splits and dividends back to the 1970s, many delisted companies included:** the fullest free list found for years before 2008 | Before 2002 its dates are not ex-dates: a payout went ex 0 to 13 days later, and before mid-2000 only the announcement is dated. Some rows were announced and never made. It names no price for some rights | One company at a time, by hand: `economictimes.indiatimes.com/<company>/infocompany{rights,bonus,splits,dividends}/companyid-<N>.cms`. **Its terms of use forbid automated downloading and keeping a database of its pages** (read 26 Dec 2026, after 553 companies had been read by script). The owner, told of this, decided the same day to finish the rest and to keep a private copy, on his responsibility. No copy in this public repository |
| BSE's scanned annual reports, 1998 on (S331, F85) | **Book closures, record dates, dividend rates, schemes, listing** for old and delisted companies, printed by the company | Scanned text: read the page when a digit matters. File names use BSE's name of the company | `bseindia.com/HIS_ANN_RPT/HISTANNR/<year>/<NAME>-<code>-MARCH-<year>.PDF`; not listed now: `HISTANNR_NA_BSE/<year>/<code>03<yy>.PDF` |
| **BSE's API** (S331, S335, 27 Dec 2026) | **Every company, those gone included:** daily open to close since 1991, volume, trades and value since 1996, delivery; dividends with book closures from 1998; links to its annual reports, many from 1997 | Prices are as traded, not adjusted. Volume is 0 before 1996. A company still listed shows only its last five actions; the market-wide list starts in 2001 | `scripts/bse_api.py`. Refused without `Origin`, `Referer`, `Sec-Fetch-Site: same-site` and a current browser version |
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

`nse_long_prices.yml` runs them after a Saturday build and publishes `long_price_audit_latest.zip` on the release. Their limits are in
`scripts/audit_limits.py`; a check that compared nothing reports that, not "clean".

| Script | Answers | Output |
|---|---|---|
| `scripts/audit_long_prices.py` | Same level as each reference? Which side moved at a break? Is each move beyond 21% confirmed, fake, disputed or unverified? | `levels.csv`, `breaks.csv`, `big_moves.csv` |
| `scripts/audit_against_screener.py` | Screener point by point; lasting steps voted on by the other references. Also run on the live store since 1 Jan 2026: a step where ours moved fails, where Screener moved warns (S310 F28; explained ones in `SCREENER_LIVE_STEPS`) | `screener_*.csv`, `screener_live_*` |
| `scripts/audit_raw_bars.py` | NSE's raw rows: bar arithmetic, large dividends, ISIN lineage, calendar | `bar_integrity_exceptions.csv`, `large_dividends.csv`, `isin_lineage.csv`, `calendar_sync.csv` |
| `scripts/audit_gaps_against_bse.py` | Each stretch of 5+ sessions with no price: NSE-only, a real suspension, or not checked | `bse_gap_verify.csv` |
| `scripts/verify_bse_fill.py` | Which gaps BSE filled, and do the filled days agree with the references | `bse_fill_gaps.csv`, `bse_fill_cells.csv`, `bse_fill_verify.json` |
| `scripts/check_long_against_screener.py` | Every build: a one-day move of 50%+ in the long file or the live Screener store and not in the other, over 60 sessions | the job's log |

A build takes about 2.5 minutes; `full=yes` reads every day from R2 again. BSE by hand (about 20 minutes, 1 GB in `data_cache/`):

```
python scripts/bse_bhavcopy.py --mode download --out data_cache/bse_raw --calendar nse_long_close.parquet
python scripts/bse_bhavcopy.py --mode build --raw data_cache/bse_raw --out data_cache/bse_daily.parquet
python scripts/audit_gaps_against_bse.py --long nse_long_close.parquet --pack nse_raw_pack.parquet \
    --bse data_cache/bse_daily.parquet --out audit/
```

## 4. Decisions in force

Each rule in short. The seven longest have their measurements and owner quotes in `docs/DATA_FINDINGS.md`, "Decisions in force".

| Decision | Where |
|---|---|
| **A year is the last 365 days, rolling: never a calendar or financial year, never 252 rows** (owner, 24 Nov and 4 Dec 2026). The window opens on the last session on or before the same date a year back, everywhere: 52-week high and low, the within-20%-of-high filter, Backtest, breadth. The record uses it from the 30 Nov 2026 signal (`high_rule_from`); earlier frozen months keep 252 rows. Annualising (Sharpe, volatility, Sortino) stays x252. A test fails on any 252-row window in `src` | `calendar_momentum.year_window_start`, `backtester._rolling_high_at`, `breadth._rolling_extremes`, `tests/test_calendar_52w_high.py` |
| **Every return window opens on the last session on or before the same date back** (S211; owner, 23 Nov 2026). The record uses it from the 30 Dec 2026 signal, the January 2027 book (`window_rule_from`); frozen months replay on the old start | `calendar_momentum.calendar_start_positions`, `period_sharpe_at(legacy_start=)`, `backtester.run_backtest(window_rule_from=)`, `tests/test_window_rule_from.py` |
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
| NSE's four-level classification for stocks outside NSE's index lists comes from Screener.in's company page; NSE's own lists win where they name a sector. Shown only at 90% coverage of a system. Since December 2026 the macro and sector are read from the Broad Industry link's market page (S283). Not checked: the Industry and Basic industry levels have no second source | `scripts/nse_classification.py --validate`, `nse_classification.MIN_COVERAGE` |
| Screener's weekly stretch is filled with NSE's daily closes **by ratio** (owner, 7 Oct 2026, S23): each Screener close kept, the sessions between two of them on NSE's moves from the earlier one; an interval where NSE's move differs from Screener's by more than 2% stays weekly. The 750 first; Nano Cap (now "> ₹2,000 Cr") and Combined too since 13 Oct 2026 with `reference/weekly_fill_nano.parquet` (S57, `PRICE_PIPELINE.md`). Sessions are added only when NSE covers 95% of the sparse stocks (`WEEKLY_FILL_MIN_COVERAGE`). Switch `UMIYA_SCREENER_WEEKLY_FILL` | `price_source.fill_weekly_from_nse`, `PRICE_PIPELINE.md` |
| Frozen track-record months are not rewritten after a restatement; a drift the owner accepts is listed with its stored value and accepted replay, and the parity gate passes only those (owner, 13 Oct 2026: Jan -0.21% and Feb +0.70% 2026 kept, replay +0.00% / +0.80% after S56) | `src/engine/parity_accepted_drift.json`, `parity_audit.compare_monthly_ledger(accepted=)` |
| A stock is measured against a 52-week high only once it has 126 sessions of prices (audit S3; owner reaffirmed 13 Oct 2026). Screener and backtester use the same rule, and so do Market's 52-week highs and lows since 11 Dec 2026 (they asked 151, three fifths of 252; S264 C04-028, decided by rule, owner to confirm). The breadth history's net new highs (`market_questions._hl_flags`: 20 closes, listed 330 days) still count otherwise (open: S264 C05-017) | `config.HIGH_52W_MIN_OBSERVATIONS`, read by `momentum`, `backtester._rolling_high_at` and `breadth.extremes_warmup` |
| Future sessions (Actions' "sessions away", the next check and fill dates) skip NSE's published holidays, not only weekends | `nse_calendar.sessions`, `actions_view.next_rebalance` |
| Sector leadership map: a sector's return is the equal-weighted mean of its stocks' adjusted price returns, not an NSE sector index; its windows are calendar months (1 or 3), last session on or before; breadth counts stocks with a close and an EMA (EMA needs 0.8 x span sessions) | `src/engine/sector_breadth.py` |
| Screener "Big movers" is a rank move of 150 places or more in a month (owner, 13 Oct 2026; 15 caught 630 of 750) | `ranking_view.BIG_MOVE_PLACES` |
| The Backtest / Track Record blend keeps its 8 steps over 2% (Oct 2024 - Jul 2025: 5 weeks where Screener's close is BSE's, 3 demergers priced by a different factor) as they are; not spread across the week (owner, 13 Oct 2026, S58) | `nse_prices.blend_screener`, TODO S58 |
| A demerger is **not** priced from the company's cost-of-acquisition split: that is a tax split by book value, not the market's (STLTECH 42% vs a 75% fall, ABFRL 76% vs 33%); the ex-date fall stays (13 Oct 2026) | TODO S58 |
| A demerger stays priced at the ex-date **close** over the last close, not the ex-date open (owner, 13 Oct 2026: the open was proposed and not adopted) | `nse_adjusted.action_factors` |
| A demerger whose price did **not** fall is priced by the new share's first close, C / (C + V) (S331; user, 26 Dec 2026: "With your recommendation"; live after the freeze). Days locked at the exchange's **lower** limit after a demerger are part of its fall, not a return (user, same day: "Yes"); runs up stay a return | `data/nse_prices/notes.json`, `nse_adjusted.locked_moves` |
| No month is frozen while the freeze's own replay disagrees with a frozen month the owner has not accepted; and the Screener night does not publish a store the three-source vote outvotes on more than 10 stocks over its 45 days (owner, 7 Nov 2026, S92, after October 2026 was struck on a store carrying BSE closes, S89; the 10 set by Claude, owner may change) | `parity_audit.freeze_refusal`, `reconcile.SCREENER_OUTVOTE_LIMIT`, `scripts/check_screener_outvotes.py` |
| Portfolio's "Since inception" headline compounds every frozen month, backfilled included, with no interval and no note (owner, 11 Nov 2026: "Keep as it is", S122); Portfolio shows no note that backfilled months are a reconstruction; the monthly table's Origin column marks each month (owner, 11 Nov 2026: "Remove the notes", after audit Q-H1) | `portfolio_view` `show_reconstruction_note=False`, `docs/archive/AUDIT_2026-11-11.md` |
| While NSE refuses GitHub's runners, a FII/DII day it does not serve is **lost, not fetched from another network** (owner, 6 Dec 2026: "C", S268). `data/fii_dii_flows.csv` keeps a hole for each refused day (NSE serves only the latest); `data/nse_dii.csv` fills its days from NSE's archive workbooks once they answer (it asks again for every missing session from 45 days before the month's first day). The Dashboard's card shows its own date. Another network (the owner's machine, a self-hosted runner) stays the owner's to start | `scripts/collect_fii_dii.py`, `scripts/collect_nse_dii.py`, TODO S268 |
| Breadth and participation history is counted over each date's members, leavers included, never today's members back in time; a signal is shown as tested only if it passes the rule fixed on 20 Nov 2026 (1 pt, the claimed direction, both halves), and a failed one stays on the page marked "Not confirmed" (owner approved mock-up v7, 20 Nov 2026, S150) | `src/engine/pit_breadth.py`, `src/engine/signal_tests.py`, `data/signal_tests.json` |
| **A night's index list that breaks NSE's size or sum rules is held back, not recorded** (S295, owner 24 Dec 2026; no bound on the number of names changed). Each index holds its fixed number, up to 2 more in a demerger; the four parts make the Nifty 500, it and the Microcap 250 the Total Market, which the Nifty 1000 holds but for a name it never held (NSE puts DHOOTTRANS in the Total Market alone from 31 Dec). The list before it stays in use, the change sits under `held_back`, and it is recorded only once a person names NSE's notice in `data/reference/membership_accepted.json` (not yet written: the first acceptance starts it) | `src/engine/index_rules.py` |
| **A big one-day step is matched against NSE's announced splits, bonuses and consolidations on that ex-date before the single-ratio table** (S310 L10). NSE's factor is taken out, not the observed step. A step NSE announced is flagged from 15%, not 35%, so a 1:2 or 1:3 bonus is covered (S311) | `src/engine/corporate_actions.py`, `scripts/check_corporate_actions.py` |
| **The Nifty 1000's and the Total Market's lists are NSE's files with NSE's due notices applied** (S309 L0, 23 Dec 2026; the 750 since S330). A notice counts when it takes effect by the next session; from a month's signal to its end, by the session after the 1st whose list the book is ranked on. The ledgers are `nifty1000_notices.json` and `total_market_notices.json` in `data/reference/nse/`. The Ultra Nano list and band apply the same notices; the sum rule compares every list with them applied | `src/engine/index_notices.py`, `scripts/update_membership_history.py` (`NOTICES`), `scripts/nifty1000_notices.py`, `scripts/total_market_notices.py` (`PARSER`), `scripts/parse_index_notices.py`, `scripts/check_index_anchor.py` |
| **The top of every page names the selected system's stocks the ranking cannot score** (S296; owner, 9 Dec 2026): an amber band from 10% of the system, a grey line under it, nothing when all are ranked. Too new means under 63 sessions of prices; a member with 63 or more and no close on the day is named with its last close (S309 F23, owner to confirm) | `src/ui/site_notice.py`, `components.render_header_kpi_bar` |

## 5. Findings already explained: do not investigate these again

**Index only. Full text, with the evidence: `docs/DATA_FINDINGS.md`.** Before calling a figure wrong, grep that file for
the ticker, the file name and the symptom (`grep -n "F27 \|PTCIL" docs/DATA_FINDINGS.md`), then read the rows it returns.

**A source looks wrong, stale or broken**
- F1 Screener refuses a fast walk (429) · F6 Yahoo flat or stale where ours moved · F30 eod2 / MarketLens do not apply rights
  issues · F31 Screener "ours moved" level shifts · F32 Yahoo values demergers differently
- F13, F14 closes and averages outside the day's range (T0 rows, lakh rounding) · F15 "fake" and "disputed" big moves ·
  F45 the nine moves with a human verdict · F46 a face-value cut flagged as a split
- F48 eight faults in NSE's all-indices archive (dates, units; P/E and P/B basis changes) · F100 its dividend yield counted anew on 31 Mar 2021, 9 and 27 Oct 2026 · F101 profit per share after new shares: over the quarter's average count, not its end · F117 a company that only changed its exchange or board is no new listing · F118 a company may count last year anew (merger, new standard): fifteen did, `results_restated.csv` · F102 a share's highest close has two values after a demerger (ITC, ABFRL, PTC); ours is the decided rule's · F103 momentum indices below their funds on 30 Dec 2026: members changed at that close · F106 loans on a company page include leases (PVR Inox: 6,020 of 6,779 Cr) · F107 NSE's list of filed results has the data file's hour, a session late in 10 of 27; the news's is in its announcements · F108 price corrections written as done and never live (all live since 2 Jan 2027) · F109 why they passed nine audit limits · F49 High Beta 50 at half its level, nine · F110 the smaller companies' October was recorded without STLNETWORK, which had no prices then (-5.72% for -6.72%) · F111 58 holidays counted as sessions in the closes at a price limit; the raw file's copies are now out of every reader · F112 dividends made from NSE's yield are too high, by 2.8 points a year for the Value 50: use its own level with dividends · F113 NSE's daily files have the 100 Low Volatility 30 4% too low from Oct 2016 to May 2017 · F116 NSE's list of shares lags new and bought-back shares by up to half a year and counts free shares of a part of the owners for all (UEL): a company's own filing counts where the two differ
  indices starting late · F50 Total Market closes on wrong dates (month-first dates)
- F54 a large dividend left in Screener, taken out of the long file (FMGOETZE) · F8 dividends filed as INTDIV / SPLDIV

**A price moves or is missing**
- F19 investment holding companies with no close on 30 Oct 2026 · F23 a long stretch with no rows (section 6) · F55 stocks that
  trade once a week · F56 the two-year closes end early · F62 five leavers missing on 28 Mar 2025, BZ days
- F29 KESORAMIND -95% (demerger) · F34 J&KBANK -18.1% (results) · F33 the middle source raw on rights ex-dates · F53 CCAVENUE
  +840% (consolidation with no ex-date)
- F27, F28 the weekly fill: days no reference matches, stocks refused (Screener's weekly close is BSE's)
- F60 a new listing's first sessions · F61 history that runs years before a listing · F12 former-member prices gone stale (BODALCHEM)

**Names, listings and counts**
- F16, F17, F18, F42 the Total Market's 750, 751, 752 or 754 names · F11 names leaving the former members' file · F51 stocks "missing"
  from a table (under 63 sessions) · F41 new listings never "near the 52W high" · F73 a large stock on the Ultra Nano list (APLLTD)
- F20 SUNDARMHLD is not RUBICON · F36 long-file columns under an old ticker · F57 Screener "twins" (HEG, ICICIPRULI) ·
  F58 SHUKRAPHAR / SHUKRAMED · F59 HEGRAPHITE · F9 one source for identity and actions
- F3 a REIT with no market cap, or one that never changes

**Two of our own figures disagree**
- F2 the side-by-side table by page · F4 two verdicts on the entry gates (owner: the 50D EMA
  needs 30 prints, the 52W high is the day close) · F22 45th here, 44th there (ACUTAAS) · F37 sector medians ·
  F38 52W high or 200-day EMA recomputed from raw closes
- F24 January 2026's Nifty 500 return · F35 history from 2010 against the live system · F43 October 2026, Backtest against the record ·
  F39 January and February drift after S56 · F21 former-member closes moved in a rebuild
- F47 past breadth looks stronger on today's members · F44 dividends of the book and the index · F26 momentum crash conditions
- F25 the benchmark is labelled `^CRSLDX` · F40 the old "no dividends" caption

**Jobs and logs**
- F5 fresh prices called stale (Muhurat Sunday) · F7 the long file held back (S225) · F10 a benchmark row written while NSE was open ·
  F52 "Precomputed ranking rejected" on every boot · F74 a week's volume on its last session after the monthly deep check ("Volume spike" 401 of 750)
  · F76 references unadjusted before mid-2006 · F77 two lines, EQ and BE, before 2002 · F78 Era Infra's 2008 split missing in the long file
  · F79 49 actions the published long file misses · F80 four large payouts in the ranking's prices · F81 three actions wrong before 2010 (Max, SSI, Vision) · F82 18 more before 2010, and four rights issues the long file misses · F83 53 more before 2010, 43 of them dividends, and five the long file misses · F84 before Jul 2001 an ex-date is a Wednesday, 22-28 days before the book closure; NSE's list answers from 1995 · F85 118 more before 2010, 24 misprinted closes, the two price files agree on 2008-2009 · F86 38 more before 2010, Sundaram-Clayton 2023, and a correction dropped under an old symbol · F87 8 more payouts of 1998-1999, from reports BSE files under later names · F88 KEC's payout of 1998; Dr Beck's of 1998 closed with a note · F89 NSE's list files DTIL's 2021 bonus under DVL; share counts confirm the other splits · F90 traps in the sources of share counts: short labels, shares for rupees, free float · F91 BSE's records against ours: three dividends missed, half the early trading was on BSE, BSE's own file of 1 Jan 1998 is wrong · F92 before 2010 BSE's close fills the days only BSE traded; takeovers keep their last price · F93 the live prices checked for 13 months: HEGAM, VEDL and TRIVENI are demergers valued two ways, EXPLEOSOL a fifth large payout · F94 the committed tables checked: all-time highs before 2016, actions missing from the stock page, results stuck on a consolidated table that stopped · F95 thin shares before 2010: the two exchanges differ by over 5% and it is the same share · F96 share counts, merger terms and exit prices from the companies' own reports · F97 BSE-listed shares NSE permits: on the Ultra Nano list from January 2027 · F98 all prices since 2010, hand corrections and volumes against BSE: four demerger factors, rights under 0.3, MBECL's return · F99 index entries and exits against outside copies: two dates before 2010 fixed, NSE's month-end files as a new check

**The record, the books and the January launch**
- F65, F66, F67 stored books: RATNAVEER / RPEL, the November replay, Combined's November · F68, F69, F70 rehearsal 1's differences ·
  F75 the pages' 200D EMA against the record's
- F71, F72 a restated close moving a December book, and the freeze gate · F63, F64 the Ultra Nano band in Screener's store

**Explained at more length** (same file, "Longer explanations"): eight small caps whose closes stop on 29 Sep 2026 (S81); three
renames refused for a 1:10 consolidation (S25); a rights issue on a wrong face value (S108: INFIBEAM, CCAVENUE, ABIRLANUVO); NSDL's
FPI record and November 2026's size (S106); a leaver of the Nano list with no prices (S261).

### What moves the audit's narrow lines (S247, 1 Jan 2027)

- **Days within 2% of SS (limit 97.63%).** Since 1 January 2027 the weekly check reads SS's own store, which a job renews every Friday, and no longer a copy of 1 October 2026 (S247). Against the copy, every split, demerger or large dividend after that day cost up to 0.1 points at once without a fault in our file: 98.06% on 7 October, 97.92% on 31 December. The store gives 98.13% on the same file, over the last 1,000 sessions of 1,306 shares instead of 1,112. About 25 shares still make nine tenths of the days outside. The file of a Saturday runs a week past the store, so a split in that week is set level by `levels`, as before. A store older than three weeks is a warning (`SS_DAYS_BEHIND`).
- **Breaks against TejHQ.** It takes dividends out of its closes, this file does not. 195 of 222 breaks on our side are a dividend on NSE's list (`breaks_by_dividend` names them); the limit is on the 27 others (2 Jan 2027).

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

What the checks found is in `docs/DATA_FINDINGS.md`, "Gaps in the file". In short: of the gaps of 5+ sessions, only three overlap
an index's membership (DYNAMATECH twice, ZODIACLOTH, Aug 2013) and none hides a month-end close; nine member stock-days on a
month-end signal stay empty by rule. GOODYEAR, NOVARTIND, KENNAMET, KIRLFER, GRAUWEIL (26 Oct 2023 to 17 Apr 2026) and FORCEMOT
(to 14 Feb 2024) were withdrawn from "Permitted to Trade" by NSE's circular, not halted. Mid-2013's 77 one-month gaps: the
reason is not established.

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

Results and the four rules' evidence: `docs/DATA_FINDINGS.md`. Three things to know before touching it:

- **An action inside a gap is on no NSE list.** GRAUWEIL's 1:1 bonus (10 Apr 2024) needed a `notes.json` correction. Any newly
  filled stock needs the same check.
- **Yahoo repeats NSE's last close on a day NSE did not trade the stock**, so such a reading is not a check of that day;
  `verify_bse_fill.py` drops it (S276).
- **A gap can lie where no action record speaks** (256 of the 492 unfilled gaps of 5+ sessions). We keep the prices, adjusted only
  by recorded actions (S293 (c)); a silent record is weak evidence either way.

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
6. Record it: TODO (S-number), `PRICE_PIPELINE.md`, and, if the finding is a pattern,
   a row in `docs/DATA_FINDINGS.md` with one short entry in section 5's index.

## 8. Index membership against NSE's own published lists

`scripts/check_nifty500_against_wayback.py` compares our Nifty 500 timeline with NSE's constituent file as the Wayback Machine crawled it (18
files, 2006 - 2026). On 3 Oct 2026, 16 of the 17 snapshots inside our history agreed on every name. Known differences: 4 May 2022 (AARTIIND /
GMRAIRPORT, a crawl on the change's own day) and 2 Jan 2010 (two renames, one spelling, and ZANDUREALT where we have 3IINFOTECH, which moves no
backtest month; S41). A snapshot's date is the crawl's, not the day a list took effect. Five other indices: `nse_index_rebuild/wayback_check.py`.

## 9. Tooling traps

- **Headers:** BSE and NSE need a browser User-Agent, BSE also its BhavCopy page as Referer; take them from `src/core/http_headers.py`. An HTML
  answer means "no file", not an error. SS is sent our name. Going beyond headers (another network, a CAPTCHA service) is the owner's choice.
- **NSE can refuse GitHub's runners** (403 on www.nseindia.com from 3 Dec 2026; nsearchives was not affected; S268). It was not the User-Agent.
- **The raw pack and the long file are not in the repository:** the `data-latest` release.
- **pandas 3:** string columns are not `object`; `concat` with an empty frame makes floats `object`, so `to_csv(float_format=)` skips them (S28);
  `idxmax` / `idxmin` raise on an all-NA column (S80: it took the site down). `df.isin` is a method: use `df["isin"]`. Test on the pinned version.
- **An action can arrive twice,** once with day and month swapped; the yearly list's date wins (`drop_swapped_twins`; ALLCARGO, HCG).
- **Market caps look a day old:** `data_cache/mcap_nse.parquet` is judged by when it was fetched, not its trade date. Delete it before a local
  audit. Live, a newer committed snapshot sets it aside (S302). Production can reach NSE's PR archive (S303 F6).
- **The app pack lags a data commit by minutes** (S303 F2), and a job holding R2 keys reads the last pack, not its own files, unless `APP_PACK_OFF=1` (X00-014).
- **A PR event can name an earlier commit:** check the PR's head before calling CI green.
