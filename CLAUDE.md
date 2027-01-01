# Working in this repository

This is the NSE Momentum Terminal: ranking, backtests and a track record on
Indian equities, fed by NSE, Screener and other price sources. The prices are
the product, so **data correctness comes before features**.

## What to read (S312)

Read what the task needs, not everything. Search the long files; do not read them whole.

| Task | Read | Search only (`grep`) |
|---|---|---|
| Any | The rows of `docs/TODO.md` for your S-number or topic (what is open, what was promised); the whole file only to choose work | `docs/archive/` |
| Continuing or handing over a stream, or merging | `docs/HANDOVER.md`: who is working, what waits on the owner, dated checks | |
| **Any work on data, always first** | `docs/DATA_CORRECTNESS.md`: how data is checked, which sources are trusted for what, the decisions taken, the index of explained findings | `docs/DATA_FINDINGS.md` for the ticker, file or symptom, **before** investigating it |
| Prices, corporate actions | also `docs/PRICE_PIPELINE.md` | |
| Where a dataset lives, who writes and reads it | | `docs/DATA_CATALOGUE.md` for the file's name |
| A backtest, a rule or a strategy, **before running or proposing one** | `docs/BACKTEST_RECORD.md`: what was tested, every result, the closed questions | `docs/archive/S329_STUDY_REGISTER_2026-12-25.md` for the idea |
| Index membership | also `docs/MEMBERSHIP_FROM_NOTICES.md` | |
| The three universes | also `docs/THREE_SYSTEMS.md` | |

Before redesigning a page, read `docs/PAGE_DESIGN.md`: the content, table,
chart and data-check rules the Dashboard redesign settled, with their sources.

Two project skills hold these as steps (owner, 28 Nov 2026: "We must have advanced skills for data, design"):
`.claude/skills/page-redesign` for any page change (the inventory, the owner's rules, a before/after list) and
`.claude/skills/data-check` for any figure or dataset.

## Rules that have been decided

- Judge a fix by independent evidence (a different source, dated, quoted). A
  check that reproduces our own numbers, or text pasted from another tool, is a
  lead, not evidence. Say what was not checked.
- Do not change a price by hand. Fix the rule, or add a `data/nse_prices/notes.json`
  correction with its evidence, then rebuild the long file and run the audits.
- NSE's files do not list a security on days NSE did not deal in it; BSE's
  bhavcopy (`scripts/bse_bhavcopy.py`) says whether it traded. Check both
  before calling a gap a halt or a download fault.
- **"Not available" is a finding to be proven** (owner, 27 Dec 2026: "See how lazy you was for not trying alternative methods or workarounds
  ... Remember it and save it"). One refusal is not an answer. Before writing that a figure or a source cannot be had, try and list: a
  browser's full header set (a **current** User-Agent, Accept, Origin, Referer, `Sec-Fetch-Site`); the owner's other repositories, which may already
  read that source; the company under its later names and codes; its own annual reports, its buyer's reports and the merger terms.
  Work a lead to its end before opening the next. BSE's API was called closed for days: a current browser version and three headers opened it
  (`scripts/bse_api.py`: daily prices since 1991, volume since 1996, reports and dividends, companies that are gone included).
  A CAPTCHA, a login or a block on this environment is still put to the owner.
- This repository is public, and some price sites let us use their data only if they are not named (owner, 2 Oct and
  24 Dec 2026). Write "SS" and "source B" in code, docs, commits and pull requests; their addresses live only in GitHub
  secrets (`SS_BASE_URL`, `SOURCE_B_BASE_URL`). `tests/test_unnamed_sources.py` fails when a name comes back (S323). What is
  already public stays: no renaming, no history rewrite, no new repository (owner, 24 Dec: "they messaged OK to keep as it is").
- Anything promised in a conversation goes in `docs/TODO.md` the same day, with
  how we will know it is done. The reply that promises it names the row's S-number and its date (owner, 29 Dec
  2026: "Many time you tell such but not putting it in to do"). A line inside another row or an archive file does not count.
- A redesign removes nothing silently (owner, 28 Nov 2026: "I am talking about silent drops by you"). Each
  redesign preview comes with a before/after list of its sections and figures, checked against
  `docs/PAGE_INVENTORY.md`; anything left out is named for the owner's decision. Approving a preview approves what
  it shows, not what was taken out.
- Before calling a choice "decided by benchmark", search `docs/*_REQUIREMENTS.md`, `docs/PAGE_DESIGN.md` and TODO
  for an owner rule on it (28 Nov 2026: S237 G4 put source lines under every chart against his 20 Nov "Let's not
  show source", and had to be reverted).

## Suggesting (owner, 23 Nov 2026)

When the owner plans something or asks a question, look for a better way to reach the goal, not
only an answer to the question as asked. Offer one or two alternatives that change the approach
(example: the owner asked about Gemini writing page text; the better way was templates drafted
offline, approved once, filled by code, S203). Mark each as a suggestion, give its cost and what it
gives up, and say which you recommend. Skip it when nothing better exists; never pad with options.
Improve wording on pages and in docs whenever you touch them.

## tipsheet.markets may be copied (owner, 28 Nov 2026)

"We can copy, it is by my friend only who works at Zerodha. We worked together and I have his go ahead."
Owner, later the same day: "this is one of its personal project not a own by zerodha": the site is its author's own, so his go-ahead covers it.

- Layout, chart forms, table design and wording may be taken from tipsheet.markets as they stand (S237), with the
  page or pattern it came from noted in the TODO row or the PR.
- Still not taken: its name, logo or anything that would make a reader think our pages are Tipsheet's or Zerodha's.
- The permission is the owner's word, recorded here; a written note from its author, if the owner gets one,
  goes in `docs/archive/`.

## Decisions when the owner is away (owner, 23 Nov 2026)

"Don't stop work ... If you want to continue working and make things ready, and I am not available, you can always benchmark with
good websites and move ahead, in most cases I will support you. There might be few where some decisions may get reverse but I am ok
with it. You can take other agents support for your decisions if needed."

- A choice that would wait for the owner (a wording, a rule, a number, a layout) is taken by benchmark instead: what established sites
  and design systems do, dated, linked and quoted (as `docs/archive/S193_BENCHMARK_HJ_2026-11-23.md`). A second agent may review the
  choice when it is close. Where the benchmark goes against a decision the owner already took, keep the owner's decision.
- Record each such choice in `docs/TODO.md` as "decided by benchmark, owner to confirm" and list it in `docs/HANDOVER.md`'s
  pending-approvals list with the evidence, so a reversal is cheap. Then build it and move to the next item; do not stop.
- Still not taken alone: anything that moves published ranks, the frozen track record, or money in the model book (for example #638).

## Working on a change

- Branch, commit and push to the branch you are given; open the pull request as a
  draft. **Merge without asking once CI is green on the PR's current head** (owner,
  23 Nov 2026: "Do not take permission if CI is green henceforth and merge it"). Check
  the head yourself (a notification can name an earlier commit), squash-merge with
  `expectedHeadSha` and your own `commit_title` and `commit_message` (GitHub's default
  body copies every commit's message; one `[skip ci]` in it skipped main's checks after
  #770 and #836), and read Production QA after. Owner decisions on what a change
  does (a page's wording, a rule, a number) are still the owner's: this is about the merge.
- After a squash merge, restart the branch from `main`; push with
  `--force-with-lease`.
- Tests: `python -m pytest tests -q`. Lint: `ruff check`. A data file the
  nightly sync writes (`data/`) is not edited by hand.
- Update `CHANGELOG.md` for a user-visible change and `docs/TODO.md` for the
  state of the work.

## Saving resources (owner, 22 Nov 2026: batch and saving measures for all new changes)

Every push to a pull request reruns the full validation (jobs side by side since S315; `v1-full-validation` is about half of
all Actions minutes), and every session reads the docs above, so text and pushes cost real resources.

- **Batch.** Finish a change locally (code, tests, docs, TODO, CHANGELOG), run the checks, then push
  once. Do not push small follow-ups one at a time; collect them and push together. Before pushing a
  docs-only fix to an open PR, ask whether it can wait for the next push.
- **Open the PR last** (owner, 23 Nov 2026). CI runs only on a pull request and on main, so commit
  and push to the working branch as you go and open the PR once the batch is finished. Every push to
  an open PR is a full run, and every merge is another on main.
- **One PR per decision round, not per item or document.** Items that are ready together go in one
  PR (S213 and S218 would have been one; item B one, opened when done). A TODO or handover update
  rides in the PR of the work it describes. Keep apart only a live fault on the site (it goes out
  alone, at once) and an item still waiting for the owner. Cap a batch at about a day's decided
  work, so a Production QA failure after the merge has few places to look.
- **Run CI's checks locally before opening the PR:** `pytest`, `ruff`, `headless_smoke.py`, and
  for page changes the number, glossary and requirement audits (`scripts/number_format_audit.mjs`,
  `glossary_audit.mjs`, `check_dashboard_requirements.mjs`), so the PR's one run passes.
- **Keep the docs lean.** A TODO row holds the requirement, how we know it is done, and a one- or
  two-line status with run IDs; the narrative goes in the PR or `docs/archive/`. Do not paste logs or
  long evidence into TODO rows.
- **One living handover** (`docs/HANDOVER.md`, S201): update it in place instead of writing a new dated file. It holds only
  what is open: an answered question or a finished check leaves it for its TODO row (S312).
- **The required docs have a size limit** (S312, `tests/test_doc_references.py`): such as HANDOVER 30 KB, DATA_CORRECTNESS 40 KB. Over it,
  move text to `docs/archive/` or `docs/DATA_FINDINGS.md`; do not raise the limit.
- **Do not wait by polling.** Use the PR's events; re-read CI only when an event says it finished.
- **Before adding a job, a schedule, a dataset or an R2 copy,** name who reads it. Nothing is written
  that nothing reads (S195 §4).
- TODO.md stays under 40 KB (S298, done 14 Dec: 303 KB on 9 Dec, 38 KB after). Keep a row's status to one or two lines
  (about 650 bytes); the long text of 14 Dec is in `docs/archive/TODO_NOTES_2026-12.md`. S199-S202 and S298 are done (`docs/archive/TODO_DONE.md`).
