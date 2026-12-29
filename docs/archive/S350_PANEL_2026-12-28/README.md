# The panel that designed the new look from the data (S237, S350), 28 December 2026

Specialists who had not seen the site worked from the data only (user, 28 Dec 2026). Working papers, as written; nothing here is a page or a rule.

| Paper | What it is |
|---|---|
| `data_expert.md`, `data_scientist.md`, `strategist.md`, `fund_manager.md` | Round one: what the data holds, 14 insights, what a reader asks, what a fund manager needs |
| `statistician_round2.md` | **Read before `market_historian.md`, `company_analyst.md` or either expert's own counts:** 36 facts approved with their wording, what was struck or changed, and what was not tested |
| `statistician.md` | **Read this first.** Every claim tested again; what may be used, in which words, and what was struck |
| `design_a.md`, `design_b.md`, `design_c.md` | Notes of three rival Dashboards. **The user liked A, 28 Dec 2026** |
| `critic.md` | The three designs judged as a retired teacher, a young trader and a fund manager would (A 34, B 29, C 36 of 50): build A, with C's versions for other days and warning box |
| `current_dashboard_list.md` | Today's Dashboard as a plain list of 39 items, for the panel to mark add, covered, leave out or elsewhere |
| `market_historian.md` | Round two (S350): the dropped ideas tested on prices from 1996, and 18 new insights. Checked: `statistician_round2.md` |
| `company_analyst.md` | Round two: results days, founders' stakes, new shares, listings; 14 insights. Checked: `statistician_round2.md` |
| `list_marks_designer.md` | Designer A's marks on the 39 items and answers to the critic |
| `list_marks_fund_manager.md` | The fund manager's marks on the same items, made alone. The two agree on 30 of 39. His own counts (†) are checked in `statistician_round2.md`, section 3 |
| `page_marks_designer.md`, `page_marks_fund_manager.md` | What each says today's page does better, after seeing it |
| `V2_BRIEF.md` | What version 2 of Design A must hold (29 December) |
| `critic_v2.md` | A new critic on version 2 (29 December): not ready, one round of repairs |
| `BALLOT_design_d.md` | **Design D** (user, 29 December): the best of A, B and C, each part voted on by the panel, then A against D |
| `D_BRIEF.md`, `votes_design_d/`, `BALLOT2_design_d.md` | What the panel voted into Design D, all ten votes with the statistician's gate, and the second ballot on eight new ideas |
| `rulings_design_d.md` | One definition for each figure where two designs differed; the new ideas checked |
| `critic_design_d.md`, `statistician_design_d.md` | Design D checked before it meets A (29 December): 13 faults; 20 wordings to change, no figure wrong |
| `statistician_confirm.md` | The repaired Design D read again: today's view in full; the other days only searched for old wordings (then read in full: `statistician_other_days.md`) |
| `statistician_other_days.md` | Design D on its other five days (buying day, list evening, bad week, late, missing), all three lists: 12 faults, sums and dates right. Fault 1 was counted again: 57% to 64% by how close falls are grouped, so the page says "about 6 in 10" |
| `COMPARE_a_against_d.md`, `votes_a_against_d/` | **A against D** (29 December): the marking sheet and all twelve judges' papers (M is A, N is D) |
| `BRIEF_repairs_phone_theme.md` | What the repairs, the phone layout and the theme file must do |
| `design_d/` | **The chosen Dashboard** (29 December, repaired, with its own phone layout): `dashboard.html` opens by itself, no network; `?day=` and `?list=` choose a view. `src/` builds it, `facts/` holds every figure it uses, `src/jump.js` tests that no chart moves. The build script's paths are a scratch folder's |
| `code/` | The coordinator's checks, as text (their paths are a scratch folder): the signals retested, places and nearest rule, the middle share, momentum indices |
| `comparison_39_items.md` | **The user's decision on each item**, with what the user asked for earlier beside the experts' marks |

The strategist's December figures were built on November's shares; the statistician's section 3 corrects them. In `statistician.md` 4.1 the 50-day question
is settled: a holding under its 50-day average alone is not sold (`exit_watch.qualified_ranks`). The December purchases followed the ranks of 30 November under the rule of that day.

**NSE's results dates are not announcement dates for the quarters ended March 2013 to December 2018** (later paperwork; found and confirmed 28 December 2026: Infosys, March 2017 quarter, 21 June in the list, reported in April).

## A against D, 29 December: twelve judges, all for D

Three of the twelve (`fresh_*`) had seen neither page before. Average mark out of ten:

| | A | D | D ahead / level / A ahead |
|---|---|---|---|
| Beautiful | 7.1 | 7.9 | 10 / 2 / 0 |
| Clear in ten seconds | 6.5 | 8.4 | 12 / 0 / 0 |
| Useful | 6.1 | 8.0 | 12 / 0 / 0 |
| Insightful | 5.8 | 8.8 | 12 / 0 / 0 |
| Honest | 6.7 | 7.8 | 10 / 2 / 0 |
| On a phone | 7.4 | 6.0 | 1 / 2 / 9 |

How sure, on average: 79 of 100 (68 to 88). The judges are models, not readers, and nine of them had worked on the designs or checked them.
