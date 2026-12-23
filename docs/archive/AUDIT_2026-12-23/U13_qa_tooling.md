# U13_qa_tooling: Production QA, headless smoke, page audits, crawl and probes

Reviewer U13, 23 Dec 2026, HEAD 0667d53. Read-only. Execution in `work/U13_qa_tooling/exec/` (a three-page Streamlit
demo app on port 8655, started and stopped by me; nothing written to the repository: every Python run used `-B` and
`PYTHONDONTWRITEBYTECODE=1`, and `git status --porcelain` is empty). GitHub REST was read for run lists, job step
times and one nightly Full Validation log (run 51237107865). Production QA logs for 9 runs from 17 to 22 Dec and 13
older runs, plus one report artifact (49839975326), came from the stopped first attempt. I checked them again before
using them.

## 1. Coverage

| File | Lines | Read | Diff since 20701ae | Runs where / against | Cost per run (measured) |
|---|---|---|---|---|---|
| scripts/production_qa.py | 2443 | 1-2443 | +864 / -113 | V1 Production QA, on each push to main + daily 03:17 UTC; **deployed site** | 3.7 min mean per run, with portfolio QA (300 runs, 17 Nov-22 Dec: 1,112 min; 253 push, 41 schedule, 6 dispatch) |
| scripts/portfolio_production_qa.py | 312 | 1-312 | +51 / -10 | same job, after it; **deployed site**, 750 only | about 15 s |
| scripts/_streamlit_nav.py | 428 | 1-428 | +66 / -31 | imported by both live probes | - |
| scripts/headless_smoke.py | 296 | 1-296 | +81 / -24 | Full Validation; **local AppTest, no R2 keys** (release files) | 51 s (run 51237107865) |
| scripts/layout_audit.mjs | 176 | 1-176 | +34 / -6 | Full Validation; local app on R2 | one browser step runs every node audit below: 902 s in all (nightly 51237107865), about 4 min of it layout and requirements |
| scripts/check_dashboard_requirements.mjs | 100 | 1-100 | +7 / -6 | Full Validation; local | in the 902 s step |
| scripts/number_format_audit.mjs | 88 | 1-88 | +21 / -9 | Full Validation; local, 17 URLs x 2 widths | about 3 min |
| scripts/glossary_audit.mjs | 123 | 1-123 | +5 / -4 | Full Validation; reads the number audit's cache | 0 s (cached) |
| scripts/_page_text.mjs | 101 | 1-101 | +64 / -34 | shared reader for the two above | - |
| scripts/_page_dates.mjs | 237 | 1-237 | +48 / -14 | rule 9 of the number audit; page_dates_audit | - |
| scripts/page_dates_audit.mjs | 38 | 1-38 | +3 / -2 | manual (header: "for the live site") | - |
| scripts/_settle.mjs | 78 | 1-78 | +20 / -6 | every node audit | - |
| scripts/_requirements.mjs | 38 | 1-38 | +38 (new) | check_dashboard_requirements | - |
| scripts/link_crawl.mjs | 377 | 1-377 | +76 / -12 | Full Validation; local, 3 systems on PRs, 4 at night | 411 s at night (4 systems) |
| scripts/chart_hover_audit.mjs | 69 | 1-69 | none | Full Validation; local, SANSERA | about 13 s |
| scripts/cold_start_probe.py | 340 | 1-340 | +37 / -21 | V1 Cold Start Probe, dispatch only; deployed | up to 60 min |
| scripts/audit_page_bench.py | 188 | 1-188 | +30 / -10 | manual, local | - |
| scripts/rehearse_pages.mjs | 89 | 1-89 | +89 (new) | manual, rehearsal sandbox | - |
| scripts/section_diff.mjs | 71 | 1-71 | +6 / -5 | manual (page-redesign skill) | - |
| scripts/_parts_diff.mjs | 19 | 1-19 | +19 (new) | section_diff | - |
| scripts/sectors_mockup_figures.py | 301 | 1-301 | +10 / -24 | manual, mock-up figures only | - |

Callers read: `.github/workflows/v1-production-qa.yml`, `v1-full-validation.yml`, `v1-cold-start-probe.yml`,
`scheduled_failure_alert.yml`; `src/ui/views/portfolio_page.py` (calendar), `src/ui/views/indices_view.py` (footer),
`src/ui/formats.py`, `src/ui/components.py` (pill), `src/loaders/app_source.py`, `app_pack.py`.

What the live checks catch (first attempts that went red since 1 Dec): 6 were the harness's own fault (Configuration
probe x5 = S306, reset button x1), 3 were false reds at the month turn (Portfolio MTD, 1-2 Dec, fixed by S263), 2 were
deploy races (fixed by S263 B6), 3 were real slowness (Actions over budget, 2 Dec) and 1 was real stale data (Late
market caps, 14 Dec). The first fault class still open is U13-01.

## 2. Findings

### U13-01  Portfolio visual QA fails on every month's last-session evening, first on 31 Dec / 1 Jan
- Severity: S2 (false red in Production QA during the launch window; no figure is wrong)
- Confidence: High (executed)
- Where: scripts/portfolio_production_qa.py:270, 282-283; the page's side is src/ui/views/portfolio_page.py:1006-1010
- What: The Calendar check needs a live-month mark shaped like "Dec so far":
  ```python
  "calendar_live_month_marked": bool(re.search(r"\b[a-z]{3} so far\b", body_folded)),
  ...
  if not (mtd_checks["calendar_grid_present"] and mtd_checks["calendar_live_month_marked"]):
      report["failures"].append(f"{name}: Calendar card live-month evidence is incomplete")
  ```
  S284 (5 Dec) took "so far" off a month that has closed:
  ```python
  closed = rc.closes_month(p.as_of)
  note = ("" if closed and this.month == 12 else f" · to the end of {this:%b}" if closed else f" · {this:%b} so far") \
  ```
  S284 updated `MONTH_TILE` in the same QA file to accept "whole month" (HANDOVER: "which Production QA's pattern now
  reads too"). It did not update `calendar_live_month_marked`. Once the page holds a month's last close, nothing on
  the Portfolio page matches the pattern.
- Evidence: `exec/cal_closed.py`. It uses the page's own `calendar_html` and the section functions on the
  `tests/test_portfolio_ux_contract._page` book, with `as_of` changed:
  ```
  2026-12-30 closes_month: False groups: [('2026', ' · Dec so far'), ...]  QA regex on grid: True
  2026-12-31 closes_month: True  groups: [('2026', ''), ('2027', ' · from January, ...')]  QA regex on grid: False on all three tables: False
  2027-01-29 closes_month: True  groups: [('2026', ''), ('2027', ' · to the end of Jan')]  QA regex on grid: False
  2026-12-31 page html (no chart specs): [] | chart specs: [] | month tile: ['whole month · dec']
  ```
  (The last line covers header, book, equity, systems and calendar together.) The previous month turn already turned
  this job red 3 times in a row (46745474615, 46784270346, 46796353276; the "MTD summary" part, fixed by S263).
- When it bites: from the moment the live app holds the 31 Dec close (fill night) until it holds 1 Jan's. This
  includes every push to main in that window, and the 1 Jan scheduled run (03:17 UTC nominal; 17-22 Dec it started
  6.0-7.3 h late, about 09:15-10:40 UTC, which is before 1 Jan's close can be downloaded). A red Production QA opens
  the scheduled-failure issue (`scheduled_failure_alert.yml:50,98`) during the freeze, and the owner reads that as
  the post-merge evidence. It fires again on 29 Jan 2027 and on every month-end after. Launch-relevant: yes.
- Prior: S263 (#754, the fill-night QA fix) and S284 (#812, MONTH_TILE only). None found in ALL_FINDINGS, TODO or
  HANDOVER (searched: calendar_live, live.month, "so far").
- Fix options: (1, recommended) Accept the closed-month state. In it, the page has no live month by design:
  `calendar_live_month_marked = bool(re.search(r"\b[a-z]{3} so far\b|whole month · [a-z]{3}|to the end of [a-z]{3}\b", body_folded))`.
  Add a test that runs the QA pattern on `calendar_html` at 30 Dec, 31 Dec and 29 Jan, as
  test_portfolio_ux_contract.py:196 does for mid-month. Cost: about 5 lines and 10 test lines; no page change. (2) Have
  the page write a mark for a closed December too. This changes wording the owner confirmed (S284, S289 item 1). Not
  recommended.
- Not checked: the live page on a real month-end evening, since none has happened since 5 Dec. I did not check the
  section_returns, section_exposure or trades text: the synthetic page lacks their inputs. Grep finds no
  "<3 letters> so far" producer in them.

### U13-02  Production QA's page walk judges each page about 0.5 s after the click; tracebacks on 8 of 11 pages pass
- Severity: S2 (silent pass)
- Confidence: High (executed; live logs)
- Where: scripts/production_qa.py:2189-2229 (walk), 1317-1344 (`settle_after_nav`), 1877-1909 (`measure_page_loads`)
- What: The walk clicks a page, waits for `settle_after_nav`, then reads the body for RUNTIME_TOKENS and
  `stException`. `settle_after_nav` waits only while `stSpinner` is present, and the app shows a spinner only on a
  cold data load (app.py:1104). On a warm session it returns after 0.45 s of "no spinner", before the page's run has
  finished. The next click then starts another run and the earlier one stops. The page-time step does wait for each
  page's run to end (`time_to_idle`), but it never reads the page. So on the deployed site, an exception on Actions,
  Screener, Market, Indices, Sectors, Watchlist, Backtest or Guide, or lower on the stock page, is never judged.
  Dashboard is judged: its full draw is checked by the 1920 px stException read. Portfolio is judged by the portfolio
  QA, and Configuration by the 1024 px read after its audit.
  ```python
  settle_after_nav(page, frame)
  frame = app_frame(page)
  body = frame.locator("body").inner_text(timeout=10_000)
  hits = [t for t in RUNTIME_TOKENS if t in body]
  ```
- Evidence: Live: in all 9 runs from 17 to 22 Dec, the walk printed `Backtest ok via page_link (0.5s)` (0.5-0.9 s).
  The same runs' page times read Backtest at 1.8-24.5 s and Portfolio at 4.4-6.8 s. Run 51031754188:
  `Portfolio ok via page_link (0.5s)` and later `page time Portfolio 6.75s`. Executed with `exec/walk_demo.py`, which
  runs production_qa's own `open_page`, `settle_after_nav` and token check against a demo page that raises
  ValueError 3 s into its run:
  ```
  walk: Portfolio  ok   via top_nav_link (20.8s); body read: '...Portfolio\n\nCurrent boo'
    4 s later, stException on Portfolio: 1 | 'ValueError' in body: True
  ```
  `exec/pagetime_demo.py` shows the page-time step would see it: `page time portfolio 3.81s; stException on the page
  at that moment: 1`.
- When it bites: a fault seen only on the deployed site passes the owner's post-merge evidence (CLAUDE.md: "read
  Production QA after"). Examples are the S302 class (an old disk copy judged fresh), a process with stale modules
  after a pull, memory on Streamlit Cloud, or data that landed after the last CI run. CI's local link crawl opens every
  page and system, but on CI's machine with R2 data, not on the deployed site. Launch-relevant: yes. Actions holds the
  January plan, and the 1-5 Jan merges are judged by this run.
- Prior: none found (searched settle_after_nav, walk, stSpinner, RUNTIME_TOKENS in ALL_FINDINGS, TODO, HANDOVER).
  Related but different: C12-004 (page times' missing readings).
- Fix options: (1, recommended) In `measure_page_loads`, after `time_to_idle` returns, count `stException`,
  RUNTIME_TOKENS and "Prices could not be loaded" in `app_frame(page)` and fail as APPLICATION. Add Screener and
  Configuration to that loop with no budget. Cost: about 15 lines and about 0.1 s per page, plus about 8 s for the
  two extra pages. (2) In the walk, wait with `time_to_idle(page, click_time)` in place of `settle_after_nav`.
  Measured cost: the sum of the warm page times, about 27 s per full-walk viewport (22 Dec), about 1 min per run. It
  also checks the reader's motion (navigation within one session). (1) is enough for the gap; (2) is optional.
- Not checked: whether Streamlit 1.67 on Cloud shows the old page's elements or the new page's first elements at
  0.5 s. Either way the end of the run is unread. A lead for S306, not verified: at 1280 px the Configuration audit
  starts about 0.5 s after the Guide click, while Guide's run may still be going.

### U13-03  The date audit dates a December pill with a January footer a year ahead: CI's number audit goes red on /indices at the year turn
- Severity: S2 (false red in CI in the launch window: it blocks merges, since a PR merges only when CI is green)
- Confidence: High for the logic (executed). Medium for when it happens: it depends on 1 Jan's index file reaching
  the app before 1 Jan's prices, and a CI run falling in that window.
- Where: scripts/_page_dates.mjs:104-115 (`pageSession`); reached through number_format_audit.mjs:76-78 (rule 9,
  1400 px); the footer is src/ui/views/indices_view.py:850, 864 (`as_of = f.as_of`, the index frames' date)
- What: The page's session takes its year from the footer, and corrects only one direction:
  ```js
  let year = Number(foot[3]);
  if (monthIndex(chip[2]) < monthIndex(foot[2]) - 6) year += 1;      // a December footer, a January pill
  ```
  The Indices footer is dated by NSE's index file, which lands a session before the prices: the pill reads "closes
  of 31 Dec" and the footer "Data to 1 Jan 2027". The year then stays 2027, so the session is 31 Dec 2027. Every end
  in 2027, including the footer and "Latest · 1 Jan 2027", is then "before the session with no rule". This state
  occurs: the module's own comment cites 3 Dec ("NSE's index closes in, the price session still 2 Dec").
- Evidence: `exec/year_turn.mjs`, run on the repository's `_page_dates.mjs`:
  ```
  pill "30 Dec", footer "31 Dec 2026": session 2026-12-30; findings 0:
  pill "31 Dec", footer "1 Jan 2027": session 2027-12-31; findings 3: to 1 Jan 2027 (2027-01-01) | to 1 Jan 2027 (2027-01-01) | Latest · 1 Jan 2027 (2027-01-01)
  ```
  With the one-line fix below (scratch copy `exec/_page_dates_fixed.mjs`): `session 2026-12-31; findings 0`, and
  the existing case still works (pill "4 Jan", footer "31 Dec 2026" gives 2027-01-04).
- When it bites: on 1 Jan, between `nse_indices.yml` (cron 14:10 UTC, late as GitHub runs are) and the 1 Jan price
  chain. Any Full Validation in that window fails: the PRs of 1-5 Jan fixes, and the nightly run if the chain is late
  (S252). `page_dates_audit.mjs` run against the live site misdates the same way. Launch-relevant: yes, once a year
  on the first session.
- Prior: S264 C10-003 (fixed: the no-footer case, the runner's year). This pill-before-footer case was not covered.
  None found in TODO or HANDOVER.
- Fix options: (1, recommended) Take the pill's day nearest the footer date:
  `return endOf(chip[1], chip[2], null, null, null, new Date(Date.UTC(+foot[3], monthIndex(foot[2]), +foot[1])))`.
  This handles both directions. Cost: 1 line, plus a fixture in tests/test_page_dates.py. (2) Date the Indices footer
  by the prices' session. This is a page change that hides the index file's real date. Not recommended.
- Not checked: tests/test_page_dates.py was not run against the fixed copy. I did not check whether other pages'
  footers can run ahead of the pill.

### U13-04  Production QA cannot see the live site on the backup copy; its data-source read finds nothing and costs about 20 s per run
- Severity: S3
- Confidence: High (logs and code)
- Where: scripts/production_qa.py:758-772 (`read_data_source`), 1072-1074, 2345-2347
- What: QA looks for the footer's "Data from:" line ("R2, or which files came from the release"). That line was
  removed (owner rule: no source names; #764 deleted the code on 3 Dec; number_format_audit.mjs:74 now forbids
  it). Every run waits out the read (15 s budget with 10 s polls, about 20 s) and prints `data loaded from : not shown`.
  The signals that replaced it are not read anywhere in QA: the footer's BACKUP_NOTE ("(the backup copy: R2 could not
  be reached)", formats.py:325) and the telemetry facts `r2_<label>` / `source_<label>` that the app publishes in
  the element QA already parses.
- Evidence: `not shown` in every log read (1 Dec 46589918924 to 22 Dec 51031754188). The live telemetry in
  49839975326's final_dom.html holds `"r2_rankings": "ok"`, `"source_rankings_nano": "r2"`, and so on.
- When it bites: if Streamlit Cloud cannot reach R2 (for example on a launch night), the app serves the release and
  committed files and the footer says so. Production QA stays green and the owner's evidence says nothing.
  Launch-relevant: partly.
- Prior: none found (searched "Data from", backup copy, read_data_source).
- Fix options: (1, recommended) Replace `read_data_source` with a check on the telemetry facts already read at
  production_qa.py:2072: any `r2_*` fact not "ok", or any `source_*` of "release", fails as INFRASTRUCTURE. Print it
  where "data loaded from" is printed now. Cost: about 10 lines, and it saves about 20 s per run. (2) Look for
  BACKUP_NOTE in the body text. This is cheaper but sees only the pages walked.
- Not checked: how complete the backup copy is today (comment at v1-full-validation.yml:179-180: "partial figures").

### U13-05  On the deployed site, only the Nifty 750 is ever opened
- Severity: Note
- Confidence: High (reading)
- Where: production_qa.py:1810-1815, 2145-2291; portfolio_production_qa.py:143-173
- What: No live check opens `?sys=nano` (Ultra Nano Cap from the January book), `?sys=1000` or Combined's retirement
  line. CI covers them on its own machine: the number and glossary audits read the nano and 1000 pages, and the
  link crawl covers every page on 3-4 systems. A fault that shows only on the deployed site and only for a second
  system goes unseen. One example is a second system's price frames in the same Cloud process (memory).
- Fix: with U13-02 option 1, add `?sys=nano` Dashboard, Portfolio and Actions to the measured pages, exception check
  only and no budget. About 15 s per run.

### U13-06  A Portfolio requirement row pins this year's drawdown dates; the Python matcher cannot express `{date}`
- Severity: Note
- Confidence: High (executed)
- Where: docs/PORTFOLIO_REQUIREMENTS.md row 5, marker `Max drawdown + 29 Jan → 23 Mar, recovered 22 Apr + Worst day`;
  scripts/headless_smoke.py:159-165 (`marker_found`)
- What: The day the 750 book's worst fall changes (a fall deeper than −13.5%), headless_smoke fails on every PR and
  nightly run. Headless_smoke is the only reader of the Dashboard and Portfolio lists. Its matcher also lacks the
  `{date}` form that `_requirements.seen` has, although this row does not need it: the line's dates carry no year
  (`dshort`).
- Evidence: `marker_found(M, "... 29 jan → 23 mar, recovered 22 apr ...")` gives True. After a deeper fall
  ("12 nov → 4 jan, not yet recovered") it gives False. `marker_found("Max drawdown + {date} + Worst day", ...)`
  gives False.
- Fix: write row 5 on its words, not its data: `Max drawdown + recovered|not yet recovered + Worst day` (1 line in the
  doc). Not urgent: the book is near its high (November +8.5%).

## 3. Cross-unit leads
- .github/workflows/v1-production-qa.yml:8-19 (and v1-full-validation.yml:7-17): `paths-ignore` drops `src/storage/**`.
  The live app imports that code (src/loaders/app_source.py, app_pack.py: `R2Archive`, `R2DatasetReader`). A merge
  touching only storage gets no post-merge live QA until the next scheduled run. No such merge since 1 Dec (all
  storage changes came with other files). Unit U08.
- v1-full-validation.yml:164-166: headless_smoke runs with no R2 keys, so it checks the release and committed-file
  path, not the R2 pack the live app reads. The next step's audits do use R2. Unit U08.
- src/ui/views/portfolio_page.py:74-76 `dshort` drops the year. From 1 Jan 2027 the Max DD line "29 Jan → 23 Mar,
  recovered 22 Apr" and similar lines name 2026 dates with no year, and a reader can take them for 2027. Portfolio
  page unit.
- S306 (Configuration first open lands on the Dashboard): possibly the U13-02 timing, since the Configuration click
  lands while Guide's run is still going. Not verified.

## 4. What is solid
- production_qa deploy correspondence: match, newer build, data-only lag, mismatch, plus `_known` fetch and the
  `wait_for_deploy` deadline cut (C12-005). `judge_browser_signals`; the `judge_page_times` app/harness split
  (C12-004); `judge_live_dates` with its grace period (tests/test_s303_live_dates_qa.py).
- CI's text audits fail closed on a broken page: rule 7 (footer) fails any page that dies before its footer, and
  `_page_text` names unread frames. `_requirements.parseRows` refuses empty alternatives in every list (test parses all).
- link_crawl: the retired-system path (Combined from 1 Jan, `ENDED` and `retired_line`, rehearsal 1), the Ultra Nano
  "See it in" name, cap and unread frames as failures, PAGES checked against app.py.
- Year turn otherwise: `_page_dates` with no footer (C10-003), the Backtest's "Data to 31 Dec" marker (rehearsal 1),
  the Actions and Guide ALLOW entries dated 2 Jan 2027, and `MONTH_TILE` "whole month".
