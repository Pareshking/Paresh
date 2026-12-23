# U07_storage_core: R2 storage, publish/retention, reload and caches, market time, NSE web, outside clock, git push

Reviewer U07, 23 Dec 2026, HEAD 0667d53. Read-only; nothing in the repository was written (`git status` clean after
every run). Scratch: `scratch:work/U07_storage_core/` (`retention_synth.py`,
`nse_web_display.py` from the first attempt, re-run and kept; `browser_answer.py`, `pack_dirs.py` new).

## 1. Coverage

"diff" = lines of `git diff 20701ae..HEAD -- <file>`; every file was read in full (lines 1-N).

| File | Lines | Read | diff |
|---|---|---|---|
| .github/workflows/app_pack.yml | 61 | 1-61 | 20 |
| .github/workflows/keep_awake.yml | 35 | 1-35 | 0 |
| .github/workflows/owner_cleanup.yml | 76 | 1-76 | 25 |
| .github/workflows/r2-focused-validation.yml | 108 | 1-108 | 66 |
| .github/workflows/r2-streamlit-production-gate.yml | 100 | 1-100 | 13 |
| .github/workflows/r2_archive_inventory.yml | 46 | 1-46 | 13 |
| .github/workflows/r2_final_acceptance.yml | 70 | 1-70 | 16 |
| .github/workflows/r2_membership_consumer_acceptance.yml | 49 | 1-49 | 13 |
| .github/workflows/r2_observed_trading_sessions.yml | 96 | 1-96 | 38 |
| .github/workflows/r2_publish_release_asset.yml | 72 | 1-72 | 11 |
| .github/workflows/r2_recovery_audit.yml | 62 | 1-62 | 24 |
| .github/workflows/r2_research_consumer.yml | 38 | 1-38 | 13 |
| .github/workflows/r2_retention.yml | 92 | 1-92 | 54 |
| .github/workflows/r2_session_continuity_audit.yml | 45 | 1-45 | 13 |
| cloudflare/clock/worker.mjs | 75 | 1-75 | 81 (new) |
| cloudflare/clock/wrangler.toml | 12 | 1-12 | 18 (new) |
| r2/consumers/__init__.py | 1 | 1 | 0 |
| r2/consumers/r2_historical.py | 60 | 1-60 | 28 |
| r2/consumers/r2_research.py | 79 | 1-79 | 0 |
| r2/consumers/r2_streamlit.py | 63 | 1-63 | 54 |
| scripts/_git.py | 39 | 1-39 | 45 |
| scripts/app_pack.py | 102 | 1-102 | 57 |
| scripts/commit_and_push.sh | 117 | 1-117 | 123 |
| scripts/keep_awake.py | 59 | 1-59 | 0 |
| scripts/owner_cleanup.py | 341 | 1-341 | 67 |
| scripts/r2_audit.py | 108 | 1-108 | 0 |
| scripts/r2_cost_audit.py | 40 | 1-40 | 0 |
| scripts/r2_historical_evidence_bootstrap.py | 257 | 1-257 | 58 |
| scripts/r2_inventory.py | 325 | 1-325 | 75 |
| scripts/r2_membership_live_validation.py | 55 | 1-55 | 0 |
| scripts/r2_publish.py | 72 | 1-72 | 391 (body moved to src/storage/publish.py) |
| scripts/r2_recovery_audit.py | 246 | 1-246 | 179 |
| scripts/r2_research_live_validation.py | 34 | 1-34 | 0 |
| scripts/r2_retention.py | 576 | 1-576 | 238 |
| scripts/r2_session_continuity_audit.py | 140 | 1-140 | 133 |
| scripts/resolve_rebase_conflict.sh | 83 | 1-83 | 89 |
| scripts/start_successors.sh | 31 | 1-31 | 37 |
| src/__init__.py | 6 | 1-6 | 0 |
| src/core/__init__.py | 3 | 1-3 | 0 |
| src/core/build_info.py | 89 | 1-89 | 16 |
| src/core/code_reload.py | 174 | 1-174 | 32 |
| src/core/datasets.py | 292 | 1-292 | 136 |
| src/core/disk_memo.py | 139 | 1-139 | 77 |
| src/core/http_headers.py | 53 | 1-53 | 59 |
| src/core/logger.py | 43 | 1-43 | 20 |
| src/core/market_time.py | 267 | 1-267 | 121 |
| src/core/memory.py | 291 | 1-291 | 68 |
| src/core/nse_web.py | 279 | 1-279 | 286 |
| src/core/startup_metrics.py | 366 | 1-366 | 83 |
| src/core/sync_all.py | 82 | 1-82 | 45 |
| src/engine/__init__.py | 3 | 1-3 | 0 |
| src/loaders/__init__.py | 3 | 1-3 | 0 |
| src/loaders/app_pack.py | 265 | 1-265 | 117 |
| src/storage/__init__.py | 22 | 1-22 | 0 |
| src/storage/manifest.py | 100 | 1-100 | 15 |
| src/storage/publish.py | 374 | 1-374 | 380 (moved from scripts/r2_publish.py, S264 C12-016) |
| src/storage/r2.py | 324 | 1-324 | 130 |
| src/storage/reader.py | 322 | 1-322 | 131 |
| app.py (lines 1-260 only, as briefed) | 260 | 1-260 | (not measured) |

Also read for context (callers/callees, not audited line by line): app.py 690-800, `src/loaders/shared_prices.py` 1-140,
`src/loaders/nse_long.py` 100-200, `src/loaders/nse_calendar.py`, `src/engine/freeze_bundle.py` 1-60 and 399-480,
`scripts/data_catchup.py` 75-90 and 260-445, `scripts/track_record_r2_copy.py`, `scripts/precompute_systems.py`, the
publish/commit steps of `screener_sync.yml`, `daily_sync.yml`, `nse_long_prices.yml`, `monthly_track_record.yml`,
`bse_daily.yml`, `fii_dii.yml`, `screener_catchup.yml`, and the callers of `nse_web` (`collect_fii_dii.py`,
`sync_nse_holidays.py`, `collect_results_calendar.py`, `nse_backfill.py`).

Correction to the brief (for the coordinator): `market_time.session_is_complete` settles a session at **16:00 IST**
(`SESSION_SETTLES`, market_time.py:26, 193). The 22:30 IST rule is `session_is_downloadable` (`DOWNLOAD_SETTLES`,
:215, 231). See cross-unit lead 2.

## 2. Findings

### U07_storage_core-01  The browser fallback's answer crashes every `nse_web.get` caller (`PageResponse` has no `raise_for_status`)
- Severity: S2
- Confidence: High (verified by execution)
- Where: src/core/nse_web.py:49-58 (`PageResponse`), :165-182 (`_browser_get`), :273-278 (`get` returns it); call sites
  scripts/collect_fii_dii.py:42-43, scripts/sync_nse_holidays.py:128-129, src/loaders/nse_backfill.py:193-198
- What: when plain requests and curl_cffi are both refused and the headed-browser fetch succeeds, `get` returns a
  `PageResponse`. That class defines only `__init__` and `json`. All three callers of `nse_web.get` call
  `r.raise_for_status()` immediately, so the one path that obtained NSE's data raises `AttributeError` and the job fails.
  ```python
  class PageResponse:            # nse_web.py:49
      def __init__(self, status_code: int, text: str, url: str = ""): ...
      def json(self): return json.loads(self.text)
  # collect_fii_dii.py:42-43
      r, _ = nse_web.get(API_PATH, page=PAGE, timeout=30)
      r.raise_for_status()
  ```
  (`session_for`'s browser session is used by collect_results_calendar.py:88-91, which reads only `status_code`,
  `content`, `json()`, so that caller works.)
- Evidence: `python .../work/U07_storage_core/browser_answer.py` (requests and curl_cffi mocked to 403, the page's
  fetch mocked to 200 + JSON):
  ```
  NSE /api/fiidiiTradeReact: answered by https://www.nseindia.in in the browser
  nse_web.get returned PageResponse 200 from https://www.nseindia.in
  has raise_for_status: False
  caller fails: AttributeError 'PageResponse' object has no attribute 'raise_for_status'
  ```
  `tests/test_s268_nse_browser.py` tests `nse_web` alone, never a caller after a browser answer.
- When it bites: NSE refusing GitHub's runners (it did 3-4 Dec, S268) in a way curl_cffi does not get past. Then
  `fii_dii.yml` loses the day's FII/DII report (perishable: NSE keeps only the latest, datasets.py:75), and
  `nse_reference_sync`'s `sync_nse_holidays.py` cannot load NSE's 2027 holiday list (S137, needed by 27 Jan).
  Launch-relevant: only if a block coincides with 30 Dec-5 Jan or the holiday-list window; the S268 fallback has never
  answered in production (HANDOVER S268: "First real test: the first refusal after the patch lands").
- Prior: S268 (built 4 Dec, untested live); S264 C01-025 is a different `get` fault (fixed). None found for this
  (grepped ALL_FINDINGS.tsv: nse_web, PageResponse, raise_for_status).
- Fix options:
  1. (recommended) Add to `PageResponse`: `ok`, `reason`, and `raise_for_status()` raising `requests.HTTPError` for
     status >= 400; add a test that drives each caller's call shape (`get` then `raise_for_status` then `json`)
     through a browser answer. About 10 lines plus a test, under an hour; no behaviour change on the plain path.
  2. Build a real `requests.Response` in `_browser_get` (`_content`, `status_code`, `url`, `encoding`). Same cost; ties
     the shape to requests' private attribute.
- Not checked: a real Chrome/Xvfb run on a runner (no network to NSE from here).

### U07_storage_core-02  The browser fallback works once per process: `DISPLAY` is left pointing at an Xvfb it has killed
- Severity: S3
- Confidence: High (verified by execution, Playwright and Xvfb mocked)
- Where: src/core/nse_web.py:85-93, 100-106 (`_playwright`), :167-177 (`_browser_get` closes the session after each
  host); workflows fii_dii.yml:38-43, nse_history_import.yml:71-78, nse_reference_sync.yml:36-43,
  results_calendar.yml:34-41 install `xvfb` but do not run under `xvfb-run`
- What: with no `DISPLAY` (a GitHub runner), `_playwright` starts `Xvfb :99` and sets `os.environ["DISPLAY"]=":99"`;
  `close()` terminates that Xvfb but leaves `DISPLAY` set. The next launch sees `DISPLAY`, starts no Xvfb, and Chrome
  fails with "Missing X server". `_browser_get` closes the .in session before trying .com, so on a runner the .com
  browser attempt always fails, and so does every later browser attempt in the same process
  (`nse_backfill.fetch_actions_year` calls `get` once per index and per year).
  ```python
  xvfb = subprocess.Popen([exe, ":99", ...]); os.environ["DISPLAY"] = ":99"     # :90-92
  ...
  finally: pw.stop(); if xvfb is not None: xvfb.terminate()                    # :104-106, DISPLAY not restored
  ```
- Evidence: `python .../work/U07_storage_core/nse_web_display.py`:
  ```
  NSE /api/x: https://www.nseindia.in answered the browser HTTP 403
  NSE /api/x: the browser could not ask https://www.nseindia.com (RuntimeError: Missing X server or $DISPLAY (DISPLAY=':99', running=[]))
  call 1: None
  DISPLAY after call 1: :99 X servers running: []
  NSE /api/x: the browser could not ask https://www.nseindia.in (RuntimeError: Missing X server ...)
  call 2: None
  ```
- When it bites: an NSE block that curl_cffi does not pass; halves the fallback for single-call jobs and disables it
  after the first call in multi-call jobs. Logged ("could not ask"), so not silent. Launch-relevant: as -01.
- Prior: none found (grepped: DISPLAY, Xvfb, xvfb in ALL_FINDINGS.tsv, TODO, HANDOVER).
- Fix options:
  1. (recommended) Start Xvfb once per process and keep it (module-level handle, `atexit` terminate), so every
     BrowserSession reuses it. About 8 lines.
  2. In `close()`, `os.environ.pop("DISPLAY")` when this call set it. 2 lines; each host still pays a fresh Xvfb and
     Chrome start (~3-4 s).
  3. Run the four steps under `xvfb-run -a`. Workflow-only; leaves the library fault for local use.
- Not checked: real Xvfb/Chrome behaviour on a runner.

### U07_storage_core-03  Extracted app packs are never removed from the temp directory
- Severity: S3
- Confidence: Medium (accumulation verified by execution; the cost depends on Streamlit Cloud's /tmp, not checked)
- Where: src/loaders/app_pack.py:155-164 (`_extract`), :201-208 (`refresh` switches `_STATE["dir"]`)
- What: each new pack is unpacked into `<tmp>/app_pack/<revision[:16]>/` (3.34 MB of files today) and nothing removes
  earlier revisions' folders. A process lives across pulls (only reboots restart it), and a new pack is published
  after most writer runs.
- Evidence: `python .../work/U07_storage_core/pack_dirs.py` (fake reader, three packs):
  `extracted pack dirs on disk: 3 bytes: 7890000`. Pack size measured on the checkout:
  `total MB 3.339835` (36 files), zip 0.687 MB. Rate: 178 commits touching `app_pack.FILES` from 1 to 22 Dec
  (`git log --since=2026-12-01 -- <FILES>`), 8.1 a day, so up to about 27 MB a day, ~190 MB a week without a reboot.
- When it bites: a long-lived process; if /tmp is memory-backed it counts against the ~2.7 GB limit the memory guard
  defends (memory.py:247-258). Not launch-specific.
- Prior: none found (grepped: app_pack, _extract, rmtree).
- Fix options:
  1. (recommended) After a successful switch, `shutil.rmtree` sibling folders other than the new one and the one just
     replaced (a thread still reading the previous pack keeps its files). About 6 lines.
  2. Extract into a fixed `current/` folder by atomic rename. More change, same result.
- Not checked: whether Streamlit Cloud's /tmp is tmpfs; the live process's actual folder count.

### U07_storage_core-04  The shared price frames' disk copy keeps two keys, but each system is its own key
- Severity: S3
- Confidence: Medium (by reading; key construction and keep count quoted)
- Where: src/core/disk_memo.py:28, 120-122; src/loaders/shared_prices.py:106-111; app.py:712-731, 760
- What: `resolved_prices` is keyed on the system's symbols (`symbols_key = _symbols_hash(symbols)`, app.py:760) and the
  in-memory cache holds 4 (`max_entries=4`, app.py:712), but the disk copy keeps the two most recently written or read
  keys per name (`KEEP = 2`). From January there are three ranked systems (750, 1000, Ultra Nano) plus Combined's
  read-only ledger. A reader who opens two other systems evicts the 750's disk copy, and the next data-only cache drop
  rebuilds it (S304 A: 6.9 s live, against a 1.3 s hit).
  ```python
  KEEP = 2                                                          # disk_memo.py:28
  for old in kept[KEEP:]: old.unlink(missing_ok=True)               # :121-122
  ```
- When it bites: the first default-system visit after a data commit that changes no price input, whenever two other
  systems were opened since; it works against S304 A's bar ("`resolved_prices_disk: hit` on the first visit").
  Production QA does not switch systems (no `system=` in production_qa.py), so QA readings will not show it.
- Prior: S304 A (built 17 Dec); none found for the keep count (grepped: disk_memo, KEEP).
- Fix options:
  1. (recommended) A per-name keep (`get(..., keep_n=4)` for `resolved_prices`), matching the in-memory 4. 3 lines;
     costs disk: four pickles of the shared frames (size not measured here; the frames are ~35-50 MB in memory per
     app.py:716-719).
  2. Leave as is and say in S304 that the hit applies to the last two systems used.
- Not checked: pickle size per system; whether /tmp is memory-backed (as -03).

### U07_storage_core-05  After every data commit the pages read the previous app pack for minutes, then every cache is dropped a second time
- Severity: S3
- Confidence: High on the mechanism (by reading), Medium on the size of the window (app_pack run time not measured)
- Where: src/loaders/app_pack.py:80 (`REFRESH_S = 15 * 60`), :167-212, :227-236; app.py:233-255;
  .github/workflows/app_pack.yml:7-21 (runs on `workflow_run` completed of each writer)
- What: in step 1 the pack is built from main after the writer's whole workflow completes. The writer's commit reaches
  the app first; the pull drops every cache and the rebuilt caches are filled from the previous pack's files (index
  lists, market caps, Nano Cap lists, `book_exposure.csv`, ...), while prices come from R2 already. When `app_pack.yml`
  has published (writer's remaining steps, plus about a minute of pip install) and the app's next 15-minute refresh
  sees it, `take_replaced()` drops every cache again. So each writer run costs two cold loads, and in between a page
  mixes the new night's prices with the previous pack's lists and caps (on a night the lists change, the precomputed
  ranking's contract, which names the universe (ranking_store.py:133-154), does not match and the app ranks live on
  the old lists; caps are not a contract term, so they are only shown stale).
- Evidence: by reading the code above. Rate: 8.1 pack-file commits a day (1-22 Dec, measured as in -03), so up to ~8
  extra full drops a day. The F1 QA check already allows "a 60-min grace for the app pack" (TODO S303), and F2's text
  names the window; what is new here is the count and a fix that removes both the window and the second drop.
- When it bites: every night; on 30 Dec / 1 Jan the stale window covers the signal night's lists and the freeze's
  `book_exposure.csv` (the freeze's S185 replay steps run after its commit, so its app_pack starts only after them).
  The header pill shows the older caps date meanwhile, so it is visible, not silent.
- Prior: S303 F2 (window described, drop on switch built), S172 step 1. Not reported as a fault; a cheaper rule.
- Fix options:
  1. (recommended, a suggestion) In step 1, `resolve()` serves the committed file whenever its SHA-256 differs from
     the pack's listed SHA (the pack is built from main, so a difference means the pack has not caught up), and
     `refresh()` sets `replaced` only if a file the app actually served changes. Removes the stale window and the
     second drop; R2 still serves whenever it agrees with git. About 25 lines plus tests; the hashing is ~3.3 MB per
     refresh. Gives up nothing in step 1; must be revisited at step 2, when git stops holding the files.
  2. Trigger app_pack from the writer's commit step (start_successors right after the push) instead of on workflow
     completion. Shortens the window, keeps the double drop.
- Not checked: live app_pack run durations; how often two writer commits fall inside one 15-minute refresh.

### U07_storage_core-06  Note: retention counts a date with manifests but no pointer as "kept"
- Severity: Note
- Confidence: High (verified by execution)
- Where: scripts/r2_retention.py:298-306 (`dates = pointers | manifests`), :267-279 (`keep_dates`)
- What: "The newest date is always kept, so every current reader resolves exactly as before" (docstring :43-44) holds
  only if the newest dates have pointers. `resolve_current` skips a folder without `current.json`
  (reader.py:99-105). With `KEEP_LATEST_ONLY = 2`, if the two newest dates both lost their pointer (a publish stopped
  between manifest and pointer, publish.py:357-367), retention keeps those and deletes every date that has one.
- Evidence: `retention_synth.py`, second case (2 dates with pointers, 2 newer dates with manifest and payload only):
  `KEEP_LATEST_ONLY case keep: ['2026-12-16', '2026-12-17'] drop: ['2026-12-14', '2026-12-15']`, then
  `pointers left: []`.
- When it bites: needs two consecutive interrupted publishes of the same dataset (a same-bytes re-run repairs the
  pointer via `_already_published` returning False). Very unlikely; `snapshots/daily_history` is rebuilt by the app.
- Prior: none found (grepped: KEEP_LATEST_ONLY, pointer-less).
- Fix options: keep the newest N dates **that have a pointer** in `keep_dates` for KEEP_LATEST_ONLY and
  PROTECTED_KEEP_NEWEST (bse/daily keeps 1); 5 lines and a test. Optional.
- Not checked: whether R2 holds any pointer-less date today.

### U07_storage_core-07  Note: `app/pack` keeps every revision: about 2 GB a year at today's rate
- Severity: Note
- Confidence: Medium (rate measured from git; R2 revision count not read)
- Where: scripts/r2_retention.py (no table names `app/pack`); docs/DATA_CATALOGUE.md:33 ("every revision kept")
- What: one 0.687 MB zip per changed pack, up to 8.1 a day (as -03), about 5.6 MB a day, ~2.0 GB a year: 40% of the
  owner's 50%-of-10 GB ceiling (r2_inventory.py:98-104) from one dataset. Decided ("once the jobs stop committing, R2
  holds these files' only history"), so not a fault. While step 1 lasts, git already holds every version.
- Suggestion: until step 2, thin `app/pack` like `prices/screener` (7 dates + month-ends); switch to keep-all when the
  first job stops committing. One table row; gives up per-commit pack history that git duplicates. Owner's call.

## 3. Cross-unit leads

1. `daily_sync.yml:274` (`nse_classification.py --lists-missing`) and `nse_classification.yml` (monthly, 2nd 20:17 UTC)
   both write `data/reference/nse_classification.csv`; daily_sync's pathspec is `data/` with "this run's copy wins"
   (daily_sync.yml:484-488, resolve_rebase_conflict.sh:56-57). If both change it in one night, the later pusher's copy
   replaces the other's (the monthly refresh can be lost for a month).
2. `scripts/build_benchmarks.py:181-185` and `scripts/build_benchmark_indices.py:43-47, 143` accept Screener's row
   for today from 16:00 IST (`session_is_complete`), not 22:30; reachable by a hand dispatch between 16:00 and
   22:30; whether Screener's index bar is final at 16:00 is not established.
3. `.github/workflows/r2-streamlit-production-gate.yml` makes CI of any PR touching `app.py` depend on live data (the
   release's screener store must equal R2's current revision): a failed R2 publish, or a run in the minutes between
   the release upload and the R2 publish, fails an unrelated code PR.
4. app.py (whole run, other units): a run that started before a pull keeps running old code after the drop and can
   refill `st.cache_data` entries whose function source is unchanged but whose callees changed; bounded by TTL
   (1 h; 24 h for `_load_tv_cached`). Observation only, no instance seen.

## 4. What is solid (checked closely)

- Publish order (src/storage/publish.py:323-373): payload `IfNoneMatch` put, then size + streamed SHA-256 read-back,
  then immutable manifest, then pointer, then manifest/pointer re-read. A reader cannot resolve a pointer to an
  unwritten object; a concurrent second publisher of the same dataset/as_of fails its own `_verify_publication`
  (pointer names the other revision) and alerts. Readers check manifest identity, HEAD size and full SHA.
- Retention planning, executed on a synthetic listing (`retention_synth.py`): nested and protected datasets
  (`max_history`, `record/freezes`) untouched; pointer, manifests, payloads in that order; on a kept date both the
  pointer's and the newest-`created_at` revision survive; orphans taken only on dropped, non-newest dates; no dangling
  pointer after apply. Frozen months' S185 bundles hold the Screener store inside the zip, so no ledger SHA depends on a
  prunable `prices/screener` revision.
- S303 F14 drop-due (app.py:72-231): set under the import lock, taken by one atomic `vars(sys).pop` after the last
  yield point; a stopped or failed run's drop is taken by the next run; a pack switch in the same run as a revision
  drop is consumed without a second drop. S232's lock is one `RLock` on `sys`, and Streamlit 1.68's
  `flush_pending_evictions` (verified present) is wrapped once per run.
- Outside clock: `7 17`, `37 18`, `37 20` UTC MON-FRI are 22:37, 00:07 (Tue-Sat), 02:07 IST, covering each weekday's
  session; 401/404/422 are final, other failures retried at 2/4/8 s; a weekday with no call is flagged by
  `data_catchup.clock_verdict` (runs named "Price sync catch-up (outside clock)" since the settle + 1 h).
- `market_time._ist` converts aware times to IST and reads naive ones as IST; `last_due_session` returns "cannot
  tell" for a year without NSE's list (S137, decided); commit_and_push/resolve_rebase_conflict already reviewed
  (K01-002/013/014, X00-015) and found consistent with that review.
