# Audit brief: NSE Momentum Terminal (Pareshking/Paresh), 23 Dec 2026

You are one reviewer in a focused code audit. Your unit's file list is given at the end of your prompt. This brief
is the shared understanding every reviewer starts from. Earlier audits of this repository produced hundreds of
low-value findings because reviewers did not understand the product; read this brief fully before opening code.

## 1. What the product is

A Streamlit site (`app.py`, deployed on Streamlit Cloud at paresh.streamlit.app) that ranks Indian equities by a
momentum score, holds a 20-stock model book per "system", records that book's monthly performance in an
**append-only, frozen** track record, and shows Dashboard, Actions, Screener, Portfolio, Market, Indices, Sectors,
Watchlist, Backtest, Configuration and Guide pages. **The prices are the product: data correctness comes before
features.** Everything is pre-tax unless a page says "after tax".

Owner: Paresh (non-programmer, decides rules and wording). Many rules look odd but were decided by the owner; they are
recorded (see §4). The repository is public.

### The score (System-1)
`src/engine/calendar_momentum.py`: for 1/3/6/9/12 calendar months, a "period Sharpe" = log return over the window /
(population daily SD x sqrt(n)); each window winsorised at ±3σ, z-scored, clamped ±3; weighted 10/30/30/20/10,
renormalised over the windows a stock has. No skip-month (deliberate). Windows open on the last session ON OR BEFORE
the same date back (S211, from 5 Dec 2026; replay of older frozen months uses the old "on or after" rule via
`legacy_start` / `window_rule_from`). Entry gates (EMA, near 52-week high, etc.) live in `momentum.py`/`backtester.py`.
A stock needs 63 sessions to be ranked (`momentum.MIN_OBSERVATIONS`), 126 to be judged against a 52W high.

### Systems (universes)
Today: Nifty 750 (`750`, default, NSE Nifty Total Market), Nifty 1000 (`1000`), `nano` (> ₹2,000 Cr outside the
750), `combined` (750 + nano). **From the January 2027 book (signal 30 Dec 2026) there are three systems**: 750,
1000, and Ultra Nano Cap (key still `nano`: ≥ ₹1,000 Cr outside the Nifty 1000, tracked to ₹500 Cr, priced from
₹800 Cr; `src/engine/ultra_nano.py`); Combined retires (ledger kept read-only). All system definitions:
`src/engine/systems.py`, `src/engine/extra_universe.py`, `docs/THREE_SYSTEMS.md`.

### Prices (the critical chain)
- Screener.in closes (R2 `prices/screener`) are the ranking's first source; NSE's own daily closes
  (`data/nse_prices`, two-year closes on R2/release, adjusted for splits/bonus/demergers/rights/large dividends)
  fill what Screener lacks; Screener's weekly stretch (older than ~1 year) is filled with NSE daily moves by ratio.
  One function decides the frames for both the app and the nightly precompute: `src/loaders/price_source.py`
  (`ranking_frames`). No Yahoo anywhere (owner, 2 Oct 2026).
- The NSE long file (`nse_long_close.parquet`, R2) holds adjusted NSE closes from 2010 for backtests; NSE-only gaps
  filled from BSE raw closes (`bse_fill.py`). Corporate actions parsed from NSE files (`nse_bundle.py`,
  `nse_adjusted.py`), renames via `nse_identity.py`, hand corrections with evidence in `data/nse_prices/notes.json`.
- Rules for prices: `docs/PRICE_PIPELINE.md`. Explained data findings: `docs/DATA_CORRECTNESS.md` §5 and §6.

### The nightly chain (GitHub Actions; GitHub's scheduler starts runs 4-22 h late, S252)
`screener_sync.yml` (Screener walk, ~35 min) → `daily_sync.yml` (workflow_run; NSE collect, membership, market
caps, lists, benchmarks, precompute rankings per system, publish to R2 + release `data-latest`, commit `data/`) →
`nse_long_prices.yml` (long file build + audits + daily history) → `canonical_parity.yml`, `app_pack.yml` (bundles
job outputs into R2 `app/pack` which the app reads, S172). `screener_catchup.yml` every 3 h re-dispatches a writer
that is behind; `cloudflare/clock/` is an outside timer (S307, not yet deployed). Data commits carry `[skip ci]`.
A session's close is downloadable as final only after 22:30 IST (`DOWNLOAD_SETTLES`, `market_time.session_is_downloadable`); `session_is_complete` is the 16:00 IST market-close test.

### The app's data path
`app.py` loads prices for the selected system on every page (cached: `st.cache_resource` shared frames, disk copy
`src/loaders/shared_prices.py`), applies flagged corporate actions (`engine/corporate_actions.adjust_ohlc`), then
accepts the nightly precomputed ranking only if every term of its contract matches (`ranking_store.ranking_terms`,
`pipeline.price_fingerprint`), else ranks live. Code/data pulls trigger module reloads and cache drops
(`src/core/code_reload.py`, `src/core/memory.py`, `app_pack.refresh/take_replaced`).

### Track record, model book, freeze
`src/engine/track_record.py` (`TRACK_RECORD_CONFIG`, `SHADOWS`), `model_record.py`, `freeze_bundle.py`,
`parity_audit.py`, `scripts/update_track_record.py`, workflow `monthly_track_record.yml` (1st-5th of each month).
Closed months are frozen once into `data/track_record*.json` with a config fingerprint; replays must reproduce them
(parity gate; accepted drifts in `src/engine/parity_accepted_drift.json`). Rules are **forward-dated**: a rule change
applies from a named signal date so frozen months replay unchanged (`FORWARD_DATED_KEYS`, `high_rule_from`,
`window_rule_from`, `GAP_RETURNS_FROM`, `MEMBERS_ONLY_SCORING_FROM`). S185: each frozen month has an evidence bundle
on R2; stored books are held as stored; the freeze refuses if the new book moves (tolerance 0.01 pp). Portfolio and
Actions read the record's pinned replay (`src/ui/canonical_book.py`, `model_plan.py`); Backtest is independent
research on the NSE long file.

## 2. Where we are: launch on 1 Jan 2027
- Code freeze 24 Dec 2026 (rehearsal 2). Signal night **30 Dec** (January book ranked at the 30 Dec close, S245),
  fill night **31 Dec** (bought at the 31 Dec close). Both nights a scheduled task dispatches `screener_sync`.
- **1-5 Jan**: the freeze writes December 2026 into every ledger (750, 1000, nano, combined) and the first months of
  the shadow books (skip-5 etc.). S185 gate and parity gate run. The Ultra Nano switch (S198) and Combined's
  retirement take effect with the January book.
- NSE's 2027 holiday list is missing (S137, needed by 27 Jan).
So: anything that can make 30 Dec - 5 Jan go wrong (a wrong January book, a refused or wrong freeze, a page that
breaks at the year turn or month turn, a stale or missing price that night) is the highest-value finding.

## 3. Prior audits: do not repeat them
- `docs/archive/S264/ALL_FINDINGS.tsv` (622 rows, 2 Dec 2026, read at commit 20701ae): columns
  id, final, filed, status, group, category, where, what, fix, verified, verdict, note. **Before reporting anything,
  grep it for your file name and the symbol.** If it is there and fixed, report only if the fix is wrong, incomplete
  or regressed (give its ID). If it is there and open or closed by the owner, do not report it.
- `docs/HANDOVER.md` section "Found, not fixed"; `docs/DATA_CORRECTNESS.md` §4 (decisions in force) and §5 (findings
  already explained); `docs/TODO.md` (open items, S-numbers). Something listed there is known: do not report it,
  unless you have new evidence that it is worse than recorded.
- Code changed since the S264 read (`git diff 20701ae..HEAD -- <file>`) has had the least review. Read every file
  in full, but spend extra care on those hunks. `git log --format='%h %ad %s' --date=short -- <file>` shows why it
  changed.

## 4. Decided rules: these are not bugs
Owner decisions are recorded in `CLAUDE.md`, `docs/DATA_CORRECTNESS.md` §4, `docs/*_REQUIREMENTS.md`,
`docs/PAGE_DESIGN.md`, `docs/TRACK_RECORD.md`. Examples: no skip-month; period Sharpe not annualised; √252 annualising;
52W = last 365 days rolling; dividends < 10% left in prices; demergers priced at the ex-date fall; Screener first,
NSE second; frozen months never rewritten; forward-dated rules; "decided by rule/benchmark, owner to confirm" items.
If you think a decided rule is itself wrong, you may say so as a **Note** with your reasoning and evidence, never as a
bug. Before calling anything a bug, search the docs for the rule (`grep -rn <keyword> docs/ CLAUDE.md`).

## 5. What to report (and what not)
Report, in order of value:
1. **Wrong numbers**: a figure on a page, a rank, a book, a frozen month, a published dataset that is or can become
   wrong, with the condition under which it happens.
2. **Broken or fragile production paths**: a job, a chain step, a cache, a reload, a publish that fails or silently
   does nothing under conditions that occur in practice (late GitHub runs, a month/year turn, a holiday, NSE
   refusing, a partial download, R2 down, two runs racing, a rename, a new listing).
3. **Silent failures**: an exception swallowed, a warning where a failure is needed, a fallback that serves stale or
   different data without saying so.
4. **Launch risks** (§2).
5. **Cost/speed/maintainability** only where it is material and measurable (minutes, MB, seconds, a duplicated rule
   that has already disagreed), each with a cheaper or faster alternative.

Do **not** report: style, naming, comment length or tone, type hints, lint-level nits, "could add a test" without a
concrete gap, hypothetical inputs that cannot occur in this pipeline, anything §3 or §4 already covers. Ten verified
findings are worth more than a hundred guesses. An empty report for a clean file is a valid result.

## 6. Evidence standard
- Quote the code (path:line and the lines themselves) for every finding. Read the callers and callees across files:
  a finding that depends on how a function is called must show the call site.
- **Reproduce by execution wherever possible** (a few lines of Python on synthetic input or on committed `data/`).
  Say "verified by execution" and paste the command and output, or "by reading only" and why it could not be run.
- Say what you did not check. Do not overstate. Give your confidence: High (executed or certain from code),
  Medium, Low.
- Independent evidence for data claims: a different source (NSE/BSE file), dated. Our own output reproducing itself
  is not evidence.

## 7. Environment and rules for you
- Repository: `/home/user/Paresh` (HEAD = origin/main, 0667d53, 22 Dec 2026). **Read-only.** Never edit, create or
  delete a tracked file, never run `git checkout/stash/reset/commit/push`, never run workflows or `gh` writes, never
  call NSE/BSE/Screener/R2. Other reviewers share this checkout.
- Python 3.14 venv with all requirements: `. (the audit venv)/bin/activate`. Run
  from the repo root (`cd /home/user/Paresh`) so `src` imports. The two-year NSE closes are cached at
  `data_cache/nse_prices_closes.parquet` (to 4 Dec 2026). Committed data is in `data/`. No R2 credentials.
- Write scratch files only under your own directory: `scratch:work/<UNIT>/`.
  Do not run the full test suite (it is being run separately). You may run single test files with
  `python -m pytest tests/<file> -q -p no:cacheprovider`. If anything you run writes into the repo, report it.
- Do not spawn further agents.

## 8. Output
Write `scratch:out/<UNIT>.md` with:

1. **Coverage table**: every file in your list, its line count, "read 1-N", and the git-diff-since-20701ae size you
   reviewed. Every file must appear. If you could not read part of a file, say which lines and why.
2. **Findings**, each as:
   ```
   ### <UNIT>-NN  <one-line title>
   - Severity: S1 | S2 | S3 | Note      (S1 wrong figure/broken production path reachable in practice or on the
     launch path; S2 latent wrong figure, silent failure or data-loss risk under plausible conditions; S3 material
     cost/speed/maintainability with a measured or clearly bounded effect; Note: a decided rule questioned, or an
     observation)
   - Confidence: High | Medium | Low
   - Where: path:line[-line] (and call sites)
   - What: the defect, precisely
   - Evidence: quoted code; execution command and output, or "by reading only"
   - When it bites: the concrete condition and the page/figure/job/dataset affected; launch-relevant? (yes/no, why)
   - Prior: S264 ID / TODO S-number / DATA_CORRECTNESS row if related, else "none found (grepped: <terms>)"
   - Fix options: 1-3 options, each with cost (lines/hours), risk, what it gives up; mark the one you recommend
   - Not checked: what remains unverified
   ```
3. **Cross-unit leads**: anything you saw that belongs to another unit's files (one line each, path:line, why).
4. **What is solid**: at most 5 lines naming the parts you checked closely and found right (so they are not
   re-audited).

Return to the caller a summary of at most 25 lines: counts by severity, the S1/S2 titles with IDs, and the path of
your output file.
