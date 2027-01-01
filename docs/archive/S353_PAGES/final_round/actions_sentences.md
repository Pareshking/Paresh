# Actions: words typed by hand that hang on the day (S367: in January code fills each)

Files: `work/fin_actions/src/actions.body.html` (B) and `actions.js` (J). **L** = leave, **C** = come in, **E** = L − C, places that stay empty. Numbers to twelve in words; one share by its name, more by their number.
**Filled by code now, both ways round:** heading, sentence, scale and names of "Since the last change"; why a share leaves; calendar; room; the plan; orders; foot (shares ranked, gaps).

## One rule for many

| Rule | Where | Today | Opposite · none · all · tie |
|---|---|---|---|
| **1 Headline** | B, `h1`, three lists and 28 December | "If decided tonight, none of the 20 would leave." "two would leave and two would come in" | one: "X would leave and Y would come in" · E > 0: "… six would leave and only two could come in. Four places stay empty." · L = 0 and C > 0 (a place was free): "none would leave, one would come in" · L = 20: "all 20 would leave" |
| **2 Day of the check** | B, `h1` (4), J `BEFORE`, `B.push('2026-12-30' …)` | "To be decided on Wednesday." 30 and 31 December, 28 and 29 as evenings before | weekday of the check; the evening before: "tomorrow"; more than six days off: "on 28 January". On the check evening: "Six leave, six come in. Decided." · L = 0: "None leaves, none comes in. Decided." After: "Done: …" · L = 0: "Nothing was traded." |
| **3 Evening to compare** | B, J: `NOW`, `MONTH`, `MONTH3`, every "24 December", "23 November", "24 September", the names of the evenings, `dated()` | 24 December, 23 November | date of the file; one and three months before it, the last day with prices |
| **4 "Tonight" sentences** | B `#line`, `#why58` | "None is shown leaving tonight, so none would come in." | L = 1: "One is shown leaving, so the first in line would come in." · L > 1: "Three are shown leaving, so the first three in line would come in." · E > 0: "… but only two pass the filters." On a made-up or past evening: "On 24 December …" |
| **5 How often a plan held** | B, `.sure` beside the calendar (2) | L = 0: "Tonight names nobody. Of 100 shares that did leave, 23 had not been shown three evenings before." | L > 0: "Seen two evenings before, of 100 shown leaving 84 did leave; of 100 shown coming in 69 did." 23, 84, 69, "three evenings": row of AC2 for tonight's distance. "never, at 61": "at 5 of 61" one evening before; the count grows by one a check |
| **6 What little room meant** | filled by code now (J `little()`) | "of shares with under 5% to fall, about 3 in 10 did leave at the check (84 cases); with 5 to 10%, 14 of 100; with more, 4. Three evenings before" | row of AC4 for the distance; no row: the line goes; under 5 of 100: "fewer than 1 in 10" |

## One place each

| Where | Today | Hangs on | Other cases |
|---|---|---|---|
| B, "So quiet a plan is rare" | "at all 61 past checks", "seven of 202", "at four of them" | L = 0 on 24 December | L 1 to 2: "Past a line is not yet out. … 16 of 100 were back inside" (28 December has it) · L of 9 or more: "So many are rare", from AC22 (8 in 10 checks: 2 to 8) · else leave it out |
| B `#climbers h2` | "12 of the best 20 places have changed hands since 23 November." | count of climbers | 0: "The best 20 are the same as on …" · 1: "One of the best 20 places has …" · 20: "All 20 …" |
| B, below it | "That is about the usual number." | 12 against 9 to 14 (8 in 10 months) | under 9: "Fewer than usual." · over 14: "More than usual." |
| B, below it | "Glenmark climbed from 56th to 9th, Force Motors from 198th to 16th; Sigma fell from 6th to 50th." | the two longest climbs, the longest fall of the model's own | nobody of the 20 fell: leave the half sentence out |
| J `climb`, how to read | "The seven on the list are inside the three lines and stay." | held among those that fell, and still inside | 0: "None of them is on the list." · 1: "The one …" · some past a line: "Five of the seven … stay; two would leave." |
| B `#why58` h2 (2), text (3) | "Why does the 58th stay while the 8th waits?" Shyam Metalics, Navin Fluorine; 28 December: 69th, 9th | lowest place inside, first in line | first in line stands lower than all inside, or nobody in line: leave the part out |
| B `#line h2` | "none comes in unless one leaves" | the rule | E > 0 last time, so a place is free: "Next in line: three places are free." |
| B `#since` | "One month says nothing about the next." "Over 60 past checks it came out level." "29 times"; J `#sixty` 29 of 60 | days since the change; AC6 | under 15 days: "Three weeks say …" · the range no longer holds zero: "… came out ahead / behind" · the count grows by one |
| B `#acting`, `#new`; B check evening "The old lines" | "From 30 December 2026 it falls …", "New lines from the check of 30 December", "four stay only because of the new lines: …", "This note goes after 31 December." | date | after 31 December `#new` goes, as it says; "The old lines" goes with the example of 30 November |
| B `#early`, `#missed` | "no real check has run under the new lines yet" | real checks since 30 December | from tonight: "one real check has run …"; then the number |
| B `#early`; J `month` | "5 of 61", "never", "61 of 100", "69"; "on 21 December the plan would have shown …; on every other evening …, nobody" | AC2, AC14; AC1 | several evenings: "on 5, 9 and 14 January …" · every evening: "on every evening" · none: "on no evening of this month" |
| B `#done`, card "One price all day" | "3 of 44", Sigma, HFCL, STL Tech, "In three live changes", 1.6%, 7 of 100, 0.6% | AC18, AC19 | 0: "None of the 56 live trades met a price limit." |
| B, card and `#missed`, `#late` | "30 of 60", "level on average"; "1 to 2 points a year behind", "not proven" | AC11, AC12 | outside chance: "came out worse / better", with the range |
| B `#amount` | "On 28 December Cupid frees 4.9%, Navin Fluorine gets 4.7%"; "28.04%", "a sixth", "4.67%"; "1 October"; "30 March 2027" | that evening's plan; last change; last and next reset | L = 0: leave the line out · the 5% limit binds: "each gets 5%, the rest stays in cash" |
| B `#book` (2) | "Chemicals from 4.7 to 9.4%, everyday goods from 9.4 to 4.4%" | the two largest moves | L = 0: "Nothing changes." |
| B `#qualified` | "210 of the 750", 280, 47 in February 2025, "All 210", "Every past list found its 20" | AC21 | under 20: the headline of the made-up evening |
| B `.box` (smaller companies) | Ratnaveer, ₹514.55 to ₹296.45, 42%, three sessions, "23 and 24 December" | a leaver that stood at its limit all day | none: no box · one that could sell again: gone |
| J `dates1`, `dates2` | "nothing before 31 December"; "The first is Kotak Mahindra Bank's results on 23 January"; "looked up on 28 December" | results_calendar.csv, corporate_actions_recent.json (reach is filled) | some: "Two before 31 December: X, results on 29 December; …" · file missing: is there |
| J `own` | "about 90 of the 750 are inside on 24 December", "two of 20", "none to five", "half … rose", "54 of 100" | AC8, AC9 | by count |
| J `own`, 28 December | "except the model's 20 and Navin Fluorine" | only the example | goes with it |
| B check evening | "tomorrow's close", "The other 14", "Example, under the old lines"; `CAME`, `FREED`, "4.67%", "all six", "a sixth" | L and C of the check | the words "six" in the orders come from two lists of six; other numbers need both counts, and L ≠ C two lengths |
| J `SAMPLE`, button, file name | "Download the example of 30 November", `example_orders_30_november_2026_…` | past check or tonight's | tonight's: "Download the order file", `orders_30_december_2026_…`, and "not for sending" goes |
| J `evnote`, `E` | "You see the check of 30 November 2026, one that really happened." | which examples are kept | goes when the examples go |
| B `nobook`, `ended`, `few` | October 2026; "ends with December 2026"; "six … two … four" | states a list can be in | `few` becomes rule 1 with E > 0 |
| B foot, "Where a name leads" | "This file stands alone, so they end here." | only this file | goes when the names are links |
| B "(the Nifty Total Market began in October 2021)", "since November 2021" | first check | fixed | stays |

**"Six" typed inside code** (J `desk`, `filebox`): "All six", "Freed by the six that leave", "The six purchases cost …", "None of the six": needs L and C, and the singular: "Freed by the one that leaves", "It is held".

## After the four experts (31 December 2026; A1 to A5, and the line on luck)

| Where | Words | Hangs on | Else |
|---|---|---|---|
| J `lim()`: beside the room of the two nearest shares in the picture, in the plan, under the name in "All columns" | trading limited since 11 Dec | `LIMITED` (data.py): series BE or BZ in the exchange's file on the last day, and the first day of that run; all three lists | not limited: nothing · longer than eleven months: with the year. On 28 December it stands on the file of the 24th |
| J `room()`, computer and phone | It leaves at a check: past 90th place, more than 20% below its one-year high, or below both averages. | the three lines | - |
| J `climb()`, under both pictures | Places here count all 750. | count of ranked shares (`U750`) | - |
| J `since()` | Since the trades of 1 December they rose ... | first day of the series | - |
| B `#late` (stays), `#new` (goes after 31 December) | From 30 December it checks a day earlier; that this did better may be luck. | fixed: a decision of the test | goes when a year of checks has run |

## After the vote (31 December 2026; V1, V9, V26, the fourth trade, the fault)
Filled by code (`limits()`, `queue()`, `planBox()`, `room()`, `cal()` in `actions.js`, from `exits.json`); typed are only the words around the figures.

| Where | Words | Hangs on | Else |
|---|---|---|---|
| Under the room (`below`), Total Market | When the 20% line sends a share out, the middle one is already 24% below its high, one in six 30% or more. Below its high, not below what you paid. | the 90 best at each check since November 2021, those past the line at the next (`exits.py`) | the part is the nearest of one in three to one in ten · other lists: no line, nothing was counted for them |
| `done`, `late` box (`atlim0` to `atlim3`) | Not always: at 4 of 44 live trades the share closed at its limit, at 3 of them it stood there all day. · One price all day: Sigma, bought on 1 October; HFCL and STL Tech, sold on 2 November. Only at the close: Sigma, bought on 1 December. | the live trades and the day's prices | all of them all day: "stood at its limit all day" · none: "So far, yes: …" |
| `done` (`limited`) | In limited trading a share closed at its price limit on 15 of 100 days since November 2021; otherwise on fewer than 1. Of 27 such trades one was stuck all day. | series BE or BZ, members of the month; the rule replayed since November 2021 | "none was", "two were" |
| An evening when none leaves and none comes in (`QUIET`) | "none" stands in the headline only. Calendar: "all stay", "All 20 would stay". Picture: "Nearest to a price line" in place of "Would leave tonight: None"; "The door opens only when one leaves." Plan: "Would stay", "First in line" | the plan of the evening | one leaves or comes in: the words of before |
| "Next in line" | fold: Navin Fluorine, 8th, would be the first to come in if a share left. | the same; folded in the two examples as well, whose lower half shows 24 December | one leaves: open, as before · nobody outside passes: "No other share passes both filters." |
| How the room is read | A row is a range of places, a column a range of room to fall, the least on the right. Inside a box the shares are only sorted by place. | fixed | - |
| `dates1` | Our lists show nothing before 31 December. | as above | - |
