# Handover: Pareshking/Paresh

The one living handover (S201). Edit it in place at each handover; do not write a dated copy. Paste the prompt at
the end as the first message of a fresh session.

The full text as it stood before this rewrite is in [`archive/HANDOVER_2026-12-01.md`](archive/HANDOVER_2026-12-01.md).
It holds the state entries of 22 Nov - 1 Dec, the full approvals list (answered and open), and the 22 Nov tables.
Every item still open is carried below; the answered ones are in their TODO rows. Earlier handovers are in
`docs/archive/HANDOVER_*.md`.

_Last updated: 7 Dec 2026 by the "Codebase forensic audit" session (session_016X4g5WqGFf6gwUwN5oBxeu): S276's
fill, S289's records and S290. Before that, 1 Dec 2026 ~17:30 IST by the "December 2026 investment indices"
session (session_016X4g5aU88KkMc61YP1YNy2), which worked S246 and S248-S254._

## Who is working (check before starting anything)

Read `list_sessions` and `list_triggers` first. Two sessions must never do the same check or merge each other's branch.
Only this repository's sessions are listed; work in other repositories is not tracked here.

| Session | Owns | Branch | Waiting on |
|---|---|---|---|
| **"Handover and session setup"** (session_016X4g5Y1bsnhgFzzKddp8Wc), coordinating | It runs four work loops (:05 :20 :35 :50 UTC) and every dated check below. It also owns S247, S253 and the TODO queue (#638 moved to the S264 session 5 Dec, owner's answer typed there; told the same day). | `claude/handover-session-setup-7bd5zk` (at main) | The owner's yes on #638 after the 1 Dec fill |
| ~~"December 2026 investment indices"~~ (session_016X4g5aU88KkMc61YP1YNy2) | Archived 1 Dec ~17:20 IST (owner: "you will lead everything"); nothing unpushed. Its data-sync stream (S246, S248-S254) moved to the coordinating session | - | - |
| **"Relative strength index Supertrend strategy"** (session_016X4g5ayNmCauwL71Ww8YBu) | S243, indicator research. Its Portfolio shadow-returns table is 3 commits not on main. | `ccr-225af36f-uukjt8` | The owner's approval of its Portfolio preview |
| **"Codebase forensic audit"** (session_016X4g5WqGFf6gwUwN5oBxeu) | S264: the line-by-line code audit (report `docs/archive/CODE_AUDIT_2026-12-02.md`) and its live-fault fixes (#757, merged). | `claude/codebase-forensic-audit-mwytwp` | Merged: P1 round 1 and package 3 (#763), X00-001's shared headers and group 5's dead code (#764). Dead CSS (C06-022, C08-040, #765). Group 6 remnants, C01-005 and S265's diagnostics (#766). S265's cause found (the freeze publishes NSE's closes after the day's sync) and fixed for an added unranked session, with the BSE, breadth and NSE DII writers' loud failures (C10-016, C10-023, C11-003; #767; Production QA 47030961108 reads the hit). Group 2 constants and group 3 formats (#768; 28 figures move; owner items with figures in TODO S264). Round 9 (group 8 tests, group 7 engine and core) merged (#769, Production QA 47093388293 green). Rounds 10, 14-16, 18 and 19 merged (#770, be48dfb); S267 (#771); round 20's records and the refreshed patches (#774, 172c129); round 21, five duplicates made one (3 Dec); S272's ⏸ mark and C06-011 (#789, 0c8ca32, 4 Dec); the wording round (#790, cb6da71, 4 Dec; Production QA 47363047223 green on re-run, its first attempt failing once on desktop Configuration's lookback sliders, unexplained); S268's runner probe (#791, 75859b5, 4 Dec; Production QA 47373327653 green); S273, Configuration on a phone (#793, 420509c, 4 Dec; Production QA 47385772815 green). The fourteen held patches (`docs/archive/S264/held/`: c12_023, r10, r12, r13, r16, r20-r28) applied together on 4 Dec, the owner lifting the 1-5 Dec freeze ("why we are waiting?? Can't it be done today"): November was in all five ledgers (finalized 1-2 Dec) and the other shadow books start in December, so the 5 Dec 19:00 UTC slot added nothing, as designed (run 47588888577, started 00:39 UTC 6 Dec, green, no-op; S198 (a)'s read-only `s198_measure` dispatched after it, run 47590237444: **pass**, `docs/archive/S198_MEASURE_2026-12-06.md`); suite on the stack 5162 passed, 1 skipped; /configuration and /guide joined CI's layout audit. #794 (40b141e) and #795 (4fd2aea), 4 Dec: Production QA 47391793901 and 47410434744 green (served, 0 failures; the precompute misses from round 27's frame change until the next sync). Round 28 (#796, merged as 6ddca68; Production QA 47419148170 green, 0 failures, precompute missed on the new pipeline version until the next sync): C04-031, C05-014, C04-023, C04-026, C10-042, and the round-9 deferred code with batch B's groups B and C (41 rows). Round 29 (#798, merged as 5691934; Production QA 47440840445 green, precompute hit, 0 failures): C05-017, C02-017, C02-024, K01-022, X00-014, C05-005 and C14-014 fixed; C04-018 (b), K01-021, D2-006 left as is by rule; C14-003 nothing left (11 rows; pending list below). S274, a live fault found 4 Dec (#799, merged as eb7ebb3; Production QA 47441658235 green: served eb7ebb3, precompute hit, 0 failures): nsearchives.nseindia.com answers NSE's category-wise DII workbooks with a "not accessible in your region" page, so `data/nse_dii.csv` stopped at 30 Nov; `collect_nse_dii.py` now asks nsearchives.nseindia.in, then archives.nseindia.com, and reads only a real .xls. S275, a live fault found 4 Dec (#800, merged as 777ee7a; Production QA 47446076192 green: served 777ee7a, precompute hit, 0 failures; main's V1 Full Validation 47446076279 green again): main's V1 Full Validation 47441658366 on eb7ebb3 lost `data/both.json` in a resolver test. `git diff --name-only` rewrites a stat-dirty index after printing the conflict list, so the resolver's first `git checkout` met its index lock; the old script read that failure as "this side deleted it" and ran `git rm` on a file both sides kept. `scripts/resolve_rebase_conflict.sh` now reads the list before acting, deletes a path only when the chosen side has no stage for it, and stops the rebase (exit 1) when a checkout, add or rm fails; two tests force the race with a slow git. None of the 10 committing runs between #794 (which added the script) and #800 logged a rebase conflict, so it deleted nothing on main. Next: Mon 7 Dec 14:47 UTC, the scheduled `fii_dii` run commits `nse_dii.csv` from 1 Dec and names the host (S274; checked from the container, not yet from a runner); C05-048 when S211 lands (its naming half closed by C05-005: the score's Sharpe keeps the owner's word); C02-024's parity check, done 5 Dec (47451641895: no frozen month moved; Production QA 47459814478 on #803's merge c5110cc: precompute hit). S276 (NSE closes NSE's files list but ours lacked): our half fixed by rule in #804 (8e2224e: stored closes win, blanks filled, both R2 checks count blanks); the monthly run's two checks warn on RAJESHEXPO's three blanks on 5 Dec and on 1 Jan before that run's update fills them (expected, TODO S276); the source fix and the 260-cell fill are the owner's (TODO S276). #806 (S198 (c) band, S197 (a)) merged as e4ac090: Production QA 47488547671 green (served e4ac090, 0 failures; precompute miss on the fingerprint until Monday's sync), V1 Full Validation 47488547747 green. S198 (e) PR 2 built and checked 5 Dec (5,374 tests, NSE prices, smoke), held as `docs/archive/S198/held/s198e_pr2.patch` (its own TODO, HANDOVER and plan edits inside) until S198 (a)'s result; apply with `git am`, then remove the file. 5 Dec live faults, each merged on green with Production QA green: S280 (#807, 01a9087: Portfolio's side-by-side table reads each system as its own page does), S282 (#808, 7d31fd6: the Dashboard names the book's largest sector), S283 (#809, d6e82f6: Screener's company page no longer names the sector, so it is read from the industry page, and the nightly sync asks for list stocks without one; check after Mon 7 Dec's daily_sync that CRYSTALCP, EDELALTS, MAHACOAL, SFCTECH, SHUKRAMED, SHUKRAPHAR and TECHNOCRAF landed and only DUMMYINXGN was asked again). S281 (phones: Configuration 12 px and Portfolio 1 px sideways at 390 px) merged as 83059b8 (#810, QA 47510353297 green). Check-ins: every 30 minutes from 4 Dec (owner: "keep half hour schedule till we finish everything"; 5 Dec: "Keep half hourly on till Monday's check is done"), so the two half-hourly schedules (`trig_01QgJPBacCcFssFajszWwj9J`, `trig_01PBHhfppAnqnAt8edjxEByR`) stay on until Mon 7 Dec's `fii_dii` run is read, recorded and merged. The 5-hourly wake at 01:07, 06:07, 11:07, 16:07 and 21:07 IST (`trig_01W5K8HSqEhUN4nDdDLkfx3a`) turns them back on if either is off before then, reads the dated checks above, and all three go off with a summary to the owner once that record merges; `trig_01SRtv8T2NX4kXcC3rmtj9Ef` reads the 5 Dec freeze run at 21:07 UTC |
| **"Audit planning and checklist"** (session_016X4g5XH6mcx5sgL5PKWDa9) | `docs/FULL_AUDIT_PLAN.md` (never on main). Idle since 25 Nov. | `ccr-f4456fda-j3oyd5` | The owner's yes or no on each of the 7 groups |

An owner's answer to another session counts only when it is typed in that session. Words relayed by a different
session are intent only.

## Standing rules

CLAUDE.md first. In addition:

- **Reporting (owner, 1 Dec):** "keep me posted on what is planned, what is finished, what and how we finished and what
  is still pending for today in simple words."
- **Owner decisions** go one at a time. Each comes with a recommendation and a bold reply line, and records whether it
  is the owner's or "decided by benchmark, owner to confirm". Not taken alone: published ranks, the frozen record, money
  in the model book, any deletion.
- **S-numbers:** check main and every open PR first. **Next free: S255.** The audit plan's branch calls itself S227,
  which is taken (SHUKRAPHAR).
- **Tests:** run `python scripts/fetch_nse_closes.py` first, then `python -m pytest tests -q -n 4 --dist worksteal`,
  then `ruff check`. Run CI's page audits before opening a PR for a page change.
  - **On Python 3.14**, the version in `.python-version` that CI and Streamlit Cloud run: a session's own Python may
    be older (3.13 on 4 Dec). `uv python install 3.14`, then a venv from `requirements.txt`. 3.14's argparse checks a
    help string when the argument is added, so a bare `%` failed #794 on CI and passed on 3.13
    (`tests/test_argparse_help_percent.py` now reads the source on any version).
- **Never `git checkout` in a checkout another agent uses;** use `git worktree`.
- **Secrets:** the repository is **public**. Never write the owner key, a token or the owner's email in the
  repository, a PR or chat.
  - The owner key is case-sensitive. The owner has it, and the owner chose to keep it as it is.
  - In the Streamlit secrets box, a key below a `[section]` line belongs to that section. `OWNER_KEY` and
    `GITHUB_DISPATCH_TOKEN` sit at the top, above `[r2]` (found 1 Dec).
- **No `daily_sync.yml` by hand between 09:15 and 16:00 IST.** S251 now keeps a midday Screener row out of
  `benchmarks.csv`, but that rule covers one file.
- **GitHub's timer (S252):** the owner chose to stay on GitHub's own scheduler (Option B, 1 Dec). Do not move a job to
  an outside timer without the owner's explicit words.
- **Whatever a session starts (PR, CI, merge, workflow run), it finishes before it hands over** (owner, 22 Nov).
- **A squash merge gets its own title and message** (`-f commit_title=... -f commit_message=...`). GitHub's default
  body copies every commit's message, so one `[skip ci]` commit on the branch skips main's validation and Production
  QA (#770, 3 Dec: Production QA dispatched by hand, run 47174321939).

## State at handover (1 Dec 2026 ~17:30 IST)

**Main:** `4b5e970` (#747); Production QA 46622607270 green on it.

**Merged on 1 Dec:**
- #732: S227 SHUKRAPHAR held at the fill; long-file audit rule.
- #733: S246, the index catch-up.
- #734 and #736: S245, ranking at the second-last close from the January 2027 book; the after-tax replay.
- #735: S248, one registry of the files the pages read, and a night catch-up for all of them.
- #738: S250, BODALCHEM live fault.
- #739: S249, the sync button.
- #740: S248, former members' prices.
- #741: S193 L budgets; S247 (e).
- #742: S251, no midday index close; the date audit across the year end.
- #743: S252, the schedule, and 15 more files listed on Configuration.
- #744: S247 (b).
- #745: S253, INTDIV/SPLDIV read as dividends.
- #747: S254, Configuration's file table.

**Open PRs:**
- **#607** (S187): parked by the owner.
- **#746** (Dependabot: boto3 1.44.13, pyyaml): validate fails at the R2 step because Dependabot runs get no R2 keys
  (log: "Secret source: Dependabot", R2_* empty). The fix is the owner's Dependabot secrets (TODO S209).

**This stream's branch:** `ccr-55032bde-bi6ypq` = main + TODO S254 ticked + this rewrite, in one PR.

**Tonight is the first night on S252's times** ([evidence](archive/S252_SCHEDULE_DELAYS_2026-12-01.md)). GitHub starts
this repository's scheduled runs 4-9 h late, in cron order.

| Job | Cron (UTC) | Nominal IST | Expected on November's delays |
|---|---|---|---|
| `screener_sync.yml` (the daily sync chains after it) | 13:07 | 18:37 | Start ~03:05 IST; prices on the site ~03:50 (median), ~05:05 (p90) |
| `screener_catchup.yml` slot 1 | 17:37 | 23:07 | ~05:20 IST |
| `monthly_track_record.yml` (November freeze, 1 Dec fill) | 19:00 on 1st-5th | 00:30 | ~05:25 IST (median 4.9 h late), after the sync in queue order |
| `screener_catchup.yml` slot 2 (opens an issue for any file still behind) | 20:37 | 02:07 | ~06:30-08:30 IST |

- A punctual night is still right: the sync keeps a bar only once it is final (22:30 IST). A catch-up slot finding the
  store one session short dispatches the sync. A dispatch starts at once, ahead of the queue.
- **If the site still lacks 1 Dec's prices at 07:00 IST:** dispatch `screener_catchup.yml` by hand, or ask the owner to
  press Configuration's "Sync everything behind" (owner link, `?owner=`). Never dispatch `daily_sync.yml` in market
  hours.

**Live today:**
- The sync button works. Its first press was run 46614570239.
- Configuration's file table fits its box at 1400 px (S254).
- 1 Dec's midday index row was removed before the freeze (run 46600170081, S251).

**1 Dec ~17:45 IST, answered by the owner in the coordinating session:** S193 L page budgets at p95 x 1.5 ("With your recommendation"): Dashboard 6, Portfolio 11, Actions 5, Sectors 14, Watchlist 3.5, Market 11, Indices 6, Guide 3.5, Stock 5 s; Backtest 31 kept (S220). S245 confirmed ("exactly right"). S255: packages checked against PyPI (pandas 3.1.2, PyYAML 6.0.4, boto3, ruff 0.17.6 taken; pyarrow stays 24).

## Waiting on the owner

The open items only. Each is typed in the session named.

1. **#638 (S211): answered 5 Dec**, typed in the S264 session: "Yes", after the rank changes on live data (the 750 moves on 16
   of 24 sessions since 2 Nov; the January book is the same under either rule). Merged 5 Dec as dcf726f (#812; Production QA
   47541841386 and the parity gate green); #638 closed as superseded. Its wording fault (the Guide and the stock page still said
   "on or after") was fixed alone the same evening (TODO S211): #813, merged as 3772bc1, Production QA 47545657118 green. The Backtest's since-live windows follow on the working branch (0edd59e and after; rides the next PR).
2. **Portfolio shadow-returns table (S243), in the RS session.** The owner asked "Wasn't it failed the back test?".
   - Answered 1 Dec: yes, RS and Supertrend failed.
     - The best Supertrend gate (10,3) gained +1.85 pts a year, but only +0.33 in 2018-26.
     - RS above its 50-day EMA (+1.30) was within luck: a random gate gave +0.44 on average, and 10 of 40 random
       draws passed.
     - A Supertrend exit lost 10-15 pts a year.
     - No RS book was built.
   - The table shows only the six shadow books that already run, and it is display only.
   - Recommended: approve it, with no "N of M ahead" heading until each book has 6 frozen months. Ask that session to
     confirm nothing is unpushed and to give the before/after list.
3. **The audit plan's 7 groups, in the audit session.** The owner said "Yes" in the indices session on 1 Dec.
   Recommended conditions:
   - redo it on today's main, under a new S-number;
   - move S245's rule (section 6 of `track_record_portfolio_architecture`) to `TRACK_RECORD` before archiving that file;
   - group 6 (R2 specs, `PENDING_DELETIONS`) after the 1-5 Dec freeze, keeping every pending decision;
   - research notes to `docs/archive/`;
   - one PR for the rest.
4. **S264 code audit: answered 2 Dec** ("Approved all", then three choices). The two open P0s (C07-017, C04-021) are fixed. X00-001: fetchers send a browser User-Agent and Referer. D2-005: keep the 1 Oct base, now written in TRACK_RECORD. C09-004: no vendor named on Portfolio. #638's √252 was done by #759. P1 round 1 done (S264 P1 PR; TODO S264 lists each finding). Package 3 built 2 Dec (moves no published rank or frozen month). Group 5 dead code removed 2 Dec (`PENDING_DELETIONS.md` lists each item). Its keep-or-delete choices, answered 4 Dec: retire `fetch_nse_history.py` (done) and the R2 historical-evidence job; still the owner's: the evidence files and `owner_cleanup` (`PENDING_DELETIONS.md`). Left: package 1 and the other P2s, which overlap item 3 and can replace its groups. **D2-002, answered 4 Dec: yes from 2027-01** (the record's fingerprint carries the fill rule, `fill_rule_from` 2027-01). With it, no frozen month changes; October and November stay 4cc739e503d7 and December 5970eb248f0e, and January and February become cafa9ea7e08c. 85 places read TRACK_RECORD_CONFIG, so it is its own PR.
5. **S95 and S111:** decided after the 2 Dec rebalance checks (18:00 IST task).
6. **Pending approvals** (decided by benchmark or by rule, owner to confirm):
   - **S287 (6 Dec), answered:** owner "Apply 146"; run 47676582118 deleted 146 (740 MB), recovery audit PASS. The scheduled cap: **owner, 6 Dec, "A. Raise it to 250 ... Approved"** (was 100 from 2 Dec, S263 B4; 50 before, which stopped 22 Nov's 68 and 29 Nov's 74; 100 stopped 6 Dec's 146). Built on the branch, rides the next PR; check 13 Dec's scheduled run deletes its plan unattended and #612 closes.
   - **S284 (5 Dec), decided by rule, owner to confirm:** rehearsal 0's four wording faults, fixed: the check evening reads as settled; the next check by its date, not "month-end"; no "so far" for a closed month ("Whole month · Dec", which Production QA's pattern now reads too); the year note on the calendar span. On the check evening, Actions' near-rule list, Actions' next-in-line block and the Dashboard's "on the edge" sentence are left out; the names stay in the Hold table and the Buy row. The owner chose "A" for all three (6 Dec: left out on the check evening, as built), and "B" for a fourth (6 Dec, "Approved", replacing an earlier "A"): on the 31 Dec close the 750's risk table shows three identical rows (since 1 Jan 2026, the last 12 months and 2026 are the same year that evening); they stay, with one line under the table saying they cover the same sessions, built 6 Dec ([before/after](archive/S284_BEFORE_AFTER_2026-12-05.md)). The 04:53 IST scheduled validation runs on 31 Dec and 1-2 Jan: 13 requirement markers now accept both wordings, and the date audit allows Actions' swaps span, which under S245 ends in the month before from a month's first session to its fill.
   - **S286 (6 Dec), the month change-over, owner chose "A: Read off curve":** built 6 Dec on the working branch (rides the next PR). Launch day reads December +0.87% with all 247 sessions, and a closed month not yet frozen stays in the month table as "Closed, awaiting freeze" with the value the freeze leaves (TODO S286). **Owner, 6 Dec: "OK"**: "systems, side by side" stays hidden on 1 Jan between the prices and the freeze (S194 F5 unchanged).
   - **Owner, 6 Dec, answered:** (1) Ultra Nano gets no upper cap ("eventually it will get upgraded to any indices at the time of NSE indices stocks adjustment"); told with it that 35 of the 52 stocks of ₹10,000 Cr or more listed before 2026 and sit outside every NSE list we hold (TODO S198). (2) The old `screener_ultra_nano.parquet` release asset: option B, kept until the 1-5 Jan freeze read has passed, then deleted (6 Jan task). (3) S227: "let's do it now only": SHUKRAPHAR is read as SHUKRAMED in every month, built 6 Dec on the working branch (rides the next PR); the record replays identically, no trade (TODO S227).
   - **S278 rehearsals (5 Dec), decided by rule, owner to confirm:** the January cycle is rehearsed with synthetic carried-forward sessions after the last real close, in a sandbox worktree under `faketime`, not by moving the switch dates a month back (that tests edited code and misses the year boundary). Adds `update_track_record --archive-dir` and `scripts/rehearse_january.py` before the 24 Dec freeze. Plan: `docs/archive/S278_REHEARSAL_PLAN_2026-12-05.md`. Rehearsal 0 (5 Dec, `docs/archive/S278_REHEARSAL_0_2026-12-05.md`): ten ledgers froze and replayed PASS, pages clean; its four wording faults are S284. S284's fixes are decided by rule, owner to confirm: a "checked" state on the check evening, the next check's date in Portfolio, "so far" only while a month is open, and the year note on the calendar. Rehearsal 0's harness gaps closed on 5 Dec but for gap 7: `rehearse_january.py` gained `prepare --long`, `night` and `status`, with `rehearse_pages.mjs` and `rehearse_ci.py` beside it. The commands are in the plan's "Running one sandbox". The per-change "off" runs are built too (`books`, `off`, `diff`, tried on a 1 Jan sandbox: S245 off changes 0 to 3 names per system, the whole-share tolerance none); S198 (e), #638 and S226's cap get theirs when their code is in.
   - S261 Nano/Combined November freeze: built with the S261 rule fix in #750 before the freeze, so Nano's November is struck with PASHUPATI eligible (-1.86%, not +0.48%); the owner approved "freeze, then fix the rule" and is told the order was swapped and why (1 Dec). Dashboard fill-day headline wording (#750, "The December book was bought at the 1 Dec close; its first move is the next session's."): decided by rule, owner to confirm (it was labelled "by benchmark", but S237 G1, the only benchmark on file, covers the headline's form, not the night the book is bought; S289 item 2).
   - **S263 (2 Dec):** the owner agreed C-F3/F4, C-F5, C-F8 and B4 ("Agreed for all above"); built in this branch. Pushback reported: the Screener's past-rank columns stay on its all-750 scale (moving them onto the qualified trail breaks the row against its own Rank). Taken by industry practice, owner to confirm: the NSE middle file never drops a column (C-F2); Market's charts and Nano's tiles on the members of each date (C-F6, C-F7); the Foreign tile says 'the latest day published'; the date audit's allow entries for the flows record, the record's monthly-reset row and Configuration's rule-study window.
   - **S237 full page:** two changes from the approved preview, made by the owner's earlier rules. No sign tint on the
     calendar-year and quarter tables (INDICES_REQUIREMENTS #11); the Nifty Total Market note kept under "Valuation, the
     whole record".
   - **S236 F19, answered 28 Nov** ("With your recommendation ..."), built 28 Nov (TODO S236).
   - **S264 P1 round 1 (2 Dec):** C09-009, a 0.0% trade is neither a win nor a loss on Portfolio and Backtest. NinjaTrader 8's statistics, pyfolio's round_trips and the TradeStation report count it as neither; QuantConnect LEAN counts it as a loss, backtrader as a win. No figure shown on 1 Dec changes. Also: the Backtest's and Guide's trade-timing sentences read one phrase (C08-016); the Midcap/Smallcap missing-index sentence (C08-025); the doc check treats CHANGELOG, `PENDING_DELETIONS`, `docs/archive/`, dated files and superseded docs as history (X00-004); Production QA fails on a broken browser view, warns on a wrapper 4xx (C12-001). **S264 package 3:** a split on the first print after a missing session is flagged only when NSE's own action file lists a split, bonus or consolidation inside the gap (C04-034); flagging every step across a gap would neutralise 63 real moves (PSB, April 2025). Decided by rule, owner to confirm.
   - **S264 group 6 (2 Dec):** C01-005, the deep history (Screener's whole store, read by the stock page and the page-level statistics) gets the corporate-action pass the 400-day window has; no figure moves on 2 Dec because Screener has restated all 37 logged events. Decided by rule (one basis for every reader), owner to confirm. Page wording for the owner, not changed: C08-005 (Actions' "Now" weights for My holdings are an assumed equal weight), C08-043, C08-052 (what "about 22 bps" covers: STT and stamp on the Guide, plus fees and GST on Backtest), C08-056, part of C06-028, and C09-041 (does the export keep Stop Loss and Chand Exit); all decided by rule on 4 Dec (C08-005 and C09-041 in the 4 Dec entry below, the rest in the wording round). C09-018 is not one: a code comment, fixed in #766. C04-019: the Backtest download states the live rule's resets and fixed buys (decided by rule: the file promises the run's own settings). C04-045, which book a frozen month is replayed from: its premise answered 4 Dec (the January 2027 book bought on 31 Dec "is my requirements"; r26, in the 4 Dec entry below). The retirements in `PENDING_DELETIONS.md`: answered 4 Dec (item 4 above).
   - **S264 round 8 (3 Dec):** the header bar reads "at its 200D EMA" when the gap rounds to 0.0%, not "0.0% below" (S203 rule 4, "level" when a figure reads zero, by analogy; C06-004). Configuration's sync time reads a stamp with no zone as UTC, the clock of the runners that write it (C01-020, C02-008): 2 Dec's stamp 14:33:05 is in the sync commit dated 14:37:06 +00:00, so it shows as 20:03 IST.
   - **S264 round 10 (3 Dec), group 7 UI, decided by rule, owner to confirm:** "Late: Prices · date unknown" when the freshness check fails; the Screener CSV's Data Gap column in words; "has no qualified place"; weights "0.25"; half up and compared as shown; a missing month bar drawn as a gap. Owner to choose, still open: two wordings, C09-034 (the stock page says "no events before the fill" when the results calendar cannot be read; recommended "could not be read just now", Actions' words) and C06-016 (skipped holdings are not named); the failures themselves are logged, by rule (S289 item 39). Decided by rule since, owner to confirm: C08-034 and C07-024 (the 4 Dec entry below); C06-011 went into S272. C08-045 is not one: S193 E rule R4 (owner, 23 Nov) gives its words, built 4 Dec. Figures and options: TODO S264.
   - **S264 round 10 (3 Dec), group 7 scripts and groups 1 and 6:** decided by rule, owner to confirm: an empty new Screener store is held back, not published (C10-045; a missing SS or NSE store still only warns, S92). For the owner: C11-036 (answered 4 Dec by the owner's S212 group C rule: the archive list holds the agent/* branches; `main` is never taken); C07-036's second request (not needed: both deep nights in 45 sync logs added the latest close at full coverage); C10-043 (answered 4 Dec: the workflow downloads the value file and actions pack, after the freeze); C11-013 (answered 4 Dec: a test that every committed data file is listed; done in the 4 Dec batch); C04-031 (answered 4 Dec: fix from 6 Dec, rankings from then on; 12 of 438 ranks moved by up to 3 on 1 Dec, top 75 unchanged); C12-022, retiring `scripts/r2_screener_history.py` (`PENDING_DELETIONS.md`). In the commit held to 6 Dec (`docs/archive/S264/held/r13_group1_6_after_freeze.patch`), decided by benchmark, owner to confirm: C05-002, no annualised return under a year (GIPS, "Returns for periods of less than one year must not be annualized" (CFA Institute's 2026 Level III reading on the GIPS standards, "Overview of the Global Investment Performance Standards", and the GIPS Q&A "Partial Period Returns Question 2" (gipsstandards.org/?GIPSID=370, archived, effective 2012-2019), fetched 3 Dec 2026); no page reads `summary_stats`); C05-019 (decided by rule, not by the benchmark; S289 item 19), Market's 10-month percentile among the rule's daily readings (Nifty 50 71st to 72nd, Microcap 250 39th to 36th), or a page note "against month-end readings" instead.
   - **S268 (3 Dec), owner:** NSE's website has refused GitHub's runners since 16:54 UTC (FII/DII and the results calendar; not the User-Agent, run 47183364608). Recommended: wait for the 4 Dec runs. Each job keeps its committed file and lands on the failure alert, but 3 Dec's provisional FII/DII row is lost if the block lasts until NSE posts 4 Dec's. A runner on another network is the owner's choice: it costs a machine to run, and its address can be refused in turn.
   - **S268 (6 Dec), owner chose "C": accept the gap.** If NSE refuses GitHub's runners at both Monday slots (and r28's two retries fail), that day's FII/DII row is lost; no run from the owner's machine or a self-hosted runner. `nse_dii.csv` recovers its days from NSE's archive once it answers (a block shorter than about six weeks loses none). Reversal is cheap: route (a) or (b) in TODO S268 can be taken up on any later block.
   - **S268, ways to ask NSE again (4 Dec), built after the owner's asks** ("let's do it for NSE on repo Paresh"; "we must test using runner ... explore one more such options"). Held as `r28_nse_browser_after_freeze.patch` because `nse_web.py` and `.github/` are frozen to 5 Dec. After a refusal (401, 403, 429) on both hosts, `nse_web.get` and `session_for` ask again (1) with curl_cffi (Chrome's TLS and HTTP/2 fingerprint), then (2) from inside the page in a headed Google Chrome on a virtual display; four workflows install `curl_cffi`, `playwright` and `xvfb` (a failed install never fails the job). No headless browser: the runner probe (#791, 4 Dec: run 47361347822 at 15:14 UTC and a second run after e742473, both on files for 3 Dec) had NSE reset Playwright's headless Chromium and Chrome's new headless mode with net::ERR_HTTP2_PROTOCOL_ERROR on every page, BSE refuse headless with 403, and plain requests, curl_cffi and headed Chrome answered every NSE endpoint with data. The block had lifted by then (plain passed on that runner), so which of the two ways beats a block is NOT known; only that headless is detected even when plain is allowed. First real test: the first refusal after the patch lands (log lines "through curl_cffi" or "in the browser"). If both are refused too, the routes are the owner's machine or a self-hosted runner (TODO S268). Not covered: `sync_nse_reference.py`'s corporate-actions call and the static NSE files fetched by about ten other scripts (the agents' inventory, 4 Dec: 34 endpoints, none needing a browser from the Claude container).
   - **S264 round 13 (held to 6 Dec), decided by benchmark, owner to confirm:** C05-002, the record's summary gives no annualised return under a year of elapsed time (the GIPS standards: "Returns for periods of less than one year must not be annualized"; CFA Institute's 2026 Level III reading on the GIPS standards, "Overview of the Global Investment Performance Standards", and the GIPS Q&A "Partial Period Returns Question 2" (gipsstandards.org/?GIPSID=370, archived, effective 2012-2019), fetched 3 Dec 2026; the backtester's `window_years` flag already intends it). `summary_stats` has no page reader, so nothing shown changes; on the committed ledgers the Nifty 500 record's 11 months (+55.6% a year) and the 1000, Nano, Combined and shadow records' one or two months read none. C05-019 (decided by rule, not by the benchmark; S289 item 19), Market's 10-month percentile is taken among the rule's daily readings (four percentiles move on 2 Dec's data); the alternative, a page note "against month-end readings", is a page change for the owner.
   - **S264 round 15 (3 Dec), decided by rule, owner to confirm:** C08-024, on any run but the default, Backtest's note says the lead is up to the index's dividend yield smaller, because the book's own 0.5% was measured on the default rules only (2020-25); the default run reads as before (1.3%, 0.8 points). Owner: X00-008 (answered 4 Dec: a tolerance, fills from the next rebalance on, past holdings counted first), whole shares are the floor of a float, so on an exact boundary a holding is one share short (1.1e6 / 1.1 = 999,999.99..., 4,999 for 5,000); a tolerance would change published share counts, so it waits for you.
   - **S264 round 14 (3 Dec), owner, a figure or wording each:** D2-003 (answered 4 Dec: the ranking's way; done in the 4 Dec batch, the 200D line too, which now matches Market's reading), the stock page's 50D EMA drops holes, the ranking's keeps them (34 of 1,352 last EMAs differ, DSKULKARNI −2.00%; recommended: the ranking's way); C09-023, one footer wording ("0 with a price gap" against "none with a price gap"); C14-003 (answered 4 Dec: research reads the record; done in the 4 Dec batch, rs_supertrend 19.648 → 19.676% a year); C04-020 (answered 4 Dec: one builder, the screen's names; the 4 Dec batch); C09-028 (answered 4 Dec: one rule, strictly higher; after 6 Dec).
   - **S264 round 16 (held to 6 Dec), owner:** K01-019, on a failed Screener sync the release gets the checked store and R2 does not; (a) R2 follows the release (recommended) or (b) both skip.
   - **S264 round 18 (no owner decision):** the Dashboard's gather() -> HomePlan (C08-044, page text byte-identical) and S266's tests for the engine's and loaders' never-run functions; merged in #770 (be48dfb).
   - **S264 round 19 (no owner decision):** S266 for src/ui, src/core and src/storage (16 tested, 1 dead removed, 2 dead in a frozen file for 6 Dec), the index-files dialog read as CSV (X00-010), the /track-record date allowance; X00-009 after the freeze. Merged in #770 (be48dfb).
   - **S264 round 20 (held to 6 Dec), decided by rule, owner to confirm:** C10-026, a month's Nano Cap list more than 20% shorter than the month before is refused (`NANOCAP_SHRINK_LIMIT`; the 10% feed rule is too tight for a list above a fixed market-cap floor, which moves with the market; largest fall on file 4%, Sep to Oct 2026); C10-030, a Total Market snapshot adding or removing more than 15% of the members is refused (`MEMBERSHIP_CHANGE_LIMIT`; largest real change 59 of 750, 7.9%, 30 Mar 2026). Owner: C10-037 (b), the SHILCTECH 2/3 factor moved into `data/nse_prices/notes.json` (answered 4 Dec: after 6 Dec, with r20).
   - **S264 round 9 (3 Dec):** `r2_session_continuity_audit.py` fails a gap over 5 days within 365 days of the last session (the 12-month lookback reads that year; 1 Dec's release passes, its 34 older gaps all before 8 Jun 2024). Held to 6 Dec, decided by rule: C02-007, a downloaded constituent list shorter than 90% of the one it replaces is refused and the old list kept (a real reconstitution that shrinks a list by more than 10% would then stop the sync loudly). Owner figures for C04-012, C05-024, C05-027 and C04-004/D2-004 are in TODO S264.
   - **Answered 4 Dec (owner):** all five round-22 items go in after the freeze (rule changes measured before and after; a frozen month that would move is forward-dated instead); D2-002 yes from 2027-01; K01-019 (a); retire `fetch_nse_history.py` (done), the R2 historical-evidence job, the Screener-history step (script kept) and `weekly_full_sync.yml`. Still open below: the rest. From the 4 Dec sweep, to confirm: C04-023, the backtester's own annualised return follows C05-002's GIPS rule (none under a year; decided by benchmark); C04-026, the book's 20-day traded value takes the ranking's 15-of-20 rule (decided by rule; 0 of 90 holdings affected on 2 Dec). C02-017 was measured and is not yours: no rebalance date can move. From the 4 Dec check of the "fixed" claims, to confirm: K01-003, a manual long-price build (nightly=no) still publishes past a failed step check, as the override PRICE_PIPELINE.md describes; now that builds are dispatched by hand, keep it (recommended: no, a manual build stops on a step too, and a deliberate override takes an input). Also to confirm, decided by rule: C08-022, a Backtest run with other weights reads "monthly reset to equal weights" (or its own weighting) instead of "to 5%", and a run charged less than the statutory costs says every figure is better than a real book would get; C06-031, the stock page's data check says "At least 126 sessions" (approved template st.data.1 said "More than", wrong for exactly 126) and "not checked" where the carried-forward share is missing; C05-045, Actions names a trade whose month could not be measured. **S272, answered 4 Dec (owner): "Alias now".** Shipped alone in the freeze (PR #785): Nano reads SHUKRAPHAR's closes from SHUKRAMED, the same Screener company, until the January rename; locally ₹85 on 3 Dec (BSE 85.14), not ₹100, and the book's holding ₹86,245 lower. December's record freeze reads the store itself: the January rename goes first, or it gets the same read (TODO S272). Asked next: the Screener marks a stock ranked on its last close (⏸ in its gap column), but Actions and Portfolio, where a holding is read, do not. C04-038: decided by rule on 4 Dec (below).
   - **S264 rounds 22 and 23 (held to 6 Dec), owner:** the five items that would move a figure are left for you, with figures in ALL_FINDINGS. C04-016 moves weights by at most 3.39e-9, C05-006 moves figures by at most 7.63e-6 pp, C02-024 moves the two-year closes, C05-017 and the C05-014 tie-break are rule changes. D2-002 is item 4 above. Round 22 adds one fact to it: adding `fill_rule_from` as a forward-dated key fails `test_forward_dated_rules_fall_on_a_month_end_signal`, so the 2027-01 option needs that test's rule settled with it. To apply after r21, in order: `r22_frozen_duplicates_after_freeze.patch`, then `r23_commit_and_push_after_freeze.patch`. All nine held patches apply in order on df51fe0 (main after #776), and the suite on them gave 4979 passed.
   - **S264 round 24 (4 Dec), answered by the owner the same day:** C09-025, Market's sentences keep "52W" (the approved S237 preview, 30 Nov; GLOSSARY 14 notes the exception). S272's ⏸ mark: "Mark + count" on Actions and Portfolio, to be shown on real data before its PR. Nothing else in round 24 needs you; `r24_retention_comment_after_freeze.patch` joins the held patches, applied after r16.
   - **S264 4 Dec batch, answered by the owner the same day:** D2-003, C14-003 and C11-013 done (above); C04-020 in the batch; C04-031, C09-028, C10-037 (b), C10-043 and X00-008 after 6 Dec. The 52W window is "the last 365 days, rolling" in docs and comments (owner: "52 week high is rolling week never a calendar or financial year"); the frozen files' comments wait in `r25_52w_wording_after_freeze.patch`, applied after r24. C14-003's follow-up is closed (round 29): `src/engine/portfolio_history.py` already reads `run_backtest_kwargs`, `high_rule_from` included, since batch B (C05-032), as do `s226_measure.py` and `canonical_parity_check.py` (C10-039). X00-013 measured: no rank or flag moves; held as r27 (next entry).
   - **S264 4 Dec, decided by rule, owner to confirm** (owner, 4 Dec: "Unless you feel it's my mistake, don't ask"). Built in the 4 Dec batch: C04-038 (b), a book month within 0.1 pts of the market is level, the momentum indices' rule, and the tile names it ("Behind in Feb; level in Jan"); no 2026 month moves today (closest gap 0.33 pts, February, 750). C09-023, one footer sentence for Market, Sectors, the Screener and Actions ("1,000 stocks ranked; 0 with a price gap, 1 with a short history.", the S237 previews' wording); only Actions reads differently (it said "1000" and "none with"). C08-005, Actions on My holdings says its Now weights are equal ("your share counts are not known"). C08-034, Configuration's owner key leaves the address bar once read and the match lasts the session; the first request still carries it. Suggestion: Streamlit's own sign-in (`st.login`, in the pinned 1.67) in place of the URL key; it costs an identity-provider set-up and secrets, and gives a key in no URL at all. Recommended once the app has a second user. C07-024, the Guide's questions end with TradingView's attribution notice and a link to tradingview.com, as the library's README asks (read 4 Dec 2026: "You shall add the 'attribution notice' from the NOTICE file and a link to https://www.tradingview.com/ to the page of your website"); in the Guide, not under each chart (20 Nov: no source lines). Held: C04-045 (`r26_month_book_after_freeze.patch`), the month's stored book leaves out the January 2027 book bought at the 31 Dec close, so December's freeze lists the November and December books; to apply after r25 and before December's freeze; no figure moves. The owner confirmed the premise on 4 Dec: the January 2027 book bought on 31 Dec "is my requirements" (S245), and r26 rests on it. So December's stored book does not list the trades made at the 31 Dec close; January's does, with their cost (the backtester charges a fill's cost on the first session after it, `backtester.py:1625`). After the freeze: K01-003, a manual long-price build stops on a failed step check too, and passing one takes an override input with a reason written to the run summary (.github); C10-047, TradingView's labels kept with their date of change, and replays read the label in force at the month's signal (classify_missing.py); the ATR columns removed (T04-013, C09-041) under the owner's 22 Nov "we don't have exit or SL so remove it" (they show nowhere today: the pipeline drops them on every close-only source). Closed: C06-011 goes into S272 (next entry); C09-022's card stays on 50D, as it says. Listed here as not decided (money in the model book or a published file): C04-018 (b), a holding not in the ranking keeps its drifted weight in the free cash `_fixed_buys` computes; read on 4 Dec and left as is, by rule, owner to confirm (round 29 below); `portfolio_history.py` (above).
   - **X00-013, decided by rule, owner to confirm:** Screener prints before a gap of more than a year are another listing's and are dropped (`r27_relisting_gap_after_freeze.patch`, src/loaders/price_source.py, applied after r26). Ten stocks on the 1 Dec store; four match the earlier NSE ticker to the paisa (PIRAMALFIN = DHFL, HEXT = HEXAWARE, ORCHPHARMA = ORCHIDPHAR, SWANDEF = RNAVAL). Ranked with and without: the same 1,202 ranks and Short History flags; only the stock page's All chart changes. Not checked: the other six (ALGOQUANT, DIACABS, DOLPHIN, EFCIL, ELLEN, VINCOFE) against BSE, and past months (the frozen record is not rebuilt; forward only).
   - **S272 ⏸ mark, decided by rule, owner to confirm** (owner, 4 Dec: "Mark + count"; preview on real 3 Dec data sent 4 Dec; merged #789, 0c8ca32). Actions and Portfolio show ⏸ beside a stock with no close on the page's day, with "No close on 3 Dec 2026; priced at its 30 Nov 2026 close." on hover and for screen readers. The footers of Market, Sectors, the Screener and Actions, and Portfolio's "20 holdings", add "1 on an old close". By rule: the clause shows only when the count is above 0, so the approved sentence is unchanged on other days. C06-011: a holding with no price at all reads "–" in Price, Value, P&L and Since entry and is left out of the totals (the page used to stop). Not changed, listed (money in the model book): the book's "not invested" figure still counts such a holding as cash (`book_series.py`, logged as a warning); it can happen only with no print at all on or before the record's day, since the tracker carries the last print with no age limit. Suggestion not built: the footer also names the stock and date ("1 on an old close (SHUKRAPHAR, 30 Nov)"), since a phone shows no hover; it costs a longer footer on those days.
   - **S264 wording round (4 Dec), decided by rule, owner to confirm** (owner, 4 Dec: "Unless you feel it's my mistake, don't ask"). Before → after:
     - Dashboard, the "Heavy foreign buying" row: "FPI net, last 20 sessions, ₹ thousand Cr · top quarter of months: on" → "… · month so far in the top quarter of months: on" (C08-043 (a)). The cells stay the 20-session totals; the state was always the month so far against the monthly cut, and the label now says so. Not built: showing the month so far as the Now cell, which moves a figure.
     - Dashboard, a failed signal test's reason: "the halves disagree" or "under the 1-point bar" → also "both halves point the other way" and "a half of the record has no months on or none off", read by `signal_tests.fail_reason` from the stored test as `run` judged it (C08-043 (b)). Both failures stored today (the rebound and the participation jump) still read "the halves disagree", so the page does not change until a test fails another way.
     - Indices, Sectors and Actions, a price at its 52-week high: "at high" (Indices, Sectors) and "at the high" (Actions), each within 0.05% → "New high", the Screener's word and rule (owner 7 Nov, SCREENER_REQUIREMENTS row 8: at the high itself). A gap under 0.05% now reads "0.0%", as it does on the Screener (C08-056 (a)).
     - Indices, the value table: its text adds "The table lists the latest 520 weeks, ten years; the chart has every week." (C08-056 (b)). Not built: a table of every week.
     - Guide and Backtest, the statutory part of the cost: the Guide named STT and stamp duty only, the Backtest's help listed four parts → one sentence on both, "STT (0.1% on the buy and on the sell), stamp duty (0.015% on the buy), and the exchange and SEBI fees with GST on them take about 22 bps" (C08-052). With every part at zerodha.com/charges' rates (read 4 Dec 2026) it is 22.25 bps, so "about 22" stands. The Backtest help drops "(S123)", an internal reference.
     - Screener, a missing FFill: "0.0%", sorting as zero → "–" with no sort value (C06-028).
     Nothing is removed. Not checked: NSE's own circular for the exchange fee (the rate is the broker's page, dated); the live pages until the merge.
   - **S264 4 Dec evening batch (after the freeze, owner 4 Dec: "Can't it be done today"), decided by rule, owner to confirm:**
    C09-028's long Nifty 500 heading words its larger side ("lower than on 62% of days", read "higher than on 38%");
    K01-003, a manual long-price build publishes past a failed Screener step check only with `steps_override` set to a
    reason, which goes to the run's summary. Open questions, not changed: Indices' approved S203 template says "at or
    above", and the Dashboard's momentum split reads "at or below"; both count ties one way, against the owner's "One
    rule: strictly higher" (4 Dec). Change them to the one rule? Their wording is an approved template, so it is yours.
  - **S270 (3 Dec), decided by rule, owner to confirm:** Backtest's month-so-far sentence reads "December so far, to 2 Dec 2026, the latest day published in NSE’s long price file, is not in the table: ..." (S164's rule words; the long file can end a session before the page on an evening). Market's long breadth chart adds the sessions after the file from today's prices, by the file's own rule (no wording change).
   - **S271 (3 Dec), decided by rule, owner to confirm:** the alert scan (three times a day) now names a failed catch-up run on its "Scheduled workflow failing" issue, or opens one, once per run. Nothing else alerted on such a run while an issue was open. It also reads past a run that never ran (skipped, or cancelled in the queue), as the watchdog does. Reversal: drop `unreported_failure` (and `ran`) from `scripts/alert_green_scan.py`.
   - **S273 (4 Dec), decided by rule, owner to confirm** (the owner's phone screenshot of Configuration, 4 Dec: "Many items in the list ... shows sync is having issue"; PAGE_DESIGN §3, owner 20 Nov). Before → after:
     - Sources table, phone: Status past the 412 px screen, unseen → under each Latest date; the Status column hidden under 640 px only. Desktop: kept.
     - Files the pages read, phone: Its rule and Status past the screen → the verdict under each date; Its rule still to the right; Status hidden under 640 px only. Desktop: Status ran 7-21 px past the 871 px box → wraps at 10em, every column in view.
     - "… behind its rule": grey → amber with the caution "!" (`WARN_ICON_SELECTORS`), as stale data reads elsewhere.
     - The space between sections: 56 px (desktop), 50 (phone) → 38 and 36, under PAGE_DESIGN's 40 px rule (owner, 20 Nov); the two portfolio-limit sliders on a phone: 63 px apart → 31 (the medium column gap, as PAGE_DESIGN asks for stacked columns).
     - Kept: every row, column, caption and the Local copies table. Lost on a phone: sorting by Status. Not met: 360 px (the verdict cut by 13-21 px); the Local copies table's Size and File scroll to the right at 412, its state in view (one frame height serves both screens, so a phone line there leaves about 90 px empty on a desktop screen).
   - **S264 round 28 (4 Dec), decided by rule or benchmark, owner to confirm** (owner, 4 Dec: "Unless you feel it's my mistake, don't ask"):
     - C04-023, by benchmark (GIPS: "Returns for periods of less than one year must not be annualized"): a Backtest run under a year shows "–" for "A year before costs" (it read the part-year scaled to a year). Reversal: `metrics.a_year_rate` back to `cagr` in `backtester.py`.
     - C04-026, by rule: the model book's traded value takes the ranking's 15-of-20-sessions rule; 0 of 90 holdings affected on 2 Dec. No page shows it.
     - C10-047, by rule: each TradingView label change is dated in the file `src/core/config.py` names as TV_CLASSIFICATION_CHANGES_FILE (written at the first change), and the record, Portfolio, Backtest and freeze replays cap under the label in force at each signal. Nothing moves until a change is recorded. Follow-ups: the file in the app pack once committed; `after_tax` and the research scripts.
     - Owner-approved, measured: C04-031 (3 Dec's ranks in CHANGELOG; the top 25 and 75 unchanged on every system) and C05-014 (no tie today).
     - Yours, not changed: C12-015 (truthful `release_tag` and `source_asset` change the manifest contract, so re-publishing a date fails), C10-015 (a new audit limit for post-2021 changes), the record's part-year rule (C04-005; C05-005 and C14-014 moved the other copies onto `metrics.py` in round 29, no figure moved), C05-029's float32 fingerprint (float64 ends every snapshot match), C02-026's remedy (refuse, or freeze, a changed row inside the frozen history).
     - Lead, not checked against an NSE notice: a local run of the live sync found HEGRAPHITE missing from NSE's current Smallcap 250 and Total Market lists; four membership tests may fail on main after tonight's sync unless the membership history records the change.
   - **S264 round 29 (4 Dec), decided by rule, owner to confirm:**
     - C05-017 (owner-approved 4 Dec, the direction by rule): the pages take the ranking's settings, not the other way round. The 50D EMA counts a stock from its 30th print (EMA_MIN_PRINTS, owner 10 Nov; the pages asked 40), and the 52-week high and low read the engine's window, the last 365 days, rolling, from the last session on or before the same date a year back (the pages' window started one session later). On 2 Dec's data the latest readings are unchanged; Total Market's net new highs differ on 250 of 1,263 sessions by at most 1.08 pts. Reversal: `breadth.ema_warmup` back to `ma_warmup`, and `rolling_year` back to a 365-day window in `breadth._rolling_extremes` and `market_questions`.
     - C02-024 (owner-approved 4 Dec): the two-year NSE store takes out what the long file takes out (schemes, dividends of 10%+; owner 3 Oct). JAGRAN, with no Screener id, is the one name whose served closes move (5 Jun 2026 step, 13.0%); FMGOETZE, PTC, CCAVENUE and INFIBEAM move in the store only. Not measured: a replayed frozen month (the Screener store is on R2); the parity check after the next sync reads it, and a month that moves is forward-dated.
     - X00-014 (found 4 Dec, P1): a job step that holds R2 keys read the 37 pack files from the last published pack, not the files the same job had written. The 4 Dec daily_sync's former-member rebuild so read a Smallcap 250 list that still had HEGRAPHITE (out 5 Dec, in no model book), and main's `test_former_members` was red until the next daily_sync priced it (47435635083, 22:10 UTC, after the Screener sync started from your account; green on main's data since). Fixed: `APP_PACK_OFF=1` in the eight workflows that hold R2 keys and commit.
     - Left as is, by rule: C04-018 (b) (the plan frees an unranked holding's money as the record does; the finding's fix would buy less than the record), K01-021 (the two publishers' race writes only immutable objects; `current.json` is last-writer-wins between two valid revisions of a day), D2-006 (a month is complete at the next month's first session; counting it at its last would need a second valuation rule in the after-tax replay).
   - **S264 round 30 (5 Dec), decided by rule, owner to confirm** (owner, 4 Dec: "Unless you feel it's my mistake, don't ask"):
     - C08-025, wording: a Backtest drawn without NSE's index closes says, where each would have been, "Nifty Total Market’s closes could not be read for this run, so its column is not shown." (section 3), that the comparison with Nifty200 Momentum 30 and Nifty Total Market is not shown (section 4), and that the benchmark's dividend yield is not shown (the dividend note). They dropped without a word.
     - C05-045, wording: Actions names a past trade measured over the month but not over 3 months under the 3-month figures ("… could not be measured over the 3 months after the trade and is left out of the figures over 3 months.").
     - C07-037, a number: the membership update refuses an index that would lose more than twice its largest one-date removal on record (at least 20%; the Nifty 1000, with no history, takes 20%, an estimate), records the others, and warns; it exits 0 so the sync's later steps still run.
     - Yours, not changed: C14-012 (the momentum-health fix rewrites the committed `data/momentum_health*.csv` history and the inputs to `signal_tests.json`: 29 of 202 months move by 0.005 points or more, the latest 12 months from 5.02 to 5.21 points); C14-008 (no point-in-time industry source is stored; the Wayback crawls of NSE's Nifty 500 list are fetched, not kept); dropping the second Total Market collector (C11-007: `data/nse_total_market.csv` equals the store's series on all 1,275 dates; dropping it changes the readers, the app pack list and six tests).
     - Trade-off taken: the corporate-action log's and `benchmarks.csv`'s checks moved from the unit suite to warnings on every sync (T01-021, T02-012), so a hand edit to the log in a PR is caught at the next sync, not on the PR.
    - **S277 (5 Dec), answered** (owner, 5 Dec, on whether the page names them: "Ok"): the stock page names a dividend only where its history was rescaled at it. Today that is no page, so nothing is built: the Data section is drawn only for ranked stocks, every member of the three lists has a Screener id (1000 of 1000, 750 of 750, 426 of 426 on 5 Dec), and Screener's series keeps dividends in. The one large dividend NSE's adjuster took out (10% of the close or more), JAGRAN's Rs 10 ex 5 Jun 2026 (BSE: 78.20 to 66.81, open 67.80), is on a stock in none of the lists. A version that named it was built and taken out the same day: it read the two-year price file on every stock page for a line no page could show. Schemes: none in NSE's list today. Revisit if a ranked stock is ever priced on NSE's series.
    - **S198 (e), the Ultra Nano Cap switch (5 Dec), decided by rule, owner to confirm** (plan: `docs/archive/S198E_PLAN_2026-12-05.md`). D1: one Screener store; the band's names move into the store the app loads (about +27% names, measured before the merge), their first fetch kept on the band's time budget. D2: the rule is dated from 2027-01 through the three existing mechanisms (a `nano_history` month marked `ultra_nano`, `sector_before`, a `BOOK_MONTH` key), so October to December replay unchanged. D3: `nano`'s former-member prices are counted against its own list, not the 750's, so a past member now in the 750 (PFIZER) is priced on its pages (nothing moves today, measured). D4: Combined's last month is 2026-12, its record kept and marked retired. D5: the first Ultra Nano list counts December's list as former members (tracked to ₹500 Cr). D6: on Actions, a model-book holding off the month-end list reads Sell with its reason. Reversal: each is its own PR (PR 1 prices, PR 2 record and freeze, PR 3 pages), and rehearsal 1 (~18 Dec) shows you the January book before and after. Owner, 5 Dec, on PR 3's weak point 1: "Leave out + 750 link" (Combined's Actions page at the 30 Dec check draws no trade sections and links to the Nifty 750's trades; built, local).
    - **S279 (5 Dec), decided by rule, owner to confirm:** SS's Friday run (1,400 stocks) took its 1,645 A to Z, so 48 of the 750 at the end of the alphabet got no SS fetch on 4 Dec (WIPRO none since 7 Oct) and the pre-publish vote could not judge them. It now takes the 750, the Nifty 1000 and the Nano list first (1,230, all reached), then the rest by longest since served (every second Friday). Same requests and pace; more rounds for a weekly turn of the rest is yours (TODO S279).
    - **S276 (7 Dec), the holes filled, owner-approved** ("We should and we must fill all those holes, Now"). Built on the working branch, rides the next PR: the collector reads NSE's full daily file each night (7 stock-days in all since 2008 that the short file left out); the long file fills 1 to 4 session gaps from BSE (+1,277 closes, 0 changed; Backtest from 2010 unchanged in 203 of 203 months); `--fill-holes` for the two-year closes (+263, 0 changed, run by the backfill workflow behind its parity check). **Decided by rule, owner to confirm:** the long-price audit's BSE limits, 71 outliers and 0.9813 within 2% (were 42 and 0.9858), after the check stopped counting a reference day where Yahoo repeats its own last close (230 of 244 disagreements were that). Merged in #817 (bea3093). `nse_prices_backfill.yml` run 47744782647, 7 Dec: 263 cells in 7 columns (RAJESHEXPO 224, FCONSUMER 34, ATGL, BHEL, IRCTC, NHPC, UNIONBANK 1 each; 5 from NSE's full daily file), parity all pass (ledger match 10, accepted 1, drift 0), published. The manual `nse_long_prices` build, run 47745079145, dispatched 03:50 UTC 7 Dec: read its audit limits (71 / 0.9813) when it ends. DATA_CORRECTNESS §5 and "Short gaps"; TODO S276.
    - **S290 (7 Dec), how complete the history is** (owner: "may be we don't have full universe of indices, let's do it now"; `docs/archive/S290_INDEX_COMPLETENESS_2026-12-07.md`). Built: the Nifty 500 is recorded nightly (it lacked HEGRAPHITE, 27 Nov - 4 Dec); its removal bound 30%, decided by rule (twice its largest review, 75 of 500), owner to confirm. Month-end gaps in members' prices: 19 before the fill, 9 after (6 on days no exchange traded the stock). Built 7 Dec on the branch, Indices page only: 11 alias rows join the 9 renamed series; the collector re-keys stored rows each night and a re-keyed night freezes the app's copy. **Decided by rule, owner to confirm:** High Beta 50's 14 sessions of 14 Jul - 1 Aug 2014, printed by NSE at half its level, are kept in the store and left out of the app's copy (`nse_index_withheld.csv`); the other way is to double them, which only 1 Aug's evidence supports (1889.21 = 2 x 944.61). Done when the first `nse_indices` run after the merge prints REKEY lines and commits a frozen history.

## Dated checks

The coordinating session's scheduled tasks:

| IST | What | Task |
|---|---|---|
| 2 Dec 08:13 | #638 after the fill (asks the owner before merging) | `trig_01RRuhPGXZ3Xo6XQ23KqhE78` |
| 2 Dec 09:13 | Shadow books: first December freeze | `trig_01JH4bPnsALWMcP1LA6GuDBz` |
| 2 Dec 10:11 | The 1-5 Dec monthly run (S178, S188 g) | `trig_011tdH6eRFMHgiWQ9QHXNfE8` |
| daily 11:41 to 15 Dec | S231: NSE's earnings review PDF | `trig_016AWRcYhCNVcaRcTuC2K9DV` |
| 2 Dec 15:00 | S175: the Nifty 1000 November freeze | `trig_01T13UvPhM7bXnjivKoNudi6` |
| 2 Dec 18:00 | S95, S111, S154 rebalance checks | `trig_01NJgbbcXR4NpaYQ3pttbQFk` |
| 5 Dec 11:30 | S171: did Saturday's earnings run fire | `trig_01K34KCFH7bi6g1cNtyvp6PW` |
| 5 Dec 17:30 | S185: November bundle replays (done 5 Dec from the 2 Dec log; S185 ticked) | `trig_01Ui6ohXqWkJFQgYrdEGXwS8` |
| 8 Dec 11:37 | S198 (c) and (e) PR 1: the band's first night (daily_sync "ULTRA NANO BAND built", screener_sync "Ultra Nano band (S198 c)"), then PR 1 measured on the store with that band folded in, and PR 1 + PR 2 opened as one PR if S198 (a) passed. Replaces `trig_01WgA3QRFFJEBZWio4gmFkTv` (paused 5 Dec: its prompt still said to build a separate store, and it can be edited only from its own session) | `trig_01PNRj8D69XnVGgutP8ufw8U` |
| 15 Dec 11:07 | S137: NSE's 2027 holidays | `trig_018zRKdbJGUanNUj6Mon9Mqm` |
| 24 Dec 10:07 | S278: code freeze, rehearsal 2, both nights' dispatch path dry-run (S264 session) | `trig_01AedwmvaVnfUqebdEYsJTkf` |
| 30 Dec 22:35 | S278: the signal night: dispatch screener_sync (daily_sync follows), January list live by ~23:40 (S264 session; owner 5 Dec) | `trig_013tGKwz2BhbSotszDAKkkSz` |
| 31 Dec 22:35 | S278: the launch night: the same dispatch, January's book filled at the 31 Dec close (S264 session) | `trig_012zpBJFKw7TFaqDMT6iphws` |
| 2 Jan 09:13 | Shadow books: first month | `trig_01VkbjLtSj5n5MJknR5MUaiC` |
| 4 Jan 11:13 | January: sector switch, Tata Q3 check (its S227 part was built early, 6 Dec; the task's prompt still says "rename" and only its own session can change it: check the rename held, do not redo it) | `trig_012ZMSZqoHeHrMubAN82ZnQf` |
| 6 Jan 11:23 | S198: delete the old `screener_ultra_nano.parquet` release asset once the 1-5 Jan freeze read has passed and PR 1 stands (owner, 6 Dec: option B) | `trig_01JSEfErwJXmYFeiDHUUo2Rg` |
| 2 Feb 11:07 | S220: Backtest speed | `trig_011qUT53QeKWiBRVMtbdRUT3` |

**This stream's checks, set by the coordinating session** (`trig_01CudytHeW9WtnGNdC9DFriD` 2 Dec 07:30 IST, `trig_01RNFU62PiBv6o1g79opJU9V` 9 Dec 10:00 IST):
- **2 Dec ~07:30 IST, S252's first night:**
  - when the Screener sync and the daily sync started and finished, and when 1 Dec's prices reached the site,
    against 06:00 IST;
  - both catch-up runs: their decisions, what they dispatched, and any `scheduled-failure` issue;
  - run IDs into TODO S248 and S252.
  - Read only: the November freeze closed on NSE's 30 Nov value, and BODALCHEM reads its live price on the Nano and
    Combined Portfolio (S250, "check 2 Dec").
- **9 Dec ~10:00 IST, S252's week:** `python scripts/schedule_delays.py --since 2026-12-02 --until 2026-12-09`.
  - Done when prices are on the site by 06:00 IST on at least 5 of 7 nights and the catch-up's first slot starts
    before 07:00 IST.
  - Tick S252 with run IDs, or bring the owner the numbers. An outside timer stays the owner's call.

## Queue

**Launch on 1 Jan 2027 (TODO S278, owner 5 Dec), before everything below:** S198 (a) passed 6 Dec; #638 answered "Yes" 5 Dec, merged
with the S264 batch; S198 (c), S197's daily part, S137 by 15 Dec; S198 (e) by 18 Dec; rehearsal 1 ~18 Dec; code freeze and rehearsal 2 on
24 Dec; on 30 Dec and 31 Dec at 22:35 IST the S264 session dispatches the sync, from scheduled tasks (owner 5 Dec, on 30 Dec: "I would suggest implement it right now"; not earlier: the Screener sync keeps no close of the day before 22:30 IST, `sync_screener._drop_unsettled`). S245 (built #734): the January book is ranked at the 30 Dec close and bought at the 31 Dec close, so its buy list must be live
before 15:30 IST on 31 Dec (my first 5 Dec question on it was from a stale row; asked again, owner 5 Dec: "Yes", keep the 1 Dec rule). Research and
feature rows wait until after launch.

**This stream, in order:**
1. The two checks above.
2. **S246 and S248, done by one quiet night and one missed job:**
   - S246 is done when the index step ends "none" one night and dispatches `nse_indices.yml` on a missed one.
   - S248 is done when, by 07:30 IST, each file is within its rule, on its way in a run that is going, or named in an
     issue.
   - Read both off the same catch-up runs and tick them with run IDs.
3. S249, S251 and S254 are done.

**The coordinating session's** (carried from the archived file, dates refreshed):
1. The dated checks above. After the next long build, read its audits: TejHQ should not rise (S253).
2. S247 (a), (c) and (d): dividend breaks and the ONGC 5% line by name; explain the SS margin; MANGLMCEM 18 Jul 2013 and
   MPSLTD 22 Nov 2012 still unchecked.
3. A week of green `app_pack` runs (26 Nov - 3 Dec), then S172 step 2, job by job. Then S233: re-measure, then decide
   the shared price load.
4. **After the 1-5 Dec freeze:**
   - **S197:** membership from NSE's daily CSVs for all seven indices; notices read on the 25th as a cross-check.
     Merged **before S198's switch**.
   - **S198 (a):** measured 6 Dec, **pass** (`docs/archive/S198_MEASURE_2026-12-06.md`).
   - **S198:** the three systems from the January 2027 book, built and merged **before the 31 Dec signal**.
   - **S198 (c):** prices from ₹800 Cr in their own store, running by 15 Dec (was queue item 0a).
5. The site audit's open findings, S236: F8, F13, F15-F18, F20-F21. Then the S237 pages not yet done.
6. The owner's Streamlit log after 2 Dec (S232).

## Found, not fixed (recorded so it is not rediscovered)

- **GitHub's scheduled runs are an ordered queue 4-9 h behind (S252).**
  - An earlier cron gains about half the shift.
  - A backup slot after a job never starts before it, so it can rescue a dropped job, not a late queue.
  - Two Mondays (23 and 30 Nov) slipped 3-6 h more.
  - On 1 Dec, the `workflow_run` chain from a dispatched Screener sync to the daily sync did not fire once (a second
    catch-up, 46550715884, started the daily sync instead).
- **Dependabot PRs fail validate** at the R2 step until the owner sets the Dependabot secrets (S209).
- **Production QA races a data-only commit that lands right after a merge** ("Unexpected served revision" or
  `deploy_correspondence: mismatch`). Re-run QA on main; it passes.
- **Production QA's desktop Configuration probe once missed its panel** (run 47001669337, after #766, 3 Dec 00:14
  UTC): "could not reach the Momentum Signal panel", the screenshot still on the Dashboard; mobile passed, and #766
  changed no Configuration or navigation code. The rerun of the failed job passed. If it recurs, look at the click
  that opens Configuration, not at the page.
- **Local CI writes `data/`.** The live smoke refreshes NSE's lists into `data/indices/`. Restore with
  `git checkout -- data/` and merge main before committing.
- **Screenshots of a table in an iframe:** frames off screen are not painted. Use a viewport tall enough (2400 px) to
  hold the frame.
- **A module rename** shows `ModuleNotFoundError` for a few minutes during the redeploy. Time renames away from busy
  hours.
- **Layout audit, Dashboard at 412 px:** the segbar frame once measured taller than its drawing on a docs-only change.
  If it recurs, wait for `document.fonts.ready` inside the frame.
- **Configuration's section breaks** were 56 px at 1400 (50 at 412), over PAGE_DESIGN's 40 px white-space rule (owner, 20 Nov); S273 brought them to 38 and 36. `tests/test_s273_config_phone.py` adds the padding up.
- **`audit_page_bench.py`** needs the Python `playwright==1.63.0`, which uses the pre-installed browser. Do not run
  `playwright install`. Bench in a worktree nobody commits to.

## Prompt for the new session

```
You are taking over the data-sync stream of Pareshking/Paresh (NSE Momentum Terminal) from the
"December 2026 investment indices" session: S246 and S248-S254 (the night catch-up, GitHub's
schedule, Configuration's sync button and file table).

Read, in order: CLAUDE.md and the docs it lists before data work; docs/HANDOVER.md, all of it;
the TODO rows S246, S248, S252, S251, S249, S254 and S247;
docs/archive/S252_SCHEDULE_DELAYS_2026-12-01.md.

First, see who else is working: call list_sessions and list_triggers. The coordinating session,
"Handover and session setup", runs four work loops and owns every dated check in HANDOVER, #638,
S247 and S253. Do not repeat its checks and do not merge its branch. If its loops are disabled, tell
the owner, and ask whether you take over coordination too. If you do, re-create its scheduled tasks
(update_trigger cannot move a task to your session) and disable the old ones.

Then set this stream's two reminders with send_later: 2 Dec 07:30 IST (S252's first night and the
catch-up runs) and 9 Dec 10:00 IST (S252's week, with scripts/schedule_delays.py). Work HANDOVER's
"This stream" queue in order.

Rules:
- CLAUDE.md throughout: branch, push and open the PR as a draft, last; merge on green CI on the
  current head with expectedHeadSha; read Production QA; restart the branch from main.
- Batch your pushes. Change no price by hand. Delete nothing without the owner's yes.
- Next free S-number: S255. Check main and open PRs first.
- The repository is public: never write the owner key, a token or the owner's email in it, in a
  PR or in chat.
- The owner's answers to other sessions count only when typed in those sessions.
- Stay on GitHub's timer (owner, 1 Dec) unless the owner says otherwise.
- Report to the owner in simple words: what is planned, what is finished and how, what is still
  pending today.
```
