# Deletions waiting on the owner

Owner, 11 Nov 2026: *"Record items which required delete as I am on mobile and
can't do it, whatever possible please delete it."*

## S264 dead code (removed in the repository, 2 Dec 2026; restorable from git)

Owner, S263 (A): "clean repo with only usable code"; "Approved all". Group 5 of `docs/archive/CODE_AUDIT_2026-12-02.md`
(66 findings). Each removal was checked by grep over src/, app.py, scripts/, tests/, static/ and the workflows; the
ranking contract has no source hash, so no published ranking is invalidated.

**Removed (files):** `research/` (README and two scripts, which read the `prices.parquet` retired 22 Nov),
`scripts/build_market_cap_history.py` and its test (`market_caps/nse_history` retired by the owner, S224 (d)),
`scripts/s224_r2_copies.py` and its `s198_measure.yml` step (S224 closed 28 Nov), `tests/test_market_questions_view.py`
(no test in it), `tests/test_price_field_extraction.py`. Moved: `src/engine/momentum_crash.py`,
`scripts/research_lookback_sweep.py` and `scripts/research_regime_sweep.py` to `scripts/research/`;
`tests/test_aria_tables.py` to `tests/test_exit_watch_ema_room.py` (the one test with a reader).

**Removed (code with no production reader):** `PortfolioOptimizer` and `volatility_target`; page_kit's `page_nav`,
`page_nav_html`, `spark_img`, `pts`, `pct`, `callout`, `badge`, `headline`; the footer's freshness ribbon;
lw_chart's unused colours and `render(key)`; `FORMAT_MAP`, `fmt_weekday`, `_unusedTable`; Dashboard's `brief_book`,
`_trail_cell` and the never-shown book headings; Portfolio's `page_parts`, `book_size_words` and five unread
history keys (including a month-end max drawdown shallower than the daily one the page shows); Sectors' and
Qualified's `_leader_link`, `_pct`, `_tone` and two unread board fields; the backtest's two underwater durations
and lag-1 autocorrelation; the stock chart's candle path (no source has an open, high or low since Yahoo went);
`last_downloadable_session`, `join_prices`, `is_confirmed`, `nse_levels_present`, `buy_orders`, `face_values`,
`read_current_parquet`, `read_historical`, `read_membership_as_of`, `build_market_caps`, `joined_renames`,
`nse_adjusted.SERIES`, `WeightMethod`; flags nothing read (`FORCE_FULL`, `build_benchmark_indices --strict`) and
unused arguments (`industry_months`' benchmark, `next_rebalance`'s `held`, `combos_factorial`'s value path).

**Kept, with the reason:** `R2Archive.get_file` (`bse_daily.yml` reads the store with it; it now writes atomically);
`membership_from_frame` (`r2_membership_live_validation` reads it); `investigate_raw.py` (DATA_CORRECTNESS cites it);
the backtest's `calmar` and `cost_drag_total` (research scripts read them) and its two `h_days` fallbacks (not
proven unreachable by a test; NaN would change a figure if reached); Sectors' `Stocks`, `6M Return` and singles
(`sectors_mockup_figures.py` reads them).

**Removed (CSS, C06-022 and C08-040):** every rule whose class, Streamlit test id or BaseWeb part nothing on any page
draws. page.css went from 165 class names to 72 (1,496 lines to 894), HOME_CSS from 147 to 105, and six rules went
from four other page stylesheets and three selectors from the warning-icon list. Among them: the Exit watch, the
old Actions rows, the Sectors leaderboard, the top-50 cards and the v6-v8 Dashboard's cards, bars and groups; the
st.metric, st.tabs, sidebar and st.dataframe styles (the app calls none of those widgets); and every rule on a BaseWeb
part (`data-baseweb="select"` and the like), since Streamlit 1.67 draws its inputs with react-aria and its bundle has
no BaseWeb attribute at all.

Proof, main against the change on 2 Dec:
- Markup: every page, in all four systems and on an iPhone 13, carries the same classes and test ids. No removed name
  is in any page's markup.
- Computed style: every rendered element and its `::before` and `::after` is the same on all 12 pages, at 1,400 px
  and on the phone.
- Screenshots: the full-page screenshots are identical but for 7 pixels on the Watchlist at 1,400 px, none more than
  1 of 255 off in any colour, where every computed style is the same.

Kept, though no page drew them on 2 Dec: states a page shows only sometimes (the stale-data notices, the warning pill,
the empty states, the Watchlist's list (empty in the local data), Sectors' one-sector note, the Dashboard's calendar
check). `tests/test_css_classes_have_a_producer.py` fails on a rule whose class nothing draws.

**Removed in group 6 (remnants, 2 Dec):** `config.PRICE_HISTORY_PERIOD` and `PRICE_ARCHIVE_PERIOD` (the Yahoo download windows; only their own test read them, removed with them); `nse_sample_check --yahoo` and its Yahoo columns; the Screener table's twin price spans and their `.px-d`/`.px-m` rules (both held the same figure); the unused `s_ema20` colour token; `MomentumEngine._precompute_signals`' two unread arguments; unused parameters in the Market page's questions; the mock-ups of 16-20 Nov moved to `docs/archive/mockups/`. `PRICES_FILE` and `MCAPS_FILE` are kept: `sync_data.py` and the Configuration page still read them.

**Removed in group 3 (units and formats, 3 Dec):** the two local `_mb` helpers in `scripts/r2_inventory.py` and `scripts/r2_retention.py`, which printed binary megabytes (n / 1024²) beside decimal gigabytes. Both scripts now import `src.storage.r2.megabytes`, which prints decimal MB, the unit R2 bills in (C12-011). Also removed: an unused `turn` line in `scripts/research/residual_momentum.py` (C14-020).

**Removed in round 19 (3 Dec, S266):** `actions_page.page_parts`, which nothing called (`render` draws the same sections itself, with widgets between). After the freeze: `membership_history.record_snapshot` and `india_today` in `src/core/membership_history.py` (X00-011; every live `record_snapshot` call is `src.engine.membership`'s); tests pin them until then.

**Removed in group 7 (silent failures, 3 Dec):** `indices_loader._has_symbol_column`, replaced by `_list_problem`, which also asks for an industry column and enough rows (C02-007); nothing else read it.

**Removed in round 23 (after the 1-5 Dec freeze):** `--with-nifty-1000` (C10-036), from `daily_sync.yml`'s two calls and from `build_weekly_fill_extra.py`: it did nothing since 23 Nov, when the Nifty 1000's members outside the 750 became the default set. Each workflow's own commit-and-push loop, 15 of them, for `scripts/commit_and_push.sh` (K01-014).

**Not dead:** `fill_from_backup`'s NSE-session branch (C02-030) is not dead: measured 2 Dec, 745 of
Total Market's 751 stocks are within 1% of Screener, so the 2 Dec session cleared its 98% gate at 99.2%. Kept.

**Removed in round 21 (3 Dec, duplicates):** `src/loaders/index_levels.py` (`nse_benchmarks`, a second reader of `data/benchmarks.csv` that skipped the pack; Market and the Dashboard read `benchmark_store` now, C02-001); `actions_view._session` and `_sessions_between` (`datasets.sessions_between` does the same count, C08-015).

**Owner, 4 Dec 2026: retire the first, second, third and sixth items below.** `fetch_nse_history.py` deleted 4 Dec; the
other three are workflow edits that go in after the 1-5 Dec freeze; they were made 4 Dec, with `decile_research.yml`
(C14-013), and are listed below. Still the owner's: `owner_cleanup`. The evidence files: see "Documents deleted 24 Dec 2026" below.

**Removed in S264 batch B (4 Dec 2026, owner's approval; restorable from git):** the workflows
`.github/workflows/r2-historical-evidence-bootstrap.yml` (C12-010), `.github/workflows/weekly_full_sync.yml` with
`tests/test_weekly_full_sync_publishes.py` (T04-018) and `.github/workflows/decile_research.yml` with
`scripts/research/decile_split.py` and its one test (C14-013), all retired; the step "Screener store history across R2
revisions" of `r2_observed_trading_sessions.yml` (C12-022). Kept: `scripts/r2_historical_evidence_bootstrap.py` (a
test of the dual publication imports its `_membership_intervals`, and a hand run can rebuild the set),
`scripts/r2_screener_history.py` for hand runs, and every stored R2 revision.

**For the owner (keep or delete):**
- `scripts/fetch_nse_history.py` (C11-018): no workflow runs it, and `nse_collect.py` fills R2 with the same bundles.
  **Deleted 4 Dec** (owner); `NSE_PRICE_BASIS.md:55` now names the cache `fetch_days` writes.
- The R2 historical-evidence job (C12-010): it publishes six datasets after each sync, and only the freshness check
  and the manual final acceptance read one of them. **Retired 4 Dec** (owner), with the freshness check's two entries.
- `weekly_full_sync.yml` (T04-018): runs only by hand since 24 Nov 2026, and its `FORCE_FULL` went with Yahoo. **Retired 4 Dec** (owner), with its test.
- The ATR columns (T04-013, with C09-041): **removed 4 Dec** under the owner's 22 Nov 2026 "we don't have exit or SL so remove it": `ATR_DERIVED_COLUMNS`, the engine's ATR, Stop Loss and Chand Exit, the Screener's Exits group, the ranking's `intraday` flag and the tests that pinned them. No source the app ranks on had an intraday high or low since Yahoo went, so no published table carried them and no figure moved.
- `scripts/owner_cleanup.py` and `owner_cleanup.yml` (T02-015), once the clean-up they plan is done.
- `scripts/r2_screener_history.py` (C12-022): written for one September 2026 question (the observed-session archive
  held 1000 dates on 21 Sep and 720 on 25 Sep; its docstring), and answered. It still runs after every overnight
  Screener sync (`r2_observed_trading_sessions.yml`, step "Screener store history across R2 revisions"), downloading
  and parsing every retained `prices/screener` revision in full (14 dates, 122 MiB on 2 Dec, `RESOURCES.md`; a
  number that grows by 12 month-ends a year) and printing a table to the log. Nothing reads its output: the next
  step builds from the release file and `check_observed_sessions.py` does the check. Its readers in code are its own
  test and a comment in `r2_session_continuity_audit.py` that cites `describe_store`. Recommend taking the step out
  of the workflow (a .github change, after the 1-5 Dec freeze) and keeping the script for a hand run; or delete it
  with its test, `RESOURCES.md:447` and the workflow's path trigger. **Step removed 4 Dec** (owner: the script stays).
- Evidence files no code reads (X00-005): `reports/**` (16 CSVs, Oct 2026), `nse_index_rebuild/current/*.csv`,
  `rules/ambiguities.csv`, `reference/scribd_*.txt`, `docs/archive/S237/*.jpg`. **Superseded 24 Dec 2026, see the end of this file.** Recommend keeping them: they
  are the record behind decisions already taken.
  **Kept (owner, 11 Dec 2026: "Keep them").** Counted that day: 41 files, 1.6 MB (`reports/` 20: 17 CSV and 3 md; 8 + 1 + 1 under
  `nse_index_rebuild/`; 11 screenshots). Not on the deletion list.

## S212 branches (owner, 23 Nov 2026, PR #640: groups A and B deleted, group C kept as `archive/<branch>` tags)

This session cannot push tags or delete branches (proxy 403), so `owner_cleanup.yml` does it on GitHub's runner
(27 Nov). `.github/cleanup/archive_tags.tsv`: the 15 group-C branches, each tagged at its listed tip, the tag read
back, then the branch deleted. `.github/cleanup/branches.tsv`: 13 merged or closed branches. Every tip read 27 Nov and
unchanged since 23 Nov; all are bundled into the 90-day artifact first. Kept off the list: `ccr-681026d4-y7db8l` and
`ccr-5b2956f6-7ybas4` (coordinating sessions' branches, protected by `tests/test_owner_cleanup.py`). Run: dry run,
the owner reads the plan, then `delete`.
**Done 27 Nov 2026** (owner: "Yes"): dry run 45955640700 planned 28; delete run 45956749746: 15 tagged and deleted, 13 deleted; 14 heads left, 15 `archive/*` tags; bundle artifact `unmerged-branches-bundle` 15179635262 (90 days).

## S224 (d) clean-up (owner, 24 Nov 2026: "Yes")

- **R2 `market_caps/nse_history`, `market_caps/nse_snapshot`, `prices/ss`, `nse/source_checks`**: nothing reads them
  (DATA_AUDIT_2026-11-24 b4, b6, b7). Writers stopped in the same PR (`r2_market_cap_history.yml` removed, the
  bootstrap's snapshot step, `ss_sync`'s R2 step, `nse_collect`'s check publish); in `RETIRED_DATASETS`, protection
  lifted for these names only (`RETIRED_BY_OWNER`). Deleted by a dispatch of `r2_retention.yml` with `apply` and the
  dry run's count, after the merge. **24 Nov:** merged in #680 (ea662a6); dry run 45454590953 planned 399 keys, 225.6 MB (the four: nse_history 9, nse_snapshot 132, prices/ss 9, source_checks 181; routine pruning 68). **Done 24 Nov:** apply run 45455963163 deleted them (the plan matched 399, the apply step refuses otherwise), recovery audit after it passed. `prices/ss` was kept on 22 Nov (4.2); the 24 Nov yes replaces that.
- **Kept, not deleted:** the membership set (`indices/membership/*`, `indices/constituents/*`,
  `universes/point_in_time`, b5, ~8 MiB). It has no reader today, but it is point-in-time evidence that can't be
  downloaded again, and S197/S198's membership builder is its reader in December. Approved by the owner, 24 Nov 2026 ("Ok for all").

## S195 clean-up (owner, 22 Nov 2026: "go with your recommendations")

`docs/RESOURCES.md` section 4 has the evidence for each.

- **R2 `calculations/rankings`** (25 MiB, retired 16 Nov) and **`indices/prices/research`** (7 MiB, retired
  22 Nov): in `RETIRED_DATASETS`, protection removed for them only. The retention workflow plans on merge (dry run);
  the deletion is a dispatch of `r2_retention.yml` with `apply` and the dry run's `RETENTION_DELETE_COUNT`.
- **Release `reconcile_*`** (six files, 0 downloads each): `ss_sync.yml` stops uploading them; listed in
  `owner_cleanup.py` at their 22 Nov size and downloads. Deleted by an `owner_cleanup.yml` run (dry run first).
- **Branches** `claude/friendly-hawking-0fp25l` (Watchlist WIP, merged in #619) and `claude/laughing-cray-ynqt45`
  (S195 draft, merged via #620): owner, 22 Nov 2026, "delete both branches". In `.github/cleanup/branches.tsv`;
  the same `owner_cleanup.yml` run bundles and deletes them.
- **Done 22 Nov 2026:** R2 retention dispatch 45051716173 deleted 514 keys (446 for the two datasets, 68 routine
  weekly pruning), recovery audit PASS; `owner_cleanup.yml` run 45051454256 deleted the six `reconcile_*` assets and
  the two branches (8 deleted, 0 failed; branches bundled first).
- Not deleted, by the same answers: `prices/ss` (4.2), `prices_full.parquet` (4.3, its premise was wrong),
  the evidence set (4.5), the three git records (4.8).

## RRG (removed 21 Nov 2026, S169): nothing waits on the owner

The page and its code were deleted in the repository by #587 (`ab5adc7`), which
needed no owner step: `src/ui/views/rrg_view.py` (with `compute_rrg_data` and
`render_rrg_view`), `render_rrg_chart`, `_build_rrg_html` and `rrg_summary` in
`src/ui/charts.py`, the RRG rules in `src/ui/theme.py`, `_page_rrg` in `app.py`,
and `tests/test_rrg_centre_is_the_benchmark.py` and
`tests/test_rrg_missing_data_integrity.py`. It had **no data of its own**: it read
the ranking's prices and `fetch_benchmark_history`, so there is no R2 prefix,
release asset or `data/` file to remove for it.

Kept on purpose, as the evidence for the removal: `docs/RRG_ANALYSIS_2026-11-21.md`,
`docs/archive/RRG_REQUIREMENTS.md` (marked superseded), `scripts/research/rrg_vs_stockcharts.py`
and `scripts/research/fetch_sector_index_closes.py`.

Left in the code (a tidy-up, not a deletion for the owner; checked 22 Nov): the
`QUADRANT` column badges in `src/ui/theme.py`'s table renderer, which no table
now has; the docstring of `src/ui/charts.py` ("Stock chart and the Relative
Rotation Graph") and the comment on `BENCHMARK_SYMBOL_N50` in `src/core/config.py`
("offered beside it on the RRG").

Not RRG, but next to it: the R2 dataset `indices/prices/research` and its job
`r2_nse_index_prices.yml` (NSE sector and size indices, in practice Screener's
charts) have no reader: the one function that read them,
`src/loaders/index_levels.fetch_index_levels`, was deleted with the old Dashboard
in #601 (S179), and
`scripts/r2_inventory.py` still requires the dataset fresh. Retiring the job is
TODO S168 (c), **done 22 Nov 2026** (job, script and test deleted; dataset out of
`DAILY_DATASETS`). Its stored revisions sit under `indices/`, which
`scripts/r2_retention.py` protects, so removing them would be an owner decision
and a change to that list, not a clean-up run.

## Done, 15 Nov 2026

Run 43674615797 (`owner_cleanup.yml`, mode delete, on `fc976c8`) ended
**"done: 235 deleted, 0 failed"** after a dry run (43671866353) that listed the
same 235 with 0 skipped: 233 merged branches (321 branches before, 88 after; none
of the listed ones left; `main`, `agent/*`, stage4b, the backup and the three
open-PR branches all still there), the R2 prefix `scratch/bse_bhavcopy_2026-10-03/`
(23 objects, 1,221.8 MiB) and the release asset `tmp_session_2026-10-03.zip`.
Items 1 and 2 below are therefore done; they are kept for the record.

Still the owner's call, one by one: 69 branches holding unmerged work
(`Sandbox`, `redesign-v2*`, `feat/r2-*` and others, listed with their evidence
in the 15 Nov classification), and `history_backtests.zip` (3.3 MB, 7 Oct, named
nowhere in the code or docs).

## Third batch (15 Nov 2026): the branches of two closed PRs

Owner, 15 Nov: "Yes add both branches to the clean-up job", then "Delete them if you can". **Done.** Dry run 43708207307 listed "2 to delete, 0 skipped by a check, 4 already gone". Delete run 43708240986 first backed both branches up into the artifact `unmerged-branches-bundle` (28,280,240 bytes, expires 13 Feb 2027), then ended "done: 2 deleted, 0 failed". The repository has 17 branches.

| Branch | Tip | Why |
|---|---|---|
| `ccr-cd46f9c8-zksr9j` | `58373e2` | PR #511, closed and replaced by #535. Its tip is main's own #535 commit, so it holds nothing unmerged |
| `claude/investment-platform-audit-djf1we` | `d4db9b3` | PR #513 (the Dashboard design audit), closed. Owner: "drop it entirely". The delete run bundles it first, so it can be restored for 90 days |

Each is deleted only if its tip still matches the sha above and no pull request is open on it.

## Second batch (15 Nov 2026): the unmerged branches and `history_backtests.zip`

**Done.** Dry run 43677292481: "70 to delete, 0 skipped by a check, 2 already gone".
Delete run 43677526783: backup first, artifact `unmerged-branches-bundle`
(22,790,482 bytes, expires 13 Feb 2027), then **"done: 70 deleted, 0 failed"**.
The repository now has 19 branches: `main`, the ten `agent/*`, the stage4b
branches, `archive/probe-test`, `audit-backup-20260831`,
`fix/r2-membership-test-live-change` and the three with open pull requests.
Nothing is left on this page for the owner.

Owner, 15 Nov: *"Yes delete it"*. `.github/cleanup/branches.tsv` now lists the 69
branches that hold work never merged (24 with no PR, 45 whose PR was closed
unmerged; each with its tip sha), and `owner_cleanup.py` adds
`history_backtests.zip` (3,311,385 bytes, 3 downloads, 7 Oct 2026, named nowhere).

**Backup first.** A delete run bundles every listed branch into the artifact
`unmerged-branches-bundle` (kept 90 days) before deleting anything: 69 heads,
about 22 MB (built and verified locally on 15 Nov). To restore one:

```sh
# download the artifact from the run page, unzip it, then in a clone:
git fetch /path/to/unmerged-branches.bundle "refs/backup/<branch>:refs/heads/<branch>"
git push origin <branch>
```

## The one-tap way (15 Nov 2026)

Owner, 15 Nov: *"Build the one-tap clean-up job."* GitHub's own runner can do
what the cloud session cannot, so `.github/workflows/owner_cleanup.yml` does items
1 and 2 below plus the 233 merged branches, from a phone:

1. Open **github.com/Pareshking/Paresh/actions/workflows/owner_cleanup.yml**.
2. Tap **Run workflow**, leave *mode* on **dry-run**, tap the green **Run workflow**.
3. Open the run and read the log: one line per item, `delete`, `skip` (a check
   failed, with the reason) or `gone`, and a total. Expect **235 to delete**:
   233 branches, the R2 prefix and the asset.
4. If that is what you expect, run it again with *mode* = **delete**.

`scripts/owner_cleanup.py` re-checks each item when it runs and skips, never
forces, anything that changed: a branch someone pushed to since 15 Nov, or one
with an open pull request; an R2 prefix that is not exactly 23 objects and
about 1,221.8 MiB; an asset that is no longer 10,851,823 bytes with 0
downloads. The branch list is `.github/cleanup/branches.tsv` (each a merged PR
whose branch tip is still the PR's head, or a branch with no commit off main;
checked against all 506 PRs). Not in it: `main`, `agent/*`, stage4b, backups,
the three branches with open PRs, and 69 branches holding unmerged work, which
are the owner's call one by one. A deleted branch can be restored from its PR
page ("Restore branch").

---

Nothing on this page could be deleted from the cloud session. Both items are
outside what it can reach, for two different reasons, both verified on 11 Nov:

- **R2** — no credentials at all. `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`,
  `R2_ACCOUNT_ID`, `R2_BUCKET` and `R2_ENDPOINT` are all unset in the
  container, so no object can be listed, let alone removed.
- **GitHub release assets** — refused by the platform, not by a missing
  permission we could grant:
  `HTTP 403: Creating, editing, or deleting releases is not permitted for this
  session type.`

Each item below states what it is, why it is safe to remove, **what to check
before removing it**, and the exact command. Check first in every case: a
deletion that turns out to be wrong cannot be undone, and two of the three
candidates originally on this list did not survive their own check.

---

## 1. The BSE scratch prefix on R2 — 1,221.8 MiB, 39% of the bucket

`scratch/bse_bhavcopy_2026-10-03/` — 23 objects: 19 raw tar files, the built
table, the gap CSV, `status.csv` and `MANIFEST.json`.

**Why it is safe.** The alignment work it was created for has shipped: the BSE
fill of NSE-only gaps (S38), the ISIN-first `bse_fill.map_code` the gap audit
now shares with the fill (S52/S53), and `bse_daily.yml` keeping both the
release asset and `archive/bse/daily` current. Nothing under the prefix is a
live source — the table is superseded, the gap CSV is rebuilt on every
long-file build, and the raw tars are re-downloadable with
`scripts/bse_bhavcopy.py --mode download`. It sits outside every dataset
`scripts/r2_retention.py` knows, so nothing prunes it and nothing reads it.

**The one thing that used to block it is already fixed.**
`.github/workflows/bse_daily.yml` seeded from
`scratch/bse_bhavcopy_2026-10-03/bse_daily.parquet` as its third fallback;
since commit `b4f7111` it exits with an instruction to re-run with `full=yes`
instead, so deleting the prefix cannot cause a silent eighteen-year
re-download.

**Removed 15 Nov 2026** (no longer true): `.github/workflows/bse_bhavcopy_r2.yml`
carries this prefix as its *default input*. That is the dispatch-only job which
*wrote* the scratch. It never runs on its own and it writes rather than reads,
so it does not block deletion — but dispatching it would recreate the prefix.

**Check, then delete** (needs the R2 credentials):

```sh
# 1. Confirm what is there: expect 23 objects, 1,221.8 MiB
aws s3 ls --recursive "s3://$R2_BUCKET/scratch/bse_bhavcopy_2026-10-03/" \
  --endpoint-url "$R2_ENDPOINT"

# 2. The same command as a removal, without removing anything
aws s3 rm --recursive "s3://$R2_BUCKET/scratch/bse_bhavcopy_2026-10-03/" \
  --endpoint-url "$R2_ENDPOINT" --dryrun

# 3. For real, once step 2 listed exactly what step 1 did
aws s3 rm --recursive "s3://$R2_BUCKET/scratch/bse_bhavcopy_2026-10-03/" \
  --endpoint-url "$R2_ENDPOINT"
```

---

## 2. One dead release asset — 10.85 MB

`tmp_session_2026-10-03.zip` on the `data-latest` release: **10,851,823 bytes,
0 downloads**, untouched since 2026-10-03. `docs/archive/AUDIT_PLAN.md` mentions it
only as an observation that it is waste; nothing reads it, and no workflow
names it.

```sh
gh release delete-asset data-latest tmp_session_2026-10-03.zip \
  --repo Pareshking/Paresh
```

---

## What came off this list, and why

**`ref_long_price_audit_2026-10-03.zip` is NOT dead — do not delete it.** It
was on this list as the second "dead asset" (330,498 bytes, 0 downloads,
superseded by `long_price_audit_latest.zip`). Reading
`docs/R2_RECOVERY_AND_RETENTION.md` before deleting showed otherwise: it is
named there as part of the deliberately retained 3 October reference set,
beside `ref_nse_action_list_api_2008_2026.zip` and `ref_marketlens_sectors.csv`,
mirrored in the owner's local backup. The `ref_` prefix is the convention for
reference evidence. `long_price_audit_latest.zip` is the rolling current audit,
which does not replace a dated snapshot. Zero downloads is what you expect of
an archive.

So the figure of "two dead release assets, 11.18 MB" was wrong: it is **one
asset, 10.85 MB**.

**`nse_index_rebuild/` stays** (owner, 11 Nov 2026). 12,101 KB of the
repository's 25,689 KB, 1,314 of its files NSE announcement text. It is live —
read by `src/engine/index_universe.py`, two scripts, two workflows and a test —
and it is what makes the membership history defensible. The 20%-less-space
target was dropped rather than paid for out of this.

**Two empty files were deleted** (`nse_index_rebuild/announcements/dl.log` and
`dl_old.log`, 0 bytes each, referenced by nothing; `*.log` now ignored). Across
2,046 tracked files a reachability audit found nothing else worth removing:
0 of 105 `src` modules are unimported, and every script with no caller is
either a documented hand-run tool or named by description in a spec.

## Documents deleted 24 Dec 2026 (S312)

Owner, 24 Dec 2026: "Delete most of the things don't require, even we have unnecessary documentations etc in repo". 98 files, none read by code,
a test or an open TODO row: superseded audits (V1, adversarial, Sep and Nov), S264's per-batch write-ups, coverage lists and applied
patches, the S198 patch, mock-ups, old handovers, answered owner questionnaires, before/after lists, and research briefs whose decisions
are in the requirement files. All are in git at `c16bb2b`. Kept: the launch's records (S278, S198E plan, the 23 Dec audit), and every file a test or script names.

The same day the owner reversed 11 Dec's "Keep them" (S264 X00-005) for the evidence files below ("Yes, delete the screenshots and CSVs"): the 11
S237 screenshots and the 17 CSVs under `reports/`; the written reports stay. **Not deleted, and not dead:** `nse_index_rebuild/current/*.csv`.
X00-005 said nothing reads them, but `nse_index_rebuild/reverse2.py` and `trace.py` build their names at run time.

## Branches, 24 Dec 2026 (done: 17 deleted)

User, 24 Dec 2026: "You need to delete branches which are not required or all, review it". A cloud session may not delete a branch or push a
tag (HTTP 403, tried that day), so the reviewed branches went into `.github/cleanup/` and the user ran "Owner clean-up (one tap)" the same
day: dry run 51525300862 ("17 to delete, 0 skipped"), delete run 51525543871 ("17 deleted, 0 failed"). Checked after: the four branches
kept are there, the 11 tags point at the reviewed commits, and the run's artifact holds a backup until 24 Mar 2027.

Each branch was compared with main. None may be merged whole: the old ones are 193-542 commits behind and would put back older rules (S211's
branch dates the window rule 31 Dec, main 30 Dec).

| Branch | What it held | What happens |
|---|---|---|
| `ccr-5b2956f6-7ybas4`, `ccr-681026d4-y7db8l`, `ccr-2092d95e-svthk0`, `ccr-55032bde-bi6ypq`, `claude/live-faults-2026-12-02`, `claude/wonderful-mayer-il78mo` | Nothing that is not on main | Deleted |
| `ccr-b633a7d9-f1fqfl` (S211), `-s205`, `-s208`, `-s212`, `-s213`; `ccr-92ffad7f-tdg4o2` (S209) | Earlier versions of merged work (S211's also a December-only monitor script, never merged and due to go after 31 Dec) | Tagged, deleted |
| `ccr-edd9990a-number-format` | An unfinished draft of S173, done another way by 25 Nov | Tagged, deleted |
| `ccr-edd9990a-9t3v43` (#607, S187) | Its change is in S315's PR | Tagged, deleted (#607 closed) |
| `dependabot/pip/numpy-2.5.5` | numpy 2.5.5, taken on 23 Nov (#645) | Tagged, deleted |
| `ccr-225af36f-uukjt8` (S243) | Six indicators tested, 0 pass: carried to `docs/archive/INDICATOR_SEARCH_2026-11-28.md`. The Portfolio shadow table's code and the test script | Tagged, deleted; the table is HANDOVER item 2 |
| `ccr-f4456fda-j3oyd5` (S227) | `docs/FULL_AUDIT_PLAN.md`, 25 Nov, never run. The 23 Dec audit read the code; S312 cut the documents; S163 and S172 keep the data items | Tagged, deleted |
| `claude/handover-session-setup-7bd5zk`, `claude/codebase-forensic-audit-mwytwp` | Their notes are in S315's PR; both sessions are at work until the launch | Kept |

To read a tagged branch again: `git fetch origin tag archive/<branch>`.
