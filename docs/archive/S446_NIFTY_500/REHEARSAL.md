# The Nifty 500's monthly record: the first write, the rehearsal, the way back (S446)

Written on 2 January 2027. Nothing of it has run on the real record: no file in `data/` was changed, no job started. The rehearsal ran in a
copy, on the real prices to 1 January and made-up ones after.

## The days

| Day | Who | What | Done when |
|---|---|---|---|
| after the run of 6 January, 00:30 IST | whoever merges | The code goes to `main`. Earlier is safe but noisy: that job runs five nights from the 2nd, and each would end red, saying the Nifty 500's record has not begun | The night job makes `rankings_500.parquet`, three nights in a row |
| by 14 January | **the user says yes**, then whoever works | The first write (below) | 12 months "worked out" equal `months_2026.csv`; the job's own replay of the 12 is green |
| 20 January | whoever works | The rehearsal again, on that day's code and prices (below, 4 minutes) | Its last line reads `fourth list: ok` |
| 28 January, evening | whoever works | February's plan is saved on GitHub before it is bought (S358) | A file with GitHub's time |
| 29 January, evening | whoever works | NSE's list of the evening against that of the 28th | No warning about `nifty_500` in the night's log |
| 2 to 6 February, 00:30 IST | the job, by itself | January is locked for the Total Market, Nifty 1000, Ultra Nano and Nifty 500 | One new month in each of the four files |

## The first write

2026 is written once, by hand: the scheduled job would otherwise write it the first night the code is on `main` and ask nobody. The evidence files go
to R2, whose keys only GitHub has, so it is a run of the monthly job with one word in a box.

1. Look first; this writes nothing: `python scripts/update_track_record.py --system 500 --force --no-archive --dry-run`. Twelve months, as in `months_2026.csv`.
2. Start it: GitHub, Actions, "Monthly Track Record Freeze", Run workflow, `2026` in the box of S446. Or `gh workflow run monthly_track_record.yml -f first_write_500=2026`.
   The job runs `python scripts/update_track_record.py --system 500 --force --note "2026 worked out in January 2027, ..."`. It refuses when the
   record exists already and in any month but January 2027: in February, `--force` would write January too.
3. Read the result: the job's commit, its replay of the twelve months, and December's portfolio for January against `january_2027.json`.

| What it writes, in this order | Where | Size, as measured |
|---|---|---|
| 12 evidence files, one a month: prices, list, rule, portfolio | R2, `record/freezes/500` | 9.7 MB each, 116 MB together, kept for good (135 MB on the rehearsal's made-up closes, which pack worse) |
| The shares of the 12 months | `data/record_books.json`, a new part "500" | 152 KB becomes 317 KB |
| The 12 months, each `backfill` (worked out), and a `rebuilds` entry with the note | `data/track_record_500.json`, new | 7 KB |

If an evidence file cannot be stored, neither file in `data/` is written. The other lists' months and portfolios stay as they are (checked in the copy).

**How it is undone:** a pull request that takes out `data/track_record_500.json` and the part "500" of `data/record_books.json`. Do not revert the job's commit
as a whole: it can hold that night's prices of former members too. The evidence files stay on R2 and harm nobody. From then on the job refuses the Nifty 500 again, until a new first write.

**The user says yes to:** (1) twelve months of 2026 in the record, called worked out, not to be rewritten in silence afterwards; (2) 116 MB on R2, and
10 MB more each month; (3) is settled: January is live, next.

## What January 2027 is called

**Live, as for the other lists** (the user, 2 January, evening: "not by 29 Jan, but as others same date"). One constant says it: `RECORDED_FROM` in
`src/engine/extra_universe.py`, now `"2027-01"`. January's row in the record reads `"origin": "recorded"`, the twelve months of 2026 `"backfill"`, worked out.
Tried before with `"2027-02"` on the same freeze: one word of one row differs, the returns and the evidence are the same. As a live month January waits
for a member without a close on 30 December and for a list changed after it; neither happened. A locked month is never rewritten, and a forced rewrite
always says "worked out": so `--force` is for the first write in January alone.

## The rehearsal

`python scripts/rehearse_january.py init --sandbox DIR`, then `fourth-list` (its arguments stand at the top of the script). It makes the first write, the nights of
28 and 29 January and 1 February, the freeze of January for all lists, and that freeze again with each fault. On 2 January it took 3 min 40 s and ended `ok`:

- First write: twelve months as in `months_2026.csv`; December's evidence holds January's 20 shares and weights of `january_2027.json`.
- January was locked for all four, and the 20 shares were those December's evidence holds. Combined ended with December and gets no month.

| Fault put in | The Nifty 500 says | The other three | The cure |
|---|---|---|---|
| A member without a close on 28 January | `1 Nifty 500 member(s) without a close: AADHARHFC` | January as without the fault, to the last digit | The price comes; the next night's run locks the month |
| NSE's files changed on 29 January, no notice | `NSE's list changed after the signal night of 28 Jan 2027 with no notice on record (AXISCADES in, AADHARHFC out)` | the same | Find NSE's notice. Once the nightly reader or `data/reference/membership_accepted.json` has it, the run goes on |
| December's evidence file is gone | `the evidence file of 2026-12 is not in ...` | the same | Read it from R2 again; never lock without it |

All three stops are new. The same rehearsal on the code before them (commit `230adfcf`) ended `FAILED`: January was locked in spite of each fault.

**Not rehearsed:** storing on R2 and reading back from it (the copy has no keys, so the other lists' December evidence was not compared either), the job on
GitHub itself, and the pages. A Nifty 500 that stops turns the night's run red (PLAN.md, 1.7); the other lists' months are saved before that.

## The way back

- **Before the first write:** nothing to undo; the job refuses the Nifty 500 and goes on with the others.
- **After it:** as above. A reader sees no change either way: the new pages count the twelve months themselves while there is no file, and show the same figures from it.
- **January does not lock by 6 February:** the cause is in the freeze step's log. Cure it and start the job again. In March it would lock January and February together, with no proof
  of February's portfolio but the plan saved on 28 January.
- **Not ready by 25 January:** the first write waits, January's 20 shares stay proven by GitHub, and March's portfolio is the first live one: the constant becomes `"2027-03"`, and the
  box takes January in as well (its month is checked in `monthly_track_record.yml`).
