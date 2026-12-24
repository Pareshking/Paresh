# Price pipeline: sources, the nightly run, and the rules

How prices reach the app, what runs each night, and the rules that keep every
adjustment automatic. Owner, 2026-10-02: "all the adjustment should be
automatic and no manual work, we have 3 source and those can give hints to
each other along with official read from NSE."

_Last updated: 2026-11-21 (the Screener night's extra lists, S175)_

## The three sources and NSE's own record

| Source | What it gives | Adjusts for | Where it lives |
|---|---|---|---|
| **Screener** | Close and volume (NSE + BSE volume), ~1,167 stocks, 10 years | Splits, bonuses, usually rights | R2 `prices/screener`, release `screener_prices.parquet` |
| **SS** | Daily OHLCV, NSE volume only, whole-paisa prices, 1,216 stocks, 1,000 sessions each (page 1) | Splits, bonuses, **most rights issues** (8 of 10 measured) | Release `ss_prices_YYYY.parquet` + `ss_manifest.json`; R2 `prices/ss` |
| **NSE** | The exchange's own bhavcopy: every security, unadjusted OHLC, value, volume | Nothing (raw), adjusted by us | R2 `nse/prices_daily`, 10 Jun 2010 to date; committed `data/nse_prices` (2 years, adjusted) |

The site behind SS belongs to a friend of the owner, who allowed its use on one
condition: "do not hammer my site by downloading entire universe in one go,
give some breathing to my website". Until 8 Nov 2026 every SS request was 4 s
apart with 5 minutes' rest every 40 stocks; on 8 Nov he told the owner "no rest
is required, keep 3 sec between requests", so requests are now at least 3 s
apart (never less: the jitter only adds) with no rests. Its name stays "SS"
everywhere.

**What the app ranks on:** Screener first, NSE for what Screener lacks
(`src/loaders/price_source.ranking_frames`), Screener's weekly stretch filled
with NSE's daily moves (below, "The weekly stretch is filled"); the liquidity
floor uses Screener's NSE + BSE volume. Owner, 2 Oct 2026: **keep Screener as the app's
source for now.** SS is collected and checked weekly (Fridays, since 17 Nov 2026; nightly before), not ranked on.

Measured 2 Oct on a year of 192 stocks: SS and Screener identical to the paisa
on 187. Screener's volume is NSE + BSE (exact on 99.9% of 1,165 stocks); SS's
is NSE's exactly.

## The Screener night (`screener_sync.yml`, 18:37 IST from 1 Dec 2026, S252; 22:37 from 19 Nov, 00:15 before) and when it is late

- **When GitHub is late, or drops the night** (23 Nov 2026: GitHub started the 17:07 UTC slot only at 08:47 IST on the 24th, 10 h late and two minutes after a run started by hand, and neither daily-sync slot on time; the site kept 20 Nov's closes until then), `screener_catchup.yml` looks every 3 hours (S252, owner 9 Dec 2026; until then at 23:07 and 02:07 IST, which GitHub started a median 5-6 h late). It dispatches the Screener sync when the published store does not reach the newest settled session (holidays from NSE's list), the daily sync when the store does but no daily sync has succeeded since, and nothing when both are current or a Screener run is queued or running (S221). The outside clock (S307, `cloudflare/clock/`, once the owner deploys it) asks GitHub for the catch-up at 22:37, 00:07 and 02:07 IST on weekdays; a run asked for that way starts within minutes, and GitHub's own slots stay as the backup.
- **A month closes a day or two late, with the same value, and that is the retry working** (the handover session, 1 Dec 2026). `monthly_track_record.yml` (19:00 UTC, the 1st to 5th) closes a month once the next month's first session is in the Screener store. On a night the Screener sync starts before 22:30 IST and the catch-up's 23:07 slot starts just ahead of the freeze, the 1st's bar is not in yet, and the freeze closes the month on the 2nd. It is append-only, so the value is the one the 1st would have frozen. The old schedule had the same race (October froze on 3 Nov, 9b83d9c). Five days without a close would be the fault.
- **The Nifty 1000 is gated like the 750** (owner, 22 Nov 2026: "Nothing should be
  without proper price history ... same process we must follow";
  `sync_screener.gated_universe`): the members of `ind_nifty1000_list.csv` outside
  the 750 are swept after the 750, a newcomer has its history forced, one Screener
  cannot serve is recorded as pending (the run fails after publishing), and one that
  loses its history blocks publication. The same holds in every other step the 750
  goes through: SS weekly (already, by the membership record), the weekly fill
  (`build_weekly_fill_extra.py`, whose default set holds them), the long file
  (`index_universe.RECORDED_ONLY` emptied), former-member prices
  (`sync_former_member_prices.nifty_1000_former`) and NSE's two-year closes (joined
  only by `sync_nse_prices.py --backfill`, run by hand from `nse_prices_backfill.yml`,
  over the file's whole span; the monthly append never starts a column of the
  latest sessions). R2's `nse/prices_daily` holds most securities only from 5 Oct 2026, so the backfill and
  `--fill-short` read the release's raw pack (NSE's bhavcopy, every security, from 2010), and the workflow runs the
  parity check on the new file before it publishes (owner, 22 Nov 2026). Until 22 Nov they were best-effort extras, and a member that left
  the ₹2,000 Cr list was not fetched at all: on 21 Nov 58 had no 30 Oct close.
- **Beyond the Nifty 1000** (`sync_screener.extra_symbols`): the ₹2,000 Cr list
  (`ind_nanocap_list.csv`), fetched after the gated universe and best effort, so a
  stock Screener cannot serve never fails the night. A new one starts with ten
  years weekly plus the daily year.

- **A new index member Screener has no history for** (TRIVENIPT, listed 9 Oct
  2026) is recorded in `data/screener_pending_history.json` with the day it was
  first missed. It does not stop the night: every other stock is fetched and
  published, then the run fails at its last step, so the failure alert issue
  opens. The site names it under the header only if the ranking cannot score
  it either (S296, 9 Dec 2026: the line reads the ranking, not this file). Until 10 Oct one such
  stock stopped the whole night, and no stock got 9 Oct (owner, 10 Oct:
  "continue, still alert"). A member that **had** history and lost it still
  stops the night (exit 3).
- **Prices are behind** when a session's closes are missing at 09:00 IST the
  next day (`market_time.last_due_session`; weekends and NSE's holiday list
  skipped). A session held back while Screener is still publishing it is
  waiting, not missing. Then the header pill turns amber and a line under the
  header says which session is missing, on every page. The old rule, one trading
  day behind counts as current, let 8 Oct read as current all of 10 Oct.

## The weekly run (`ss_sync.yml`, Fridays 22:02 IST; weekdays until 17 Nov 2026)

1. **SS, gently:** page 1 (1,000 sessions) for each stock, the next 40 not
   yet updated tonight (`sync_ss.py --stale-hours 12`), about four hours for
   the universe. A stock whose history SS restated, or that jumped past the
   limit, re-downloads whole. HTTP 403/429 stops the run and keeps what was
   fetched; the next run resumes.
2. **Saved** to the `data-latest` release and published to R2 as `prices/ss`
   (7 nightly copies + month-ends kept).
3. **The three-source check** (`scripts/reconcile_report.py`) over the last
   45 days. Its report is the run's summary page and is saved to the release
   (`reconcile_report.md`, `reconcile_summary.json`, CSV detail). It never
   changes a stored price.

GitHub starts scheduled runs late (often an hour or more), so the SS update
usually finishes between 02:00 and 05:00 IST.

Other nightly jobs: `screener_sync` (Screener store), `nse_collect` (every 4
hours: NSE's daily bundle into R2), `daily_sync` (rankings, benchmark,
membership).

## The rules

### Corporate actions

- **Splits, bonuses, consolidations:** from NSE's corporate-action file, each
  applied only where the price actually moved by its factor
  (`src/loaders/nse_adjusted.py`).
  - NSE abbreviates some consolidations (`CNSLDATNRE1 TO RS10`, CCAVENUE, Oct 2026)
    and lists some with a record date and no ex-date. Both are read: under T+1
    the ex-date is the record date (`nse_bundle.fill_ex_dates`), and the price
    check still decides (S213).
- **Rights issues** (`src/engine/reconcile.py`): the factor comes from NSE's
  terms, `(held·cum + new·issue) / ((held+new)·cum)`, with issue = face value
  + premium.
  - **Face value:** from NSE's corporate-action list, which states it; otherwise
    inferred from the factor SS or Screener applied (₹1, 2, 5 or 10), else ₹1.
    UTKARSHBNK, TIL and RELTD are ₹10, as inferred.
  - **Whether SS already adjusted it:** SS's ex-date move is compared with
    NSE's raw move (NSE never adjusts rights). Equal: SS left it raw, so the
    factor is applied. A gap equal to the factor: SS already adjusted, left
    alone. Another gap: SS used its own factor, kept and flagged. No NSE price:
    nothing applied, flagged.
  - Measured on 10 rights issues, Oct 2025 – Sep 2026: SS had adjusted 8; we
    adjusted ADANIENT and JAYKAY, matching Screener's own factor (0.9695,
    0.9239).
- **Demergers:** there is no single right factor; sources legitimately differ.
  NSE prices it at the ex-date's own fall. A lasting SS/Screener level shift on
  a demerger ex-date is tagged with the action, not flagged as unexplained.
- **Dividends** are not added back anywhere: the strategy is price-only, like
  the Nifty 500 price index it is compared with.

### The vote (every stock, every session)

One-day moves are compared on a shared calendar, so a move never spans a day a
source lacks. Within 0.5 percentage point: agreed.

- **Two of three agree:** their move is used; the odd source is named.
- **All three differ:** NSE's move is used (the exchange's record); flagged.
- **Two sources only:** NSE's move if NSE is one of them. Without NSE and more
  than 20% apart: the smaller move is used and flagged. One of the two has
  mishandled a corporate action (SS divided TVSHLTD by 47 for a
  preference-share bonus, Sep 2026).
- **The reconciled series** starts from SS's level and chains the settled
  moves; a session SS lacks is filled from the others and logged.
- NSE judges every stock: the report fills NSE's closes for stocks outside
  the committed set from NSE's raw daily files on R2, adjusted the same way.

What the vote found (Aug–Sep 2026, 1,210 stocks): SS outvoted 52 times (new
September listings ~1% off, a 10 Aug two-series day, TVSHLTD); Screener
outvoted 18 times (INA, MARSONS, JAYKAY, TVSHLTD: a non-NSE close); 1
unresolved (HEG's demerger day, NSE's 0% used).

### Renames (`src/loaders/nse_identity.py`)

An old symbol maps to today's listing from NSE's own records, no hand-kept
list:

1. NSE's symbol-change list (`data/reference/nse/symbolchange.csv`, 1999 on);
2. the same ISIN (`data/reference/nse/isin_history.csv`: every symbol–ISIN pair
   in NSE's bhavcopy, Jun 2011 – Jun 2021; `equity_l.csv` for today's);
3. the ISIN's first 9 characters (issuer and security type): an ISIN changes
   with the face value (20MICRONS INE144J01019 → …027 after ₹10 → ₹5).

575 renames, 267 confirmed by both records, 0 conflicts; the 21 renames once
kept by hand in `data/nse_prices/notes.json` are all among them, plus
GUJGASLTD → GUJENERGY (1 Jul 2026). An automatic rename is joined only where
the two price series meet (at most 15 days apart, within ±25%): a company
restructured in insolvency keeps its issuer code but not its price (DHFL →
PIRAMALFIN). The check runs on NSE's raw closes, and the closes are adjusted after the
join, so a split or bonus filed under the new symbol reaches back into the old
symbol's years (INFOSYSTCH → INFY, then three 1:1 bonuses; from #356). `notes.json` still overrides, and holds the three renames no NSE record
has (KBL → KIRLOSBROS, ASIANHOTEL → ASIANHOTNR, PROVOGUE → PROVOGE), found by
joining index membership to the bhavcopy (`reports/membership_bhavcopy_check_2026-10-02.md`).
The membership join (`scripts/index_symbol_map.py`) uses the same NSE list.
Asking for an old name returns its successor's joined series. NSE prices are
read for every series of the company's ordinary share, best first (`nse_adjusted.SERIES_RANK`):
EQ, then BE / RR / IV (REITs and InvITs are index members), BZ, T0, SM / ST, SZ.

## NSE history back to 2010 (R2)

| Dataset | Coverage | Source |
|---|---|---|
| `nse/prices_daily` | **2008 – today** (4,216 sessions from 4 Jan 2010 confirmed complete, 0 days missing; 2008–2009 being imported) | NSE's daily bundle (`nse_collect`, from 4 Jan 2010); NSE's classic bhavcopy archive for 2008–2009 (`fetch_nse_bhavcopy.py`: a ranking on 1 Jan 2010 needs a year of history before it); the GitHub mirror [tilak999/NSE-Data-bank](https://github.com/tilak999/NSE-Data-bank) of NSE's full bhavcopy for Jun 2010 – Sep 2023 |
| `nse/corporate_actions` | Oct 2023 – today, per listing day | NSE's daily Bc file |
| `nse/corporate_actions_history` | 2008 – 2026, one file per ex-date year, with face values | NSE's corporate-action list, one request a year |
| `nse/closed_days` | Days with no bundle a week later | `nse_collect`, so each holiday is asked once |

The mirror is NSE's file unchanged: equal to NSE's own on close and volume for
every row of 2 Jan 2012 (1,491) and 10 Aug 2026 (2,712). Imported 2 Oct by
`nse_history_import.yml` (8 sessions at a time, 0 failures).

### Which days are sessions (3 Oct 2026)

NSE never publishes a bhavcopy on a holiday (its bundle URL answers 404). The
GitHub mirror, though, files a copy of the previous session under every holiday
from 2021 (`sec_bhavdata_full_26012024.csv` is 25 Jan's file, `DATE1`
25-Jan-2024), and 73 such copies reached R2 as trading days. Three checks now:

1. **The file's own date:** the importer refuses a file whose rows are dated
   another day (`nse_backfill.NotThatDay`).
2. **Copies:** a session repeating the one before for over 90% of stocks (close
   and volume) is dropped by the long-file builder and listed by the audit
   (`nse_adjusted.copied_sessions`).
3. **The calendar** (`src/loaders/nse_calendar.py`): no session on a weekend
   unless NSE announced it (`data/reference/nse/special_sessions.csv`: Muhurat,
   Budget days, special Saturdays), on a fixed holiday (26 Jan, 1 May, 15 Aug,
   2 Oct, 25 Dec), or on NSE's published list (`data/reference/nse/holidays.csv`,
   from its holiday-master API; a `muhurat` day there is a holiday with an
   evening session).

**Traded value:** the mirror's `TURNOVER_LACS` holds rupees, not lakhs, in its
2010 – 2018 files; R2's rows for those years carry value x 1e5. The importer now
reads the unit off average price x quantity, and the long-file builder scales a
day back when its value over close x volume is near 1e5 (R2 is not rewritten).

**One action, once:** NSE lists an action in its daily Bc file and its yearly
list, worded differently; `nse_adjusted._parsed` keeps one row per symbol,
ex-date, kind and factor (500 splits and bonuses had gone unapplied, #348).

## The long price file (backtests from 2010)

`scripts/build_nse_long_prices.py` (weekly, `nse_long_prices.yml`; ~2.5 minutes since 7 Oct 2026: it reads from R2 only the sessions and corporate-action days its two packs lack, then recomputes every factor from all of them; once a month it reads them all again, see "What runs unattended" below) reads every
session on R2 from 2008 and writes to the `data-latest` release: closes adjusted
for splits, bonuses, consolidations, demergers, rights issues and dividends
of 10% or more, renames joined (owner, 3 Oct 2026: correct data first), for every stock any index ever listed (1,380, plus 38 old
tickers and Tata Motors DVR: 1,418 series);
traded value in Rs Cr; and a report (units by year, copies dropped, calendar
flags). `src/loaders/nse_long.py` reads it; the Backtest page's "History from
2010" mode runs on it with each index's own point-in-time list
(`src/engine/index_universe.py`; Nifty 100 = Nifty 50 + Next 50).

### How the long file is checked (3 Oct 2026)

`scripts/audit_long_prices.py` compares it, every stock and every day, with
independent histories (all kept on R2 under `reference/`, protected from
clean-up): Yahoo, eod2, source B (only series whose level matches NSE
MarketLens), Screener's full history, SS, and -- as references that can show
a move is fake but never confirm one -- TejHQ (adjusts only within an ISIN)
and NSE MarketLens (leaves some old splits raw). It reports the share of days
on the same level, level breaks and which side moved, and every move beyond
21% up or down: confirmed when more references agree than are flat, fake
when more are flat.

What the audit found and what fixed it:

| Fault | Fix |
|---|---|
| A split worded without "from", or with a bonus in the same row, read as no factor (95 + 31 rows, 2008 - 2021) | `classify_purpose` (#350) |
| One action in both the Bc file and the yearly list, applied twice | dedupe (#348); once per session even under a month-first date (#353) |
| Old actions filed under today's symbol (TATACONSUM 2010 traded as TATAGLOBAL) | moved to the symbol that traded (`on_trading_symbol`, #353; 1,947 rows) |
| Actions in neither NSE list | TejHQ's list fills gaps only (#354) |
| A notes.json correction plus a later-listed action (SHRIRAMFIN) | a correction steps aside once an action covers it (#355) |
| Stocks in BZ (trade-for-trade) dropped out, 4,921 stock-days | every equity series read, ranked (`SERIES_RANK`, #355) |
| 2008 - 2009 splits no list has; rights and schemes of index stocks | 19 hand corrections in `notes.json`, each with its evidence (#355) |
| Rights issues never priced (M&MFIN 2020 read -33% in a day; CENTRALBK 2011, NDTV 2025, NCC 2014: 74 lasting steps against Screener) | `rights_factor`: the theoretical ex-rights price, (held x P + new x S) / ((held + new) x P), S = face value + premium from NSE's yearly list; applied only when S is under the last close. 141 priced, 7 at or above market, 5 with no issue price (3 Oct 2026) |
| Rights issues worded "Rhs", "Rht", "Rhts", "Right" in NSE's 2008-2013 lists (HINDALCO 3:7 at Rs 96, Aug 2008; TATASTLBSL 2013): 15 missed | `classify_purpose` reads the abbreviations (145 rights priced); TRENT's 2010 CCPS rights issue, worded without "rights", is a `notes.json` correction |
| Small bonuses (1:10, 1:5, 1:3) the day's move hid: KTKBANK 17 Mar 2020, KARURVYSYA 2018, GOLDIAM 2026 | a bonus or split with factor >= 0.7 is applied on NSE's word, once within 45 days (`SMALL_FACTOR`); 8 actions |
| SME actions missing from NSE's main list (JSLL 4:5 bonus 2023, 1:5 split 2025) | `notes.json` corrections |

Three more audits (3 Oct 2026), run by `nse_long_prices.yml` after every
build and published as `long_price_audit_latest.zip` on the release:

- `scripts/audit_against_screener.py`: every Screener point matched to our
  close on the same date (no Friday resampling: Screener's old points fall on
  any weekday). 97.8% of 887,093 intervals within 2%; each lasting level step
  is pinned to its interval and the other references vote on which side
  moved. After rights and small bonuses: 26 steps where ours is the odd one,
  most of them demergers we price and the references leave raw (ALEMBICLTD,
  MASTEK, TRIVENI, ZEEMEDIA, ABFRL 2025) or old splits only two raw
  references cover.
- `scripts/audit_raw_bars.py`: NSE's raw rows (the pack). Bar arithmetic:
  240 closes outside [low, high], all in series T0 (the build takes EQ's
  close those days), and 1,372 average prices off by rounding on tiny
  volumes. Calendar: the 73 sessions the build drops are all days the
  Nifty 50 did not trade; no session missing. Symbol changes against
  `isin_history.csv`: 95 same ISIN, none changed, 218 too old for the ISIN
  history. Dividends of 5% of the price or more: 199 (23 of 10% or more,
  PFIZER's Rs 360 on 5 Dec 2013 the best known) -- not adjusted, see below.

Web check of the 50 largest History trades (Nifty 500, 2010 - 2026; four
independent searches, NSE's own bhavcopies for 12 of them): 49 real, the 50th
(PFIZER Dec 2013, -32.6%) a real price fall of which Rs 360 was a dividend
(holder's return about -11%). An AI-written check that reproduced our own
numbers to the decimal was not counted as evidence.

### What runs unattended, and what fails it (S47, 13 Oct 2026)

Owner, 13 Oct 2026: "long price file: must be automated and autonomous". The R2
review of 7 Oct found the yearly list imported by hand only, a session read once
never read again, and no audit that could fail a job. Now (GitHub cron is UTC):

| When (UTC / IST) | Workflow | What |
|---|---|---|
| 2nd of the month, 21:13 / 02:43 on the 3rd | `nse_history_import.yml` | NSE's yearly corporate-action list for last year and this year (so January also re-reads the year just ended); no prices (the mirror ends Sep 2023, all of it on R2). Fails when NSE gives no year |
| 3rd of the month, 22:37 / 04:07 on the 4th | `nse_history_audit.yml` | The history audit, then its limits (`audit_limits.py history`; `nse_history_audit.py --fail-on-limits` does the same by hand) |
| Saturdays 03:30 / 09:00 | `nse_long_prices.yml` | Build, publish, audit, then the audit limits. Each scheduled build ignores both packs: every session and corporate-action day read from R2 again (as `full=yes`), so a file revised on R2 after it was first read is picked up (owner, 13 Oct 2026: "every Saturday"). Each build adjusts NSE's raw closes from scratch, actions deduplicated, so a full read never adjusts twice |

Every build of the long file also compares it with the live Screener store
(`scripts/check_long_against_screener.py`, S213): a one-day move of 50% or more in
one and not the other, over the last 60 sessions, fails the job and stops the publish
of every build but a manual one, the nightly ones included (S264 K01-003). That is an
action one of them did not apply. The Saturday audits compare against Screener's frozen
3 Oct 2026 copy, so they cannot see a new one.

The import runs on the 2nd and the audit on the 3rd; the long-file builds share
one concurrency group, so two never run at once. A manual run reads only what
the packs lack unless `full=yes`. The yearly list is read whole by every build,
so it needs no pack of its own.

**Audit limits** (`scripts/audit_limits.py`). Each audit's summary is checked
against the counts of its latest run, named constants with the run they come
from: the long-file audits against the build of 10 Oct 2026 (run 38043565842:
fake moves 1 down, 1 up; disputed 2 down; level breaks where ours moved, per
reference, e.g. Source B 446, Yahoo 421, eod2 2; Screener steps where ours moved
265; raw bars 137 + 103 closes outside the range; 73 holiday copies; 42 BSE-fill
outliers; 1 unpriced; 16 renames refused); shares within 2% may fall by 0.5
point at most. The history audit against run 37047812302 (2 Oct 2026, its latest:
35 missing weekdays, 87 gap days, 584 "no move", 1,401 unexplained jumps, 142
renames refused; those counts predate #348, so the first scheduled run will show
lower ones, and the limits should then be tightened). A count above its limit, a
share below, a summary missing, or a step `check_long_against_screener.py` finds
fails the job; the report and artifact upload all the same, and
`scheduled_failure_alert.yml` turns a failed scheduled run into an issue. The
audits run **before** the publish. On the Saturday build a failure holds the
file back (S225 (1); owner, 24 Nov 2026: "Hold back on Saturday"): last week's
file stays live, and `nse_long_hold.json` on the release stops the nightly
builds, which run no audits, from publishing the same breach the next night.
The audit zip on the release then describes the held file. A build whose audits
all pass (the next Saturday, or `workflow_dispatch` after the fix) lifts the
hold. A manual build publishes even on an audit-limit breach, so the owner can override it (the
catch-up's dispatches are nightly builds, so they cannot). A Screener step stops the publish of every
build, manual ones included (S264 K01-003; decided by rule 4 Dec 2026, owner to confirm): a manual build
publishes past one only when `steps_override` gives the reason, which the run's summary records. A fix or
explanation that lowers a count lowers its constant in the same change.

### Gaps in the file, checked against BSE (3 Oct 2026)

The price audits compare only days both sources have, so a stretch NSE has no
rows for is invisible to them. `scripts/bse_bhavcopy.py` downloads BSE's bhavcopy
2008 - today into one table (a weekly run that adds a range with an NSE session and
no BSE file in it writes nothing, so the next run asks for it again: S264 C10-016) and `scripts/audit_gaps_against_bse.py` checks every gap
of 5 or more sessions against it: 147 are NSE-only (BSE traded the stock), 79 are
suspensions BSE shows too, 18 partly, 182 could not be matched. The largest, 26 Oct
2023 - 17 Apr 2026 (GOODYEAR, NOVARTIND, KENNAMET, KIRLFER, GRAUWEIL; FORCEMOT to
14 Feb 2024), is NSE's withdrawal of dealings under "Permitted to Trade"; no
backtest is affected because the stocks were out of the indices for it. The
method, the numbers and the explanation are in `docs/DATA_CORRECTNESS.md`
(sections 5 and 6). KESORAMIND's 10 Mar 2025 demerger (-95%, 1 UltraTech share per
52) was found by the same audit and is priced at the ex-date fall in `notes.json`.

### NSE-only gaps filled from BSE (owner, 7 Oct 2026, S38)

The build fills a stretch of 1+ sessions NSE has no row for with BSE's close
where BSE traded the same company (`src/loaders/bse_fill.py`; 5+ until 7 Dec 2026, S276). The rule:

- **Raw space.** BSE's closes go into NSE's raw closes before any action is
  confirmed or applied, so every factor (and `notes.json` correction) reaches the
  filled days as it reaches NSE's; an action dated inside a gap is confirmed on
  BSE's move. BSE's closes are never mixed with adjusted ones.
- **Same company** by ISIN (near the gap, else another period); the gap audit's
  price match only when no ISIN finds a code; an ambiguous match, or a code whose
  ISIN names another issuer, is refused.
- **BSE traded** on at least half the gap's sessions with a BSE file (else a
  suspension, not filled); only the sessions it traded are filled.
- **Junctions**: BSE within 2% of NSE (median of the 3 nearest common days) at
  both ends, else refused.
- **NSE's own days are never overwritten**; traded value is not filled.

BSE's table comes from the release asset `bse_daily.parquet`, extended weekly
with the new sessions by `bse_daily.yml` (Fridays 20:30 UTC, before the Saturday
build) and copied monthly to R2 `bse/daily` (protected from clean-up). Without
it the build fills nothing and says so (`bse_fill.status` in the report). Each
build writes `bse_fill_cells.csv` and `bse_fill_gaps.csv`; the audit step adds
`bse_fill_verify.json` (agreement with source B, Screener, Yahoo, eod2, SS) to
`long_price_audit_latest.zip`. Local rebuild of 7 Oct: 24 gaps filled (20 stocks,
3,443 sessions, GOODYEAR, NOVARTIND, KENNAMET, KIRLFER and GRAUWEIL across 26 Oct
2023 - 17 Apr 2026 among them), 387 refused; 98.6% of the filled cells a
reference covers are within 2% of one. Numbers and the refusals:
`docs/DATA_CORRECTNESS.md` section 6.

S276 (owner, 7 Dec 2026: "We should and we must fill all those holes, Now"):

- **Short gaps.** Gaps of 1 to 4 sessions are filled by the same rule: 1,270 more cells, 2008 - 2025, none changed.
  A reference that repeats its own previous close on a filled day, while ours moved more than 2%, is not counted
  by `verify_bse_fill.py` (Yahoo carries a close forward on a day it had no trade).
- **Stock-days Pd leaves out.** NSE's PR bundle (`Pd<ddmmyy>.csv`) can leave out a stock its full bhavcopy lists
  traded (five Next 50 leavers on 28 Mar 2025). The collector reads the same day's full bhavcopy
  (`nse_bundle.fetch_full_bhavcopy`, UDiFF) and adds those rows to `prices_daily` with mkt "F"; when the full file
  cannot be read the day is published from Pd alone, with a warning. The seven past ones (2008 to Dec 2026) are in
  `data/nse_prices/full_extra.parquet`, written by `scripts/nse_full_extra.py`; the long build adds them
  (`nse_bundle.with_full_extra`, only on a session it holds and for a stock with no row that day), and
  `sync_nse_prices.py --fill-holes` fills the two-year closes' empty cells inside each column from the raw pack and
  this file, never changing a stored close. The fill runs by hand in `nse_prices_backfill.yml`, gated by the parity
  check. Numbers: `docs/DATA_CORRECTNESS.md` sections 5 and 6.

### Dividends: only the large ones are adjusted

Ordinary dividends stay in the price, as in Screener's (the live system's
source), so the History and Live backtests stay on one basis. A payout of 10%
of the last close or more is taken out (owner, 3 Oct 2026, option 1): factor
C / (C + D) on the ex-date, C its close, so the ex-date return is the holder's
(C + D) / P - 1 (since 11 Nov 2026; it was (P - D) / P, which booked PFIZER's
5 Dec 2013 as -5.03% instead of -3.97%), every amount in the text added ("Final Rs 6.50
and Special Rs 60" is 66.50), applied only where the price fell by at least
half of it (`nse_adjusted.LARGE_DIVIDEND`). 28 events 2008 - 2026: PFIZER's
Rs 360 and WYETH's Rs 145 on 5 Dec 2013, STAR 2013, PATNI 2010, IDFC 2023,
HINDZINC 2016, BPCL 2021 ... The four dividend falls the +-15% screen called
fake are gone; Nifty 500 History 2010 - 2026: 19.9%/yr, Sharpe 0.70, maximum
drawdown -37.1%.

### Screener's history is sparse before the latest year

Screener's store holds daily closes for about the latest year and weekly or
irregular ones before (726 rows since 2016 for a stock NSE has 2,500 - 4,600
days of). Where both have a day the closes are identical. But the momentum
windows count rows, so on Screener's sparse stretch "252 rows back" reaches
further than a year: GVT&D's 12-month return at end-May 2026 read +173% on
Screener against +125% on NSE, enough to swap a stock in or out of the top 20.
A 2026 Total Market backtest on each (same engine, settings and point-in-time
list) differs by about one holding a month and 0.3 - 0.5 points a month.

Readings a year or more back (owner, 23 Nov 2026, S193 B) read a daily frame:
Market and Sectors `daily_history.frame` (the ranking frame, its weekly years
filled from the long NSE file by `price_source.daily_history`), a stock's chart
`daily_history.stock_close`, the all-time-high snapshot the same fill; new highs
count a seven-day week, not five rows. The deep store stays for the record's pages.

The Market and Sectors fill is also built each night (S304 B; owner, 13 Dec 2026: "Build it in the nightly job and
publish it"): `scripts/build_daily_history.py`, in `nse_long_prices.yml` right after the long file is published,
publishes it to R2 (`snapshots/daily_history`). The app takes it only when the ranking frame, the long file's
columns and the code all match the fingerprints stamped in it, and the frame hashes to its own stamp
(`src/loaders/daily_history_store.published`); otherwise it fills as before. It changes no price: the same
function builds both.

### A new listing's first sessions (owner, 23 Nov 2026, S218)

Screener can start a new listing a few sessions late (TRIVENIPT: listed 12 Oct
2026, Screener from 14 Oct). For a stock whose first NSE close is on or after
12 Oct 2026 and whose Screener history starts within 5 NSE sessions of it, the
ranking frame chains NSE's first closes backwards from Screener's first close
(`price_source.extend_new_listings`), provided the first 10 common closes keep
one ratio within 1%. Earlier listings are left alone, so no frozen month's
replay moves (owner: "From now on ... No frozen month changes").

### The weekly stretch is filled with NSE's daily closes (7 Oct 2026, S23)

Owner, 7 Oct 2026: "fill Screener's weekly stretch of history with NSE's daily
closes: yes, but be careful with price adjustment". The live ranking frame
(`price_source.keep_and_fill`, which the app and the nightly precompute both
call) now does, in `price_source.fill_weekly_from_nse`:

- **By ratio, interval by interval.** Between two of Screener's own closes pa
  (day a) and pb (day b), each NSE session in between gets pa x NSE(t) / NSE(a).
  Every Screener close stays exactly as Screener has it; the result has
  Screener's level and adjustment basis and NSE's daily path. Not chained
  backwards from Screener's first daily close: that would carry NSE's
  adjustment basis (rights, 10%+ dividends, demergers priced at the ex-date
  fall) into Screener's history, and the levels would leave Screener's own
  weekly closes before every such action.
- **Refused where the two disagree.** When NSE's move from a to b differs from
  Screener's by more than 2% (`WEEKLY_FILL_TOLERANCE`), the interval stays
  weekly and is listed in the frame's `weekly_fill` report. 12 intervals on the
  6 Oct 2026 store: three demergers in NSE's action file (ABFRL 22 May 2025,
  STLTECH 24 Apr 2025, DBREALTY 18 Jul 2025); five where NSE and eod2 agree
  with each other and Screener, SS and Yahoo with each other, the pattern of an
  action one side adjusted (UPL Nov 2024, THANGAMAYL Feb 2025, M&MFIN May 2025,
  LLOYDSENGG May 2025, LLOYDSENT Aug 2025; the actions were not looked up); and
  four where Screener's weekly close disagrees with SS, Yahoo and eod2, NSE
  agrees with them and only source B sides with Screener (PTCIL Oct 2024, SKYGOLD
  Oct 2024, SHAILY Feb 2025, MANORAMA Mar 2025): a Screener close to look at,
  not changed here. Screener's closes are kept in all twelve.
- **Only the weekly stretch.** A stock's daily stretch starts at its first run
  of 20 closes on consecutive NSE sessions (`WEEKLY_FILL_DAILY_RUN`); a hole
  after that is the old one-day chain's job (`fill_from_backup`). Nothing is
  filled before a stock's first Screener close or outside NSE's file.
- **Source:** NSE's committed adjusted closes (`nse_prices.middle_close`, the
  same input as the middle-source fill; 30 Sep 2024 onwards), so the app and
  the precompute fill from the same bytes. The long file was not used: it
  is a 17 MB download on the ranking's cold start and changes weekly.
- **The seven NSE's file lacks** (owner, 7 Oct 2026) come from a small committed
  file, `data/reference/weekly_fill_extra.parquet`, built once by
  `scripts/build_weekly_fill_extra.py` (the stretch is history): the REITs
  BIRET and EMBASSY (NSE's committed file has no REIT rows) and JSLL (it starts
  in Aug 2025) from the long NSE file; SGMART, SHILCTECH, TIMEX and PICCADIL
  from BSE, where they traded before listing on NSE (Sep 2025, Nov 2025, Apr
  2026, Jul 2025), the BSE code found by ISIN. It is used only where NSE's file
  has no close, and the 2% check applies as to every stock. With it the 750 is
  699 of 699; every filled day of the seven agrees within 2% with each
  reference that has it (source B, SS, Yahoo; JSLL 174 of 177 with Yahoo). An action
  inside the stretch before a stock listed on NSE is in no NSE list, so the build
  applies it with its evidence (`ACTIONS`): SHILCTECH's 1:2 bonus, record date
  6 Jun 2025 (shares 76,26,800 -> 1,14,40,200; BSE 8,287.75 -> 6,007.75, a real
  +8.7%), which the 2% check had first refused; with it the week matches source B
  to the paisa.
- **Nano Cap and Combined too (13 Oct 2026, S57; owner: "do it").** The
  engine's returns are row to row, so an added session where a stock has no
  price deletes that stock's weekly return across it. Sessions are added only
  when NSE fills at least 95% of the stocks with a sparse stretch
  (`WEEKLY_FILL_MIN_COVERAGE`). NSE's committed file holds most Nano Cap
  stocks only from Oct 2026 (Nano Cap was 90 of 363 and Combined 785 of 1,062,
  so both were left weekly until 13 Oct). A second committed file,
  `data/reference/weekly_fill_nano.parquet` (`build_weekly_fill_extra.py --nano`),
  holds NSE's closes from 1 Oct 2024 for every stock a Nano Cap list has held
  (the current list and every month-end in `nanocap_membership.json`, less
  today's 750: the 750's frame is not changed by it, checked cell for cell).
  They come from the long file's raw pack (every NSE row, SME series included)
  and are adjusted exactly as the app's NSE file is (`nse_prices.adjusted_close`;
  the daily action files and NSE's yearly list merged as the long file merges
  them; the yearly list alone carries ten SME splits and bonuses of the
  stretch, e.g. JASH, MOTISONS, FISCHER). Before a stock listed on NSE, BSE's
  closes by the ISIN's BSE code, scaled by the stock's adjustment at its first
  NSE session (12 stocks, 1,352 days). With it, Nano Cap 362 of 362 and
  Combined 1,061 of 1,061; 38 Nano Cap weeks refused (thin trading: IBULLSLTD,
  which trades in BE, RELTD, NACLIND...; EFCIL's and SHUKRAPHAR's actions while
  on BSE only). Checked against the references on the release (13 Oct): of
  67,928 filled days, 66,576 have a reference, and 66,575 agree within 2% with
  at least one (SS 99.99% of 66,376, TejHQ 99.98%, eod2 99.99%, source B 99.80%,
  Yahoo 99.37%); the one left is RAYMOND's demerger ex-date (14 May 2025),
  where Screener's week agrees with ours. The daily sync rebuilds the file
  (`--nano --if-missing`, from the release's packs and R2's yearly list) only
  when a stock on the list is not on file. From 14 Dec 2026 (`--with-band`,
  S198 (e)) it holds the Ultra Nano price band too, the stocks the January 2027
  list is drawn from: without them NSE covered 234 of the 377 band stocks with a
  weekly stretch (62%) and the Ultra Nano frame's fill was skipped whole; with
  them 375 (99.5%). Stocks only the band wants rebuild the file only when more
  than 2% of the band is missing (`BAND_REBUILD_SHARE`; the band gains 1-10 a
  night). A local rebuild on 14 Dec (816 stocks, 28 s) left the 1,266-stock
  ranked frame identical.
- **Switch:** `config.SCREENER_WEEKLY_NSE_FILL` (env `UMIYA_SCREENER_WEEKLY_FILL`,
  default on). It and the three constants are in the ranking contract
  (`pipeline._settings_digest`).

Checked 7 Oct 2026 on the 6 Oct store (128,025 filled prices, 695 stocks,
7 Oct 2024 - 25 Sep 2025), each filled day's move against the references:

| Reference | Filled days covered | Move within 2% | Level within 1% after rescaling |
|---|---|---|---|
| SS | 127,826 | 99.92% | 99.58% |
| Source B (verified) | 113,687 | 99.89% | 99.50% |
| Yahoo | 127,993 | 99.36% | 98.83% |
| eod2 (built from NSE's files, so not independent of NSE) | 128,020 | 100.00% | 99.36% |
| At least one | 128,020 | 128,017 | |

The 3 days no reference matches are demerger ex-dates priced at the fall
(ITC 6 Jan 2025, SIEMENS 7 Apr 2025, QUESS 15 Apr 2025), where Screener's
weekly move agrees with ours. Rescaling is one ratio per stock over the filled
days; what remains is mostly Yahoo's dividend adjustment.

Effect on the 750 ranking (same 6 Oct store, replayed at month-ends): 6 Oct
2026 and every month-end from June on unchanged (the 12-month window is daily,
and the old one-day chain already filled 1 - 25 Sep 2025). 30 Jan 2026: 1 of
the top 20 (APLAPOLLO in, KMEW out) and 4 of the top 50; 31 Mar: 1 and 1
(TORNTPHARM in, ONGC out); 30 Apr: 0 and 1. ONGC's 12-month return at 30 Mar 2026
read +26% without the fill because, in the weekly stretch, the first row on or
after 30 Mar 2025 was 4 Apr 2025, after an 8% fall (226.01); with the fill the
window opens on 1 Apr 2025 (248.07) and reads +15%. The other part of the
effect is volatility: daily returns instead of a mix of weekly and daily ones. In today's table the stock page's past ranks move
(-6M: 1 of the top 20; -3M: 1; -2M: 0), and `ATH` / `% ATH` for 124 stocks:
a daily closing high between two weekly closes now counts (none crosses the
"At ATH" line).

## Running it by hand

```
python scripts/reconcile_report.py --ss data_cache/ss --start 2025-10-01   # the three-source check
python scripts/sync_ss.py --stale-hours 12 --limit 40                      # one gentle SS round
python scripts/import_nse_history.py --prices --mirror mirror/data --workers 8
python scripts/import_nse_history.py --actions --from-year 2010
python scripts/build_isin_history.py --mirror mirror/historic_data         # once; history
python scripts/nse_history_audit.py --since 2010-01-01                     # the history audit
```

**The history audit** (`nse_history_audit.yml`, monthly on the 3rd and on demand; read only; its audit limits fail it on a regression) checks
R2's NSE history: missing days, both by the calendar (weekdays neither held nor
a known closed day) and independently by NSE's own previous closes (a session
whose previous close does not match our previous session for most stocks);
every split, bonus and demerger with whether the price confirms it;
unexplained one-day moves beyond 1.8×; renames refused by the continuity
check.

Workflows on demand: `ss_sync.yml` (mode daily/backfill), `nse_collect.yml`
(backfill, minutes, since), `nse_history_import.yml` (any years, prices from the
mirror), `nse_history_audit.yml`, `nse_long_prices.yml` (`full=yes`).

## To do

- Missing-days check, 2010 to today: `nse_collect` asks NSE once for every
  weekday R2 lacks; done when a run reports 0 days to go.
- Run the adjustment check across 2010–2026 on the full NSE history, then the
  long backtests.
