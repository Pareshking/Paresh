# Live findings ledger

Audit of `pareshking/Paresh` at `20701ae` (branch `claude/codebase-forensic-audit-mwytwp`), started 2 Dec 2026.
This file is updated as each batch finishes. Batch findings live in `batches/<ID>.findings.md`.

## Coverage plan

| scope | files | lines | method |
|---|---|---|---|
| code (py, mjs, js, css, html, sh) | 331 | 82,460 | line-by-line batch agents C01-C14 |
| tests | 369 + 1 fixture | 47,400 | line-by-line batch agents T01-T04 |
| config (workflows, Docker, requirements, ruff, pytest, streamlit, devcontainer) | 65 | 6,137 | batch agent K01 |
| docs (md) | 122 | 26,968 | mechanical reference check + adversarial docs/code cross-check (D) |
| data (csv, json, parquet, xls, tsv) | 116 | 125,617 | mechanical: reader/writer per file, schema sniff (not line-read: data, not code) |
| NSE notice text (`nse_index_rebuild/announcements`) | 1,312 | 184,666 | mechanical: inventory + reader check (evidence copies, not code) |
| fonts/images | 21 | n/a | inventory only |
| **total** | **2,338** | | |

## Mechanical passes (done)

| output | what |
|---|---|
| `00_file_manifest.txt` | every tracked file: class, lines, bytes, last commit, commit count |
| `mech/symbols.tsv` | 7,132 symbols (6,309 functions, 337 methods, 247 nested, 239 classes), 2,933 outside tests |
| `mech/duplicate_function_names.md` | 196 top-level function names defined in more than one non-test file |
| `mech/duplicate_bodies.md` | 7 groups of identical bodies (5+ lines) across files |
| `mech/duplicate_constants.md` | 133 UPPERCASE constants defined in more than one file, 106 with different values |
| `mech/reachability.md` | 252 non-test code files reachable from app/workflows, 8 test-only, 65 unreachable |
| `mech/unreferenced_symbols.tsv` | 6 symbols never referenced, 29 referenced only by tests |
| `mech/ruff_extended.txt` | 1,419 hits on audit rules beyond the CI gate (BLE001 143, S110 21, DTZ 68, ...) |
| `mech/vulture_*.txt` | vulture at 60% confidence, with and without tests |
| `mech/domain_constants.md` | every site of 252/250/365/21/63/126/crore/₹2,000 Cr/sqrt/pct_change/log/tz |
| `mech/format_patterns.md` | every percent/sign/₹/Cr/bps formatting site |

## Batch progress

Updated 2026-12-02 02:50 UTC. Status `COMPLETE` means the mechanical verifier found every file read 1..N and every symbol with a verdict.

| batch | scope | files | symbols | status | P0 | P1 | P2 |
|---|---|---|---|---|---|---|---|
| C01 | app.py … src/__init__.py | 22 | 165 | COMPLETE | 0 | 6 | 26 |
| C02 | src/loaders/__init__.py … src/loaders/tv_loader.py | 32 | 336 | COMPLETE | 0 | 6 | 30 |
| C04 | src/engine/__init__.py … src/engine/liquidity.py | 19 | 243 | 3 files without a coverage row; 48 symbols without verdict, e.g. src/engine/freeze_bundle.py:51 system_key | 0 | 6 | 38 |
| C05 | src/engine/market_questions.py … src/engine/ultra_nano.py | 29 | 303 | COMPLETE | 0 | 8 | 41 |
| C06 | src/ui/__init__.py … src/ui/system_param.py | 24 | 256 | 17 files without a coverage row; 178 symbols without verdict, e.g. src/ui/daily_history.py:31 _built | 0 | 1 | 10 |
| C07 | src/ui/theme.py … scripts/verify_bse_fill.py | 26 | 175 | 21 files without a coverage row; 119 symbols without verdict, e.g. scripts/screener_earnings_measure.py:95 quarter_label | 0 | 1 | 15 |
| C08 | src/ui/views/__init__.py … src/ui/views/indices_view.py | 8 | 282 | COMPLETE | 0 | 7 | 49 |
| C09 | src/ui/views/market_questions_view.py … src/ui/views/watchlist_view.py | 10 | 275 | COMPLETE | 0 | 10 | 32 |
| C10 | scripts/_page_dates.mjs … scripts/classify_missing.py | 44 | 215 | no coverage_files; no coverage_functions | 0 | 1 | 6 |
| C11 | scripts/cold_start_probe.py … scripts/precompute_systems.py | 36 | 240 | 29 files without a coverage row; 205 symbols without verdict, e.g. scripts/data_catchup.py:73 Finding | 0 | 1 | 9 |
| C12 | scripts/production_qa.py … scripts/screener_earnings.py | 26 | 236 | no coverage_files; no coverage_functions | 0 | 2 | 5 |
| C14 | scripts/research/backtest_mockup_numbers.py … r2/consumers/r2_streamlit.py | 55 | 207 | no coverage_files; no coverage_functions | 0 | 1 | 7 |
| K01 | .claude/settings.json … ruff.toml | 65 | 0 | no coverage_files; no findings file | 0 | 0 | 0 |
| T01 | tests/_config_nav_probe_app.py … tests/test_html_escaping.py | 112 | 976 | 112 files without a coverage row; no coverage_functions | 0 | 1 | 9 |
| T02 | tests/test_index_csv_fetch_budget.py … tests/test_qa_tab_list_matches_the_app.py | 98 | 1153 | 91 files without a coverage row; no coverage_functions | 0 | 1 | 4 |
| T03 | tests/test_qualification_mask.py … tests/test_screener_catchup.py | 83 | 1221 | 67 files without a coverage row; no coverage_functions | 0 | 0 | 7 |
| T04 | tests/test_screener_earnings.py … tests/fixtures/screener_quarters_TCS.html | 78 | 849 | 69 files without a coverage row; no coverage_functions | 0 | 0 | 5 |
| X00 | cross-cutting (mechanical) | – | – | COMPLETE | 0 | 2 | 5 |
| **total** | | 767 | 7,132 | INCOMPLETE | **0** | **54** | **298** |

Coverage so far: {'files': 767, 'files_ok': 168, 'syms': 7132, 'syms_ok': 1725, 'findings': 345}

## Lead-auditor verifications (D00)

- C07-001: CONFIRMED
- C08-001: CONFIRMED
- X00-003: REFUTED-AS-P1 (kept as P2 via C09-036)
- C09-016: CONFIRMED-DISPLAY-ONLY
- C05-046: UPGRADED to P0 (imminent)
- C02-005: CONFIRMED, UPGRADED to P0

## Baseline facts (lead auditor)

- `ruff check` (project config): clean. Extended audit rules: 1,419 hits (see `mech/ruff_extended.txt`).
- `pytest tests` (local, Python 3.13; the repo targets 3.14): 4,175 passed, 1 skipped, 6 errors. The 6 errors are
  tests/test_nse_prices.py needing the R2-published closes, which CI fetches first. That is the environment, not a code fault.
- Coverage: 544 of 2,677 non-test functions are never executed by the suite (`mech/untested_functions.tsv`).
- Data files: 100 read by production code, 1 by tests only, 39 with no reader. The 39 are evidence copies:
  reports/, nse_index_rebuild/current, and the archive screenshots (`mech/data_files.tsv`).
- Living docs: 35 path and 2 function references that do not exist at HEAD (`mech/doc_broken_refs.md`).
