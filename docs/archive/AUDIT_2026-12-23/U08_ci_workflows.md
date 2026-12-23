# U08_ci_workflows: CI, alerting and build configuration

Reviewer U08, 23 Dec 2026, repository at 0667d53 (read-only). GitHub data read through `gh api` (REST, read-only).
Scratch evidence: scratch:work/U08_ci_workflows/ (`treediff_out.txt`,
`push60.tsv`, `md_reads.json.*`, `human_commits.txt`). Nothing was written into the repository (`git status` clean
after every run).

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| .dockerignore | 19 | 1-19 | none |
| .github/dependabot.yml | 38 | 1-38 | none |
| .github/workflows/actions_minutes.yml | 35 | 1-35 | +2/-2 |
| .github/workflows/lint.yml | 30 | 1-30 | none |
| .github/workflows/schedule_watchdog.yml | 329 | 1-329 | +61/-16 |
| .github/workflows/scheduled_failure_alert.yml | 179 | 1-179 | +19/-10 |
| .github/workflows/v1-cold-start-probe.yml | 62 | 1-62 | +1/-1 |
| .github/workflows/v1-full-validation.yml | 258 | 1-258 | +48/-16 |
| .github/workflows/v1-production-qa.yml | 94 | 1-94 | +1/-3 |
| .gitignore | 107 | 1-107 | +6/-3 |
| .python-version | 1 | 1 | none |
| .streamlit/config.toml | 100 | 1-100 | none |
| Dockerfile | 30 | 1-30 | none |
| pytest.ini | 4 | 1-4 | none |
| requirements.in | 95 | 1-95 | +4/-1 |
| ruff.toml | 27 | 1-27 | none |
| scripts/actions_minutes.py | 112 | 1-112 | none |
| scripts/alert_green_scan.py | 359 | 1-359 | +138/-25 |
| scripts/build_fonts.py | 56 | 1-56 | +3/-1 |
| scripts/ci_already_validated.py | 72 | 1-72 | none |
| scripts/data_dictionary.py | 232 | 1-232 | +91/-16 |
| scripts/doc_refs_audit.py | 102 | 1-102 | new file (102) |
| scripts/schedule_delays.py | 135 | 1-135 | +3/-3 |

Cross-workflow view: the `on:`, `concurrency:`, `permissions:`, job `if:` and `workflow_run` lines of all 49 files
in `.github/workflows/` (the prompt says 50; `ls | wc -l` gives 49), parsed with PyYAML. Also read to answer the
questions: `scripts/commit_and_push.sh`, `scripts/resolve_rebase_conflict.sh`, `app_pack.yml`,
`canonical_parity.yml`, `nse_classification.yml`, `r2-streamlit-production-gate.yml`, the commit and S300 steps of
`daily_sync.yml`, the freeze steps of `monthly_track_record.yml`, `tests/test_docs_only_validation.py`,
`tests/test_data_dictionary_writers.py`, `src/engine/track_record.py:199-270`, the S278 rehearsal records.

## 2. Findings

### U08-01  The 1-5 Jan freeze commits five new ledger files that have no DATA_DICTIONARY row: every CI run goes red in launch week
- Severity: S2
- Confidence: High
- Where: `.github/workflows/monthly_track_record.yml:258` and `:263-265`; `src/engine/track_record.py:204-244`;
  `tests/test_data_dictionary_writers.py:104-112`; `docs/DATA_DICTIONARY.md`
- What: five shadow books start with the December 2026 book. The first freeze that closes December (1-5 Jan) writes
  their ledgers for the first time, and the freeze commits them with a glob:
  ```
  track_record.py:208  pd.Period("2026-12", freq="M"), LEDGER_PATH.with_name("track_record_shadow_high90.json")),
  (also _breadth_long, _skip5, _loose_exit, _loose_exit_skip5 from 2026-12; _mid25 and _long20 from 2027-01)
  monthly_track_record.yml:258  git add data/track_record*.json data/record_books.json ...
  ```
  The owner's "every file listed" test (S264 C11-013) then fails on main, because none of the seven names has a row:
  ```
  test_data_dictionary_writers.py:110  assert not files - listed, f"no row for {sorted(files - listed)}: {fix}"
  ```
  A pull request's run checks out the merge with main, so from the freeze commit on, every PR's
  `Full regression suite` is red too, as is the nightly V1 Full Validation. Only Markdown-only PRs pass, because they
  do not run this test (U08-03).
- Evidence: executed.
  ```
  python -c "import scripts.data_dictionary as dd; ..."   # listed_files() against the 7 SHADOWS paths
  not in DATA_DICTIONARY.md: ['data/track_record_shadow_breadth_long.json', ..._high90, ..._long20, ..._loose_exit,
                              ..._loose_exit_skip5, ..._mid25, ..._skip5]
  in git now: []
  pytest tests/test_data_dictionary_writers.py::test_every_committed_data_file_has_a_row_and_every_row_a_file  -> 1 passed (today)
  same test with dd.data_files() plus data/track_record_shadow_high90.json ->
  AssertionError: no row for ['data/track_record_shadow_high90.json']: rerun `python scripts/data_dictionary.py` ...
  ```
  The rehearsals confirm the files are written: `docs/archive/S278_REHEARSAL_1_2026-12-15.md:45-47` ("the five shadow
  books ... The ten with a December each gained exactly that month"). Neither rehearsal ran pytest on its output:
  rehearsal 1 ran CI's page step only. There is a precedent: on 6 Dec the sync's new `data/indices/ind_ultra_nano_band.csv`
  turned main red (nightly 47606147310, the same assertion) until #815 added the row.
- When it bites: the first freeze run that closes December, 1 Jan 19:00 UTC plus GitHub's 4-22 h delay. From then
  until a PR regenerates the dictionary, every code PR is red. This is the week the launch fixes have to merge "once
  CI is green" (CLAUDE.md). It happens again in February for mid25 and long20. No figure is wrong. Launch-relevant:
  yes, because it blocks the merge path from 2 to 5 Jan.
- Prior: S264 C11-013 (it added the test; this interaction is not recorded). Grepped TODO, HANDOVER and the S278
  archive for DATA_DICTIONARY, high90, data_dictionary: nothing found.
- Fix options:
  1. **Recommended.** Write the seven rows now, marked "first written by the freeze of Dec 2026" (or "Jan 2027").
     Make the "a row for a file that is gone" half of the test skip rows with that mark, so the owner's
     every-file-listed rule still holds. About 8 lines of test and 7 doc rows, under an hour; low risk.
  2. Have the test build the expected ledger names from `track_record.SHADOWS` and `systems`, so a configured book's
     ledger never needs a hand-written row. About 15 lines. It gives up the row's columns until the next
     regeneration.
  3. Regenerate the dictionary inside the freeze job. Not recommended: it needs 60 days of git history and a docs
     commit from a data job.
- Not checked: whether any other job writes a data file for the first time between 30 Dec and 5 Jan. A
  string-literal scan of `src/`, `scripts/` and the workflows found no other untracked `data/...` path, but paths
  built with `with_name` or f-strings can escape it.

### U08-02  Data commits on main make the "already validated" shortcut fail on almost every merge: 21 of 22 full reruns were avoidable
- Severity: S3
- Confidence: High
- Where: `scripts/ci_already_validated.py:31-40` (the tree test), called at `.github/workflows/v1-full-validation.yml:86-93`
- What: a merge runs the light checks only when main's tree after the merge equals the tree of the PR's last
  commit:
  ```
  if not head_tree or head_tree != tree:
      return False, f"#{pr.get('number')}: main's files differ from the PR's last commit (branch was behind main)"
  ```
  The nightly writers commit `data/` to main several times a day, so a PR branch is almost always behind main by
  bot data commits when it merges. The merge then reruns the whole ~15-minute job (browser audits included) on files
  whose code already passed on the PR.
- Evidence: executed through the API. There were 60 push runs of V1 Full Validation on main from 3 to 18 Dec: 38
  light (29.8 min) and 22 full (337.2 min). For each full run I compared the PR head's tree with the merged tree, blob
  by blob (`git/trees?recursive=1`, script `treediff.py`). 21 of the 22 differ only under `data/`
  (#854 18 files, #851 29, #848 25, ... #852 1). Only #791 also differed in code. `scripts/actions_minutes.py` over
  8-22 Dec: V1 Full Validation 955 min of 3,766 in total, of which push 232 min over 25 runs.
- When it bites: on every merge. It costs about 200-220 Actions minutes a fortnight (~450 a month, ~5% of the
  repository's minutes, ~22% of Full Validation's), and each merge's main check takes ~15 min instead of ~1 min.
  Launch-relevant: no.
- Prior: S141 built the shortcut; its TODO row lists "1-7 Dec's minutes" as still open. Nothing on this cause.
  Grepped ALL_FINDINGS, TODO and HANDOVER for ci_already_validated and "already validated".
- Fix options:
  1. **Recommended.** Also accept a merge when every path that differs between the PR head and the merged tree is
     under `data/`, and every commit main has that the head lacks (the `commits` list of
     `GET /compare/{head}...{sha}`, minus the squash commit itself) is by `github-actions[bot]` with `[skip ci]`.
     About 25 lines and a test. Saves about 21 of 22 reruns. It gives up a re-test of the PR's code against data
     newer than its PR run. The nightly scheduled full run (`23 23 * * *`) and Production QA on every push already
     cover that, the same way they cover any data commit.
  2. On a data-only difference, run pytest (~2.5 min) but skip the 11-min browser step. Saves about 75%, keeps a
     data-plus-code check.
- Not checked: the exact billed minutes. `actions_minutes.py` counts wall time, a floor.

### U08-03  Markdown-only PRs skip two tests that read Markdown, and the alert scan then closes a red Full Validation as "Recovered" on a 40-second run
- Severity: S3
- Confidence: High
- Where: `.github/workflows/v1-full-validation.yml:109-111` (the light list); `tests/test_docs_only_validation.py:43-51`
  (its guard); `scripts/alert_green_scan.py:336-352` (recovery); `scripts/ci_already_validated.py:60-62`
- What: (a) S199's owner rule says a Markdown-only PR still runs the tests that read Markdown. The list holds six
  files. Two more read Markdown and are missing:
  - `tests/test_data_dictionary_writers.py` reads `docs/DATA_DICTIONARY.md` through `scripts/data_dictionary.listed_files()`.
  - `tests/test_outside_clock.py:84` reads `cloudflare/clock/README.md`, the crons the owner pastes when he deploys
    S307.

  The guard test cannot see either one. Its pattern only matches `/ "docs" /` or a `.md` suffix set:
  ```
  pattern = re.compile(r'/ "docs" /|"\.md"\}|suffix in \{[^}]*"\.md"')
  ```
  (b) A light push run "succeeds", and `alert_green_scan` closes the V1 Full Validation failure issue on it.
  `ci_already_validated` counts any successful PR run, the PR's own light run included.
- Evidence: executed. A pytest plugin with an audit hook on `open`, run over the 69 test files that mention docs or
  `.md`, lists the Markdown each test opens (`md_reads.json.*`). It flags MISSING for
  `test_data_dictionary_writers.py` (`docs/DATA_DICTIONARY.md`) and `test_outside_clock.py`
  (`cloudflare/clock/README.md`). Incident, read from the API:
  - The nightly run 47606147310 (6 Dec, schedule) failed on
    `test_data_dictionary_writers.py::test_every_committed_data_file_has_a_row...`, which opened #814.
  - The fix, #815, touched only `docs/DATA_DICTIONARY.md` and `docs/TODO.md`. Its PR run 47611389512 took 40 s and
    was light.
  - The merge's push run 47611701065 also took 40 s: it was "already validated", so light.
  - The scan then commented "Recovered: V1 Full Validation succeeded on 06e10ca" and closed #814. The failing test had
    not run anywhere.
- When it bites: a Markdown-only PR can break the dictionary test or the clock README's crons and merge green. Main's
  nightly then fails, and with U08-01's mechanism every later code PR fails too. A failure issue can also close
  without proof, so the next nightly opens a new one. Launch-relevant: partly. A docs-only PR that edits
  DATA_DICTIONARY.md in launch week is exactly this case.
- Prior: S199 (done, `docs/archive/TODO_DONE.md:387`). Not in ALL_FINDINGS (grepped S199, docs-only,
  Markdown-only, ci_already_validated).
- Fix options:
  1. **Recommended.** Add the two files to the light list. In the guard test, also flag tests that import
     `scripts.data_dictionary` or read any `README.md`. In `alert_green_scan`, do not close a V1 Full Validation
     issue on a run whose "Full regression suite" step was skipped: read the steps from the jobs API it already
     calls. About 15 lines.
  2. Replace the hand-kept list with a pytest marker (`@pytest.mark.reads_markdown`) and `-m reads_markdown`, so the
     guard is the marker itself. About 30 lines over 8 files.
- Not checked: tests outside the 69 candidates. A full-suite audit-hook run was not done (the brief bars the full
  suite). Reads made through a node subprocess are not seen by the hook.

### U08-04  Warning issues never close, and the watchdog's 12-hour grace is below December's queue delay
- Severity: S3
- Confidence: High (behaviour), Medium (impact)
- Where: `scripts/alert_green_scan.py:269-290` (warnings), `:343-352` (only failure issues close);
  `.github/workflows/schedule_watchdog.yml:82`
- What: (a) Warnings on a green run are reported once per run, as a comment on "Scheduled workflow warning: <name>".
  Nothing ever closes that issue, and nothing separates a new kind of warning from a recurring one. #704 (Daily Sync)
  has been open since 26 Nov with 17 comments, most of them recurring ETF "DISAGREE" lines. The 16 Dec
  "Corporate-actions check DID NOT RUN (exit 2) -- it scanned nothing" (run 49922646842) went in as the 17th comment
  and has no TODO or HANDOVER entry. #541 has been open since 16 Nov with 25 comments, and #816 holds the freeze's
  warnings. (b) `GRACE = dt.timedelta(hours=12)` dates from November's 7 h delays. S252 now measures 17-22 h, so the
  watchdog reports late runs as "not firing" (#843, #830: each listed slot was a late run, not a dead cron).
- Evidence: by reading, plus issue history through the API (issues 704, 541, 816, 834, 811, 843, 830).
- When it bites: a real failure that a job only flags as a warning reaches the owner as one more comment on a
  weeks-old issue. The owner's 18 Dec "Alert at the end" fixed this for freeze refusals only. The watchdog noise
  trains readers to ignore "not firing". There is no issue storm: each title is reused. Launch-relevant: weakly. The
  freeze's own warnings land on #816.
- Prior: none found (grepped ALL_FINDINGS and HANDOVER for "warning issue", GRACE, #704, "DID NOT RUN").
- Fix options:
  1. **Recommended.** Comment only warnings whose text, with digits stripped, was not on the issue in the last 7 days,
     and say "(new)". Close the warning issue when the latest green run has none. Set GRACE to 24 h. About 25 lines.
  2. Raise warnings that mean "a check did not run" (`DID NOT RUN`) as their own failure title. This belongs in
     daily_sync.yml (cross-unit lead).
- Not checked: who receives GitHub notifications for bot-authored issues (repository watch settings).

### U08-05  No automated guard against `[skip ci]` in a squash body: the rule is procedural only
- Severity: Note
- Confidence: High
- Where: CLAUDE.md "Working on a change"; no check exists in `scripts/`, `tests/` or `.github/` (grepped `skip ci\]`)
- What: GitHub skips every push-triggered workflow, V1 Full Validation and Production QA included, when the head
  commit's message holds `[skip ci]`. Only the scheduled runs remain as a backstop, and they start 4-22 h late
  (S252).
- Evidence: executed. Of the 99 non-bot commits on main since 20 Nov, exactly two have no V1 Full Validation and no
  Production QA push run: be48dfbe (#770, 3 Dec, 7 `[skip ci]` lines in its body) and 12c7568f (#836, 11 Dec). These
  are the two recorded incidents. There has been none since 11 Dec.
- When it bites: the next merge whose body copies a branch commit's `[skip ci]`. Main then goes up to a day without
  validation or QA. Launch-relevant: only if it happens on a launch-week merge.
- Prior: CLAUDE.md and HANDOVER "Standing rules" record the incidents. No guard in TODO.
- Fix options: **suggested.** In `schedule_watchdog.yml`, for each non-bot commit on main in the last 48 h, require a
  V1 Production QA run with that `head_sha` and open an issue when there is none. About 15 lines; it runs daily, so
  it is late but not silent. An alternative: a PR check that fails when the PR's commits contain `[skip ci]`. It is
  noisier and gives up nothing the merge-message rule does not already cover.
- Not checked: none.

### U08-06  Coordinator lead 1, confirmed (low probability): two writers rewrite `nse_classification.csv`, and "this run's copy wins" takes the whole file
- Severity: Note (S3 at most)
- Confidence: Medium
- Where: `.github/workflows/daily_sync.yml:274` (writes the file with `--lists-missing`) and `:484-488` (`git add -A data/`,
  pathspec `data/`); `.github/workflows/nse_classification.yml:60-63`; `scripts/resolve_rebase_conflict.sh` (`git checkout --theirs -- "$f"`)
- What: both jobs commit `data/reference/nse_classification.csv`, and on a rebase conflict each keeps its own copy of
  the whole file, not just the conflicting rows. Take a daily sync that adds rows for new list stocks, starts before
  the monthly job pushes its refresh (up to 900 rows, ~35 min of Screener calls) and pushes after it. Its copy then
  replaces the refreshed file. The only trace is a `::warning::Rebase conflict ... kept this run's copy`, which lands
  on #704 (U08-04). The other order loses only the daily rows, and the next night re-adds them.
- Evidence: by reading. Since 20 Nov the daily sync has changed the file once (bcbef12, 5 Dec). The monthly runs were
  3 Dec (2 min) and 24 Nov (84 min, dispatched). Overlap needs the daily sync (~6 min) to straddle the monthly push.
  Early January is the likeliest time: the 2-3 Jan monthly slot comes while new Ultra Nano names are still being
  filled 60 a night.
- When it bites: rarely. The cost is one month's sector refresh, which the next monthly run redoes as stale rows. It
  does not touch the January book (signal 30 Dec). Launch-relevant: no.
- Prior: none found (grepped ALL_FINDINGS for nse_classification and resolve_rebase).
- Fix options: **recommended.** Add `--main data/reference/nse_classification.csv` to the daily sync's
  `commit_and_push.sh` call. One line. The monthly refresh always survives, and the daily rows lost in a conflict are
  re-asked the next night by `--lists-missing`. Or merge the file by symbol, keeping the newer row (~30 lines, like
  `merge_actions_log.py`).
- Not checked: whether `nse_classification.py --lists-missing` rewrites the file byte-identically when there is nothing
  to ask. The single daily commit in a month suggests it does.

## 3. Answers to the focus questions (short)

1. **Chain graph.** All 31 `workflow_run` upstream names match a workflow `name:` (checked by script;
   `test_s300_catchup_chain` and `test_all_workflows_are_valid` also guard them). Every scheduled or chained workflow
   except the alert itself is watched by the failure alert.
   - Chains: screener_sync (13:07) → daily_sync, r2_observed_trading_sessions (both only on `success`), app_pack (any
     conclusion). daily_sync → nse_long_prices (success, and only when daily_sync itself was chained or dispatched,
     deliberately), canonical_parity (success), app_pack. The monthly freeze → canonical_parity, app_pack. Nine more
     writers → app_pack.
   - app_pack runs after a failed upstream by design: it packs `main` and publishes only changed bytes. It also fires
     on PR runs of `NSDL FPI` (no `branches:` filter), harmlessly.
   - Catch-up dispatches use GITHUB_TOKEN, which fires no `workflow_run`. S300's last step in each writer starts the
     successors (`triggering_actor == github-actions[bot]`).
   - The 30 Dec signal-night dispatch is a person-token dispatch (`trig_013tGKwz2BhbSotszDAKkkSz`). It chains
     normally and is "attended", so a failure of it raises no issue; the session watches it.
   - Writers have separate concurrency groups. Two can commit at once, and `commit_and_push.sh` (rebase-retry 5x)
     serialises the pushes. The one lossy pair found is U08-06.
   - Overlap: GitHub's scheduled queue is ordered (S252), so the freeze (19:00) runs after the 13:07 Screener sync
     starts. Chained and dispatched runs jump the queue, so the daily sync can run while the freeze runs. The freeze
     keeps its own former-member prices (`--main`, K01-013).
2. **Cost.** Per PR push: Lint ~0.6 min, Canonical parity ~1 min, V1 Full Validation ~14.7 min. The browser step is
   10.9 min of that (page audits ~3 min, number audit ~2.6, link crawl ~3.7). Playwright and Chromium install
   ~18 s, pip ~20 s: not worth caching. The measurable waste is U08-02 (~210 min a fortnight). `ci_already_validated`
   cannot pass unvalidated code: it demands blob-identical trees and a successful `pull_request` run on that head.
   Its only weakness is the light PR run counting as validation (U08-03).
3. **Safety.**
   - No `pull_request_target` anywhere.
   - No untrusted `github.event.*` or `head_ref` reaches a `run:` (only `concurrency` groups and a checkout `ref`).
   - Dispatch inputs go through `env` (cold-start probe, bse_daily).
   - `contents: write` appears only where a job pushes or uploads a release asset.
   - R2 secrets reach PR code in V1 Full Validation, but only for same-repository PRs; forks get none.
   - The `[skip ci]` guard is U08-05.
4. **Alerts.**
   - Failed, timed-out and cancelled-after-5-min runs alert at once.
   - Bot-dispatched runs, which fire no `workflow_run`, are caught by the 8-hourly scan (S271).
   - A dropped cron is caught by the watchdog: 12 h grace, false positives at December's delays (U08-04).
   - Green-with-warnings runs are reported, but buried and never closed (U08-04).
   - `startup_failure` is not in `RED` in any of the three, so an invalid workflow file would be silent there.
     `test_all_workflows_are_valid.py` and the watchdog's "not firing" cover it; 1 such run in the repository's
     history (Oct).
   - No storm: one issue per title.
5. **Versions.**
   - CI (`.python-version` 3.14), the Dockerfile (`python:3.14-slim`) and Streamlit Cloud (3.14.10 per
     requirements.in) agree.
   - `requirements.txt` is a full uv compile. `requirements-ci.txt` pins pytest, xdist, playwright 1.63.0 (Python and
     npm both), ruff 0.17.6, xlrd and curl_cffi; `tests/test_s264_workflow_pins.py` holds every workflow to them.
   - `pyarrow==24.0.0` is held below Streamlit Cloud's forced <25. `boto3>=1.35,<2` floats on purpose.
   - Nothing pinned has a problem I could find.

## 4. Cross-unit leads

- `daily_sync.yml:422`: "Corporate-actions check DID NOT RUN (exit 2)" is only a `::warning::`. It happened on 16 Dec
  (run 49922646842) and was never followed up. The check guards prices, so this should be an error or its own issue.
- `r2-streamlit-production-gate.yml` (coordinator lead 2): **confirmed as a coupling, not a fault.** Every PR or main
  push touching `app.py`, `price_source.py`, `src/storage/**` or `requirements.txt` asserts that live R2's
  `prices/screener` pin equals the release asset's sha. It goes red if R2 fails while the release upload succeeds, or
  in the seconds between `screener_sync.yml:268` (release) and `:278` (R2). The last 99 runs (65 PR, 34 push) were
  all green; the last failure was 7 Oct. A rerun clears the timing case. Note only.
- 15 test files read the wall clock (`date.today()`, `datetime.now`). None was run with a clock set to 1-5 Jan 2027
  (no faketime or freezegun here). Owner: the tests unit.
- `monthly_track_record.yml:263-265`: the freeze's rebase policy keeps this run's ledger. That is correct for an
  append-only file. It is noted because U08-01 adds new ledgers.

## 5. What is solid

- `ci_already_validated.py`: blob-identical tree plus a successful `pull_request` run on the head; any API error falls
  back to the full run. I found no route to skipping unvalidated code.
- The alert's `if:`, the scan's `unattended()` and `ran()`, and the watchdog's reconciliation agree; the tests hold
  them together (`test_s271_*`, `test_scheduled_alerting.py`). The alert list matches every scheduled or chained
  workflow.
- Permissions are least-privilege where checked. There is no injection path from event payloads into shells.
- Version pins are consistent across `requirements*.txt`, the workflows, `.python-version` and the Dockerfile, and
  tested.
- `doc_refs_audit.py` (new) and `data_dictionary.py` (diff since 20701ae): no defect found beyond U08-01 and U08-03.
