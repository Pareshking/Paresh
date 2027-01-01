# Handover: Pareshking/Paresh

The one living handover (S201). Edit it in place; do not write a dated copy. It holds only what is true now (S312, 24 Dec 2026):
finished work goes to the TODO row, the PR or `docs/archive/`, and an answered question leaves the list below.

The full text up to 24 Dec 2026, with every closed approval, its evidence and the state entries of 9-18 Dec, is in
[`archive/HANDOVER_2026-12-24.md`](archive/HANDOVER_2026-12-24.md). Search it for an S-number or a finding ID (such as C09-006); do not read
it whole. Earlier ones are in git at `c16bb2b`.

_Last updated: 1 Jan 2027, 08:15 IST. **A new session starts at "Start here"**; the state further down is of 25 Dec._

**Everything pending, in one list:** [`PENDING_ALL.md`](PENDING_ALL.md) (temporary; user, 24 Dec 2026). It gathers every open TODO row, audit lead,
issue and scheduled check. Strike a line there when it closes.

**By date and status:** a private Claude Doc, "Paresh task tracker", kept by the coordinating session (user, 28 Dec 2026: "i am worried that
we may miss many"). Tell that session when an item opens, closes or moves. It checks the list against every session, branch, issue and scheduled task each Monday.

## Start here (1 Jan 2027, 08:15 IST)

For a session that takes over from "Paresh's six PRs" (user, 31 Dec: "if this chat window had a problem and I start new one it should not start everything from 0").

1. **Everything is on `claude/amazing-hopper-kwcpmz`** (no pull request yet, on purpose). Twelve new pages are built on real figures behind `NEW_LOOK`, which is off (S388). Read
   [`archive/S388_BUILD/README.md`](archive/S388_BUILD/README.md): what stands, how it was checked, "Next round" = the work left. Backtest alone is a patch there
   (`zcat` it into `git apply` on this branch; tried on 1 Jan) and needs `claude/vibrant-shannon-i0iq0d`.
2. **Rules:** [`PAGE_MOVES.md`](PAGE_MOVES.md), "The build". All twelve go live on one day, aim Saturday 9 January 11:50 IST, on the user's go only. **List closed on 1 Jan** (user: "we have enough things", live early once all is tested): before the go only S356, S366, S378, S393, S398 (with S363, S364), S400-S402; a new idea gets a number and waits. **Earlier (user, 1 Jan: lock December "as a one time task", tested "with Monday's price"):** December locked by hand once on 1 Jan, 23:50 IST, when that day's closes are in; full read then, not on the 5th; clean: merges from 2 Jan, switch off, **without parts 3, 4 and 6 of `vibrant-shannon`** (user, 1 Jan, 10:20: the price file later with the live ranks, after old and new figures; it would stop the nightly build, #914): the new Backtest page on today's two price files; the user alone sees them 3 Jan; Monday's night read; aim Tuesday 5 January, else the 9th. Nothing merges before the 3 January 10:05
   check; ranks, prices, record, engine and data jobs wait for the read of 5 January.
3. **The launch of 1 January is complete** (31 Dec, 23:57 IST: prices and January's books live, all 48 trades equal NSE's closes, Production QA 53016320666 green; three separate checks). December's freeze: first try in the night of 1 to 2 January.
   **Order of work now:** the "Next round" list; S351's corrections ready for 7 January; memory of two pages beside an own test; the live site's own speed with the switch on "owner" before the 8 January table.
4. **The checks fire into the old session.** `list_triggers` shows them, "Dated checks" below says what each is for: re-create each in the new session (`get_trigger` gives its text), then switch the old one off.
   **All helpers of the night are merged, S372's too. One works since 07:40 IST:** S401 (eleven pages looked at, branch `s388-eyes`); from 09:42 two more: S398 with S363 and S364; S400 with S356 and S378. If they are gone, start them again from their TODO rows. S351's corrections with S379: [patch and report](archive/S351_BUILD/README.md).
   **Read once, kept on R2:** `fundamentals/screener_companies`; `events/nse_announcements` (S397, 1.67 million since 2006); on their way from GitHub: `fundamentals/nse_result_files` (S398, run 53065940162; its last step fails, so put it there with `.github/keep_once.start`), then S400's ownership files.
   **S359's pages are read** (1 Jan, 01:36 IST, run 53021182699: 1,538 of 1,538 companies, none refused) and stay in R2 (`fundamentals/screener_company_pages`; `scripts/screener_pages_keep.py unpack` gives them back): nobody asks the site for them again before the next results.
5. **Only on the old machine:** test copies of the prices (rebuilt by letting the app download them once into an empty `UMIYA_DATA_DIR`), pictures, and the studio's working files. The drawings,
   reports and [small tools](archive/S388_BUILD/tools) are in the repository (`SCRATCH` in a tool = your own scratch folder).
6. **How the user works:** plain words, weak points first, at most four helpers, nothing new from 92% of a five-hour limit, all saved at 95%. Every removal from a page is theirs to decide.

## Who is working (check before starting anything)

Read `list_sessions` and `list_triggers` first. Two sessions must never do the same check or merge each other's branch.

| Session | Owns | Branch | Waiting on |
|---|---|---|---|
| **"Handover and session setup"** (session_016X4g5Y1bsnhgFzzKddp8Wc), **the lead** (owner, 23 Dec: "You are only the lead") | Leads the launch (S278): reviews rehearsal 2, checks both nights after the forensic audit session runs them, runs any step it missed. Also S247 and the TODO queue | `claude/handover-session-setup-7bd5zk` | - |
| **"Codebase forensic audit"**, now titled "Duplicate nightly sync runs" (session_016X4g5WqGFf6gwUwN5oBxeu) | S264, S278's rehearsal 2 and both nights' dispatches. S316, "skip a fetch already done", for January. Its branch's notes are on main (S315's PR) | `claude/codebase-forensic-audit-mwytwp` | - |
| **"Code audit, 23 Dec"**, now titled "Paresh's six PRs" (session_016X4g5aACrfRvYSeC8VeWUB) | **Coordinates every merge** (user, 24 Dec). S309-S311, S315, S317, S329: the audit, its fixes, the later selling rule and "Best mix", done | `claude/amazing-hopper-kwcpmz` | Items 10-13 below |
| **A session on the owner's other Claude account** ("account B"; user, 1 Jan 2027) | Asked on 1 Jan: what could stop that night's lock of December, reading only | its own new one | Talk: [issue #914](https://github.com/Pareshking/Paresh/issues/914), read hourly; information, not approval |

An owner's answer to another session counts only when it is typed in that session. Words relayed by a different
session are intent only.

## Standing rules

CLAUDE.md first. In addition:

- **The freeze starts on 31 Dec** (user, 25 Dec 2026: "I think we are going for freeze from 31 Dec so be it 31 Dec"). Until then a change
  merges when CI is green on its head, and stays small. The code that runs on 30 and 31 Dec has been rehearsed (S278): whatever merges
  after r11 (4055b95, #899) is named to the forensic audit session, which runs its checks again on it. The track record's own freeze, 1-5 of each month,
  is a different thing: it saves the finished month.
  **From 3 January, if December is saved by then, new page files may merge with their switch off** (user, 31 Dec; S388, [the rules](PAGE_MOVES.md)); everything else waits for the read of 5 January.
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
- **S-numbers:** check main, every open PR and the two launch branches above first. Next free: `docs/TODO.md`, top.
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

## State (25 Dec 2026)

- **Main:** the January batch (#888, `65d76b88`), the later selling rule (#890, `dd638fe8`) and a live-site fix (#892, `0560d65d`), all on 25 Dec, Production
  QA 51722169007 green; then the clean-up of the same day (S295's DHOOTTRANS case; the Backtest opens on the live rule).
  **The site was down for about 25 minutes that morning** (09:14 to 09:39 IST) after #890: Streamlit kept the old `app.py` in memory because a tab was open.
  `code_reload.main_script_is_old` now restarts such a run. A rehearsal that starts the app afresh cannot see this kind of fault.
- **Launch, 1 Jan 2027 (S278):** rehearsals 0, 1 (twelve faults fixed, #849) and 2 passed; 2 ran on 24 Dec on 3b56d96, 111dc6a and 8cb81c3, with the
  same books and bundles (D1 moves only the Backtest's figures). On 8cb81c3 its 2 Jan glossary check failed on S243's breadth note ("200-day
  average"; "200D SMA" from the PR after #879). The full set passed in both Total Market cases on 47ae4439 (r7, 24 Dec), and on dd638fe and 0560d65 (r8, 25 Dec) but for a harness fault and five tests that fail on main from 30 Dec IST: #893 fixed both, and the full set passed on its merge commit 7f435b1 in both cases (r9, 25 Dec), and on #899's 4055b95 (r11, 26 Dec); on 29 Dec only what the newer data can change is re-run. The January book
  is ranked at the 30 Dec close and bought at the 31 Dec close (S245), so its buy list must be live before 15:30 IST on 31 Dec. No earlier start
  than 22:30 IST: a session settles then, and the sync keeps no bar before it.
- **Prices on time (S252, S307):** GitHub starts scheduled runs many hours late (a median of 14 h in mid-December). The outside
  clock worked on its first night: called 22:37 IST on 24 Dec, prices live 23:45.
- **NSE's 2027 holiday list (S137):** in the file since 24 Dec, from NSE's circular NSE/CMTR/78111; NSE's API still returns 2026 alone.
- **Page loads (S304):** seven pages read over budget two minutes after #892, while this session had three more tabs loading. Read alone the same day: Guide 0.4 s
  of server time, Watchlist 0.9, Actions 1.8, Dashboard 2.2; the same speed as 24 Dec's code side by side. Read the page times of a run nothing else was loading.

**If the site still lacks a night's prices at 07:00 IST:** tell the owner, who may press Configuration's "Sync everything behind".

## Waiting on the owner

Only what is open. The item numbers are the old list's (TODO rows cite them); the others are closed. Evidence for each: the
archived handover, same number.

**Before the January freeze:** nothing.

**Built by rule or benchmark, owner to confirm** (reversing each is cheap)

- **6. Built after the 12 Dec confirmation:**
  - S264's five display choices (#845): the Score to three places; the 52W-high miss to one decimal; the Day P&L tile as the account's
    and the holdings foot as the holdings'; Indices' P/E places as in the approved mock-up; research cost labelled "60 bps a round trip".
  - S304 B: R2 keeps the newest 2 dates of `snapshots/daily_history`.
  - S304 reading order: the counted cold Sectors reading opens the Dashboard first.
  - S185: the freeze gate compares the new book even when no stored month drifted (option A; `docs/TRACK_RECORD.md`). Its 0.01 pp
    tolerance and the alert at the end are the owner's own (18 Dec).
- **10. S309 PR 4's wordings (#863).** Answered for the 30 Dec buy list: a stock with no close that day (⏸) is not bought, and is sold if held
  (user, 24 Dec: "yes, keep this rule for the 30 December buy list"). Still to confirm: a holding off the January list; "Past a sell rule" on Combined; "has no recent close, so
  it is not ranked"; "The model book could not be read just now".
- **11. S310 (#865):** F2, from the 1 Jan session an Ultra Nano stock whose Screener close is not NSE's is not written that night, so on
  a signal night it is not bought and a holding is sold (answered 24 Dec: NSE's close is to be used instead, built in S324); F29, the Friday SS run takes enough rounds for every ranked stock, at least 35;
  F28, the Saturday audit fails only where our long file moved.
- **12. S311 (#868):** a bonus or split NSE announced is flagged from a 15% step, not 35% (checked for the owner on BOSCHLTD, 24 Dec: no false flag); a Screener walk cut short is walked again the same
  night, twice in all; the next Ultra Nano list's sectors are asked from now, not first on the signal night; a file newer in the checkout than
  in the app pack is read from the checkout; Portfolio's past dates carry their year from January; a change to `src/storage/` or
  `r2/consumers/` runs V1's full validation and Production QA (`docs/R2_ENGINEERING_LOOP.md`); each kind of nightly warning has its own issue,
  at most three new per scan; a trade Actions planned and the record did not make fails the parity check, and so every PR, until it is accepted
  under `"plans"` in `src/engine/parity_accepted_drift.json`.

**Decisions with no date**

- **14. The live selling rule (S317, S329): decided, live from the January 2027 book.** Sold below the 200-day average or past rank 90 (to December 50-day, rank 40), all three systems; owner,
  25 Dec: "yes, approve both, rehearse January by 29 December". Rehearsed 25 Dec from 30 Dec to 1 Feb on made-up prices. Every figure: [BACKTEST_RECORD](BACKTEST_RECORD.md) §4-5; it is a judgement, not proven.
  Open: the Nifty 1000 and Ultra Nano have no dated history to test it on. The Backtest page opens on it since 25 Dec; its cost, tax and review-day tests return with the Sunday 27 Dec run. To take it back: `rehearse_january.py off --change s329` runs January without it.
- **D4 for later months** (after the launch): this year is settled, "Keep 30 Dec, this year" (`rebalance_calendar.PLANNED_SIGNALS`).
- **S264:** C05-029, the float32 fingerprint; `owner_cleanup`, keep or retire (`docs/PENDING_DELETIONS.md`). **Approved, built and merged with the January batch, 25 Dec:** C02-026, refuse a changed row inside the frozen index history; S295's size and sum
  rules. C11-007 is closed: the owner keeps the second Total Market collector ("keep it", 24 Dec).
- **S331, after the freeze read of 5 Jan (approved by the user, 26 and 27 Dec):** the live-price half stays on `claude/vibrant-shannon-i0iq0d`: 60 missed actions, the demerger and payout rules of the ranking, all-time highs from 1997 ([old and new figures](archive/S331_CORRECTIONS_OLD_NEW_2026-12-27.md)). The index with dividends waits there too: its nightly step is in that half. The Backtest's years before 2010 and the share counts went first, in a pull request of their own (27 Dec: "Let's go live today").
  The new audit limits go in the same PR; SS and source B need a run the user approves by name.
- **Parked, after launch:** S167 (d) SS and Kaggle as backup sources; S156; S159.

**Suggestions not built** (raise again only with a reason): a GitHub App token for the catch-up's runs (S301); a QA run after each green daily sync
(S303); Streamlit's `st.login` in place of the URL key, once there is a second user; 12 Mar 2015 for every index from niftyindices.com
(S297); the stock's name in the "on an old close" footer (S272).

## Dated checks

Scheduled tasks, in date order; compared on 25 Dec with every dated row of TODO and PENDING_ALL (user: "Save all the required schedule checks for
different dates so we don't miss anything"). A finished one leaves this table; its result is in its TODO row. "audit", "forensic" and "lead" are the
sessions that hold them: **archiving a session loses its tasks**, and this table is then the only list. Morning checks are read-only.

| IST | What | Task |
|---|---|---|
| 31 Dec, only if NSE is shut at short notice | S311 D4: nothing to do that night. The freeze refuses December until `data/reference/nse/holidays.csv` holds 31 Dec (`sync_nse_holidays.py` adds it once NSE lists it; else add it with NSE's circular as its source), then freezes with the January books ranked on 30 Dec and bought on 1 Jan | - |
| **Every hour at :45, day and night**, until the day after all twelve new pages are live | The launch and the freeze first, then S388 and S389; a dated check that did not come is done (user, 31 Dec: "a different dates trigger already set for 24x7 so we don't miss anything") (audit) | `trig_01KwVkAHVHgXaknL3evDvkPJ` |
| **1 Jan, 00:15 to 12:15, every hour at :15** (with the :45 visit: each half hour) | S393, S392, the "Next round", S389; the last visit deletes the task (user, 31 Dec: "a half hourly schedule for next 12 hours to finish everything") (audit) | `trig_01PyJDn2cbXV1GzcjAjG1gtt` |
| 31 Dec 22:35 | S278, the launch night: the same dispatch, January's book filled at the 31 Dec close. RATNAVEER (Ultra Nano, 5.9%) was locked at its lower limit on 22, 23 and 24 Dec, 42% down, on real sessions: if it is on the sell list the record sells it at the close as always, though a reader might find no buyer. Not a price fault (forensic audit session) | `trig_012zpBJFKw7TFaqDMT6iphws` |
| 31 Dec 23:15 | Lead check, as on 30 Dec | `trig_013C7zbcvk11iSRAQtggEDUr` |
| 1 Jan 08:20 | The live site on launch morning: the three systems, Combined gone, Best mix started, disclaimer, no error text (audit) | `trig_014mq4DjytdpZcAVxZ6V9boq` |
| 2 Jan 08:20 | The first January night: S330 (did NSE's list move the 750's book), S324's first NSE closes, year labels, S319 (audit) | `trig_0178UGc48AGAG2oTHLhps9rt` |
| 2 Jan 20:10 | S399: did the Saturday job fill the 254 companies without quarterly results? Nothing by hand | `trig_01Gdc9VUpKKiRMSRmJbCqMiM` |
| 3 Jan 09:43 | Practice books: December, the first month of the five that began with it. Not 2 Jan: December's first scheduled freeze run started at 20:50 IST on the 2nd (lead) | `trig_01VkbjLtSj5n5MJknR5MUaiC` |
| 3 Jan 10:05 | S388: is December saved in every record? If clean, new pages may merge behind the switch, one at a time (audit) | `trig_015gEfgyhTaSeYo55SeCk7QB` |
| 4 Jan 09:20 | PENDING_ALL D2-D5: recovery audit, filled holes, `momentum_health`, history import (audit) | `trig_01ASXyNmJSV6e4R1qtKFDhfH` |
| 4 Jan 11:13 | January: the sector switch; S227's rename (done 6 Dec) held through the new list (lead) | `trig_012ZMSZqoHeHrMubAN82ZnQf` |
| **Every Monday, 10:41**, from 4 Jan | S348: the task tracker against every session, branch, issue and scheduled task, and every TODO number in it by program (30 Dec: 27 of them were not); late or unlisted items to the user (audit) | `trig_011jYyYtxyS2kCcoqv4MoK2C` |
| **5th of every month, 18:47** | Last month frozen in every live and practice record; the monthly jobs; the next signal's morning check set. January: the whole 1-5 Jan freeze read (D1). February: the first month on the new selling rule, and the Budget's tax rates against `after_tax.py`. October: the 29 Oct 2027 fill is a Muhurat-only session, the user decides. December: NSE's 2028 holidays (audit) | `trig_01Az1WEjrQajDAYheJ7hPred` |
| 6 Jan 11:23 | S198: delete the old `screener_ultra_nano.parquet` asset once the freeze read has passed (owner, 6 Dec: option B); then "skip a fetch already done" | `trig_01JSEfErwJXmYFeiDHUUo2Rg` |
| 7 Jan 09:40 | Work that waited for the freeze: S332 (built; the job goes in with this batch, first run the Sunday after), S209, S319, E6, S188 (h), J6; the seven small choices were answered on 28 Dec (PENDING_ALL, A) (audit) | `trig_01K4cjT1s2XzFYRnn5rkdTcc` |
| 7 Jan 10:05 | S351: the twenty-one corrections (S380 is the last) on today's site, built ([patch](archive/S351_BUILD/README.md); rows 22 and 23 only with the user's yes), in the first small fixes after the freeze read. Then S369 (16 faults, items 3 and 8 ask the user), S367, S368, S362, S364, S372 to S374 with the new pages; S375's figures to the user (audit) | `trig_01XiCuKq7E6G8Ez3Bo5S5Yop` |
| 8 Jan 10:13 | S252, S307: how often prices were on time on the outside clock (lead) | `trig_014x5LSTpF3jndKvsR5QccGm` |
| 6 Jan 09:10 | S388, S389, after the read of 5 January: the Backtest branch's parts 1 to 5 (its `S342_MERGE_PLAN_2026-12-28.md`; the single price file for Backtest has the user's yes of 31 Dec; part 6, live ranking and record, needs its own after the figures) and the data the new pages lack. The user's hand: the BSE table's key and one setting (audit) | `trig_01RiwPKFLfoUHdFCP6Av1Eyq` |
| 8 Jan 17:40 | S388: twelve pages, one table, ready or not; the user's go is asked only if every row is yes (audit) | `trig_01HgawPXLJW8R9PfuXqL3zRg` |
| 6 Jan 10:40 | S359: the reader, the store and the checked figures merged, only if the 5 January read was clean; no page is asked for, all were read on 1 January (audit) | `trig_014Ezr1pAJf8B6xzaZMQFFDr` |
| 9 Jan 11:50 | S388: all twelve new pages go live, only with the user's go; an aim, not a deadline (user, 31 Dec: "after correcting everything we will ship"). After the Saturday job of ~09:53; no company page is asked for (S359, read on 1 January). Then a date for S394. Looks on 10 and 11 January are set that day (audit) | `trig_015Kr4cStv676fMvY2SexBbZ` |
| 9 Jan 15:20 | S326: all ~1,557 stocks at one a second from GitHub, by re-running #886's job (user, 26 Dec: "schedule both full tests"); moved from 2 Jan on 31 Dec, after the launch week; it asks for nothing after 15 Jan or within three hours of another Screener job (audit) | `trig_01SFeysbTvgwQZhjV5sEMbLS` |
| 10 Jan 12:20 | S326: the second full test, as on 9 Jan; both passed, the nightly pace changes after the freeze, watched for five nights (audit) | `trig_01SFvwhh9G3sq3VeYnebAV7c` |
| 11 Jan 09:40 | S330: build it, with the user's yes before the merge (audit) | `trig_01Bi4EbbrLjn7u1V1bzEiqVt` |
| 15 Jan 10:20 | GitHub minutes, 1-14 January, against the estimate in PENDING_ALL F10 (audit) | `trig_015gj8JofxhqoxVY4vCgtRsX` |
| 21 Jan 09:40 | Ready for the 28 Jan signal, the first with no start by hand (audit) | `trig_013HdUn1B1LWDPQz8ECMUcrz` |
| 25 Jan 09:20 | A26: "Volume spike" after the monthly re-read (audit) | `trig_01FMtB6LY8t2Bef7a28vUeAW` |
| 29 Jan 08:20 | February's list live before the 15:30 fill (audit) | `trig_01H8iC29hFTCvQgawEehFZkb` |
| 30 Jan 09:20 | February's book bought; the month-end breadth reading (G1) (audit) | `trig_01KXQbdPYPpXMjUDcoHEj4nB` |
| 1 Feb 10:40 | All of January's GitHub minutes against the estimate (user, 26 Dec: "compare it with real January usage") (audit) | `trig_01Rfcv9WpABK5Pc1dGRBWzPv` |
| 2 Feb 11:07 | S220: Backtest speed | `trig_011qUT53QeKWiBRVMtbdRUT3` |
| 2 Feb 11:37 | S292: the first freeze of the B and E shadow books (may not have run by then: the check of the 5th reads it too) | `trig_01B69zmKKU8HjuZ1ZwxVj3jD` |
| 8 Feb 10:10 | S171: a one-off in TMPV's or TMCV's Dec 2025 quarter? (audit) | `trig_01ByFrgYJqAmcRP3XivXSq9J` |
| 19 Feb 10:10 | S212: the bundle of deleted branches ends on 25 Feb; the 26 Feb morning check is set (audit) | `trig_018hVyxRayJ1DgbxHrwfJ9jp` |
| 22 Mar 10:10 | The 30 Mar signal: NSE's half-yearly change, S330, the first reset to 5% (S111), S196 (audit) | `trig_01FyiDLznhD9XSjiXjJ23rAr` |
| October 2027, April 2028 | S370: the test's own trades on the stock page and a year's risk on Portfolio; then the first whole tax year. No task yet: the check of the 5th sets it (audit) | - |
| 7 Dec 2027 10:10 | S144, S160: the practice books after twelve months (audit) | `trig_01WfPgpWTgZwa94giS5uq76E` |

## Queue

**The launch list first** (owner, 7 Dec), then:

1. S246: ticked when the index step dispatches `nse_indices.yml` on a missed night.
2. S247 (a), (c), (d): dividend breaks and the ONGC 5% line by name; the SS margin; MANGLMCEM 18 Jul 2013 and MPSLTD 22 Nov 2012 unchecked.
3. S172: the live log line, then step 2, job by job. Then S233: re-measure, then decide the shared price load.
4. S197 (b), after launch. The S237 pages not yet done.

## Found, not fixed (recorded so it is not rediscovered)

- **Audit items looked at and left** (S311, 24 Dec), with the evidence. U05a-04: 31 of 9,992 dividend dates show two
  amounts, mostly a correction, so summing would be wrong more often. U05a-05: no NSE name holds a comma (0 of 2,659).
  U05a-06: no revised action in 181 rows. U05b-06: the ID-twin check already names the same 5 pairs. `screener_quarters.csv`
  joins the app pack with S172 step 2 (0.29 MB in every kept revision until then). U11-05, the freshness facts shared
  between readers: each run writes them again before it reads them. The 16 research files nothing runs (U14) and the
  app pack's kept revisions (U07-07) are the owner's call (`docs/PENDING_DELETIONS.md`). P2, the Backtest's speed: measured, nothing worth
  changing before S220 (2 Feb).
- **Where the app's data came from is reported, not enforced** (S310 F32, S311). NSE's closes note their source only when
  they are downloaded (`src/loaders/nse_prices.py`), so a server that already holds them reads "not read".
- **KRISHNAGVK (TAJGVK until 17 Dec) is not in `weekly_fill_nano.parquet` yet.** The sync's rebuild step adds it by 30
  Dec; if that step fails, `test_screener_weekly_fill` goes red that night. It is this, not the signal.
- **GitHub's scheduled runs are an ordered queue 4-9 h behind (S252).**
  - An earlier cron gains about half the shift.
  - A backup slot after a job never starts before it, so it can rescue a dropped job, not a late queue.
  - Two Mondays (23 and 30 Nov) slipped 3-6 h more.
  - On 1 Dec, the `workflow_run` chain from a dispatched Screener sync to the daily sync did not fire once (a second
    catch-up, 46550715884, started the daily sync instead).
- **Dependabot's #883 stays open and unmerged until after the 1-5 Jan freeze** (S209). Its secrets work; it is red on `test_s264_workflow_pins.py` alone: put the new `playwright`, `curl_cffi` and other versions in the workflow files too, and recompile with `--universal`. Every later pip request from Dependabot needs the same two steps.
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
