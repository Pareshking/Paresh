# S278: how the January cycle is rehearsed (plan, 5 Dec 2026)

**Status:** decided by rule, owner to confirm.

**The rule.** S278's done-when (owner, 5 Dec: "Everything must be simulated, tested, tried, solved"). Rehearsal 1 is ~18 Dec, on the 17 Dec close. Rehearsal 2 is 24 Dec, on the frozen code. Each runs the January cycle end to end into a sandbox and publishes nothing. Each covers:
- the signal and the books of all three systems;
- the freeze, the bundles and the replay;
- every page at 412 and 1400 px;
- the effect of each change on the book, shown to the owner one change at a time.

No rehearsal harness existed before this plan. Earlier rehearsals were temporary edits that nobody recorded. THREE_SYSTEMS.md:189 used synthetic sessions once.

**Rehearsal 0 (5 Dec), a dry run of the harness on the 4 Dec data:** all ten ledgers froze December and replayed PASS. Every page read clean on 2 Jan. Four wording faults were found (TODO S284) and eight harness gaps. Seven were closed on 5 Dec and tried on a 30 Dec sandbox; gap 7 is left, named (the gap list in the record). Record: [S278_REHEARSAL_0_2026-12-05.md](S278_REHEARSAL_0_2026-12-05.md). The corrections it made are in this file.

## Weak points first

1. **The prices after the last real close are made up.** Each price moves by a seeded random step a day (1.5% by default; `--sigma 0` carries it flat). Flat prices made the 31 Dec and 1 Jan closes equal, so a fill one session off would have passed (rehearsal 0). The index walks are independent of the stocks, so every figure against an index is noise. That tests the mechanics only:
   - which dates are used, which rules apply, the files, the freeze, the replay and the pages.

   It does not test the values. December's frozen return and the exact January names will differ on the night. Only the 31 Dec night and the 1-5 Jan freeze read test the values.
2. **Three things the cycle reads come from R2, and this container has no R2 keys.**
   - The store pins and the bundle store: the rehearsal uses the latest real copy of each.
   - The month-end market caps behind `build_extra_universe` (14 Dec): `night` runs the real script on caps made from
     the sandbox's own files (`rehearse_january.nano_list`): `data/nse_market_caps.csv`, which `prepare` carries to
     the fake date, plus the Ultra Nano band file (≥ ₹500 Cr outside the Nifty 1000) for the stocks the first lacks.
     So the 30 Dec night builds January's list by the rule. Tried 14 Dec on a 30 Dec sandbox: 470 stocks ≥ ₹1,000 Cr
     outside the Nifty 1000, in use from 1 Jan; with S198 (e) off, 441 stocks ≥ ₹2,000 Cr outside the 750.

   What stays untested: the caps are the latest real ones, not 30 Dec's, so January's names will differ on the
   night. A stock that is in neither file (under ₹500 Cr on the real date) cannot join.
3. **NSE's 2027 holidays may not be out by 18 Dec** (S137, deadline 15 Dec). `rebalance_calendar.month_sessions` returns None for an in-progress month whose year the holiday file does not cover. Without the holidays, rehearsal 1 shows what 1 Jan looks like without them, which is worth knowing. The January "next rebalance" readings then cannot pass until the holidays are in.
4. **The 30 Dec night (settled 5 Dec).** Under S245 the January buy list must be on the site between the 30 Dec close and 15:30 IST on 31 Dec. The scheduled night sync puts it there by ~06:00 IST if GitHub's timer is on time (S252 measures this to 9 Dec). Owner, 5 Dec: "I would suggest implement it right now": scheduled tasks dispatch screener_sync at 22:35 IST on 30 Dec and on 31 Dec (TODO S278), and daily_sync follows; GitHub's timer stays the backup. Not earlier than 22:35 IST: the Screener sync keeps no close of the day before 22:30 IST (`sync_screener._drop_unsettled`), so a 20:00 IST run would not have the day's close (found 5 Dec). Rehearsal 2 dry-runs both nights' path and times them.

## The approach (recommended)

The rehearsal adds synthetic sessions in a sandbox checkout and runs it under a fake clock.

**The sandbox.** A separate git worktree of main (the frozen code in rehearsal 2). Its own `data/` is the scratch area and is never committed.
- `replay_frozen_month` reads the ledgers from `ROOT/data`, so it needs no extra flag there.
- `UMIYA_DATA_DIR` moves only the download cache, which is why the sandbox has to be a separate checkout.

**Sessions.** A script appends one row per session after the last real close, through 31 Dec, plus 1 Jan 2027:
- the sessions are the weekdays not in `data/reference/nse/holidays.csv`, so 25 Dec is skipped;
- 1 Jan counts as a session until NSE's 2027 circular says otherwise.

The rows go to every price input the cycle reads:
- the Screener store copy, which the record ranks on (`--prices screener`);
- NSE's long file, needed by the NSE-lag refusal in `update_track_record.py:342-364`;
- the benchmarks (`data/benchmarks.csv`, `data/benchmark_indices.csv`), `data/nse_total_market.csv` (the pages' Nifty Total Market) and `data/nse_indices_recent.csv`. `nse_indices_history.parquet` is left alone: `nse_indices.read_compact` joins it with the recent file;
- NSE's long price file (`src/loaders/nse_long.py`, the Backtest's prices, breadth and the all-time highs' years; `prepare --long`, gap 1);
- market caps, all-time highs, NSE's sessions and the three flow files (gap 4); the four sync stamps the Configuration page reads are re-dated, not fetched;
- the Ultra Nano band's prices: from the 14 Dec night (S198 (e) PR 1) they are folded into the Screener store
  (`sync_screener.fold_band_store`), so rehearsal 1 fetches the store after that night. On 14 Dec's assets 211 of
  January's 470 names were not yet in the store, all 211 in the band store (321 stocks the store lacked); a
  store from before the fold would leave them unranked. Rehearsal 1 checks that each of the 470 has prices.

Build step 1 lists every input from the two workflows' steps. A missed input shows up as a refusal or a stale date, not as a silent pass.

**Clock.** Every process runs under `faketime` (Debian package `faketime`, installed and tried here on 5 Dec: `datetime.now`, `pd.Timestamp.now` and `time.time` all read the fake time). There is no code change and no override in `market_time`.
- That matters because the clock is read directly in about 20 places in `src/` (for example `membership_history.india_today` and `track_record`'s stamps).
- The pages filter out dates after today (S267). Without a fake clock they would hide the synthetic sessions.
- The record's current month comes from the data's last row (`track_record.finalize_months` :545), not the clock. So December freezes once the data reaches 1 Jan.

**The run, in the order of the real workflows:**

| Fake time (IST) | Step | Read |
|---|---|---|
| 30 Dec 20:00 | daily_sync's offline steps (step 1's result, below) with data to the 30 Dec close | Actions and Dashboard show the January buy list ranked at the 30 Dec close (S245) for all three systems; the Portfolio still shows December's book; CI's requirement, number and glossary checks pass (the 04:53 IST scheduled validation runs on 31 Dec's morning, S284) |
| 31 Dec 20:00 | the same, with data to the 31 Dec close | January's book filled at the 31 Dec close; December's book sold at the same close; CI's checks pass on a closed month; Portfolio (S286): the risk table counts every 2026 session (247 on NSE's 2026 calendar), December reads off its sessions, and its figure equals the one the 1 Jan freeze writes |
| 1 Jan 20:00 | daily_sync with data to the 1 Jan close, before the freeze | Portfolio (S286): a Dec 2026 row "Closed, awaiting freeze" with the figures and value the freeze leaves; the daily curve keeps December's sessions; "systems, side by side" is hidden until the freeze (S194 F5, unless the owner takes the S286 suggestion) |
| 1 Jan 21:00 | the monthly_track_record steps: `update_track_record` for each system and shadow, then the replay | December frozen in all ten ledgers (750, nano, combined, 1000, shadow and the five shadow books), one bundle each, replay PASS on each bundle |
| 2 Jan 09:00 | `momentum_health` (momentum_health.yml runs on days 2-6) and `precompute_systems`; then every page, the stock page included, four systems, at 412 and 1400 px (`rehearse_pages.mjs`, which waits out the Backtest's run; then `rehearse_ci.py`, CI's own page checks) | no Traceback, nan, page error or sideways drag; dates read "Jan 2027" |

**S185 phase 2's gate (added 10 Dec; owner, 10 Dec: "Stop if new book moves").** The 1 Jan freeze holds the stored
books, and rehearsal 1 tries the gate twice, on scratch ledgers in the sandbox. The sandbox has no R2, so the gate
reads the November bundle from the run's `--archive-dir`. That bundle is built first, as on 10 Dec: November is
struck on the data cut at 1 Dec into a scratch ledger without it, and its bundle is written locally. Then:
- with a +1.00% drift added to a month with no stored book (the 750's February 2026), December freezes, and the
  log lists the drift and names the December book as the one November's freeze formed;
- with one December name's closes before 1 Dec raised 1.5x, the freeze refuses and names the names that moved.

The local trial on 10 Dec (October and November, `TRACK_RECORD.md`, "Stored books") gave both results.

**The effect of each change on the book.** "All on" is the real code. For each launch change, one run turns that change off and lists the names that differ from "all on":
- S198 (e), the Ultra Nano rule;
- #638's `window_rule_from`, after the owner's yes;
- S226's cap;
- S245's fill rule;
- the whole-share tolerance.

Only these "off" runs edit code, in a copy of the sandbox only. `rehearse_january.py off` makes the copy (the sandbox's commit, plus the code the sandbox changed since, `carry_code`, 15 Dec: without it the copy lost the sandbox's fixes) and moves the change's one line to 2099 (`CHANGES` in the script: `rebalance_calendar.LAST_SESSION_FILL_FROM`, `book_accounting.WHOLE_SHARE_TOLERANCE_FROM`, `ultra_nano.SWITCH_BOOK`, and in `TRACK_RECORD_CONFIG` `window_rule_from` and `nse_sector_cap_from`). It stops if that line is not in the code exactly once, and a test checks each line against the code, so a moved switch cannot be left on unnoticed. The commands and the first results are under "The off runs" below.

**Timing of the night.** Measured from past runs, with no dispatch. For example, `daily_sync` took 3.5 to 8.5 minutes on 1-4 Dec (runs 46550813206 to 47450974028). Rehearsal 2 adds:
- the whole chain, from nse_collect to the end of precompute and r2_publish;
- the monthly_track_record run of 1-5 Dec.

### The alternative (not recommended)

Move every switch date back one month (2027-01 to 2026-12) and run on November's real closes. November becomes the last month on the old rules, and December the first book on the new ones.
- **It gives:** real prices, so real books and a real transition month. It is about half a day cheaper, because no synthetic rows are needed.
- **It gives up:**
  - the year boundary (2027 holidays, "Jan 2027" labels, `month_sessions` on a new year);
  - the 30 and 31 Dec dates themselves.

  It also tests edited code. The switch dates live in at least five places (`LAST_SESSION_FILL_FROM`, `SWITCH_BOOK`, `WHOLE_SHARE_TOLERANCE_FROM`, the record's `fill_rule_from`, and #638's `window_rule_from`). A date the edit misses would pass this rehearsal and fail on 1 Jan, and that is exactly the fault a rehearsal is for.

## Code to add before the 24 Dec freeze

1. **Built 5 Dec.** `update_track_record --archive-dir DIR` (`freeze_bundle.local_publisher`; three tests in `tests/test_freeze_bundle.py`, one of them a freeze into a folder that the replay then passes). It writes each bundle to a local folder through the existing `_archive_months(publisher=...)` hook (`update_track_record.py:160`) and records its sha256 as `freeze_revision`. The replay can then check it with `--bundle`.
   - `--no-archive` is not enough: it leaves no `freeze_revision`, and the replay fails that row (`replay_frozen_month.py:75-76`).
   - A test checks that no workflow passes the flag.
2. `scripts/rehearse_january.py`. It does three jobs:
   - adds the synthetic sessions (**built 5 Dec**: `init` and `prepare`, `tests/test_s278_rehearsal.py`);
   - drives the night's offline writers (**built 5 Dec**: `night`, the 750's precompute as sync_data step 8 runs it, `precompute_systems`, `build_breadth_history`, `build_momentum_health` with `--momentum`, and the Backtest's weekly reference from the long file cut at the last Sunday) and checks every file the Configuration page dates against its rule (`status`);
   - writes the book differences per change (**built 5 Dec**: `books`, `off` and `diff`; below, "The off runs").

   Two companions read the pages (**built 5 Dec**): `scripts/rehearse_pages.mjs` (every page × four systems × 412 and 1400 px, gaps 5 and 6) and `scripts/rehearse_ci.py` (the commands of v1-full-validation's page step, read from the workflow, against the sandbox, plus `headless_smoke.py` on the fake clock; gap 8).

   It is committed, so rehearsal 2 runs the same thing on the frozen code. Its readers are the two rehearsals; it is deleted after the 1-5 Jan freeze read unless the owner keeps it for later rule switches.

Nothing goes into `market_time` and nothing goes into a workflow. If an R2 input turns out to be needed fresh, a read-only `workflow_dispatch` mode like `s198_measure` (contents: read, R2 read only, an artifact) can fetch it. That is part of the agreed S278 rehearsal plan, not a data sync.

## Running one sandbox: the commands (tried on 5 Dec, 30 Dec sandbox)

`S` is a scratch folder; the release assets are fetched through the REST asset ids into `$S/assets` (the store and
NSE's closes) and `$S/assets/long` (the long file's three files). Every command runs without the AWS or R2 keys.
faketime takes UTC: 18:00 is 23:30 IST.

    python scripts/rehearse_january.py init --sandbox $S/s30 --ref HEAD
    python scripts/rehearse_january.py prepare --sandbox $S/s30 --store $S/assets/screener_prices.parquet \
        --closes $S/assets/nse_closes.parquet --long $S/assets/long --through 2026-12-30
    (cd $S/s30/serve && python -m http.server 8765 --bind 127.0.0.1) &
    cd $S/s30
    faketime "2026-12-30 17:30:00" python scripts/rehearse_january.py night --sandbox . --cache $S/cache30 \
        --url http://127.0.0.1:8765            # add --momentum on the 2 Jan sandbox
    faketime "2026-12-30 18:00:00" python scripts/rehearse_january.py status --sandbox . --session 2026-12-30
    PYTHONPATH=. UMIYA_DATA_DIR=$S/cache30 UMIYA_SCREENER_URL=http://127.0.0.1:8765/screener_prices.parquet \
        UMIYA_NSE_LONG_URL=http://127.0.0.1:8765 UMIYA_RANKINGS_URL=http://127.0.0.1:8765/rankings.parquet \
        faketime "2026-12-30 18:00:00" streamlit run app.py --server.port 8611 --server.headless true &
    node scripts/rehearse_pages.mjs http://127.0.0.1:8611 $S/pages30
    python scripts/rehearse_ci.py --base http://127.0.0.1:8611 --out $S/ci30 \
        --smoke-clock "2026-12-30 18:00:00" --cache $S/cache30 --url http://127.0.0.1:8765

Results on the 30 Dec sandbox (5 Dec): `night` all steps ok; `status` 0 of 26 behind; the app accepted the night's
table for all four systems ("as of 2026-12-30, matched on the whole frame"); `rehearse_pages.mjs` 0 of 40 reads failed
(four pages on four systems at 1400 px, and every page on the 750 at both widths); `rehearse_ci.py` 0 of 26 checks
failed (the link crawl read 4,997 links on four systems).

What the harness still does not do:
- **The NSE press-release archive (gap 7).** The app and the night ask NSE for the fake dates' market-cap zip, get
  404s for about 5 s, and fall back to `data/nse_market_caps.csv`, which `prepare` carried forward. In the sandbox
  the cached caps file always looks 25 days old (its file time is real, the clock is not), so every ranking asks
  again. Harmless; left.
- **The Backtest reference's date.** The Configuration page dates it by its build, so it reads the night's date (30
  Dec), where the real Sunday run builds it on 27 Dec. Its prices end at 24 Dec, as the Sunday run's would.
- **The off runs of S198 (e) and S226's cap** (built 14 Dec).
  - `off --change s198e` moves `SWITCH_BOOK` to 2099 (read by `systems.py`, `ranking_view.py` and
    `build_extra_universe.py`) and puts the two Nano list files back as committed. Run `night` on that copy (same fake
    time) before `books`: it rebuilds the list by the ₹2,000 Cr rule, and the ranking tables follow it.
  - `off --change s226` moves `nse_sector_cap_from` to 2099 (read by `track_record.py` and `model_record.py`). The cap
    is applied when the book is built, not in the ranking tables, so `books` reads it with no extra `night`.
  - #638 is in (5 Dec): `off --change s211` moves `window_rule_from` to 2099, so every month replays on the old
    window start. Rehearsal 1 runs it; it should change no January name (the 30 Dec signal's five window dates are
    sessions).

### The off runs: the commands (tried on 5 Dec, 1 Jan sandbox)

A 1 Jan sandbox, its night run as above (clock 1 Jan 21:00 IST, 15:30 UTC), its `serve/` served on port 8766:

    faketime "2027-01-01 15:30:00" python scripts/rehearse_january.py books --sandbox $S/s01 --cache $S/cache01 \
        --url http://127.0.0.1:8766 --out $S/books_on.csv
    python scripts/rehearse_january.py off --sandbox $S/s01 --change s245 --dest $S/off_s245
    faketime "2027-01-01 15:30:00" python scripts/rehearse_january.py books --sandbox $S/off_s245 \
        --cache $S/cache_off_s245 --url http://127.0.0.1:8766 --out $S/books_off_s245.csv
    python scripts/rehearse_january.py diff --on $S/books_on.csv --off $S/books_off_s245.csv

`books` reads each system's book as Portfolio does: the record's book on the frame app.py passes, and Portfolio's whole
shares. Checked first on the 30 Dec sandbox: shares × price matched each system's "Holdings ₹" line on its Portfolio
page within ₹3 (the page rounds each holding). That shows the harness follows the page's path; it is our own figures,
not outside evidence. `night` was not re-run on the copies: `books` reads only each table's universe, which none of
these three changes moves.

Results at 0581b03, against "all on" (January filled at the 31 Dec close on all four systems, 20 names each):
- **S245 off.** January fills at the 1 Jan close, on the old rule (ranked at the month's last close, bought at the
  next session). The 750 and the 1000 differ by one name: INDGN with the change (9th at the 30 Dec close), SUDEEPPHRM
  without (10th at the 31 Dec close). Nano: none. Combined: three each way. With the change it buys INDGN, ORIENTHOT and
  RUBICON; without, it keeps SPECTRUM (38th) and WELSPUNLIV (40th), both at the top-40 line, and buys SUDEEPPHRM. Each
  is a name at a rank line moving with one more session of prices. The prices are made up, so these counts say nothing
  about how far the real January will differ. The weights of kept names differ by up to 0.20 points, which is their
  drift between the two fills.
- **The whole-share tolerance off.** 0 of the 80 holdings change a share count. That matches the 4 Dec measurement on
  the real 1 Dec books, where no share count was within the tolerance of a whole number. It shows the change runs and
  moves nothing here, not that it never will.
- **S198 (e) off.** No difference, as expected: the rule is not in the code yet.

## Step 1's result: what the cycle reads (5 Dec)

**Read offline, so each one gets the synthetic rows:**

| Input | Read by | Where the sandbox copy comes from |
|---|---|---|
| Screener's store (`screener_prices.parquet`) | `update_track_record` (`price_source.fetch_screener_store_bytes`, :291), the app, `precompute_systems` | The release asset, fetched through the REST asset ids. With no R2 keys, `app_source.fetch_latest` returns nothing and the code falls back to `UMIYA_SCREENER_URL` (`config.py:294`). That points at a local `http.server`, which needs no proxy because NO_PROXY covers 127.0.0.1. |
| NSE's long file (`data/nse_prices/`) | the NSE-lag refusal (`nse_prices.basis_frame`, :349-372) | the sandbox checkout |
| `data/benchmarks.csv` | `fetch_benchmark_history` | the sandbox checkout |
| `data/nse_total_market.csv`, `data/benchmark_indices.csv`, `data/nse_indices_recent.csv` | the pages' Nifty Total Market (`market_questions_view.total_market`, `sector_view`), `benchmark_indices`, `nse_indices.read_compact` | the sandbox checkout |
| NSE's long price file | the Backtest (`src/loaders/nse_long.py`), breadth, the all-time highs' years | the release assets, extended by `prepare --long` into `serve/` (`UMIYA_NSE_LONG_URL`) |
| `momentum_health*.csv` | the Dashboard's factor table | `night --momentum` in the 2 Jan step (gap 3) |
| the four ranking tables | every page's ranks (`ranking_store`) | `night` writes them as the daily sync does; `UMIYA_RANKINGS_URL` now moves all four systems (gap 2) |
| former-member prices | `former_members.with_former_members` (:382) | the sandbox checkout |
| the Ultra Nano band's prices | the Nano ranking from January | inside the Screener store from the 14 Dec night's fold (above); the band's own asset is no longer written |

**Fetched from the network each night, and replaced by the synthetic rows** (they run every night, so they are rehearsed every night):
- `nse_collect`, `build_benchmarks --update`, `build_benchmark_indices`, `collect_nse_total_market`, `sync_data`;
- the sector lookups (`classify_missing`, `nse_classification`), `sync_fo_symbols`;
- monthly_track_record's `sync_nse_prices --verify-r2 / --rehearse-append / --update --source r2`.

**Run offline:** `build_extra_universe` (the Nano list), first in `night`, on the sandbox's caps instead of R2's (weak point 2).

**R2 only, not rehearsed:** `build_ultra_nano_band`, `r2_publish`, `track_record_r2_copy`, and the bundle upload (replaced by `--archive-dir`).

**Run in the sandbox, in the workflows' order:**
1. `build_benchmarks --audit`;
2. `precompute_systems`;
3. `check_corporate_actions` on the copied store;
4. `check_ranking_frames --published` against the local store;
5. `update_track_record` for the three systems and every shadow, with `--archive-dir`;
6. `replay_frozen_month --bundle` on each bundle. `--frozen-since` cannot be used here, because it compares with a git ref and the sandbox commits nothing.

## Steps for rehearsal 1 (~18 Dec)

1. List every input of `daily_sync.yml` and `monthly_track_record.yml` (the steps in TODO S278) and where its synthetic row goes. Fetch the store release assets through the REST asset ids.
2. Build and test the two additions above; they ride the next PR.
3. Run the four steps, then the "off" runs.
4. Write the result in `docs/archive/S278_REHEARSAL_1_<date>.md` and a one-line status in TODO S278. Send the owner the books and the per-change differences.

## Pass

- **The signal.** It falls on 30 Dec (the second-last session) for all three systems; the buy is at the 31 Dec close.
- **The books.** January's book is on the new rules: S198 (e) on the Nano system, `fill_rule_from` 2027-01 and the whole-share tolerance. December's book is on the old rules.
- **The month change-over (S286).** The 31 Dec and the 1 Jan pre-freeze Portfolio read December as the freeze writes it, to the 0.0001% shown, and the value does not move at the freeze.
- **The freeze.** All ten ledgers gain exactly one month, 2026-12, with a `freeze_revision`. No earlier month moves (the parity gate's rule, C02-024). `replay_frozen_month --bundle` passes on each bundle.
- **The night's files.** `status` shows 0 files behind their rule on each sandbox's session, and the app's log reads "Precomputed ranking accepted … as of <session>" for all four systems (not "rejected").
- **The pages.** `rehearse_pages.mjs` exits 0: every page on four systems at 412 and 1400 px, scrollWidth equals clientWidth, no Traceback, nan, undefined, "Late:" or page error, every read settled, and the January book shown. `rehearse_ci.py` exits 0 on the 30 Dec, 31 Dec and 2 Jan sandboxes.
- **The change differences.** Each change's book difference is listed, and every name in it is explained by that change's rule.

## Not checked by a rehearsal

- The real prices of 18 Dec to 1 Jan, and so the real December return and the real January names.
- `build_extra_universe` on R2's caps of the 30 Dec membership day (the rehearsal builds it on the latest real caps); R2 writes and the bundle upload to R2.
- GitHub's timer on the night; NSE or Screener being late or refusing the runners.
- The browser's own clock: Playwright runs on the real date, so a chart that reads the browser's date is not covered.
