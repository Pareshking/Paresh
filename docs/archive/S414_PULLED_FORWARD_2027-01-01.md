# S414: what was planned for 2 to 11 January, and when it is done now

User, 1 January 2027, 17:30 IST: "Lots of work was planned earlier after December freeze and website going live after that also till 9 Jan can be preponed now"; ten minutes before:
"Anything which is planned for later also needs to be finished". Every dated check of `HANDOVER.md` and every TODO row with a date up to 11 January is in one of the three lists.
**A** is the first account, **B** the second, **L** the lead's session. An item moves only when the one above it in its list is clean: nothing goes in beside the twelve pages that could hide where a fault comes from.

## 1. Tonight, 1 January

| | What | Was | Who | Done |
|---|---|---|---|---|
| 1 | That day's prices, once by hand; every share's close compared with NSE's file | 22:37 | A | [x] 18:24: 1,603 of 1,603 |
| 2 | December locked, one start | 23:50 | A | [x] 18:45 eight, 19:16 the other two (#916) |
| 3 | The full read of the lock: S185, S272, S276, S278, S286, S160, S111, S188 (g) | 3 and 5 Jan | B, A | [x] clean: B 18:50 and 19:17; lead before 19:00 |
| 4 | The practice books' first month | 3 Jan 09:43 | L | [ ] |
| 5 | S358: the plan saved on 31 December against the trades booked | after 5 Jan | A | [x] 20:22: 24 sales, 24 purchases, all names equal |
| 6 | r2, r3, r4 merged, switch off; the file of a reader's own test | 2 Jan 03:05 | A, B reads | [x] 19:28, 19:48, 19:58; each read clean |
| 7 | S412's five jobs | 2 Jan morning | A, B reads | [x] all five green; the price history 22:44 |
| 8 | S332: the repository's weekly copy, first run of its job (in place of the copy by hand of 4 Jan) | 3 or 4 Jan | A | [x] second run green |
| 9 | S402, S375: old and new ranks, January's books and records with the single price file, on 1 January's closes: the table for the user | after the weekend | B | [~] counted, B 18:54: nothing of weight moves; to the user |

## 2. Saturday 2 January

| | What | Was | Who | Done |
|---|---|---|---|---|
| 10 | The first January night: NSE's closes for Ultra Nano (S324), did NSE's list move the book (S330), .in behind .com (S319), year labels | 2 Jan 08:20 | A | [[x] Read 2 Jan, 08:00. No list changed on 31 December or 1 January (the last change is 30 December's), `held_back` is empty. Ultra Nano: 604 shares served, one without a close (ELCIDIN, not dealt in at NSE). Year labels right on the live Portfolio ("2027, so far", "FY 2026-27, so far", "since 31 Dec 2026"). The Nifty 1000 list beside its own index, first real day: 13,313.80 / 12,554.75 x (1 − 0.096%) = +5.9%, the page says +5.9% (S372). UPHOT has its 31 December close (1,505.00, 34 shares at NSE) and did not trade on 1 January at NSE or BSE. One job failed: the results calendar's second run at 03:49 IST (NSE answered no list, three tries); its run at 22:38 had succeeded (issue #926) |
| 11 | The user alone; six checks; everybody | 11:35, 18:00 | user, A | [ ] |
| 12 | S393: seconds and memory on the live site | 8 Jan | A | [ ] |
| 13 | S399: the Saturday job with its mend; 5paisa shows a table | 20:10 | A | [ ] |
| 14 | S227, the sector switch, the holes in NSE's closes, `momentum_health`, recovery audit (A3) | 4 Jan | L, A | [ ] |
| 15 | One table of questions for the user, each with a recommendation: row 9; S369 items 3 and 8; the charts that no longer answer a touch (S357); S410's practice book; NSE's closes for 57 more small shares (S351 rows 22 and 23 and S330: yes, 1 Jan, 20:40; the Data page's row for the Nifty 1000's momentum file: yes, 1 Jan, 20:20, S416) | 7 Jan | A, B | [ ] |

## 3. Before the final merge (user, 1 January, 20:28 IST: "wherever is pending and can be preponed must be done before final merge")

Until that evening these waited until the pages were on for everybody. Now they go in first, one pull request a group, each with its own full test and its own way back; the audit's mends (S415) are the last merge,
and then the user is told and tries desktop and phone. The audit itself runs on a copy that stands still, so nothing here disturbs it; what a group changes on a new page is looked at again with the mends.
First 1 (pages: rows 16 and 21, S411), then 2 (night jobs: row 16, S413 off), both before the evening's 22:30 IST; then 3 (rows 17 and 18); then 4 (row 19).

| | What | Was | Who | Done |
|---|---|---|---|---|
| 16 | B's finished branches together: S316 and S362 (a fetch already done is skipped), S171, S247, S258, S368 (one all-time high), SS's living store | after 5 Jan | A joins | [x] #922, 20:58 |
| 17 | #909 (S314: prices kept over a small change), after its open point: a wait with an end | 5 Jan 20:30 | A | [x] #923, 21:09 |
| 18 | S351 with S379, S380, S382, S384: the corrections of the old pages. They are the way back, so they should be right too | 7 Jan | A | [x] #923, 21:09 |
| 19 | S209 (#883, #889, #915: pinned versions), S319, E6, E10, E11, J6 (documents, second pass) | 7 Jan | B builds, A joins | [~] #909's change is in by #923; #883 and #889 closed; #883's versions wait in #915, for three clean days |
| 20 | S330 and S413 built; S330's merge needs the user's yes | 11 Jan | B | [x] S330 with the user's yes in #922; S413 in it, off |
| 21 | S339, S411, S394's trial, S360's test | 6 to 15 Jan | B | [ ] |
| 22 | S390 by the user's rule of 1 January, 18:00 IST (a buy waits for its sale, never over 20): figures, then built; starts with February's book | after 10 Jan | B | [ ] |

## 4. What cannot be moved, and why

| What | When | Why |
|---|---|---|
| Saved files deleted (S405, S406; the old asset of S198) | after three days live and clean | The user's own condition of 1 January |
| Two tests of Screener at full speed (S326) | 9 and 10 January | A refusal could hold back the prices of Monday 4 January, the new site's first normal evening |
| The pages read on real evenings (S367), the first normal night | 4 to 6 January | They need trading days; 1 January is the first of them |
| Prices on time by the outside clock (S252), GitHub minutes (F10) | 8 and 15 January | Counts of days |
| The live ranks, the record or the books changed (S402, S390) | after the user's yes | Old and new figures first |
| New versions of Streamlit and numpy (#915, part of row 19) | after three days live and clean | Every browser test of the new pages ran on the versions of today; a new one could break all twelve at once and gives a reader nothing |
