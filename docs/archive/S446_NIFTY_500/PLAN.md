# The plan: the Nifty 500 as the fourth system (S446). No code yet

93 files of the program and 106 test files name the systems (counted at commit `c3ffa82a`, without `docs/` and `scripts/research/`). Most need
one more entry in a table. The dangerous ones stand first. Tried on 2 January with the real files in a scratch folder; nothing in `data/` was written.

## 1. The monthly freeze: what goes wrong, and the cure

| | Risk, as seen | Cure |
|---|---|---|
| 1 | **A key the code does not know becomes another system, in silence.** `systems.membership_for("500")` gives Combined's 1,174 companies. With "500" added to the name tables alone, the freeze's dry run ended without an error: twelve months of Combined's companies under the Nifty 500's name (December −11.9% instead of +1.0%). `extra_members` and `system_universe` (`extra_universe_loader.py`) fall through too | First of all: an unknown key raises in these three. A test for each |
| 2 | **December 2026 would be marked "recorded"**: a first freeze in January marks the month just closed so. It was worked out | The twelve months are written once with `--force --note "..."`: tried, all twelve then read "backfill". Better: a date per system in `systems.py`, "recorded from", which cannot be forgotten |
| 3 | **January's 20 could move before they are locked.** The freeze compares them with those formed then only if December has its evidence file; without one it says "not compared" and goes on | Write 2026 in January with its evidence files (9.7 MB each, 12 of them). Tried: December's holds January's 20, equal to `january_2027.json` to the fourth place. February's run then checks January by itself |
| 4 | **The wrong price frame moves January to August 2026**, by up to 1.4 points a month: the freeze adds the smaller companies for any system that is not the 750 or the 1000 | `update_track_record.main` and `precompute_systems.run` take the Nifty 500's own list |
| 5 | A member without a close is left out in silence; only the Nifty 1000 refuses | The same refusal. All 500 had a close on 30 and 31 December |
| 6 | **The list on the signal night:** the Total Market and the Nifty 1000 follow NSE's notices, the Nifty 500 is recorded as NSE serves its file, which can change after the night's run | `index_notices.part_lists` applies the notices to the 500 already, for a check: make it the recorded list (`update_membership_history.py`, `check_index_anchor.py`) |
| 7 | A failed fourth freeze turns the night's run red and skips the parity check; the Total Market's record is safe | Accepted: the alarm is wanted. It goes last in the loop |

Files: `monthly_track_record.yml`, `update_track_record.py`, `systems.py`, `extra_universe.py`, `track_record_r2_copy.py` (else the ledger has no second copy),
`replay_frozen_month.py` (words). The rule itself is one table for all systems (`RECORD_CONFIG`): nothing to change.

**Answered by the user on 2 January, evening: January 2027 is live, as for the others** ("not by 29 Jan, but as others same date"). The advice
below was the other way and is kept as it was written.

**For the user:** what is January 2027 called? Its shares were fixed on 2 January, after their purchase. Recommended: 2026 and January "worked out",
live from February's portfolio (decided on 28 January, bought on 29 January). For the other three January is live.

## 2. The rest, in groups

| Group | Files | What each needs |
|---|---|---|
| Night | `daily_sync.yml` (two loops), `precompute_systems.py`, `build_momentum_health.py`, `system_momentum.py`, `datasets.py`, `r2_retention.py`, `r2_inventory.py`, `nse_compare.yml` and `.py` | One entry each: `rankings_500.parquet`, `momentum_health_500.csv`. No new price is fetched: all 500 are in the 750 |
| Prices, labels | `sync_former_member_prices.py`, `former_members.py`, `nse_classification.py`, `classify_missing.py`, `sync_nse_prices.py`, `index_rules.py` | NSE's own labels, as the 750's. A test rather than a change |
| Shell, old pages | `app.py`, `system_param.py`, `model_plan.py`, `stock_lines.py`, `watchlist_lines.py`, `canonical_book.py`, 13 of `src/ui/views/` | An unknown name raises here, so gaps show at once. Only what the new pages still call; the old pages get no fourth button |
| New pages, figures | `newlook/lib/`: `systems`, `everybody`, `yardstick`, `book_figures`, `stock_words`, `names`; the figures of Dashboard, Actions, Portfolio, Screener, Stock, Watchlist, Data, Guide | Two tables, `LISTS` and `ORDER`. `guide.py` unpacks exactly three lists and stops at a fourth. In `ORDER` the 500 must come last: all its shares have a place in the 750. Beside it stands the Nifty 500, from the first day |
| New pages, drawing | `theme.js` (`?list=nifty500`), `page.html` of 4 pages, `page.js` of 7 | One word each in small tables, and the sentences that count: "What are the three lists?", "the other two paper lists" |
| Checks | `v1-full-validation.yml`, `headless_smoke.py`, `link_crawl.mjs`, `canonical_parity_check.py`, `production_qa.py`, `rehearse_january.py`, `rehearse_pages.mjs` | The fourth key. A longer crawl of the old pages |
| Tests | 106 files | New: points 1 to 6, each a test that fails today |

## 3. Four names in the switch at 360 px

Measured with the theme's own letters in a browser; 328 px of room, no letter made smaller.

| Names | Needs | |
|---|---|---|
| Total Market, Nifty 500, Nifty 1000, Smaller | 345 px | 17 px too wide, the last name stands outside |
| **Total, Nifty 500, Nifty 1000, Smaller** | fits, at 320 px too | Recommended: "Market" is hidden on a phone, as "companies" is today |
| Total, 500, 1000, Smaller | fits | Not taken: bare numbers say nothing to a new reader |

From 1,200 px all four full names fit (487 px). With letters 25% larger the recommended row is 38 px too wide (today's three: 8 px): it must then break into two rows.

## 4. The order of work, and the rehearsal before 28 January

The record job in detail (the first write, the rehearsal and its result, what stops the Nifty 500, the way back): [REHEARSAL.md](REHEARSAL.md).

| By | Step | Done when |
|---|---|---|
| after the opening | Part A: point 1, then systems, freeze, night, tests. No page names it | The three others' rankings, portfolios and months are the same to the last digit, before and after |
| 12 January | The night job ranks the fourth | Three nights in a row; its January equals the file here |
| 14 January | 2026 is written, with evidence, marked worked out | Ledger and `months_2026.csv` equal; December's evidence gives `january_2027.json` |
| 20 January | Rehearsal in a sandbox (`rehearse_january.py`, the 500 in its `SYSTEM_KEYS`): the nights of 28 and 29 January and the freeze of January, made-up prices. Faults put in: a member without a close, a list changed late, no evidence file | January freezes for all four; each fault stops the 500 alone and says why |
| 25 January | Part B: the pages and the switch, at 360, 390, 1,200 and 1,440 px | The user has seen them |
| 28 January, evening | The fourth plan is saved on GitHub before its trades, as on 31 December (S358) | A file with GitHub's time |

Way back: out of `LISTS`, it is off the pages at once; its ledger stays and hurts nobody. If part A is not rehearsed by 25 January, it waits for
March's portfolio; the 20 shares saved here remain.

**Not checked:** memory and speed with four systems open at once (to be measured before part B), the night's length, the test files one by one.
