# U14_research: scripts/research (46 files), narrow scope

Reviewer U14_research, 23 Dec 2026, HEAD 0667d53. Scope given by the caller, narrower than the brief's §5: (1) does any
of these files reach production (src/, app.py, workflows, tests); (2) do the live shadow books and rules run the same
code path as the research numbers they were decided on; (3) which files nothing runs or reads. Research style and
method were not reviewed.

## 1. Coverage

"Full" means read line by line. "Targeted" means the parts named. "Refs" means only its imports, outputs and who
references it were checked (grep over src/, scripts/, tests/, app.py, .github/, cloudflare/, r2/), as the narrow scope
asks for files that are neither on a decision path nor reached by production.

| File | Lines | Read | Diff since 20701ae | Who reaches it |
|---|---|---|---|---|
| _engine_run.py | 68 | full 1-68 | +68 (new) | 15 research scripts; tests/test_s264_c14_003_research_reads_the_record.py |
| backtest_mockup_numbers.py | 304 | targeted 1-130 | +39/-10 | tests/test_s264_mockup_dates_from_data.py (imports span_label, year_to_month); text read by test_s264_c05_005_one_home.py |
| candidates_check.py | 127 | full 1-127 | +127 (new) | tests/test_shadow_books.py (imports `parse`); candidates_tax.py |
| candidates_tax.py | 48 | full 1-48 | +48 (new) | nothing |
| combos_factorial.py | 122 | refs | +4/-9 | regime_audit.py, midbreadth_lowvol.py (so imported transitively by test_s264_batch_b_code.py) |
| cost_and_index_tax.py | 77 | refs | +27/-27 | tests/test_s264_r12_group7_scripts.py; text read by two other tests |
| crash_state_vs_portfolio.py | 96 | refs | +2/-1 | nothing (named in DATA_CORRECTNESS.md:173 as evidence) |
| dividend_gap.py | 146 | refs | +55/-29 | tests/test_s264_r13_research.py |
| ema_cross.py | 74 | refs | +3/-2 | nothing |
| exit_diagnostics.py | 160 | refs | +5/-6 | text read by tests/test_drawdown_is_one_helper.py |
| exit_grid.py | 87 | full 1-87 | +2/-1 | nothing (evidence for the loose_exit books) |
| exit_rules.py | 117 | full 1-117 | +4/-10 | exit_grid.py; text read by test_drawdown_is_one_helper.py |
| exit_universes.py | 120 | targeted 1-20, 60-85 | +7/-5 | tests/test_s264_r30_research.py |
| fetch_sector_index_closes.py | 61 | full 1-61 | +44/-24 | tests/test_s264_r12_group7_scripts.py (C14-019 test) |
| fixed_buys.py | 114 | refs | +20/-12 | tests/test_s264_r12_group7_scripts.py, test_s264_c14_003_... |
| indicator_screen.py | 253 | refs | +47/-24 | 4 research scripts; tests/test_s264_r13_research.py, test_s264_r14_one_research_helpers.py |
| let_winners_run.py | 107 | refs | +19/-11 | tests/test_s264_c14_003_... |
| long_only_momentum_health.py | 99 | refs | +7/-3 | tests/test_s264_r13_research.py |
| lookback_sweep.py | 454 | targeted 55-70 (LIVE), the four statistics functions by their test | +454 (moved from scripts/) | regime_sweep, strategy_search, candidates_check; tests/test_research_lookback_sweep.py, test_s264_batch_b_rests.py, test_s264_r14_one_live_settings.py |
| loose_exit_checks.py | 180 | full 1-180 | +27/-28 | tests/test_s264_c14_003_... |
| midbreadth_lowvol.py | 99 | refs | +51/-15 | tests/test_s264_batch_b_code.py |
| momentum_abc_overlays.py | 222 | targeted 170-192 (breadth) | +51/-11 | tests/test_s264_r13_research.py, test_s264_r30_research.py |
| momentum_crash.py | 133 | refs | +133 (new) | crash_state_vs_portfolio.py; tests/test_momentum_crash.py |
| overextension_gate.py | 84 | refs | +6/-8 | nothing |
| pyramid_3m.py | 189 | refs | +189 (new) | pyramid_reserve.py only |
| pyramid_design.py | 233 | refs | +233 (new) | pyramid_grid.py only |
| pyramid_grid.py | 106 | refs | +106 (new) | pyramid_design.py only |
| pyramid_plan.py | 280 | refs | +280 (new) | pyramid_3m, pyramid_design, pyramid_reserve only |
| pyramid_record.py | 221 | full 1-221 | +221 (new) | strategy_search and candidates_check call its `engine` at run time (the S292 search ran through it) |
| pyramid_reserve.py | 177 | refs | +177 (new) | nothing |
| pyramid_top25.py | 322 | targeted 43-80, 224-231 (a_year, max_dd, index_curve) | +322 (new) | strategy_search (a_year, max_dd), pyramid_record, the other pyramid scripts |
| qualified_dispersion.py | 89 | refs | +22/-18 | tests/test_s264_r30_research.py |
| rebalance_rules_after_tax.py | 82 | full 1-82 | +25/-171 | loose_exit_checks, special_dividend_line, dividend_gap, cost_and_index_tax; tests/test_s264_c14_003_... |
| regime_audit.py | 193 | refs | none | nothing (midbreadth_lowvol reads its output CSV) |
| regime_sweep.py | 423 | refs | +423 (moved from scripts/) | tests/test_s264_r14_one_live_settings.py |
| research_common.py | 48 | full 1-48 | +48 (new) | 13 research scripts; tests/test_s264_r14_one_research_helpers.py |
| residual_momentum.py | 275 | refs | +19/-9 | momentum_abc_overlays.py; tests/test_s264_r13_research.py |
| rrg_vs_stockcharts.py | 121 | refs | none | text read by tests/test_volatility_convention.py |
| rs_daily_exit.py | 134 | refs | +8/-14 | nothing |
| rs_daily_exit_cash.py | 78 | refs | +4/-4 | ema_cross.py only |
| rs_supertrend.py | 217 | full 1-217 | +30/-22 | 12 research scripts; 3 tests (its `run` is the engine call behind the loose-exit evidence) |
| score_skip_engine.py | 90 | full 1-90 | +13/-14 | tests/test_s264_c14_003_... |
| score_skip_universes.py | 138 | refs | +3/-3 | tests/test_s264_c14_003_... |
| special_dividend_line.py | 71 | refs | +3/-2 | text read by tests/test_s264_c05_005_one_home.py |
| strategy_search.py | 193 | full 1-193 | +193 (new) | tests/test_shadow_books.py (imports `kwargs`); candidates_check, candidates_tax |
| verify_exit.py | 147 | refs | +2/-1 | nothing |

### Answer to question 1 (production reach)

**No file in this unit is imported or run by production.** Nothing in `src/`, `app.py`, `r2/`, `cloudflare/`, any
non-research script under `scripts/`, or any `.github/workflows/*.yml` `run:` line imports or runs a
`scripts/research/*.py` file (grep for each file's stem across every .py/.yml/.sh/.mjs/.js outside scripts/research
and docs). The only mentions in `src/` are comments: `src/engine/after_tax.py:4,187`, `src/engine/portfolio_history.py:16`,
`src/engine/track_record.py:246`. The weekly reference build no longer imports the research tax replay: it moved to
`src/engine/after_tax.py` (tests/test_s264_after_tax_one_module.py). The research files also cannot shadow other imports:
no research module name matches another file in the repo or an installed package (checked by execution).

Tests do reach these files: 16 test files (CI's `pytest tests`) import about 25 of them, directly or through another
research script, and read 6 more as source text. All 16 were run here:
`python -m pytest -q -p no:cacheprovider <the 15 files> ` gave **184 passed in 8.38 s**, and
`tests/test_shadow_books.py` gave **26 passed**. None of these tests reads the wall clock
(grep for today/now/utcnow), so none of them changes at the year turn. Cost to CI: about 8 s.

## 2. Findings

Question 2 found no mismatch that affects a live book (see "What is solid"). The two findings below are evidence-quality
Notes on the S292 scripts written on 7 Dec, after the S264 read. Neither changes a live book, rank or frozen month.

### U14-01  candidates_tax.py reports an empty turnover for every rule set (S264 C14-018's fault again, in a new file)
- Severity: Note
- Confidence: High
- Where: scripts/research/candidates_tax.py:36-41
- What: the script presents itself as "after tax and turnover for the short-listed rule sets" (docstring line 1). It
  reads turnover from a `metrics` key that the result does not have. `after_tax.run` returns the
  `run_backtest` result unchanged (src/engine/after_tax.py:219-226), and that result keeps turnover under
  `stats["avg_turnover"]`. So `turn` is always `{}`. S264 C14-018 fixed this same read in score_skip_engine.py
  (its line 69 comment: "There is no "metrics" key ... so this was always null"). candidates_tax.py was written on
  7 Dec with the old pattern.
  ```
  res, (pre, post) = after_tax.run(close, bench, "nifty_500", pd.Timestamp(ss.START), rule,
                                   settings=record_kwargs(**kw))
  m = res.get("metrics", {}) if isinstance(res, dict) else {}
  turn = {k: v for k, v in m.items() if "urnover" in str(k)}
  ```
- Evidence: verified by execution. `work/U14_research/keys.py` runs `run_backtest` (unwrapped) on 60 synthetic
  stocks and prints `top-level keys: ['benchmark', 'closed_trades', 'equity_curve', 'equity_gross', 'live_book',
  'live_meta', 'month_changes', 'monthly', 'stats', 'tradebook']`, `'metrics' in res: False`,
  `stats avg_turnover: 17.48...`, `candidates_tax turnover dict: {}`.
- When it bites: whenever S292's stage 3 is re-run. B's and E's turnover was never measured by this script. No
  decision quotes it: TODO S292, TODO_NOTES_2026-12.md#s292 and TRACK_RECORD.md §13 cite only before- and after-tax
  returns. Launch-relevant: no.
- Prior: C14-018 (fixed in score_skip_engine.py and let_winners_run.py). This file is new since 20701ae. None found in
  TODO or HANDOVER (grepped: candidates_tax, turnover, S292).
- Fix options: (1, recommended) read `res["stats"]["avg_turnover"]`, as score_skip_engine.turnover does (1 line;
  costs nothing). (2) Leave it, and record in S292's notes that turnover for B and E was not measured, since the review
  after 12 months asks about trading.
- Not checked: the script was not run on the long file (it is not in this checkout), so the numbers it prints were not
  reproduced.

### U14-02  The S292 search's "2010-17" and "2018-26" halves leave out the first session of 2018 (S264 C14-005's fault again)
- Severity: Note
- Confidence: High (the defect); High that the effect is small
- Where: scripts/research/strategy_search.py:122-126 (used by candidates_check.py:103,111,114-115). The same
  split is in pyramid_record.py:165-167.
- What: `h1, h2 = c.loc[:"2017"], c.loc["2018":]`. The second half starts at the first 2018 close, so the return
  from the last 2017 close to the first 2018 close falls in neither half. S264 C14-005 fixed this in
  `rs_supertrend.halves`, where the second half starts at the last close before the split. The 7 Dec scripts did
  not use that helper. The search's rule "ahead in both halves" (strategy_search.py:28, 172-174) is judged on these
  halves.
- Evidence: verified by execution. `work/U14_research/halves.py` builds a flat series with one +10% session on
  1 Jan 2018 and passes it to `strategy_search.stats`. The output is `'a year %': 2.411, '2010-17 %': 0.0,
  '2018-26 %': 0.0`: the whole run grows, and neither half does.
- When it bites: one session out of about 4,200 is missing from each half, for the record and for every candidate
  alike. B and E led the record by several points a year in each half (TODO_NOTES_2026-12.md#s292), so one session
  cannot reverse the S292 choice. It matters only for a close call in a re-run. Launch-relevant: no.
- Prior: C14-005 (fixed 5 Dec in rs_supertrend and exit_universes; these files are new since 20701ae). None found
  (grepped: halves, 2018-26, strategy_search).
- Fix options: (1, recommended) `from rs_supertrend import halves` in strategy_search.stats and pyramid_record.stats
  (about 4 lines; it also brings in rs_supertrend's imports). (2) Move `halves` into research_common.py, so every
  research script shares one copy (about 10 lines).
- Not checked: the size of the effect on the actual S292 figures (the long file is not here).

## 3. Answer to question 2 (decision evidence against what runs now)

Each shadow book's engine arguments were compared with the arguments its evidence script passes, by execution. The
work scripts are in `work/U14_research/cmp_kwargs.py` and `cmp_paths.py`. They replace `run_backtest` with a stub
that records its arguments. The per-call arguments (prices, membership, sector map, history window) were left out.

| Shadow (track_record.SHADOWS) | Evidence script and the number decided on | Engine arguments, evidence against shadow |
|---|---|---|
| mid25 (S292 B) | strategy_search.kwargs("mid\|25\|3x\|EMA200\|20%\|monthly") through pyramid_record.engine (`record_kwargs`) | **identical**, every key |
| long20 (S292 E) | strategy_search.kwargs("long\|20\|3x\|EMA200\|30%\|drift") | identical except `hold_cap_from` (search None, so the drift rule ran throughout; shadow 2026-11-30) |
| loose_exit | exit_rules / exit_grid via rs_supertrend.run(exit_ema_period=200, buffer_n=90), INDICATOR_SEARCH round 3 | **identical** |
| loose_exit_skip5 | exit_grid via rs_supertrend.run(score_skip=5, exit_ema_period=200, buffer_n=90) | **identical** |
| skip5 | score_skip_engine.run(skip=5) (`record_kwargs(score_skip=5)`) | **identical** |
| loose_exit / skip5 (round 5 checks) | loose_exit_checks six-monthly rule | identical except `hold_cap_from` (None against 2026-11-30) |
| recommendation (D) | regime_sweep (12 Oct) and S292 D | differs on the hold rule. Known and recorded: TRACK_RECORD.md §13 ("D in name only"; re-run 18.94% against 19.07% after tax) |
| high90, breadth_long | the 19 Nov risk-overlay study | **not checkable**: its code was in a session scratchpad and was never committed (docs/archive/RISK_OVERLAYS_2026-11-19.md:6; track_record.py:179 "scratchpad overlays.apply") |

The only difference, `hold_cap_from`, has no effect on these books. The freeze replays a shadow from its own
inception (`update_track_record.py` passes `backtest_months=months_to_cover(as_of, start)`, not a stateful history
from 2010). The first book is signalled on 30 Nov 2026 (December books) or 30 Dec 2026 (January books), on or
after 2026-11-30. So from its first book each shadow runs the same rule the evidence ran throughout.
`tests/test_shadow_books.py:288-297` compares only `_SEARCH_KEYS` (it leaves out `hold_cap_from`). The full
comparison above confirms that it misses no other difference.

Config rules: the six-monthly reset (S111) rests on rebalance_rules_after_tax.py. Its "4 semi_reset" is
`hold_rule(**after_tax.LIVE_RULE)`, which src/engine/after_tax.py:42-44 reads from TRACK_RECORD_CONFIG, so it is the
live rule by construction. The live lookback weights and sweep settings are tied to the config by
tests/test_s264_r14_one_live_settings.py, which passes. Other docs that cite these scripts: DATA_CORRECTNESS.md:173
(crash conditions; the owner decided "not on the Dashboard", so nothing runs from it) and DATA_CORRECTNESS.md:191
(dividend gap, a measurement). Neither drives a rule in code.

## 4. Answer to question 3 (dead weight: a cost note, not a deletion proposal)

Sixteen files, 2,086 lines, are not run by a workflow, imported by a test or production, or imported by a research
script that a test reaches:
candidates_tax, crash_state_vs_portfolio, ema_cross, exit_grid, overextension_gate, pyramid_3m, pyramid_design,
pyramid_grid, pyramid_plan, pyramid_reserve, regime_audit, rs_daily_exit, rs_daily_exit_cash, verify_exit, plus
exit_diagnostics and exit_rules, whose source tests only read as text (test_drawdown_is_one_helper). Notes on them:
- Most of them are cited as the evidence of a recorded decision: exit_grid, exit_rules, verify_exit and exit_diagnostics
  for loose_exit (INDICATOR_SEARCH round 3); candidates_tax for S292; crash_state_vs_portfolio in DATA_CORRECTNESS.md:173.
  Deleting them would leave those records without a way to reproduce them. This is the same "kept on purpose, as
  evidence" reasoning as PENDING_DELETIONS.md:157-159 for rrg_vs_stockcharts and fetch_sector_index_closes.
- The seven pyramid_* files (1,528 lines) are evidence for a question the owner closed ("Pyramid closed (do not
  retest)", TODO S292). Of them, only pyramid_record.engine and pyramid_top25.a_year/max_dd sit on a live evidence
  path (S292).
- Their cost is maintenance, not minutes. They run nowhere, and CI spends about 8 s on the research tests. But each
  engine or helper change still has to keep 46 research files importable and consistent with the S264 guards
  (CALENDAR_SCRIPTS, the one-drawdown-helper test, record_kwargs). The owner decides whether to move the closed
  studies (pyramid_*, rs_daily_exit*, ema_cross, overextension_gate, regime_audit) to an archive folder outside the
  import guards.

## 5. Cross-unit leads
- src/engine/track_record.py:170-182, 230-300 (breadth_on, overlay_month): the shadow's breadth overlay says it follows
  "the study (scratchpad overlays.apply)", but that code was never committed. Whoever reviews track_record should
  judge breadth_on and overlay_month on their own terms: nothing in the repo shows they match the 19 Nov evidence.
- tests/test_shadow_books.py:288-297: the S292 guard compares 9 named keys, not the whole engine argument set. It is
  correct today (verified above). A full-dict comparison that allows only `hold_cap_from` would also catch a future
  setting that the search and the shadow set differently.

## 6. What is solid
- `_engine_run.record_kwargs` and `hold_rule`: one source for the record's engine arguments. An override that the
  engine has no parameter for raises an error. Every engine-run evidence script listed in §3 goes through it.
- strategy_search.kwargs and candidates_check.parse: give exactly the settings SHADOWS mid25 and long20 run (executed).
- rs_supertrend.run, score_skip_engine.run and loose_exit_checks.run: give the same engine arguments as the
  loose_exit, loose_exit_skip5 and skip5 shadows (executed).
- The research tests: 210 tests across 16 files pass, and none reads the wall clock.

Run side effects: the test runs and imports rewrote git-ignored `.pyc` files under `scripts/research/__pycache__`
(already present at 01:38). No tracked file changed (`git status --short` was empty after every run).
