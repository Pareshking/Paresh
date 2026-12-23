# U15_tests: the test suite as a safety net for 23 Dec 2026 - 13 Jan 2027

Reviewer U15, 23 Dec 2026, repository at 0667d53 (read-only). Venv: Python 3.14 with time-machine 3.6.0 loaded
from the work folder (not installed into the venv or the repository). Scratch evidence:
`scratch:work/U15_tests/` (`full_*.log`, `scen_*.log`, `turn_*.log`,
`dumps/`, `run_full.sh`, `run_scen.sh`, `run_turn.sh`, `sim_freeze.py`, `sim_nano_list.py`, `hol/hol2027.py`,
`plug/fakeclock.py`, and three scratch copies of the repository: `repo_launch`, `repo_nano`, `repo_turn`).
`git status` in `/home/user/Paresh` was clean after every run. The only things my runs wrote inside the checkout
were `__pycache__/*.pyc` files from the first runs (gitignored; already present from earlier runs). From the second
run on, I set `PYTHONDONTWRITEBYTECODE=1`.

## How the suite was exercised

- **Clock.** A `-p fakeclock` plugin and a `sitecustomize.py` (so Python subprocesses are faked too) start
  `time_machine.travel(FAKE_NOW, tick=True)` before any `src` import. I checked by execution that it fakes
  `datetime.now`, `date.today`, `time.time`, `pd.Timestamp.now/today` and `market_time.ist_now`. It does not fake
  `np.datetime64('today')` (no code uses it), git's commit times or file mtimes. The **full suite** (5,920 tests,
  `-n 4 --dist worksteal`) ran at 8 instants: 29 Dec 11:00, 30 Dec 23:00, 31 Dec 23:00, 1 Jan 00:30, 2 Jan 11:00,
  5 Jan 11:00, 28 Jan 11:00 and 2 Feb 11:00 IST. The exact boundary was pinned with two single-file runs at 31 Dec
  18:29 and 18:31 UTC.
- **Data that will be committed in launch week.** The full suite also ran against three simulated commits, each
  applied to a scratch copy of the repository or redirected by a plugin:
  1. the 30 Dec night's first Ultra Nano Cap list (`sim_nano_list.py`);
  2. the 1-5 Jan freeze's December months, five new shadow ledgers and `record_books` (`sim_freeze.py`, with
     December's real config fingerprints);
  3. NSE's 2027 holiday list (`hol2027.py`).
- **Pages at the turn.** In `repo_turn`, the end-to-end fixture's market was moved to end on 29, 30 and 31 Dec,
  1 Jan and 4 Jan, with the clock set to match. All 10 pages of the real `app.py` were rendered for all four
  systems (200 renders).

Results, failures by instant (fake-clock artefacts marked †, explained in U15-05):

| Clock (IST) / data | Failed | Which |
|---|---|---|
| 29 Dec 11:00; 30 Dec 23:00; 31 Dec 23:00 | 2 | † only |
| 1 Jan 00:30; 2 Jan; 5 Jan; 28 Jan | 6 | † + U15-02 (4) |
| 2 Feb 11:00 | 7 | † + U15-02 + one memory-arena test (passes 6 of 6 alone; load) |
| 30 Dec list committed, 31 Dec 08:00 | 13 | † + **U15-01 (10)** + U08-01 (1, the freeze files were also staged) |
| December freeze committed, 2 Jan | 2 of 475 ledger-reading tests | U08-01 + U15-02's figures test |
| NSE 2027 holidays committed, 2 Jan | 7 | † + U15-02 + **U15-03 (1)** |

**Timeline this gives for the owner's merge-on-green path (every PR runs the full suite on a merge with main):**
the 30 Dec night's sync commit turns 10 tests red (U15-01). At 00:00 IST on 1 Jan, 4 more go red (U15-02). The first
freeze commit adds 1 more (U08-01). The night NSE posts its 2027 list adds 1 more (U15-03). If nothing is fixed
before the 24 Dec code freeze, CI is red from signal night through the freeze window. All four have small,
tests-only fixes, verified below.

## 1. Coverage

The unit is the whole `tests/` folder: 543 Python files, 75,165 lines. All of it was **executed** (13 full runs
plus 6 page matrices). I did not read every file. These are the files I read, in full or in the part stated:

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| tests/conftest.py | 253 | 1-253 | +23 (all) |
| tests/test_system_param.py | 78 | 1-78 | +15 (all) |
| tests/test_s264_figures_agree.py | 265 | 120-210 | new file; 160-186 in detail |
| tests/test_screener_catchup.py | 76 | 1-76 | +4/-4 (all) |
| tests/test_s303_live_dates_qa.py | 144 | 60-118 | not diffed (artefact only) |
| tests/test_s264_r11_ui_bugs.py | 583 | 185-215 | not diffed (artefact only) |
| tests/test_s245_last_session_fill.py | 129 | 1-129 | read in full |
| tests/test_s286_month_change_over.py | 164 | 1-150 | read |
| tests/test_s198e_pr3.py | 528 | 1-180, 215-230, 315-340, 515-528 | read |
| tests/test_s185_phase2_pins.py | 692 | 1-60, 340-400 | read |
| tests/test_freeze_bundle.py | 345 | test list; 290-322 | read |
| tests/test_navigation_is_visible.py | 199 | 1-160 | read |
| tests/test_market_time_and_nse_fallback.py | 119 | 100-119 | read |
| tests/test_data_catchup.py | — | 175-205 | read |
| tests/test_s203_stock_guide.py, test_s203_watchlist_backtest.py, test_stock_page_v2.py, test_watchlist_redesign.py, test_nifty1000_system.py | 562/838/403/219/199 | the lines naming "> ₹2,000 Cr" (grep) and the failing tests | not diffed |
| tests/test_memory_guardrails.py | 412 | 280-312 | not diffed |
| tests/test_s264_r12_group7_scripts.py | 796 | 236-290 | not diffed |
| Callees read to judge the tests | | `src/ui/system_param.py` 1-90, `src/engine/systems.py` 1-120, `src/engine/rebalance_calendar.py` 1-166, `src/loaders/nse_calendar.py` 1-112, `scripts/screener_catchup.py` 40-80, `app.py` 1358-1371, `src/ui/model_plan.py` 40-110, `src/engine/membership.py` 185-218, `src/engine/freeze_bundle.py` 101-131, 340-358, 430-520, `scripts/update_track_record.py` 235-330, 495-520, `scripts/build_extra_universe.py` 91-230, `src/loaders/extra_universe_loader.py` 295-340, workflows' pytest steps | |

The other ~520 test files were run, not read. A test that is wrong in a way no clock or data change exposes is
outside what this review can see.

## 2. Findings

### U15-01  The 30 Dec night's Ultra Nano Cap list turns 10 tests red: they pin Nano's old name while reading the committed list
- Severity: S1 (no figure is wrong, but it is certain, and it blocks merge-on-green from signal night through the
  freeze window, when launch fixes have to merge)
- Confidence: High
- Where: `tests/test_s203_stock_guide.py:444` (`test_gd_step_1`, 3 cases); `tests/test_s203_watchlist_backtest.py:276`
  (`test_wl_nr_1`), `:475` (`test_bt_head_5[nano]`); `tests/test_stock_page_v2.py:48-49`, `:368`;
  `tests/test_watchlist_redesign.py:186`; `tests/test_nifty1000_system.py:24-25`, `:189`. The data trigger is at
  `scripts/build_extra_universe.py:91-93` and `:212-214`, committed by `daily_sync.yml:478` (`git add -A data/`).
  The pages read the name at `src/loaders/extra_universe_loader.py:301-305` (`list_rule`) and
  `src/engine/extra_universe.py:57-62` (`nano_terms`).
- What: the Nano system's words are chosen by data, by design ("Names: the night the first Ultra Nano Cap list is
  written (the 30 Dec sync, its `"rule": "ultra_nano"`) ... with no code change after the 24 Dec freeze",
  `docs/archive/S198E_PR3_BEFORE_AFTER_2026-12-05.md:7-8`). Ten tests call the page code without fixing the rule,
  so they read `data/nanocap_membership.json` as committed today and assert today's words:
  ```
  test_nifty1000_system.py:24  assert xu.SYSTEM_NAMES == {"750": "Nifty 750", "1000": "Nifty 1000",
                               "nano": "> ₹2,000 Cr", "combined": "Combined"}
  test_stock_page_v2.py:48     assert nano.rank_label == "Rank in the > ₹2,000 Cr list"
  test_s203_stock_guide.py:444 assert "The Nifty 1000 and the > ₹2,000 Cr list follow the same steps on their own lists." in t
  ```
  `tests/test_s198e_pr3.py:40-45` already has the right tool, a `rule` fixture that sets `list_rule`. These ten tests
  do not use it. They pass today only because the committed list was built before the switch.
- Evidence: verified by execution, isolated. In a clean copy (`repo_nano`), the five files gave
  `292 passed`. I added one entry, `"2026-12-30": {"effective_from": "2027-01-01", "rule": "ultra_nano", ...}`
  (November's symbols, `sim_nano_list.py`, the shape `build_extra_universe.py:205-214` writes), at the real clock:
  ```
  FAILED tests/test_s203_stock_guide.py::test_gd_step_1[750-want0] / [1012-want1] / [None-want2]
  FAILED tests/test_s203_watchlist_backtest.py::test_wl_nr_1, ::test_bt_head_5[nano-want2]
  FAILED tests/test_stock_page_v2.py::test_each_system_names_its_own_universe, ::test_the_page_runs_for_every_system
  FAILED tests/test_watchlist_redesign.py::test_the_systems_own_index_tags_are_named
  FAILED tests/test_nifty1000_system.py::test_f7_the_new_tags_have_display_names, ::test_four_systems_in_order_with_the_old_keys_kept
  10 failed, 282 passed
  E  'Rank in the Ultra Nano Cap list' == 'Rank in the > ₹2,000 Cr list'
  E  {'nano': 'Ultra Nano Cap'} != {'nano': '> ₹2,000 Cr'}
  ```
  On the full suite (`repo_launch`, clock 31 Dec 08:00 IST), the same 10 plus the known ones failed and nothing
  else did (`scen_nano.log`).
- When it bites: the 30 Dec daily sync builds the list (`ultra_nano_rule(day)` is true for the 30 Dec close) and
  commits it with `[skip ci]`. From that commit on, every PR's "Full regression suite" (it runs on the merge with
  main) and the nightly V1 Full Validation (`23 23 * * *` UTC) are red. That opens an alert issue as early as 30 Dec
  23:23 UTC (31 Dec 04:53 IST). This lands on signal night, the night before the fill, and holds through the 1-5 Jan
  freeze. Launch-relevant: yes. The S278 rehearsals ran the pages under faketime on the 30 Dec sandbox, not pytest
  (`S278_REHEARSAL_PLAN_2026-12-05.md:117`), so they could not see this.
- Prior: none found (grepped ALL_FINDINGS, TODO, HANDOVER, S198E/S278 archives for list_rule, nano_terms,
  "2,000 Cr", the test names). U08-01 is the same kind of fault (a data commit turns CI red), on another file.
- Fix options:
  1. **Recommended.** In each of the five files, add a module-level autouse fixture that pins
     `extra_universe_loader.list_rule` to `""`, so the files test the pre-switch words on purpose.
     `test_s198e_pr3.py` already tests the post-switch words through its `rule` fixture. About 25 lines, tests
     only. Verified by execution: with the 30 Dec entry committed and this fixture in the five files, the whole
     suite ran `5920 passed, 1 skipped`. A single autouse fixture in `conftest.py` is **not** enough: it broke
     `test_s198e_pr3.py::test_the_rule_and_states_are_read_from_the_newest_list` and
     `test_s198e_switch.py::test_the_ranking_drops_a_list_member_now_in_the_nifty_1000_only_under_the_new_rule`,
     which test `list_rule` itself. It gives up nothing.
  2. Parametrize the ten tests over both rules, with the expected words taken from `NANO_TERMS[rule]`. About 40
     lines. This tests both states in each file, at the cost of more churn the day before the freeze.
- Not checked: the other files the 30 Dec night writes (the list CSV the pages read, the band CSV, that night's
  membership changes). My entry carried November's symbols and an empty `tracked`. Tests that read the list's
  contents, not its rule, could still move.

### U15-02  Four tests read the IST clock through Combined's retirement and fail from 00:00 IST on 1 Jan 2027
- Severity: S1 (same reasoning as U15-01: certain, and on launch day itself)
- Confidence: High
- Where: `tests/test_system_param.py:29-32`, `:40-43`, `:54-63`. Their callee: `src/ui/system_param.py:32`
  (`if system != SYSTEM_750 and retired(system):`), then `src/engine/systems.py:73-81` (`today = ist_now().date()`).
  And `tests/test_s264_figures_agree.py:175-185`, whose callee is `app.py:1367`
  (`others_running(system, (SYSTEM_750, SYSTEM_NANO, SYSTEM_1000, SYSTEM_COMBINED))`, no `today`).
- What: `test_system_param.py` uses `"combined"` as its example non-default system:
  ```
  29 def test_a_fresh_session_adopts_the_system_in_the_address(fake):
  30     st = fake({"sys": "combined", "stock": "ABB"})
  31     assert sp.current() == "combined"
  ```
  Since #824 (8 Dec), `current()` turns a retired system into the 750. Since #849 (15 Dec), `_other_rankings`
  leaves retired systems out. The figures test still expects Combined:
  ```
  181    assert sorted(_other_rankings(ranked, store, "2026-12-01")) == ["Combined", "Nano", "Nifty 1000"]
  ```
  Both changes were right. The older tests were not given a date.
- Evidence: verified by execution.
  ```
  FAKE_NOW=2026-12-31T18:29:00Z pytest tests/test_system_param.py tests/test_s264_figures_agree.py::test_other_rankings_are_matched_on_the_ranked_session
  8 passed
  FAKE_NOW=2026-12-31T18:31:00Z (same)
  test_system_param.py:31: assert '750' == 'combined'
  test_system_param.py:43: assert '750' == 'combined'
  test_system_param.py:60: assert {} == {'sys': 'combined'}
  test_s264_figures_agree.py:181: assert ['Nano', 'Nifty 1000'] == ['Combined', ... 'Nifty 1000']
  4 failed, 4 passed
  ```
  The full suite failed on exactly these four (plus the artefacts) at every instant from 1 Jan 00:30 to 2 Feb, and
  on none of them at 29, 30 or 31 Dec.
- When it bites: from 31 Dec 18:30 UTC, which is 00:00 IST on 1 Jan, on every CI run. The first nightly to fail is
  31 Dec 23:23 UTC. The freeze workflow does not run pytest, so the freeze is not stopped, but every fix PR during
  1-5 Jan is red. Launch-relevant: yes.
- Prior: none found (grepped ALL_FINDINGS, TODO, HANDOVER for test_system_param, test_s264_figures_agree,
  others_running, time bomb, wall clock). U08's note (U08_ci_workflows.md:301) said no test had been run with a
  1-5 Jan clock. This is what such a run finds.
- Fix options:
  1. **Recommended.** In `test_system_param.py`, use `"1000"` where the three tests say `"combined"`.
     `test_s198e_pr3.py:325-336` already tests the retired-Combined address. In
     `test_s264_figures_agree.py::_other_rankings`, monkeypatch `systems.others_running` to pass
     `today=date(2026, 12, 31)`. About 6 lines. Verified by execution in `repo_nano`: `19 passed` at both 23 Dec
     and 2 Jan clocks.
  2. An autouse fixture freezing `market_time.ist_now` for the whole suite. Not recommended: it would hide the next
     clock dependence instead of naming it.
- Not checked: Node-run tests (`.mjs` called from pytest) are not under the Python fake clock. None of them failed,
  and none reads `Date.now()` for a launch decision that I saw, but I did not read them.

### U15-03  The night NSE's 2027 holiday list is committed, `test_screener_catchup.py` goes red (the sibling of S264 T01-026)
- Severity: S2 (certain once it happens; the night is NSE's choice, expected in December or January, S137)
- Confidence: High
- Where: `tests/test_screener_catchup.py:44-50`. Callee: `scripts/screener_catchup.py:54-61`. The trigger is
  `nse_reference_sync.yml` (`45 2 * * *`, `git add -A data/reference/nse/`).
- What: the test computes `assumed = not covers(2027)` from the committed list and handles both cases afterwards.
  But its first assertion pins the uncovered answer:
  ```
  48    assumed = not covers(2027)
  49    t = sc.target_session(datetime(2027, 1, 27, 5, 7, tzinfo=INDIA_TZ), weekdays_if_unknown=True)
  50    assert t == date(2027, 1, 26)
  ```
  Once 2027 is covered, `target_session` skips 26 Jan, which is the fixed Republic Day holiday
  (`nse_calendar.FIXED`), and returns 25 Jan. Any 2027 row does it: the holiday does not have to be in the list.
  S264 T01-026 fixed the same pattern in `tests/test_data_catchup.py:189-197`
  (`monkeypatch.setattr(nse_calendar, "covers", lambda year: year <= 2026)`), but not here.
- Evidence: verified by execution. Pointing `nse_calendar.HOLIDAYS` at a copy of the committed file plus a single
  row `2027-03-22,Holi` gave `covers(2027): True` and the test raised `AssertionError` at line 50. On the full suite
  with a synthetic 14-row 2027 list (`hol2027.py`, clock 2 Jan), this was the only new failure:
  `assert datetime.date(2027, 1, 25) == datetime.date(2027, 1, 26)`.
- When it bites: the first night `sync_nse_holidays.py` finds NSE's 2027 list. From then, every PR and the nightly
  validation are red. Launch-relevant: yes, if NSE posts during 24 Dec - 5 Jan. It is not a production gate
  (`nse_collect`, `nse_indices` and the R2 jobs run other test files, which passed with the 2027 list).
- Prior: S264 T01-026 (fixed, round 9, 3 Dec, in `test_data_catchup.py` only); TODO S137.
- Fix options:
  1. **Recommended.** Monkeypatch `nse_calendar.covers` to `year <= 2026` for lines 48-58, as T01-026 did, and
     keep the covered-year assertion at line 60. About 3 lines. It gives up nothing.
- Not checked: the real 2027 list. My rows were synthetic.

### U15-04  The suite's only end-to-end runs of app.py never form a model book, so no test renders Actions, Portfolio or the Dashboard's book
- Severity: S3 (a concrete gap on the launch path; the measured cost of closing it is small)
- Confidence: High
- Where: `tests/conftest.py:118` (`symbols = [f"SYM{i:02d}" for i in range(12)]`), `:119`
  (`pd.bdate_range(end="2026-09-15", periods=320)`). It is used by `tests/test_navigation_is_visible.py:104-153`
  ("The end-to-end guarantee, against the real app") and the configuration tests.
- What: the record ranks index members only. The fixture's 12 symbols are in no membership list, so
  `record_run` returns an empty `live_book`, and every end-to-end run shows "No model book yet. It forms once the
  system has about 18 months of prices." The Actions plan, the Portfolio record and the Dashboard's book sections
  (the pages that change on 30 Dec, 31 Dec and 1 Jan) are covered only by unit tests of their parts and by the
  manual S278 rehearsals, never by pytest on the real `app.py`. The market also ends on 15 Sep 2026, so no
  end-to-end run sees a month or year turn.
- Evidence: verified by execution.
  ```
  record_run_uncached(close[SYM00..SYM11, 700 sessions to 31 Dec], bench, "750") -> live_book 0
  same prices renamed to 12 real 750 members                                      -> live_book 9, fill_date 2026-12-31
  ```
  In `repo_turn` the fixture took 40 real 750 members and 700 sessions ending on the night's date. All 10 pages ×
  4 systems rendered with **no exception** at 29 Dec 23:00, 30 Dec 23:00, 31 Dec 23:00, 1 Jan 23:00 and 4/5 Jan
  (`turn_R*.log`, 40 passed each, 48-77 s on 4 workers). The dumped text was coherent for the turn:
  - 30 Dec: "Next rebalance Thu 28 Jan ... fills Fri 29 Jan · NSE holidays not yet published".
  - 31 Dec: "The book, whole month · Dec".
  - 1 Jan, `?sys=combined`: "Combined ended with December 2026; its record stays on Portfolio. The pages show the
    Nifty 750."

  So the turn does not crash the pages on synthetic data. Nothing in CI would notice if a change before 30 Dec
  made it crash.
- When it bites: any change that breaks a book page at the month or year turn passes pytest. Only the browser
  audits on today's real data, the rehearsal, or Production QA after the merge can catch it. Launch-relevant: yes,
  as a safety-net gap. No defect was found behind it.
- Prior: S264 T02-011 (fixed: the navigation test now changes page); T01-001 (configuration tests drive the real
  app). Neither concerns the book. Not in TODO.
- Fix options:
  1. **Recommended.** An opt-in variant of the fixture: real member names from `membership_for("750")` on a fixed
     date, 700 sessions, an end date given as a parameter. One parametrized test renders Dashboard, Actions and
     Portfolio at `2026-12-30`, `2026-12-31` and `2027-01-01`, with `time_machine` or a patched `ist_now`. About 30
     lines; about 9 renders, roughly 15 s of wall time on CI's 4 workers. It gives up nothing. The real-name list
     depends on the committed membership file, so pick names on a past date (as I did) to keep it stable.
  2. Keep the rehearsal as the only check, and record in TODO that pytest does not render a book.
- Not checked: Backtest (not rendered, as it needs the long file), and the stock page. A synthetic market says
  nothing about real-data faults (U01-U09 cover those).

### U15-05  Note: nothing runs pytest on the turn's clock or data; two tests can never pass under a fake clock
- Severity: Note
- Confidence: High
- Where: `.github/workflows/v1-full-validation.yml:129` (pytest at the runner's real clock);
  `scripts/rehearse_ci.py` (the S278 rehearsal runs CI's page step and `headless_smoke.py` under faketime, not
  pytest). The two clock-mixing tests are `tests/test_s303_live_dates_qa.py:78-85` (a `git commit` made at real
  time, compared with Python's faked now: `age 855236 s`) and `tests/test_s264_r11_ui_bugs.py:188-209` (a "young"
  `.part` file stamped with the real mtime looks old to a faked `time.time()`).
- What: U15-01 to U15-03 share one cause. CI and the rehearsals test today's clock against today's data. They never
  test next month's clock or the files the launch nights will commit. **Suggestion** (per CLAUDE.md "Suggesting"):
  in rehearsal 2, run `faketime '2027-01-02 05:30:00' python -m pytest -q -n 4` inside the 30 Dec / 2 Jan sandbox,
  after `night` and the freeze. That sandbox already holds the 30 Dec list, the December ledgers and the January
  clock. It would have found U15-01, U15-02 and U08-01 in one ~3-minute run. A cheaper permanent alternative is a
  weekly CI job that runs the suite with the clock at the next month's 1st (`time-machine`, about 2.5 min). It would
  not see data-driven faults (U15-01, U15-03, U08-01), so I recommend the rehearsal step for this launch. Either way,
  the two tests above must be fixed or exempted first: they fail at every faked instant, whatever the code does.
- Evidence: they failed at all 8 instants and in all 3 scenarios, and passed at the real clock (`67 passed`).
  The mechanism is read from the test code: git and the file system are outside time-machine.
- Prior: none found. HANDOVER line 314 and the S278 plan describe the rehearsal clock; neither runs pytest.

## 3. Cross-unit leads
- U08 (CI): U15-01, U15-02 and U15-03 add to U08-01. Every PR from the 30 Dec night is red on four independent
  triggers, so one tests-only PR before the 24 Dec freeze clears all of them. The light (Markdown-only) list,
  `v1-full-validation.yml:111`, holds none of the failing tests, so a Markdown-only PR would still pass. That is
  U08-03's gap working the other way.
- U01/U04 (rank/nano): `scripts/build_extra_universe.py:212-214` writes `"tracked"` only for an Ultra Nano month.
  The pages' `list_states()` (`extra_universe_loader.py:308-313`) treats a missing key as none. Fine, but nothing
  tests the 30 Dec entry's real shape end to end.
- Scripts (unassigned?): several nightly scripts take the date from the runner's UTC clock (`scripts/sync_nse_prices.py:266,603`,
  `scripts/collect_nse_indices.py:226`, `scripts/collect_nse_total_market.py:139`, `scripts/nsdl_fpi.py:234`).
  The guard `tests/test_market_time_and_nse_fallback.py:112-119` checks only `app.py`, `stock_view.py` and
  `ranking_view.py`, and only the literal `pd.Timestamp.now()` and `today()`. I did not judge whether any of these
  scripts is wrong between 18:30 and 24:00 UTC.
- Flake (not clock-related): `tests/test_memory_guardrails.py:309` (`left >= 50` MB) failed once in 13 loaded
  full runs (`the thread left 27 MB`) and passed 6 of 6 alone. If it flakes on CI's runner, it blocks
  merge-on-green the same way. I did not check CI's logs for it.

## 4. What is solid
- No nightly data job is gated by a test that fails at any instant from 29 Dec to 2 Feb, or with a 2027 holiday
  list. The gated files are `nse_collect` → `test_nse_bundle.py`, `nse_indices` → `test_nse_indices.py`, and
  `r2_archive_inventory`, `r2_session_continuity_audit`, `r2_retention`, `r2_recovery_audit` → their own tests. All
  passed in every run.
- No test reads the clock in a way that fails on 29, 30 or 31 Dec, at 11:00 or 23:00 IST. The S245 transition tests
  (`test_s245_last_session_fill.py`, `test_s286_month_change_over.py`, `test_freeze_bundle.py:307-321` with a
  31 Dec fill, `test_s198e_pr3.py:97-100` member_day) use calendars that match production for December 2026
  (25 Dec removed). Their `covered` fixture gives the same 30 Dec / 31 Dec and 28 / 29 Jan answers as production's
  uncovered 2027.
- With December's months frozen under the right fingerprints, five new shadow ledgers and a December
  `record_books` entry, 473 of the 475 tests in the 31 files that read ledgers or books pass. The two failures are
  U08-01's dictionary row and U15-02's figures test (`scen_freeze2.log`). My first simulation, with November's fingerprint copied, was correctly caught by
  four guards (`test_account_sector_cap`, `test_nse_prices`, `test_rank_history`, `test_former_members`).
- The real `app.py` renders all 10 pages for all four systems, without an exception, at every night from 29 Dec to
  5 Jan on a synthetic real-name market. On 1 Jan an address asking for Combined opens the 750 with its one line.
