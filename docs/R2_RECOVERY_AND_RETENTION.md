# R2 Retention and Recovery Procedure

## Retention policy

R2 revisions are content-addressed and immutable. No automated deletion is authorized by this procedure.

A future retention policy must be approved only after confirming:
- every current pointer has at least one recoverable immutable revision;
- research runs retain their explicit dataset/as_of/revision SHA pins;
- same-date revisions needed for reproducibility remain available;
- an export or archival strategy exists before deletion;
- recovery audit passes before and after any approved retention action.

Until those conditions are implemented, retention is **retain indefinitely**.

### Approved policy (owner, 2026-09-25)

The 30-day size report (`r2_archive_inventory.yml`, `STORAGE=` lines) showed
723 MB, growing about 35 MB a day (~9 GB a year). Nearly all of it comes from
two datasets that are republished in full every day: `prices/yahoo`
(~25 MB/day) and `snapshots/application`.

- **`prices/yahoo` and `snapshots/application`:** keep the last **7** as_of dates
  plus the last as_of of **every calendar month**. This keeps the archive under
  about 1 GB.
- **Every other dataset:** full history, never touched.

### Protected datasets (owner, 2026-10-03)

The reference histories the long price file is checked against must never be
lost to a clean-up. `PROTECTED_DATASETS` in `scripts/r2_retention.py` lists
`reference/` (every dataset under it) and `prices/screener/max_history`;
`make_plan` refuses a run whose retention or retirement table names one, or
whose retired key root would hold one (`tests/test_r2_retention.py`).

**22 Nov 2026 (owner, S195 4.1 and 4.6):** `calculations/` is no longer protected and `indices/` is narrowed
to `indices/constituents/`, `indices/membership/` and `indices/nse_close_all`, so that `calculations/rankings`
(a retired byte copy of `snapshots/rankings`) and `indices/prices/research` (retired, no reader) can be
retired in `RETIRED_DATASETS`. No other dataset lost its protection.

| Dataset | What it is | Published |
|---|---|---|
| `reference/yahoo_close` | Yahoo split-adjusted closes, 1,205 stocks, daily from 2007 | 3 Oct 2026 |
| `reference/eod2_close` | eod2_data (GitHub) closes, split and bonus adjusted, 1,206 stocks, from 1995 | 3 Oct 2026 |
| `reference/source_b_close_verified` | Source B adjusted closes, 1,088 stocks whose level matches NSE MarketLens | 3 Oct 2026 |
| `reference/source_b_close_raw` | Source B as fetched, 1,308 stocks (217 matched to the wrong company) | 3 Oct 2026 |
| `reference/marketlens_close` | NSE MarketLens price history (30Y), 1,415 stocks incl. delisted; some old splits unadjusted | 3 Oct 2026 |
| `reference/tejhq_adjusted_close` | TejHQ adjusted closes (adjusted only within an ISIN), from 2010 | 3 Oct 2026 |
| `reference/ss_close` | The SS store as a wide close table (page 1, mostly from Sep 2022) | 3 Oct 2026 |
| `prices/screener/max_history` | Screener's full chart history, weekly before the latest year, from 2000, 1,345 stocks | 3 Oct 2026 |

Each is also on the `data-latest` release (`ref_*.parquet`,
`screener_max_history.parquet`) and in the owner's local backup,
`C:\Users\Quali\Paresh_reference_backup\2026-10-03\` (with NSE's raw yearly
action lists 2008 - 2026, TejHQ's action files and the audit outputs). The
release also carries `ref_nse_action_list_api_2008_2026.zip`,
`ref_long_price_audit_2026-10-03.zip` and `ref_marketlens_sectors.csv`.
Published by hand with `r2_publish_release_asset.yml`.

_Current list (17 Nov 2026, `scripts/r2_retention.py`):_
- `prices/screener` keeps 7 dates plus month-ends.
- `prices/ss` (the SS store, one whole-history file published each weeknight by
  `ss_sync.yml`) keeps its newest 3 dates, no month-ends.
- `snapshots/daily_history` (the Market and Sectors daily history, ~11 MB a night from `nse_long_prices`,
  S304 B, 13 Dec 2026) keeps its newest 2 dates, as the long file it is built from. The app reads only the
  newest, and builds the history itself when that copy is missing, so no deletion here can change a page.
- Protected but thinned (`PROTECTED_KEEP_NEWEST`), each copy being the whole
  table: `bse/daily` keeps its newest three (user, 28 Dec 2026; one before that), `market_caps/nse_history` its newest
  two. (The 2026-09-18 revision was kept for the R2 acceptance until 17 Nov,
  when that check moved to the newest revision.)
- Protected, every date kept (`PROTECTED_SUPERSEDED_ONLY`): `snapshots/rankings`,
  `_nano`, `_combined` and, since 21 Nov 2026, `_1000` (the Nifty 1000 system,
  S175) drop only superseded revisions within a date.
- After a deletion the recovery audit re-reads every one of these
  (`deleted_from()`), not only `RETAINED_DATASETS` as before 17 Nov.
`prices/yahoo*`, `app/prices_*` and `snapshots/application` are retired and
deleted whole. The NSE datasets (`nse/prices_daily` back to 2010,
`nse/corporate_actions`, `nse/corporate_actions_history`, `nse/closed_days`,
`nse/market_caps`) are one file per day or per year and keep full history.

How it is applied (`scripts/r2_retention.py`, workflow `R2 retention`):

1. **Dry run by default.** A push to the script, and any dispatch without
   `apply`, only prints the plan: the dates kept and dropped, every key to be
   deleted, and `RETENTION_DELETE_COUNT`.
2. **Deleting needs `apply=true` and `expect_deletes`** equal to that count. If
   the archive changed since the dry run, the counts differ and nothing is
   deleted.
3. **The newest date is always kept,** so every "current" reader resolves
   exactly as before. Research pins are made from current, so they survive too.
4. **Only keys directly under each dataset are considered.** `prices/yahoo/raw`
   and `prices/yahoo/bootstrap` never match.
   - A payload is deleted only if it sits under its own dataset/date path and no
     kept manifest names it.
   - A manifest pointing anywhere else makes the whole run refuse.
5. **Order:** the pointer first, then the manifests, then the payloads.
6. **The recovery audit runs after every apply.** It also lists, under each
   key root its manifests name, every payload no manifest names
   (`orphan_payloads`, a `::warning::` each): a run stopped between a manifest
   and its payload leaves one, and on a kept date no plan finds it (S264
   C12-021). It only reports; a payload on a root's newest date is left out,
   since a publish writes its payload before its manifest.
7. **Newest revision per kept date** (owner, item 7). A date can be
   republished several times a day, which is about 5 revisions per date today.
   On each kept date, every revision goes except two:
   - the one `current.json` names;
   - the one `resolve_latest_revision()` picks (newest `created_at`).

   These two are nearly always the same. Keeping both means neither reader
   changes its answer.
   - If a date's pointer or `created_at` values cannot be read, that date is
     left whole and printed as `SKIPPED`.
   - Superseded revisions count toward `SUPERSEDED=`.
8. **Weekly dry run:** Sunday at 03:17 UTC. It is watched by the scheduled-failure
   alert, so a refused plan raises an issue.

The month-end copies are the archival strategy that the conditions above ask
for.

**Deletion runs weekly** (`r2_retention.yml`, Sundays) since the owner confirmed the dry-run list; on 15 Nov 2026 it freed 291.0 MB (run 43705741007), and the recovery audit after it passed.

## Recovery

1. Enumerate archive/manifests/**/current.json.
2. Resolve each current pointer through R2DatasetReader.
3. Verify manifest schema and revision identity.
4. Verify object HEAD size and full object SHA/byte count.
5. For a pinned research run, resolve its exact dataset/as_of/revision SHA, never current.json.
6. If the current pointer is damaged but an immutable manifest exists, recover by explicitly selecting the verified immutable revision. Do not overwrite historical revisions.
7. Re-run the recovery and continuity audits after repair.

The recovery audit is read-only and therefore safe to schedule routinely.

### `snapshots/application` is no longer published (owner, 2026-09-25)

`prices.parquet` is a 2-year cut of `prices_full.parquet`, which is already
archived as `prices/yahoo`. The app reads `prices.parquet` from the release
asset, and nothing ever read it from R2. So the daily sync stops sending it to
R2. Its 14 existing copies (137 MB) stay in place until the owner deletes them.
Until then, retention still trims their superseded revisions.
