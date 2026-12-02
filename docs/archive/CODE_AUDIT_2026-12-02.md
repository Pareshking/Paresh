# Code audit, line by line (S264, 2 Dec 2026)

This audit read every file of code, test and configuration, line by line and function by function. A
mechanical pass covered the whole repository. Every P0 and P1 finding was then re-checked against current `main`
by verifiers whose job was to refute it.

- **Read at:** `20701ae`, the head of `main` on the morning of 2 Dec 2026.
- **Status as of:** `ab5a7f0`. #754, #755 and #756 merged during the audit, and #756 fixed four of its findings. #757 fixed two more P0s.
- **Full index:** [`S264/ALL_FINDINGS.tsv`](S264/ALL_FINDINGS.tsv), 614 rows, one per finding. Each row holds the final severity, status, `file:line`, the defect, the fix and how it was verified.
- **Evidence:** [`S264/findings/`](S264/findings/), the quoted code and executed proofs for each batch.

## 1. Coverage

| scope | files | lines | how | covered |
|---|---|---|---|---|
| Code: py, mjs, js, css, html, sh | 331 | 82,460 | read line by line by 13 batch agents (C01-C14) | 331 / 331 |
| Tests and the fixture | 370 | 47,400 | read line by line by 4 batch agents (T01-T04) | 370 / 370 |
| Workflows, Docker, requirements, ruff, pytest, Streamlit, devcontainer | 65 | 6,137 | read line by line by 1 batch agent (K01); every job listed | 65 / 65 |
| Functions, methods and classes (AST) | – | – | each one given a verdict (`ok` or finding IDs) | **7,132 / 7,132** |
| Docs (md) | 122 | 26,968 | mechanical check of every backticked path and function against HEAD; §4 decisions checked against code (D2) | 122 / 122 |
| Data (csv, json, parquet, xls, tsv) | 116 | 125,617 | every file inventoried: reader and writer found, schema sniffed. Not read line by line (it is data) | 116 / 116 |
| NSE notice text (`nse_index_rebuild/announcements`) | 1,312 | 184,666 | inventoried; reader check | 1,312 / 1,312 |
| Fonts, images | 21 | – | inventory only | 21 / 21 |
| **All tracked files** | **2,338** | | | **2,338** |

The proof was checked by a machine, not taken from what the agents said.
- **Per batch:** `verify_coverage.py` required a coverage row for every file with `lines_read = 1-N`, N being the file's real line count. It also required a verdict on every symbol. All 17 batches passed.
- **One exception, allowed by the brief:** the minified TradingView bundle was checked for licence, version and loading only.
- **Where the raw artefacts are:** the file-level coverage logs are in [`S264/coverage/`](S264/coverage/). The per-symbol checklists, the mechanical outputs and the tools that made them are in the audit pull request's commits, under `audit_workspace/` at `45e664e` (see [`S264/README.md`](S264/README.md)).

Mechanical passes, each over 100% of files:
- AST inventory;
- duplicate names and bodies;
- conflicting constants;
- reachability from `app.py` and the workflows;
- unreferenced symbols;
- ruff with 30 extra audit rules (1,419 hits, each judged by a batch agent);
- vulture;
- a census of domain constants and formatting;
- data-file readers;
- doc references;
- a full `pytest` run with coverage.

`pytest` results:
- 4,175 passed, 1 skipped.
- 6 errors in `tests/test_nse_prices.py`. These need the closes published on R2, which CI fetches first.
- 544 of 2,677 non-test functions never run in the suite.

**What the agents were and were not.**
- **A, B and C were lenses, not separate agents.** Each batch agent applied all three lenses (A formulas and units, B symbols and reachability, C remnants and errors) to its own files. The cross-file part of B came from the AST tooling, which is exhaustive.
- **D was separate.** Three agents re-checked all 77 P0 and P1 findings at current `main`, 59 of them by running code, and re-read 38 high-risk functions that had been marked `ok`.
- **The trade:** this covers the same ground at about a third of the reading cost of three agents each reading everything.

## 2. Results

| | P0 | P1 | P2 |
|---|---|---|---|
| 1 Repeated & conflicting formulas | – | 3 | 19 |
| 2 Magic constants | – | 4 | 29 |
| 3 Unit, scale & formatting | – | 5 | 30 |
| 4 Duplicates & missing centralisation | 1 | 8 | 75 |
| 5 Not connected to an entrypoint | – | – | 66 |
| 6 Obsolete files & remnants | – | 3 | 100 |
| 7 Bugs, silent failures & edge cases | 4 | 37 | 162 |
| 8 Tests that do not guard what they claim | – | 2 | 65 |
| **total (614; one duplicate)** | **5** | **62** | **546** |

**Phase D verdicts on the 77 P0/P1 findings as filed:**
- 59 confirmed;
- 3 raised to P0: C05-046, C02-005 and C04-021;
- 10 lowered to P2: C01-017, C01-028, C05-004, C06-001, C09-001, C09-019, C14-003, T01-005, X00-001 and X00-003;
- 0 refuted;
- 4 fixed on `main` while the audit ran (C04-002, C05-001, C02-011, C05-046).

Three corrections to the mechanical reachability list came from batch agents, and the tool was fixed. The list
had called 8 files unreachable that CI does run: `_streamlit_nav`, two research modules behind the Backtest
reference, and five `nse_index_rebuild` checks. A deletion pass on the first list would have removed live code.

## 3. P0: a wrong figure on a page, or a production path broken

| ID | where | what | status |
|---|---|---|---|
| K01-001 | `.github/workflows/nse_reference_sync.yml:29`; `scripts/sync_nse_reference.py:153` | S258 (#750) made `needs_a_look()` import `nse_bundle`, which needs numpy and pandas. The job installed only `requests`, so its first run after #750 would have crashed (reproduced in a requests-only venv). | fixed on `main` (#757) |
| C02-005 | `src/loaders/extra_universe_loader.py:195-229` | A renamed Nano stock is ranked under its price ticker (SHUKRAPHAR, S227) but its market cap was looked up under that ticker. NSE files it under SHUKRAMED, so the model-book holding showed no cap, and the Dashboard and Portfolio list shares left out about ₹4,395 Cr (executed). | fixed on `main` (#757) |
| C05-046 | `src/engine/system_momentum.py:44-69` | Nano's momentum tiles had their own membership builder. It dated the list built Fri 30 Oct as Sat 31 Oct, so the November row ranked September's 429 names instead of October's 411 (executed). | fixed on `main` (#756, S259 item 8) |
| C04-021 | `src/engine/backtest_page.py:113-121` | `months()` prepends the first fill. The default Backtest run fills on 31 Dec 2009, which adds a 0.0% "Dec 2009" month: the page reads "204 months, ahead in 117 of 204" instead of 203, and the years table gets a "2009" row (executed by D2-001; `data/backtest_reference.json` agrees). Returns are right; the counts are not. | **open** |
| C07-017 | `static/dash_charts.js:260-263` | The Dashboard's "The month" readout subtracts with no null check. In JS `null - 5.2 = -5.2`, so on the fill night (no book month yet) it prints "−5.2 pts against Nifty Total Market" (executed under node at `main`). S263 D-F4 fixed the Python note, not this. | **open** |

## 4. P1, by group

The full row for each is in `S264/ALL_FINDINGS.tsv`.

**1 Formulas**
- **C04-001:** with any rebalance step other than 21 sessions, the Backtest page reads the index list up to a month after the signal (look-ahead), and its window is shifted (`backtester.py:446-449`).
- **C05-001:** the record summary's max drawdown left out the starting capital. **Fixed on `main` (#756).**
- **C02-016:** NSE's `INTDVSPDVRS 7.50 & 86.50` wording reads as "other", and only ₹7.50 of ₹94 is taken (`nse_bundle.py:265,274`).

**2 Constants**
- **C01-009 and C05-033 (one cause):** Portfolio annualises with √250 (`portfolio_report.py:16,27`); everywhere else uses √252. Known: S211/#638, **owner to decide**.
- **T03-022:** a test pins "÷ √250".
- **C08-001:** Actions colours the 52W-high cushion amber below 3%; `exit_watch.WATCH_HIGH_CUSHION` is 5% (`actions_page.py:398-399`).

**3 Units and formatting**
- **C06-026, C09-039:** the Screener's phone 3M figure and its "What moved" 1M figure round the float ×100 half-to-even. The desktop column rounds half-up through `formats.pct`, so 0.0705 shows +7.0% against +7.1%.
- **C08-035:** the Dashboard month chart and table round twice: 1.245 shows +1.3% there, against +1.2% in the tile. About 5% of values are affected.
- **C09-035:** a 62.5% share reads 63% in the Sectors heading and 62% in the table.
- **C01-005:** `deep_adj_close` is never adjusted, but its fallback is the adjusted frame (`app.py:822,1025`).

**4 Duplicates and centralisation**
- **C05-005:** the return and risk formulas live in about eight modules. `metrics.py` holds only `drawdown` and `max_drawdown`. The copies already disagree:
  - CAGR from calendar days / 365.25 in the backtester, against months × 12/n in the record;
  - three rules for a part-year figure;
  - Sharpe 0.0 for a flat book, but NaN for its index;
  - the risk-free rate computed two ways;
  - two hit-rate bases;
  - the Screener's max drawdown re-typed in percent.
- **C02-020:** two readers of NSE's corporate actions on R2. Only one drops the day/month-swapped twin.
- **C09-009:** Portfolio counts a 0.0% trade as a loss; the Backtest does not.
- **C09-022:** Market's by-index participation has its own 50D EMA, without the engine's minimum history.
- **C10-018:** the Backtest's after-tax figures come from two `scripts/research` modules that hold the only copy of the tax rates.
- **T01-024:** the "one drawdown helper" test misses `momentum.py:439-441`.
- **C02-011:** fixed on `main` (#756).
- **C04-002:** fixed on `main` (S263).

**6 Remnants** (page text: **owner to approve the wording**)
- **C08-016:** the Backtest page and its ZIP rules sheet give the old trade timing.
- **C08-049:** so do the Guide's five steps. The run and the Guide's own "Acting on it" section use S245's timing.
- **C09-004:** Portfolio says "Prices are NSE's closes" while the ledger records `screener_primary`, and the box beside it names the vendor (PAGE_DESIGN rule 7).

**7 Bugs and silent failures**

Writers that can put less, or wrong, data over good data:
- **C10-020:** `build_benchmarks.py` reads an unreadable `benchmarks.csv` as empty and rewrites it with about a year of rows.
- **C07-032:** `sync_former_member_prices.py` rewrites the whole file from whatever the sources return.
- **C07-037 and C02-007 (one cause):** index lists have no size floor, so a short download becomes a mass removal in the point-in-time record.
- **C11-029:** `nse_collect.py` marks a session closed for good on a 5xx response.
- **K01-002:** in seven workflows, `git checkout --theirs ... || true` can commit JSON with conflict markers in it (reproduced).
- **K01-013:** the daily sync and the monthly freeze both rewrite `former_member_prices`.
- **C07-029:** two quiet exits upload yesterday's rankings as today's.

Audits that pass without checking:
- **C10-012:** `audit_limits` passes on NaN or missing comparisons.
- **C10-015:** the ISIN-lineage limit cannot fail for 620 of 1,089 symbol changes.
- **C12-001, C12-002:** Production QA never fails on JS errors, 5xx or a missing websocket, nor when the ticker probe finds no link.
- **C10-004:** the nav probe passes when the menu will not open.
- **K01-003:** a long-file build publishes when its jump check fails.
- **K01-012:** the alert, scan and watchdog ignore failed catch-up runs.
- **C12-018:** the R2 recovery audit cannot read month-filed freeze bundles and will fail on 1 Jan. Not fixed by S260.

Prices and corporate actions:
- **C04-034:** a split right after a missing session is not detected.
- **C02-012:** a dividend listed under two dates on one session is applied twice.
- **C05-038:** the reconciled close loses the move across a no-trade session. Nothing reads it yet.
- **C01-001:** the corporate-action cache key hashes only the last row.

Figures that disagree on screen:
- **C09-003:** the Portfolio holdings table rounds before testing the sell lines.
- **C07-001:** every sortable table sorts negatives as text (U+2212). Confirmed by running it.
- **C07-018:** "Is the rally shared?" prints a made-up change when a past share is missing.
- **C04-025:** "Book at risk" volatility is low because missing days are filled with 0.
- **C09-007:** the yearly max drawdown can miss the year-end close.
- **C08-006, C01-002:** Actions and "ranked elsewhere" take their session from a different frame than the other pages.
- **C08-036:** a Dashboard cache can show one reader's ranks to everyone.

Record and backtest:
- **C09-016:** Portfolio "Systems side by side" can show a recomputed figure for a frozen month. Display only; nothing writes back.
- **C05-011:** a month-books cache key leaves out membership and actions.
- **C05-020:** a corrupt `membership_history.json` silently turns off point-in-time membership.
- **C08-025:** a failed index store silently benchmarks Midcap and Smallcap runs against the Nifty 500.
- **C04-041:** the Kite upload cuts BAJAJ-AUTO to BAJAJ.

Scripts:
- **C10-016:** BSE days that fail to parse are never retried, and BSE's HTML block page reads as "no file".
- **C10-023:** breadth falls back to the Nifty 500 without saying so.
- **C11-003:** the DII collector skips the Muhurat Sunday.
- **C11-014:** re-running the `ledger` step drops the ICICIPRULI alias.

**8 Tests**
- **T02-001:** both Actions-plan tests assert nothing. The plan sizes money.
- **T03-011:** the record guard reads live `data/track_record.json` and turns red when December is frozen.

## 5. P2, by theme

**1 Formulas (19).**
- Gross MTD cost is not the inverse of net (C04-009).
- Part-year annualising in the record (C05-002); two hit-rate definitions (C05-003).
- "On or before" windows measure the two sides over different dates (C05-028, C05-043).
- Null months are skipped in chains (C05-035).
- Research studies:
  - max drawdown without the start (C14-021);
  - two CAGR forms (C14-014);
  - double cost on simplified books (C14-020);
  - small look-ahead in rank survivorship (C14-012).
- D2-003: the chart's EMA drops gap days; the ranking's does not.

**2 Constants (29).** Retyped instead of imported:
- `HIGH_SESSIONS = 126`, three times (C04-042, C06-031);
- `CRORE`, three constants plus inline `1e7` (X00-002, C05-047);
- the 5e-4 ledger tolerance, twice (C05-015, C05-026);
- 21 sessions a month (C07-014);
- thresholds typed into page text (C06-005, C06-024);
- JS-only thresholds (C07-021);
- the 52-week "enough history" rule, three numbers (C04-028).

The census of every site of 252/250/365/21/63/126/crore is in the branch artefacts (`mech/domain_constants.md`).

**3 Units and formatting (30).**
- **The contract (C06):** `formats.py` takes fractions, uses a U+2212 minus, rounds half-up via `Decimal(repr(x))`, prints "–" for missing values, and has no crore helper.
- **Ways around it:**
  - float ×100 with Python rounding (C08-017, C06-030, C05-041, C06-004, C06-027);
  - hyphen-minus in theme ratios (C07-006);
  - a JS crore formatter that disagrees with Python on half values (C06-014, C07-020);
  - the "lvl" format read back two ways (C06-018);
  - formatted text parsed back as numbers (C06-023);
  - fraction and percent mixed under "%" names in the backtest tables (C04-050);
  - naive `datetime.now()` stamps on a UTC runner (C02-008);
  - UTC clock times on Configuration with no zone (C01-020).
- **The guard is narrower than the contract:** `number_format_audit.mjs` accepts Western grouping, an en-dash minus, `−0.0%` and mixed decimals (C11-019). It also never visits `/configuration` or `?sys=nano`/`1000` (C11-020).

**4 Duplicates and centralisation (75).** 196 function names are defined in more than one file (`mech/duplicate_function_names.md`). The ones that matter:
- two owners of `membership_history.json` (C01-021);
- five rules for "is this a session" (C02-017);
- three `window_return`s with different units (C02-004);
- two `trades_table`s (C04-020);
- `standing_weights` re-implementing `_drift_holdings` (C04-016);
- two `benchmarks.csv` readers (C02-001);
- two R2 switches (C02-023);
- `price_tickers` whose `new_symbol` key means the reverse of `auto_renames`' (C02-006);
- local `pct`/`inr`/`cr`/`_lakh` copies (C09-001, C09-002, C08-037);
- research scripts retyping the record's `run_backtest` arguments (C14-003);
- three identical file-hash helpers in storage (C01-031).

**5 Not connected (66).**
- **Whole files:** 55 non-test files reach no production root: 29 in `scripts/research`, 14 in `scripts`, 10 in `nse_index_rebuild` and 2 in `research/`. Another 8 are reached only by tests. Nearly all are documented manual tools or one-off studies. The orphans:
  - `scripts/fetch_nse_history.py` (C11-018);
  - `scripts/build_market_cap_history.py`, whose workflow is gone (C10);
  - `docs/mockups/*.html` (C07-025).
- **Symbols:**
  - 6 never referenced: `read_membership_as_of`, `years_led`, `MomentumEngine.get_industry_rankings`, `R2DatasetReader.read_current_parquet`, `lw_chart.colour_for`, `theme.warn_word`;
  - 29 referenced only by tests (`mech/unreferenced_symbols.tsv`), among them `PortfolioOptimizer` (C05-031) and `actions.buy_orders` (C04-017);
  - about 250 lines of yfinance-shaped helpers in `price_loader` (C02-027, T02-018);
  - `theme.FORMAT_MAP` (C07-002);
  - backtester statistics no page reads (C04-022);
  - `FORCE_FULL`, set but read nowhere (T04-018);
  - about 69 of 165 CSS classes in `page.css` produced nowhere (C06-022).

**6 Remnants (100).**
- **Yahoo-era text** after the 2 Oct retirement: C01-011, C02-009, C02-029, T02-013, T03-003, T03-008, T03-009.
- **Docstrings that promise what the code does not:**
  - an STT and stamp-duty "matrix" (C04-008);
  - "does NOT rewrite prices" (C04-035);
  - "research only" on a module that feeds a weekly job (C02-033).
- **Broken doc references:** 35 backticked paths in living docs that do not exist (X00-004), for example `UI_ARCHITECTURE.md:366`, `RRG_REQUIREMENTS.md:8` and `TRACK_RECORD.md:426-484`.
- **Code docstring:** `index_levels.py:3` names `fetch_index_levels`, which is not defined anywhere.

**7 Bugs and silent failures (162).**
- 143 broad `except` sites, judged one by one. Most are deliberate fallbacks with a labelled footer. The ones that hide a failure are filed, for example C08-025, C09-017, C05-020 and C10-020.
- Non-atomic writes of committed data.
- `return None` on a failed read that callers treat as "no data".
- The NSE `namechange.csv` holds 251 duplicate rows (X00-006).
- Two research scripts print results typed into the code (C14-001, C14-017).

**8 Tests (65).**
- **Assertions that cannot fail:**
  - `a < b or b <= a` (T03-024);
  - a condition inside a comment (T03-020);
  - a file with zero tests (T04-014).
- **Tautological:** tests that re-implement the code (T01-005, T01-020, T04-016, the last with the wrong unit).
- **Pinned to removed features:** Yahoo, the weekly full sync.
- **Tied to data, the working directory or time:** tests on nightly-written data, and checks that expire (T04-001, T04-011).
- **Source-text greps** that can pass while the behaviour breaks.

## 6. To do, in order

Each package lists its findings, what is done, and how we know.

**P0, open**
1. **C07-017.** Guard every subtraction in `dash_charts.js` readouts with a null check (lines 260-263 and 294-297, which also fixes C07-018). Done when a node test of the readout with `v=[5.2,null,7.0]` prints "–" and no "pts".
2. **C04-021.** `backtest_page.months()` should start from the first complete month after the fill when the fill is a month's last session, and `years_table` should skip a year made only of the fill. Done when the default run reads 203 months with no 2009 row, `backtest_reference.json` is rebuilt, and a test with a curve from 31 Dec 2009 passes.

**P0, done:** K01-001 and C02-005 (#757), C05-046 (#756).

**P1 packages, highest risk first**
1. **Writers.** C10-020, C07-032, C07-037/C02-007, C11-029, K01-002, K01-013, C07-029.
   - Fix: a shrink check against the committed file and a row floor per list. Write to a temporary file and rename it. Record a closed day only on a 404 that NSE's holiday list confirms. Replace `checkout --theirs || true` with a step that fails on conflict markers.
   - Done when a test feeds each writer an empty, truncated or HTML input and the committed file is unchanged.
2. **Audits that cannot fail.** C10-012, C10-015, C12-001, C12-002, C10-004, K01-003, K01-012, C12-018, T01-024.
   - Fix: each limit fails on "not compared". QA fails on JS errors and 5xx. Alerts include `workflow_dispatch` catch-ups. The recovery audit reads month-filed revisions.
   - Done when each audit has a test where the comparison did not run and the audit goes red.
3. **Corporate actions.** C04-034, C02-012, C02-016, C02-020, C05-038, C01-001.
   - Fix: detect against the last trading session. Dedupe actions per session. Read the `DV` wording. One R2 actions reader. A full-frame cache key.
   - Done when there are tests with the crafted cases from the findings, the long-file audits pass, and per CLAUDE.md the rule is fixed and the file rebuilt, with no price changed by hand.
4. **Figures that disagree on screen.** C08-001, C09-003, C08-035, C09-035, C09-039, C06-026, C07-001, C07-018, C04-025, C09-007, C08-006, C01-002, C09-022, C09-009, C08-036.
   - Fix: every number through `formats.py`, rounded once. Thresholds imported from `exit_watch`. One session source (`session_of`). The table sort reads `data-v` as `screener_table` does.
   - Done when the number-format audit is widened (C11-019) and passes, and tests check the values from the findings.
5. **Record and backtest.** C04-001, C09-016, C05-011, C05-020, C08-025, C10-018, C04-041, D2-002.
   - Fix: membership by signal session. A guard against frozen months in `_systems`. Full cache keys. Log, and refuse, on a corrupt membership file. The tax rates moved into `src/`. The S245 fill rule in the month's config fingerprint.
   - Constraint: none of these may move a frozen month. Check with `replay_frozen_month.py`.
6. **One home for formulas and constants.** C05-005, C01-009/C05-033, T03-022, X00-002, C04-042.
   - Fix: `src/engine/metrics.py` takes CAGR, volatility, Sharpe and Sortino, and `config.py` takes `SESSIONS_PER_YEAR`, `CRORE` and `HIGH_SESSIONS`.
   - **Owner decision first:** √250 or √252 (#638), and the part-year rule.
7. **Page wording.** C08-016, C08-049, C09-004. Draft the text, then the **owner approves it**.
8. **Tests.** T02-001, T03-011. Fixtures with the columns `plan_rebalance` reads, and the guard on a fixture copy of the ledger.

**P2 (546), in themed PRs after the above.**
- Dead and test-only code (group 5): per CLAUDE.md and S263 (A), list it in `docs/PENDING_DELETIONS.md` for the owner, then remove it.
- Remnants and broken doc references (group 6): add the doc-reference check to CI.
- Formatting (group 3) rides with P1 package 4.
- Tests (group 8): one PR.
- The reachability tool (`audit_workspace/tools/reach.py` at `45e664e`) should run as a CI report, so new orphans show up.

**Owner decisions surfaced** (not decided by benchmark: they touch data sources, money or published figures):
- **X00-001:** the data-check skill says "no browser user agent". `DATA_CORRECTNESS` §9 says NSE and BSE need one, and 27 code sites send Chrome strings. Which rule holds?
- **#638 (C01-009):** √250 or √252.
- **D2-005:** at the six-monthly-reset change-over, new buys are sized from the 1 Oct fill (about 4.8% each), not the 2 Nov one (5%).
- **C09-004:** may Portfolio name its price source?

## 7. Not checked

- The live site, rendered pages and R2 contents. Every check was against committed data and local runs.
- Network sources (NSE, BSE, Screener, NSDL). For example: whether NSE still refuses a non-browser User-Agent, and whether the Muhurat flows are in NSE's monthly DII total.
- How far the Nano November tile moves after the C05-046 fix (it needs the Screener store).
- Research conclusions were checked for formula drift, not re-run.
- Python 3.14: the local suite ran on 3.13.
- Data files were inventoried, not read line by line. Doc prose was checked only through its backticked references.
