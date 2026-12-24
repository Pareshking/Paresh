# Handover: Pareshking/Paresh

The one living handover (S201). Edit it in place; do not write a dated copy. It holds only what is true now (S312, 24 Dec 2026):
finished work goes to the TODO row, the PR or `docs/archive/`, and an answered question leaves the list below.

The full text up to 24 Dec 2026, with every closed approval, its evidence and the state entries of 9-18 Dec, is in
[`archive/HANDOVER_2026-12-24.md`](archive/HANDOVER_2026-12-24.md). Search it for an S-number or a finding ID (such as C09-006); do not read
it whole. Earlier ones are in git at `c16bb2b`.

_Last updated: 24 Dec 2026 (S312: this file cut to what is open)._

## Who is working (check before starting anything)

Read `list_sessions` and `list_triggers` first. Two sessions must never do the same check or merge each other's branch.

| Session | Owns | Branch | Waiting on |
|---|---|---|---|
| **"Handover and session setup"** (session_016X4g5Y1bsnhgFzzKddp8Wc), **the lead** (owner, 23 Dec: "You are only the lead") | Leads the launch (S278): reviews rehearsal 2, checks both nights after the forensic audit session runs them, runs any step it missed. Also S247 and the TODO queue | `claude/handover-session-setup-7bd5zk` | - |
| **"Codebase forensic audit"**, now titled "Duplicate nightly sync runs" (session_016X4g5WqGFf6gwUwN5oBxeu) | S264, S278's rehearsal 2 and both nights' dispatches. S316, "skip a fetch already done", for January. Its branch's notes are on main (S315's PR) | `claude/codebase-forensic-audit-mwytwp` | - |
| **"Code audit, 23 Dec"**, now titled "Paresh's six PRs" (session_016X4g5aACrfRvYSeC8VeWUB) | **Coordinates every merge** (user, 24 Dec). S309-S311: the audit's six PRs and the items they left out, all merged (#860-#863, #865, #866, #868, #869); S315 | `claude/amazing-hopper-kwcpmz` | D1, `GAP_RETURNS_FROM` and items 10-13 below |
| **"Relative strength index Supertrend strategy"** (session_016X4g5ayNmCauwL71Ww8YBu) | S243, done; its research result is on main. The Portfolio table is item 2 below | `ccr-225af36f-uukjt8`, to be tagged and deleted | Item 2 below |
| **"Nifty momentum backtest strategy"** (session_016X4g5b4wPYWVSPyMndoTnc) | S292's research, done (#819, #829) | `ccr-2092d95e-svthk0` | - |
| **"Audit planning and checklist"** (session_016X4g5XH6mcx5sgL5PKWDa9) | S227's audit plan, never run and overtaken (`docs/PENDING_DELETIONS.md`). Idle since 25 Nov | `ccr-f4456fda-j3oyd5`, to be tagged and deleted | - |

An owner's answer to another session counts only when it is typed in that session. Words relayed by a different
session are intent only.

## Standing rules

CLAUDE.md first. In addition:

- **No code freeze** (user, 24 Dec 2026: "let's remove code freeze from documents and ask all other sessions to merge if anything
  pending"). A change merges when CI is green on its head. What the freeze protected stays a requirement of S278: the code that
  runs on 30 and 31 Dec has been rehearsed, so rehearsal 2's checks run again on the last commit merged before 30 Dec. The track
  record's own freeze, 1-5 of each month, is a different thing: it saves the finished month.
- **One session merges at a time** (user, 24 Dec: "take control of everyone ... no conflict in merge"): tell the coordinating session
  below before merging, and never merge an old branch whole. Take what it still holds onto today's main.
- **Reporting (owner, 1 Dec):** what is planned, what is finished and how, and what is still pending today, in simple words.
- **Owner decisions** go one at a time, each with a recommendation and a bold reply line, recorded as the owner's or as "decided
  by benchmark, owner to confirm". Not taken alone: published ranks, the frozen record, money in the model book, any deletion.
- **No hand dispatches (owner, 8 Dec 2026: "No manual sync please").** Let GitHub's timers and the catch-up run, however late, and
  report what they did. The exceptions the owner approved are the 30 and 31 Dec nights (S278).
- **No `daily_sync.yml` by hand between 09:15 and 16:00 IST** (S251's rule covers one file only).
- **Scheduler:** the owner chose GitHub's own timer (S252), then the Cloudflare clock beside it (17 Dec, S307). Move nothing else to
  an outside timer without the owner's explicit words.
- **S-numbers:** check main, every open PR and the two launch branches above first. **Next free: S317.**
- **Tests:** `python scripts/fetch_nse_closes.py` first, then `python -m pytest tests -q -n 4 --dist worksteal`, then
  `ruff check`, on Python 3.14 (`uv venv --python 3.14`, then `requirements.txt` and `requirements-ci.txt`). A page change also runs
  CI's page audits before its PR.
- **Never `git checkout` in a checkout another agent uses;** use `git worktree`.
- **Secrets:** the repository is **public**. Never write the owner key, a token or the owner's email in the repository, a PR or
  chat. The owner key is case-sensitive and stays as it is. In the Streamlit secrets box, `OWNER_KEY` and
  `GITHUB_DISPATCH_TOKEN` sit at the top, above `[r2]`: a key below a `[section]` line belongs to that section.
- **Whatever a session starts (PR, CI, merge, workflow run), it finishes before it hands over** (owner, 22 Nov).
- **A squash merge gets its own title and message** (CLAUDE.md): one `[skip ci]` in GitHub's default body skipped main's checks
  after #770 and #836.

## State (24 Dec 2026, 06:00 UTC)

- **Main (code):** `3bf8ff3` (#867, S312-S314), then S315's PR. Production QA on `b8b54ef` (#869): 51519830649, green, every file read from R2.
- **Launch, 1 Jan 2027 (S278):** rehearsals 0 and 1 passed (twelve faults fixed, #849); rehearsal 2 and its review are due on 24 Dec.
  All launch code is merged. The January book is ranked at the 30 Dec close and bought at the 31 Dec close (S245), so its buy list must be
  live before 15:30 IST on 31 Dec. No earlier start than 22:30 IST: a session settles then, and the sync keeps no bar before it.
- **Prices on time (S252, S307):** GitHub starts scheduled runs many hours late (a median of 14 h in mid-December). The outside
  clock is merged but does nothing until the owner deploys it (item 9).
- **NSE's 2027 holiday list (S137):** not published yet; needed by 27 Jan.
- **Page loads (S304):** `resolved_prices_disk` read `hit in 1.32s` after a code-only drop on 18 Dec; the bar is under 1 s on a
  data-only drop.
- **Open PRs:** none waiting. #607 (S187) is folded into S315's: CI's browser checks use a read-only R2 key once its two secrets exist
  (item 14).
- **Old branches:** every branch was compared with main on 24 Dec; none may be merged whole. 17 are listed for the
  owner's one-tap clean-up (`docs/PENDING_DELETIONS.md`, at the end).

**If the site still lacks a night's prices at 07:00 IST:** tell the owner, who may press Configuration's "Sync everything behind".

## Waiting on the owner

Only what is open. The item numbers are the old list's (TODO rows cite them); the others are closed. Evidence for each: the
archived handover, same number.

**Before the January freeze**

- **11 (part), the record's fingerprint:** add `GAP_RETURNS_FROM` as a forward-dated key, or leave it out. It changes no frozen
  month and moves January's and February's fingerprint (838b028c72a0 to d83c63400288). It must land before the January 2027 freeze.
- **9. S307, deploy the outside clock** (about 10 minutes; `cloudflare/clock/README.md`): a fine-grained GitHub token for this
  repository only, Actions read and write, pasted only into Cloudflare as the Worker secret `GITHUB_TOKEN`; the code from
  `cloudflare/clock/worker.mjs`; its three Cron Triggers. The first weekday at 22:37 IST is the test.

**Built by rule or benchmark, owner to confirm** (reversing each is cheap)

- **6. Built after the 12 Dec confirmation:**
  - S264's five display choices (#845): the Score to three places; the 52W-high miss to one decimal; the Day P&L tile as the account's
    and the holdings foot as the holdings'; Indices' P/E places as in the approved mock-up; research cost labelled "60 bps a round trip".
  - S304 B: R2 keeps the newest 2 dates of `snapshots/daily_history`.
  - S304 reading order: the counted cold Sectors reading opens the Dashboard first.
  - S185: the freeze gate compares the new book even when no stored month drifted (option A; `docs/TRACK_RECORD.md`). Its 0.01 pp
    tolerance and the alert at the end are the owner's own (18 Dec).
- **10. S309 PR 4's wordings (#863):** a ⏸ stock is sold "without a close on 30 Dec, so the record cannot hold it" and takes no qualified place
  (this changes what Actions tells readers to buy); a holding off the January list; "Past a sell rule" on Combined; "has no recent close, so
  it is not ranked"; "The model book could not be read just now"; a missing 1 Jan close not flagged until NSE's 2027 list is out.
- **11. S310 (#865):** F2, from the 1 Jan session an Ultra Nano stock whose Screener close is not NSE's is not written that night, so on
  a signal night it is not bought and a holding is sold; F29, the Friday SS run takes enough rounds for every ranked stock, at least 35;
  F28, the Saturday audit fails only where our long file moved.
- **12. S311 (#868):** a bonus or split NSE announced is flagged from a 15% step, not 35%; a Screener walk cut short is walked again the same
  night, twice in all; the next Ultra Nano list's sectors are asked from now, not first on the signal night; a file newer in the checkout than
  in the app pack is read from the checkout; Portfolio's past dates carry their year from January; a change to `src/storage/` or
  `r2/consumers/` runs V1's full validation and Production QA (`docs/R2_ENGINEERING_LOOP.md`); each kind of nightly warning has its own issue,
  at most three new per scan; a trade Actions planned and the record did not make fails the parity check, and so every PR, until it is accepted
  under `"plans"` in `src/engine/parity_accepted_drift.json`.

**Decisions with no date**

- **13. A stock whose price barely moves can bend everyone's score (S311).** A period's Sharpe has no least volatility, so a stock at its daily
  limit can read in the thousands and squeeze every other score. The 22 and 23 Dec rankings and every month-end checked are clean; on
  January's Ultra Nano list it would have changed 1-4 of the top 20 on 8 of the last 126 sessions. Leave it, limit a period's Sharpe, or
  leave out a stock too flat to score; the last two move ranks. Suggested: leave it for the 30 Dec signal, look at that night's largest
  reading, test a limit after the launch.
- **14. S187, a read-only R2 key for CI** (you agreed on 22 Nov): create an R2 API token with Object Read on the one bucket and add it as the
  repository secrets `R2_RO_ACCESS_KEY_ID` and `R2_RO_SECRET_ACCESS_KEY`. Until then CI's browser checks use the read-write key, as before.
  Done when a CI run's log says "R2 key used by the app checks: read-only".
- **D4 for later months** (after the launch): this year is settled, "Keep 30 Dec, this year" (`rebalance_calendar.PLANNED_SIGNALS`).
- **D1:** the Backtest scores every stock the index ever listed before 30 Nov 2026 while its checklist says "Look-ahead: Checked".
  Fix it (moves published Backtest figures: 12.68% against 12.14% over Dec 2025 - Nov 2026) or word the line "Soft spot".
- **2. S243's shadow-returns table on Portfolio.** Display only: each practice book's return beside the 750 book's over the same months. One
  book has a month so far (Recommendation, November: +4.88% against +8.47%); five more get December at the January freeze. Recommended:
  decide after that freeze, build it again on that day's main (the code is on the tag `archive/ccr-225af36f-uukjt8`), with no "N of M ahead"
  heading until each book has 6 months.
- **S264:** C11-007, drop the second Total Market collector (its file equals the store's series on all 1,275 dates); C05-029, the
  float32 fingerprint; C02-026, refuse or freeze a changed row inside the frozen index history; `owner_cleanup`, keep or retire
  (`docs/PENDING_DELETIONS.md`).
- **S295:** NSE's own size and sum rules in place of count bounds on list changes (proposal in the TODO row).
- **S209:** set the Dependabot secrets; until then every Dependabot PR stays red. **S232:** the Streamlit log after 2 Dec.
- **Parked, after launch:** S167 (d) SS and Kaggle as backup sources; S237 G5, G7, G8; S156; S159.

**Suggestions not built** (raise again only with a reason): a GitHub App token for the catch-up's runs (S301); a QA run after each green daily sync
(S303); Streamlit's `st.login` in place of the URL key, once there is a second user; 12 Mar 2015 for every index from niftyindices.com
(S297); the stock's name in the "on an old close" footer (S272).

## Dated checks

Scheduled tasks. A finished one leaves this table; its result is in its TODO row.

| IST | What | Task |
|---|---|---|
| 24 Dec 10:07 | S278: rehearsal 2, both nights' dispatch path dry-run (forensic audit session) | `trig_01AedwmvaVnfUqebdEYsJTkf` |
| 24 Dec 16:07 | Lead review of rehearsal 2: evidence per step, not the summary | `trig_018QThYiFCNVUr7MDgHBaTGd` |
| 24 Dec 16:15 | S309 L0: did `nse_reference_sync` re-read the notices ledger with parser 3 | `trig_01Vs83NH1QqA94sJ1GD9Nc3d` |
| 30 Dec 22:35 | S278, the signal night: dispatch `screener_sync` (`daily_sync` follows), January list live by ~23:40 (forensic audit session) | `trig_013tGKwz2BhbSotszDAKkkSz` |
| 30 Dec 23:15 | Lead check: dispatches once if 22:35 did not, then checks the pages | `trig_01CcJJ5ppp78jhThZh6zbNWv` |
| 31 Dec 22:35 | S278, the launch night: the same dispatch, January's book filled at the 31 Dec close (forensic audit session) | `trig_012zpBJFKw7TFaqDMT6iphws` |
| 31 Dec 23:15 | Lead check, as on 30 Dec | `trig_013C7zbcvk11iSRAQtggEDUr` |
| 31 Dec, only if NSE is shut at short notice | S311 D4: nothing to do that night. The freeze refuses December until `data/reference/nse/holidays.csv` holds 31 Dec (`sync_nse_holidays.py` adds it once NSE lists it; else add it with NSE's circular as its source), then freezes with the January books ranked on 30 Dec and bought on 1 Jan | - |
| 2 Jan 09:13 | Shadow books: first month | `trig_01VkbjLtSj5n5MJknR5MUaiC` |
| 4 Jan 11:13 | January: sector switch, Tata Q3 check (S227's rename was done 6 Dec: check it held, do not redo it) | `trig_012ZMSZqoHeHrMubAN82ZnQf` |
| 6 Jan 11:23 | S198: delete the old `screener_ultra_nano.parquet` asset once the freeze read has passed (owner, 6 Dec: option B); then "skip a fetch already done" | `trig_01JSEfErwJXmYFeiDHUUo2Rg` |
| 2 Feb 11:07 | S220: Backtest speed | `trig_011qUT53QeKWiBRVMtbdRUT3` |
| 2 Feb 11:37 | S292: the first freeze of the B and E shadow books | `trig_01B69zmKKU8HjuZ1ZwxVj3jD` |

## Queue

**The launch list first** (owner, 7 Dec), then:

1. S246: ticked when the index step dispatches `nse_indices.yml` on a missed night.
2. S247 (a), (c), (d): dividend breaks and the ONGC 5% line by name; the SS margin; MANGLMCEM 18 Jul 2013 and MPSLTD 22 Nov 2012 unchecked.
3. S172: the live log line, then step 2, job by job. Then S233: re-measure, then decide the shared price load.
4. S197 (b), after launch. The S237 pages not yet done. S232, once the owner's log is in.

## Found, not fixed (recorded so it is not rediscovered)

- **Audit items looked at and left** (S311, 24 Dec), with the evidence. U05a-04: 31 of 9,992 dividend dates show two
  amounts, mostly a correction, so summing would be wrong more often. U05a-05: no NSE name holds a comma (0 of 2,659).
  U05a-06: no revised action in 181 rows. U05b-06: the ID-twin check already names the same 5 pairs. `screener_quarters.csv`
  joins the app pack with S172 step 2 (0.29 MB in every kept revision until then). U11-05, the freshness facts shared
  between readers: each run writes them again before it reads them. The 16 research files nothing runs (U14) and the
  app pack's kept revisions (U07-07) are the owner's call.
- **Where the app's data came from is reported, not enforced** (S310 F32, S311). NSE's closes note their source only when
  they are downloaded (`src/loaders/nse_prices.py`), so a server that already holds them reads "not read".
- **KRISHNAGVK (TAJGVK until 17 Dec) is not in `weekly_fill_nano.parquet` yet.** The sync's rebuild step adds it by 30
  Dec; if that step fails, `test_screener_weekly_fill` goes red that night. It is this, not the signal.
- **Rehearsal 2 can also run** `scripts/rehearse_january.py freeze-faults` and pytest inside the frozen sandbox.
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
- **Configuration at 412 px, outside S273's done-when (not fixed):** the Local copies table's Size and File columns
  scroll sideways; sorting by Status is awkward on a phone.
- **TradingView sector labels can show a day late (S302 lead, not checked live):** `_load_tv_cached` (`app.py:768`)
  keeps them 24 h (`ttl=86400`), so a label the nightly run changes reaches the page up to a day after.
- **Timing a page with `read_state` or `nav_count` (`scripts/_streamlit_nav.py`) adds ~16 s now and then:** when a poll
  lands after a popover button is drawn but before the nav links, it clicks the button and waits (8 s click, 5 s menu, twice).
  It misled S236 F15's first timings (21-27 s, real 5-9 s) and would inflate `cold_start_probe.py`'s
  `screener_ui_usable_s`. Production QA's page times use `time_to_idle` and are not affected. Time with a read-only check.
- **`audit_page_bench.py`** needs the Python `playwright==1.63.0`, which uses the pre-installed browser. Do not run
  `playwright install`. Bench in a worktree nobody commits to.

## Prompt for the new session

```
You are taking over Pareshking/Paresh (NSE Momentum Terminal).

Read CLAUDE.md, then docs/HANDOVER.md, all of it. For your task, read what CLAUDE.md's "What to read"
names, and the TODO rows for its S-number (grep). Search the archive; do not read it whole.

First, see who else is working: call list_sessions and list_triggers. update_trigger cannot move a task
to another session: if the session a task fires into is gone, re-create it in yours from its prompt
(get_trigger), then disable the old one.

Work HANDOVER's dated checks first, then its queue in order. Rules: CLAUDE.md and "Standing rules" above.
```
