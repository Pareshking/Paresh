# Audit brief for batch agents (read all of it before starting)

Repository: `/home/user/Paresh`, the NSE Momentum Terminal. It ranks Indian equities by momentum, runs backtests and
keeps a frozen monthly track record. Prices are the product: **a wrong number shown or published is the worst kind of bug.**

The layout:

- `app.py` is the Streamlit entrypoint.
- `src/core`, `src/storage` (R2 object store), `src/loaders` (price/index/reference loaders), `src/engine` (ranking,
  backtest, track record, metrics), `src/ui` and `src/ui/views` hold the pages.
- `scripts/` holds jobs run by `.github/workflows/*.yml`, plus manual audits and research. `r2/consumers` reads R2.
- `research/`, `scripts/research/` are one-off studies. `nse_index_rebuild/` is a manual rebuild of index membership
  from NSE notices.

## Your job

You own one batch: `audit_workspace/batches/<ID>.files.tsv` (the files) and `<ID>.functions.tsv` (every
function, method and class in them, from the AST). You must **read every line of every file in your batch** with the
Read tool, using offset/limit chunks for long files. Do not skim, sample or stop early. Apply all three lenses below to
every file. The only exception: a minified third-party bundle (for example `static/lightweight-charts.standalone.production.js`).
For that, check only the licence header, the version and how it is loaded.

### Lens A: formulas, constants, units, numeric semantics
- Every formula: returns (simple/log/cumulative/period/annualised/CAGR), drawdown and max drawdown (sign convention,
  peak basis), rolling highs/lows, volatility and annualisation (sqrt(252)? 250? 365?), Sharpe/Sortino, z-scores,
  normalisation, momentum scores, ranks, weights, turnover, costs, tax, and market cap (crore = 1e7).
  Note the exact expression and its conventions so they can be compared across files.
- Magic numbers and domain constants (252/250/260/365 days, 12/21/22/63/126/189 lookbacks, thresholds, ₹2,000 Cr,
  750, 1000, timeouts, retries, rounding digits). Is the constant defined once and imported, or retyped? Does it
  conflict with the same concept elsewhere? `audit_workspace/mech/domain_constants.md` and `duplicate_constants.md`
  list every site in the repo.
- Units, scale and sign: a fraction (0.052) against a percent (5.2), a bps value against a percent; signed against
  unsigned drawdown; `+5.2%` against `5.2 %` against `5.2%`; the minus sign `−` against `-`; ₹ and Cr labels.
  Also naive against tz-aware timestamps (IST vs UTC, `date.today()` on a UTC runner), and inconsistent rounding.
- Maths bugs: look-ahead (using today's close for today's decision, `shift` direction, reindex/ffill across the
  future), off-by-one windows and slices, `iloc[-1]` on unsorted data, division by zero, NaN/inf propagation
  (`fillna(0)` on returns hiding missing data), silent dtype coercion, mixing adjusted and raw prices, and calendar
  against trading-day windows.

### Lens B: symbols, duplication, centralisation, reachability
- Is a function/class/constant here a copy or a near-copy of one elsewhere? See
  `audit_workspace/mech/duplicate_function_names.md` (same name in several files; DRIFT = different bodies),
  `duplicate_bodies.md` and `duplicate_constants.md`. For each such name in your batch, read the other copies too
  (read only what you need) and say whether they differ in a way that matters (different numbers for the same concept).
- Logic re-implemented ad hoc instead of calling a shared helper (for example a local `pct()` or `fmt` while
  `src/ui/formats.py` exists; a local trading-day calendar while `src/loaders/trading_days.py` exists).
- Reachability: `audit_workspace/mech/reachability.md` (whole files unreachable from app/workflows, or reached
  only from tests) and `unreferenced_symbols.tsv` (functions referenced nowhere, or only by tests). Confirm or
  refute each entry for your files. Also find dead branches: flags that are always one value, parameters that no
  caller passes, `if` arms that cannot run.
- Broken wiring: imports of names that do not exist, a call with the wrong signature, a CLI flag a workflow passes
  that the script does not accept (check `.github/workflows` with grep when your file is a script).

### Lens C: dead code, remnants, hygiene, error handling
- Remnants of deleted features: comments, docstrings, column names, env vars, CLI args, R2 keys or files that refer
  to things that no longer exist (grep to confirm). Commented-out code. Debug prints in library code (`src/`).
- Error handling: bare `except`, `except Exception: pass`, swallowed errors in a production path, `return None`
  that callers do not check, retries without a cap, missing timeouts on HTTP calls. `audit_workspace/mech/ruff_extended.txt`
  has the mechanical hits (BLE001, S110, S112, DTZ...). Judge each one in your files: harmless, or does it hide a
  wrong number or a lost write?
- Hardcoded secrets, tokens and local absolute paths, and fragile assumptions (column order, sorted index, file exists).
- Bloat: god-functions (>150 lines doing several jobs), near-duplicate scripts, `_v1/_old` files.

### Test batches (IDs starting T)
Read every test. Apply A, B and C where they fit, and also: tests that re-implement the formula they test
(tautological), assertions that cannot fail, `skip`/`xfail`, tests that grep source text instead of testing
behaviour (note them, they are a project convention, but say when one could pass while the behaviour is broken),
tests pinned to removed features, duplicate tests, and dependence on network, real time or the clock. Also look for
constants in tests that conflict with `src/` (for example the test uses 252 while the code uses 250). For each test
file, name in the coverage notes the src module(s) it exercises.

### Config batch (K01)
Workflows: check that every script and flag they call exists. Look for overlapping crons and cron comments that state
the wrong IST time, `continue-on-error` or `|| true` hiding failures, missing `timeout-minutes`, Python versions that
differ across `.python-version`, `Dockerfile`, workflows and `ruff.toml`, secrets or env vars referenced but never
read (grep the code) and the reverse, duplicated job logic, and permissions. Also check `requirements.in` against
`requirements.txt`, the Dockerfile, the devcontainer, the Streamlit config, and the pytest and ruff config.

## Before you report: is it already known?
`docs/DATA_CORRECTNESS.md` §5 lists findings already explained. `docs/TODO.md` and `docs/PENDING_DELETIONS.md` hold open work.
Grep them for the symbol or file. If a finding is already there, still record it, but add `known: <doc + S-number/§>`.

## Rules
- **Read-only.** Write only `audit_workspace/batches/<ID>.*`. Do not edit any other file, and do not run git
  commands that change state.
- No network access, no R2 and no workflows. Do not run scripts that write to `data/` or download. You MAY run small
  local Python snippets (`cd /home/user/Paresh && python -c ...`) that call a pure function on a crafted input
  to **prove** a bug. That is the strongest evidence; label it `verified: executed`. Do not run the full test suite.
- Every finding cites `file:line` or `file:start-end`, quotes the code, and states how it was verified (`read`,
  `grep`, `executed`) and its confidence. If you suspect something but cannot prove it, say so (confidence low) rather than drop it.
- Do not report pure style that ruff's project config already accepts, unless it hides a bug. `print` in CLI
  scripts is fine; in `src/` library code it is a finding (P2). `zip()` without `strict=` only counts if the lengths
  can really differ.

## Severity
- **P0**: a wrong number shown on a page or published (ranks, returns, backtest, track record, prices, market cap),
  data loss or corruption, a production path that is broken or silently does nothing, or a leaked secret.
- **P1**: a latent correctness risk (an edge case that will produce a wrong number), duplicated logic that has
  drifted or will drift, a swallowed failure on a production path, or a unit/format inconsistency a user sees.
- **P2**: dead or unreachable code, stale remnants, hygiene, missing centralisation without drift yet, and
  naming.

## Outputs (write incrementally, after every file or two; do not hold findings until the end)
1. `audit_workspace/batches/<ID>.findings.md`: append findings in this exact form:

```
### <ID>-<NNN> | P0/P1/P2 | <category> | lens A/B/C/T/K
- where: path/to/file.py:120-134 (also: other/file.py:88)
- what: one or two sentences stating the defect
- evidence: `quoted code` (and the executed snippet + output if any)
- impact: what goes wrong, for whom, and when
- fix: concrete change (where the single source of truth should live)
- verified: read | grep | executed ; confidence: high|medium|low ; known: no | <ref>
- not checked: what you did not verify
```
Categories (use exactly one): `formula`, `constant`, `unit-format`, `lookahead`, `numeric-edge`, `duplicate-symbol`,
`centralization`, `unreachable`, `dead-code`, `stale-remnant`, `error-handling`, `bug`, `wiring`, `security`, `perf`,
`test-quality`, `config`, `docs-mismatch`.

2. `audit_workspace/batches/<ID>.coverage_files.tsv`: a header row `file	lines_read	symbols	status	notes`, then
   one row per file in your batch. `lines_read` is `1-N`, with N equal to the file's line count.
   status = `done`. Notes: one line (for tests: the src modules exercised).
3. `audit_workspace/batches/<ID>.coverage_functions.tsv`: a copy of `<ID>.functions.tsv` with one more column,
   `verdict`. It holds `ok`, or the finding IDs that concern that symbol (`C04-003,C04-007`). Every row must have a verdict.

When done, reply with at most 25 lines: the counts by severity, the five most serious finding IDs with one line each,
and an explicit statement that every file was read 1..N (or name any that were not, and why).
