# Everything pending, in one list (temporary, 24 Dec 2026)

The user, 24 Dec: "You missed past audit findings pending and several more items, let's collect everything and update one temporary list so we
don't miss it including anything pending from other sessions."

**How to use it.** Strike a line when it is done or answered, with the PR or run. `docs/TODO.md` keeps each S-number's full row and
`docs/HANDOVER.md` the dated checks; this page only gathers them. Delete it when every line is struck or has its own TODO row.

**What was read:** TODO, HANDOVER and PENDING_DELETIONS in full; every finished TODO row for leftovers; the audits of 7, 11, 21, 24 and 28 Nov, 2 Dec
(622 findings), 7 Dec, 17 Dec and 23 Dec (55 findings, 30 notes, and each reviewer's leads); the open points in every page document; the eight open GitHub
issues; every scheduled task; and the newest messages of 24 other sessions. **Not read:** those sessions' older messages in full.

## A. Needs the user's answer

| # | Question | Suggested | Source |
|---|---|---|---|
| A2 | The rest of the choices built by rule: HANDOVER items 6, 10, 11 and 12, wordings and job retries (each reversible). They run as built | Confirm | HANDOVER |
| A3 | The later selling rule (below the 200-day average or past rank 90): **yes, live from the January 2027 book** (user, 25 Dec), all three systems | Rehearsed by 29 Dec, else the March reset. [BACKTEST_RECORD](BACKTEST_RECORD.md) | HANDOVER 14 |
| A6 | Rebalance check day if a holiday is announced late, for months after December | After the launch | D4 |
| ~~A7~~ | ~~Delete or keep: `owner_cleanup`, the 16 research scripts nothing runs, app-pack versions older than 30 days on R2~~: **keep all three** (user, 28 Dec: "yes, go with your suggestions on all seven") | PENDING_DELETIONS |
| ~~A10~~ | ~~An exact price fingerprint for the saved ranking~~: **left rounded** (user, 28 Dec: "yes, go with your suggestions on all seven") | S264 C05-029 |
| ~~A11~~ | ~~A holding that never had a price counts as ₹0~~: **left, with its warning in the log** (user, 28 Dec: "yes, go with your suggestions on all seven"). No such holding so far | S264 C06-011 |
| ~~A13~~ | ~~SS and Kaggle as backup price sources~~: **SS yes; Kaggle only for the benchmark's 1999-2012 rows, labelled as today** (user, 28 Dec: "yes, go with your suggestions on all seven") | S167 (a), (d) |
| ~~A14~~ | ~~The site's name in the header; another host or a custom domain; index returns with dividends~~: closed, not wanted (user, 24 Dec: "Close it") | S237 G7, G5, G8 |
| A15 | Backtest and long price history for the two new systems: the long file holds 196 of about 470 Ultra Nano stocks and leaves out the Nifty 1000's extra 250 | **Waits** for dated lists of who was in each (user, 28 Dec: "yes, go with your suggestions on all seven"). Do not ask again before they exist | 23 Dec audit lead; S175 |
| A16 | The caution colour: from #B54708 to the amber #9E6300 | **Yes, with the new Backtest page** (user, 28 Dec: "yes, go with your suggestions on all seven"), seen in a preview first. Why: it stands further from the loss colour #A4441A (24 against 12 in CIELAB, to a normal eye). It is a little lighter, not darker as the user was first told: 4.95:1 on white against 5.43, both over the 4.5 needed. No gain for red-green colour blindness (10 and 10), so a word or a sign stays beside it | DASHBOARD, STOCK, PAGE_DESIGN §8 |
| ~~A22~~ | ~~C11-007, drop the second Total Market collector~~: **keep it** (owner, 24 Dec: "keep it"). It reads NSE's one index figure a night for the "ahead of the market" readings; the index store was late on 5 of 19 sessions | S264, 24 Dec |
| A21 | Apply NSE's notices to the Total Market list as to the Nifty 1000's, instead of waiting for NSE's file? The file has been on time by its effective day for every change since 30 Sep, but it changes overnight, and a signal night's run can come before it | Yes, in January, before the 28 Jan signal; on 31 Dec the two lists are compared by hand | S330 |

| ~~A23~~ | ~~Whether a public page like this needs a SEBI registration~~: closed, the user is handling it (25 Dec: "Close this, I will take care of it"). Do not raise it again. The disclaimer stays on every page (S328) | S328 |
| ~~A24~~ | ~~The practice book "Best mix"~~: **yes, from 1 January 2027**: the live score read 5 sessions early, selling later, nothing bought from the Nifty 100 (user, 24 and 25 Dec), with a Screener filter for the same rules (user, 24 Dec) | S329, in the January batch | S327 §9-10 |
| A25 | Seven additions to the Backtest page that would decide rules (was each sale right, two rule sets side by side, five review days, rolling returns, fair sizes, neighbours and luck, selling on trigger) | **Yes** (user, 24 Dec: "You are free to upgrade our backtest page, add small explanations also so reader can understand output"). 1 to 4 are built, in the January batch, and wait for the user to see the preview; they are live (#888). 5 to 7 were run offline (25 Dec) and are not on the page: now in A27 | S329, [gap table](archive/S329_BACKTEST_GAPS_2026-12-24.md) |
| A26 | One night in about 30 the price sync re-reads ten years of weekly prices and stores the whole week's volume on the week's last session until the next sync; on 24 Dec the Screener's "Volume spike" read 401 of 750 until 20:24 UTC (59 after). Prices are right; volumes and Portfolio's liquidity are not for that night | **Built 24 Dec, in the January batch:** the stored daily volumes stay on that night. To do: read "Volume spike" the morning after the next re-read (about 23 Jan) | S329, `docs/DATA_FINDINGS.md` F74 |
| A27 | Backtest: the 50 items (30, 12 more saved by the user, 8 ideas from another app) asked for from 20 to 27 Dec (15 missing, 9 in part): holdings as a % of the list, market cap range, RSI, stops, sell on trigger, market and sector rules, named rule sets, results by year, month and company size, odds of luck | Engine begun, saved, stopped 27 Dec. All are discussed with the user before the page is designed | S343, [the list](archive/S343_BACKTEST_OPTIONS_2026-12-27.md) |
| A28 | After-tax returns on the Backtest for any settings, index and start | **Yes** (user, 27 Dec: "Yes, show after-tax returns for any settings"); replaces November's no | S343 |
| A29 | Backtest page redesign | **Parked** (user, 27 Dec: "hold re-design", "Park Backtest module design and focus on data cleaning"); no page work until the user says go. Then: discuss everything first, the user finalises, then build, test and deliver (user, 27 Dec) | S343 |
| A30 | Payouts of 10%+ from 1997 to date taken out of the prices, then one price file and one list of actions, then the live ranking on the same list | Payouts and file being built; the user sees figures before and after; merge after the 5 Jan freeze read | S342, [plan](archive/S342_PLAN_2026-12-27.md) |
| A31 | A second run of the NSE closes job for the 57 shares NSE permits to trade | Needs the user's word, after the freeze | [S331 list](archive/S331_NEXT_STEPS_2026-12-27.md) |

**Needs the user to do something**

| # | What | Source |
|---|---|---|
| ~~A17~~ | ~~The seven SSRN papers as PDFs~~: attached, read and tested 24 Dec; nothing new passes | S320 |
| ~~A18~~ | ~~Dependabot secrets~~: added by the owner and tested 24 Dec on its request #883: read-only key, storage answered, all page checks green | S209 |
| ~~A19~~ | ~~One Streamlit log from after 2 Dec~~: read 24 Dec, 58 pulls and no traceback | S232 |
| ~~A20~~ | ~~The user reads the 24 Nov data audit, part 1~~: **dropped** (user, 28 Dec: "yes, go with your suggestions on all seven") | S163 |

## B. Before and at the launch (dated, someone owns each)

| # | When (IST) | What | Source |
|---|---|---|---|
| ~~B1~~ | 24 Dec | ~~The lead's review of rehearsal 2~~: pass (books identical, freeze 12 of 12, replays 10 of 10) | S278 |
| ~~B3~~ | 24 Dec 22:52, 25 Dec 07:40 | ~~The outside clock's first night~~ **Worked: called 22:37 IST on 24 Dec, prices live 23:45.** | S307 |
| B4 | 28 Dec 16:45 | Does the cache change show its speed-up live (none could be seen on 25 Dec) | S314 |
| B6 | 29 Dec 09:13, checked 18:30 | A short confirmation of the full rehearsal, whose full set runs on 25 Dec on `dd638fe8` with the later selling rule (r8), and again for what merged after it; the lead checks it | S278 |
| B7 | 30 Dec 22:35 | Signal night. **Also check:** six or more Ultra Nano stocks with no 30 Dec close would step its ranking back to 29 Dec (the limit is five). In 2026 it never happened, but 30 Oct was at exactly five: BAJAJNIV, KICL, NSIL, PILANIINVS, TVSHLTD | S278; 23 Dec audit lead, measured 24 Dec |
| B8 | 31 Dec 08:00 | Stocks with no 30 Dec close; that night's largest score | S318 |
| B9 | 31 Dec 22:35, checked 23:15 (30 Dec too) | Launch night, and the comparison of December's stored books | S278, S185 |
| B10 | 31 Dec | If NSE closes at short notice that day: the rule is in HANDOVER (D4), but it was never rehearsed | S278 |

## C. Being done now

Nothing. The January batch (#888), the later selling rule (#890) and the 25 Dec clean-up are merged.

## D. January 2027

Every dated row of D and E has a scheduled check since 25 Dec; the dates and tasks are in HANDOVER, "Dated checks".

| # | What | Source |
|---|---|---|
| D1 | 1-5 Jan freeze, all systems. It also closes: December's stored books, the ⏸ and SHUKRAMED closes, the month change-over, skip 5's first month, the caption and parity of the reset rule | S278, S185, S272, S286, S160, S111, S188 (g) |
| D2 | 1 Jan: the monthly R2 recovery audit green | A3 |
| D3 | 2 Jan: the filled price holes re-verified (`--verify-r2`, `--rehearse-append` read 0; issue #874) | S276 |
| D4 | 2 Jan: first month of the practice books; `momentum_health` writes its files | S303 F12 |
| D5 | 2-3 Jan: the monthly NSE history import. Its last scheduled run failed (3 Dec); a run on 7 Dec passed (issue #781) | new |
| D6 | 4 Jan: the NSE sector switch and SHUKRAMED checked live; a date set for Tata Motors' Q3 | S226, S227, S171 |
| D7 | 6 Jan: delete the old Ultra Nano price file; then build "skip a fetch already done" | S198, S316 |
| D8 | January: Portfolio's risk table shows a second year for the first time | S188 (h) |
| D9 | 8 Feb (mid-Jan to mid-Feb): TMPV and TMCV, a one-off in the Dec 2025 quarter? | S171 |
| D10 | First week: prices on time measured again, now on the outside clock (5 of 7 weekdays by 23:45 IST); the .in files on three nights, then whether .in goes first | S307, S252, S319 |
| ~~D11~~ | **Merged 25 Dec** (owner: the freeze starts on 31 Dec): NSE's close for an Ultra Nano stock Screener cannot price (before the 28 Jan signal); a changed row in the frozen index history refused; lists held back by NSE's own size and sum rules; the small leads of §G; the S320 research; the Data page and the corporate-action check (S325, approved 24 Dec). C11-007 not done: the owner keeps the collector. After the 1-5 Jan freeze: Dependabot's #883 (six package updates), red only because 13 workflow files still name the old versions | S209, S325, S324, S264 C02-026, S295, S320, S322 |

## E. Later, with a date

| # | When | What | Source |
|---|---|---|---|
| E1 | 2 Feb | Backtest speed (11-12 s live) | S220 |
| E2 | 2 Feb | First freeze of the two rule-search practice books | S292 |
| E3 | March 2027 | The six-monthly reset; the Nifty 1000 review against our ledger | S111, S196 |
| ~~E4~~ | ~~June 2027~~ | ~~Decide the later selling rule~~: decided 25 Dec (A3) | S317, S329 |
| E5 | Dec 2027 | Review all practice books after 12 months | S144, S160 |
| E6 | after 5 Jan | The daily sync's own 23:00 start can fall while the 22:35 price sync runs: the list is about 10 minutes later, no harm. Look at the schedule once the outside clock has a week | S278, S307 |
| E7 | 1 Feb | The Union Budget: new capital-gains or STT rates would need dated values in `after_tax.py` and the cost line | 25 Dec; monthly check of 5 Feb |
| E8 | before 28 Oct 2027 | The November 2027 book fills on 29 Oct 2027, when NSE holds only the Diwali Muhurat evening session: buy at that close or on another day? The user decides | 25 Dec; monthly check of 5 Oct |
| E9 | 30 Mar 2027 | One signal night holds NSE's half-yearly index change, S330 and the first reset to 5%: rehearsed the week before | S330, S111, S196; check of 22 Mar |
| E10 | January, after the freeze | The weekly audit of the long price file reads a fixed list of NSE actions that ends on 9 Oct 2026, so it no longer checks payouts of 10% or more after that day. The file itself takes them from NSE's daily files, so no price is wrong because of it. Give the audit the daily files' rows for later days, or a new list; issue #898 stays open until then | 26 Dec, issue #898 |
| E11 | January, with S332 | R2 held 2.39 GB on 26 Dec; the old prices (0.12), 374 company documents (1.31), report texts (0.23) and BSE's history (0.10) of #899 and #901 bring it to about 4.15 GB of the free 10. The daily inventory now warns at 8 GB and fails at 9 (user, 27 Dec: "Increase it to 8gb"; was 4 and 5). Left: read the real size and the month's growth; the retention could free 332 MB (deleting needs the user's yes) | 27 Dec |

## F. Work with no date, in the order suggested

| # | What | Source |
|---|---|---|
| F1 | **User, 28 Dec: the new look comes from the data, by a panel of experts who have not seen the present or past site** (started that day, Dashboard first: data scientist, data expert, strategist, fund manager and statistician done, three rival designs shown; **the user liked A** (its first screen: must I act, how does the list stand). [Papers](archive/S350_PANEL_2026-12-28/README.md). The designer and the fund manager then marked today's Dashboard as a plain list, and after that saw the page. [The 39 items](archive/S350_PANEL_2026-12-28/comparison_39_items.md): **the user approved 29 Dec, 22 stay, 16 move, one goes**; nothing leaves before its new place is live. Version 2 is made, in repair; then **Design D, the best of A, B and C by the panel's vote, set against A** (user, 29 Dec: "I want beautiful, useful and more insightful, a page with correct statistics"; length does not matter). **Today's page to correct after 5 January: S351.** The build and the moves: S352, [PAGE_MOVES](PAGE_MOVES.md). The next pages, Market first: S353. More insights: S350). Page redesigns not started: Dashboard, Actions, Screener, stock page, Portfolio, Backtest, **and Configuration, Guide and Watchlist, which no row named**. The open points per page are in `PAGE_INVENTORY.md` §3 | S237 |
| F2 | Stop committing data files: every page reads R2 only (step 2), and the stock page's results file joins the pack. Then page load times again | S172, S233, S304, S178 |
| F3 | Index lists from NSE's daily files, notices as the monthly check | S197 (b) |
| F4 | Price-audit limits by name, not by count; two gaps still unchecked (MANGLMCEM 18 Jul 2013, MPSLTD 22 Nov 2012) | S247 |
| F5 | One rule per figure: one 52-week low, one average warm-up, one date helper; one source for who a stock is | S259, S258 |
| F6 | Data audit, the rest: R2 operation counts, Streamlit memory, terms | S163 2 (f), section 3 |
| F7 | 275 "-0.0" cells in the results file (the four stocks "without a sector" have one; closed 24 Dec) | S171 (c) |
| F8 | Page consistency: a real cold-start time was never measured, so budgets rest on warm readings; links that keep filters | S193 A5, F, L |
| F9 | Not yet seen at work: QA's pass on a slow deploy, QA's second try at Configuration (the index catch-up and the 8 Nov session on R2 were seen, 1 Jan) | S186, S306 |
| F10 | Actions minutes and repo upkeep. **Measured 26 Dec** (12-25 Dec, 1,086 runs, each job rounded up to a minute): the automatic jobs 2,827, our own changes 1,574. A month ahead: about 6,300 automatic with the outside clock (its own calls 63; the second full walk it causes on trading nights 1,440), about 4,900 once S316 skips that walk, 4,100 with S326's pace; 700 to 3,400 more for changes. Free: the repository is public and every job runs on a standard runner (GitHub's billing page, read 26 Dec). Private, $0.006 a minute less $12 a month. Repo upkeep: no figures yet | S141, S212 |
| F11 | Python 3.15 once Streamlit Cloud allows it; a separate Backtest app if memory needs it | S140, S68 |
| F12 | Nano, Combined and Nifty 1000 replays on the one sector map were never measured | S263 |
| F13 | Parked by the user: promoter pledges; ownership shares (his other repository has them) | S156, S159 |
| F14 | GitHub's terms and our use (user, 26 Dec: "I am worried because GitHub may ban my account"). No number is given: "excessive usage may result in the restriction of access to GitHub-hosted runners" (public repositories), suspension "in some cases" of misuse. Ours is one machine busy about a fifth of the time. Less of it: S316, S326. A weekly copy of the whole repository goes to R2 (user, 28 Dec; S332), the first made 28 Dec | 26 Dec; terms read that day |

## G. Small leads no row held (new on this list, all low)

Checked in the code on 24 Dec; none changes a rank, a price or the record. One row, S322, covers them.

| # | Lead | From |
|---|---|---|
| ~~G1~~ | On a month's last session before a weekend, the 10-month reading still shows the month before until the next session (29 Jan 2027 is the next case). **Fixed: the month counts once NSE has no session left in it.** | 23 Dec, U06 |
| ~~G2~~ | If NSE restated one index's close by more than a paisa, the index job would refuse the whole night, every night. Never seen. **Fixed: the stored close is kept, the rest is written, the run fails after its commit.** | 23 Dec, U06 |
| ~~G3~~ | After an index-history freeze, a newer app pack over an older checkout could hide those sessions on Indices until the pull. Not run. **Fixed: the checkout's recent sessions are kept beside the pack's.** | 23 Dec, U11 |
| ~~G4~~ | A benchmark row from Screener is accepted from 16:00 IST, not 22:30; only a hand run could meet it. **Closed: the next run asks NSE for that day again, and NSE's row replaces Screener's.** | 23 Dec, U07 |
| ~~G5~~ | The stock page's corporate-action list comes from the checkout, not the pack, so it can be a pull behind. **Closed: by design, price-correction tables stay in git and are not in the pack; the pack is built from main, so the checkout is behind it only until it pulls.** | 23 Dec, U10 |
| ~~G6~~ | NSE's earnings review for Q2 FY27 is still marked "not published yet" (since 25 Nov); nothing watches for it. **Fixed: the Saturday earnings run warns from 29 Dec until the issue is added.** | 23 Dec, U12 |
| ~~G7~~ | The study behind two practice books (near-high 90%, breadth) was never committed, so they cannot be checked against it. **Closed: near-high 90% is the engine's own high_pct; the breadth rule is written in full in RISK_OVERLAYS_2026-11-19 and pinned by tests/test_shadow_books.py. The study's figures cannot be re-made.** | 23 Dec, U14 |
| ~~G8~~ | A memory test failed once in 13 full runs; if it recurs on CI it blocks a merge. **Fixed: the test measures in a fresh interpreter, same limits.** | 23 Dec, U15 |
| ~~G9~~ | NSE's symbol-change file has had a heading row since 1 Dec; we read it as one more change with no date. Harmless. **Fixed: both readers skip the heading row.** | 24 Dec |
| ~~G10~~ | SS once said "no prices" for three ranked stocks and is never asked again. **Fixed: a ranked one is asked again once each weekly run.** | S279 |
| ~~G11~~ | The holiday file has no years 2010-2025; the readers use the sessions themselves. **Closed: past months are dated from the sessions held (month_sessions); the calendar is asked only about current months.** | S264 C02-017 |
| ~~G12~~ | Sorting framed tables by the shown text, not the stored value. **Fixed: figures sort by the stored value, months and dated cells as dates.** | S264 C07-001 |
| ~~G13~~ | Two research scripts rank over every column, not the day's members; no decision rests on them. **Closed: research only, nothing on the site imports them and the gate they rank for was not adopted; changing them would stop them giving the recorded figures.** | S264 C14-023 |

## H. Research not done

| # | What | Why |
|---|---|---|
| H1 | Rules that need dated market caps. Traded value is held since 2008 and was tested (S327); this row wrongly said it was not | No dated history of market caps held |
| ~~H2~~ | ~~Company results as a signal~~: the reaction to results tested as an exit, none of six rules passes; closed by the user (28 Dec, S345) | |
| H3 | Cost at size; the best combination on the Nifty 1000 and Ultra Nano Cap | No long list history |
| H4 | Held but not shown: India VIX, a results date in the Screener, traded value on the stock page | PAGE_INVENTORY §2 |

## I. GitHub issues that only need closing

Read 25 Dec. #874, #875, #876, #881, #882, #885, #887 and #781 close themselves after clean runs; none is a fault of ours still standing: #885, NSDL refused one
call on 24 Dec after that day's figure was in; #887, NSE's file of 24 Dec first lacked 23 indices, all 147 are in since that night. #679's three workflows are green
again, closed by hand 25 Dec.

## J. Found on 24 Dec by going through every message the user sent since 23 Dec

122 messages read in full, each input checked against the code, GitHub and the answers given. Everything else asked for was done, or is in A-I.

| # | What the user asked | What was left | Now |
|---|---|---|---|
| J1 | "reduce screener.in time consumption" | Another source was tested; the walk still took 53.6 min that night, about 43 of them our own pause | TODO S326: one stock a second worked from a session (27 min) and was refused from GitHub after 316 stocks; **no more speed tests until its owner answers** (user, 24 Dec: "Yes"), PR #886 waits |
| J2 | Source B: "keep it as back up" | Nothing in the code can read it, and its copy is of 2 Oct. If Screener fails, NSE's closes take over by themselves (`price_source.py`) | **Closed: "leave it" (user, 24 Dec).** NSE is the working backup |
| J3 | "/autocompact 500K implemented?" | Answered "set it"; it was already set (`.claude/settings.json`, 50%), and it compacts at about 490K | Closed |
| J4 | Combinations "monthly and yearly" | Only the 12-month windows were reported | Added to S317_COMBINATIONS §1; better rules then found, S327 |
| J5 | "Momentum before 2020 was having different behaviour" | Confirmed on two sources, but no practice book records the rule that did better after 2020 (half the score on the plain 12-month return) | **Closed (user, 24 Dec: "it was for your knowledge ... You can close it")** |
| J6 | "lots of documents, merge it" | 46 live documents became 31. Still overlapping: GLOSSARY, FIGURE_INVENTORY and DATA_DICTIONARY; R2_ENGINEERING_LOOP, R2_RECOVERY and the R2 archive spec; this list and TODO | January, a second pass |
| ~~J7~~ | "if there is a special sessions on NSE" | FII/DII flows are asked for on weekdays only, so Sunday 8 Nov 2026 has no row. Whether NSE published one is not checked | **Nothing to change for 2027:** its one special session is a Friday. A weekend session NSE announces later needs its day in `fii_dii.yml` |
| J8 | "remove code freeze from documents" | Removed; merges were held again by the coordinating session, and that hold ended on 25 Dec (the owner: the freeze starts on 31 Dec) | HANDOVER |

## Looked at and not pending

Live or delayed prices from Kite CLI or Kite Connect on the site: not allowed. Zerodha: "you cannot display data from Kite Connect APIs on other platforms, as this
violates the exchange's data vending policies" ([support page](https://support.zerodha.com/category/trading-and-markets/general-kite/kite-api/articles/can-i-use-historical-and-live-data-taken-from-kite-connect-api-on-other-platforms), read 24 Dec). Its login also needs a person every day.

REITs stay in the ranking (user, 22 Nov); the 7-group document plan of 25 Nov (done by #878); the RSI/Supertrend table (live, #878); the large-dividend
events and reused tickers from the US port (S191); the one-week timer test (the outside clock replaced it); export formats and the glossary point of the 28 Nov
site audit (S236 closed); nightly scripts on the runner's UTC date (after midnight in India that is still the session just closed).
