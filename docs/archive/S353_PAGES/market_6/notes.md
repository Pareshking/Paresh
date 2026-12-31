# Market page: notes (29 December 2026)

Words: `src/build.js`, each sentence once (day texts: end of `src/market.js`). Build: `data.py`, then `build.js`. Checks: `check_figures.js`, `spoil.sh`, `check_touch.js`, `check_day.js`, `days.js`, `theme_check.js market`.

## The 38 items
| Item | Where it stands |
|---|---|
| 1 | gone; index level and date: reading line of the first chart |
| 2, 3 | headline and the paragraph under it |
| 4 | four tabs |
| 5, 7, 12, 18 | open: "How many shares rise" |
| 6, 8, 11, 17, 22, 25 | gone |
| 9, 10, 23 | open: "What changed in a month, in a year?" |
| 13, 16 | fold "How did the middle share do?" |
| 14, 33 | switch 200/50-day in the same part |
| 15, 19, 21, 35 | fold "New highs or new lows?" |
| 20, 31 | first screen |
| 24, 34 | third picture of "Large companies" |
| 26, 28 | leave for Indices (28 keeps a row in "What changed") |
| 27 | Guide; one line under "Short histories" |
| 29 | fold "Which sizes led?" |
| 30, 37 | foot |
| 32 | gone but the switch: the user decides |
| 36 | Screener, linked from the highs fold |
| 38 | `?day=missing` (all readings), `&only=index`, `count`, `highs`, `profit`, `dear`, `flow`, `gap` (one or more) |

## P18 to P33
| Item | Where |
|---|---|
| P18, P19, P20 | as P20b: fold "Do the 100 strongest shares still lead?" |
| P21 | same fold, last table |
| P22, P28 | fold "Does any sign say what comes next?" |
| P24 to P27 | open: "Who bought, who sold" |
| P30, P33 | "Large companies", pictures 3 and 2; P33 by size: fold of the 100 strongest |
| P32 | fold of the middle share |
| P23, P29, P31 | not in the facts file |

## Charts and what touch gives (finger, pointer, arrow keys)
| Chart | Reading |
|---|---|
| wait; price and profit; medicines | date, fall or change, level or price for profit |
| money by month | month, foreign (exchange, new shares), Indian |
| breadth, 2 averages, 4 periods | date, of 100, index |
| 100 bars | place, change, how many did worse |
| gap; sizes over 12 months; 100 strongest; monthly saving | date, every line's value |
| three pictures by size; small companies; dear or cheap | size, all its figures |
| earnings, fifths, industries, middle share, companies of 2010 | name, figures |
| highs and lows (week, day) | date, counts |
| back at the high; change since the record; stuck | group, figures |
| years kept; ten falls; every year; start month; gold | year or date, results |

The three small strips on the first screen do not answer; each links to the open picture that does.

## Changed against the table, and why
- Order: "Is it only mine?" before the gaps (coordinator). Small companies follow in Shares, not last: who holds a fallen share asks next whether it can be sold.
- "Every year since 2000" is open under the ten falls, with its own small heading, because case 3 lands there; its fold now holds only the quick fall. The ten falls count from a record, the years from a high of the same year; both say so.
- In the gap part the table stands before the picture.
- −0.9% for 24 December is worked out from the facts' index series (23,664 against 23,878.2); no claim holds it.
- 59 and 77 of 100 are 41 of 70 and 53 of 69; the counts stand beside them.

## Theme: what it lacks
- **For step 8: `frame` needs a `start` option for the arrow keys** (theme.js line 58, `value:o.rest?0:o.n-1`: a chart with `rest` starts at its first point). Until then my dated charts pass no `rest`, and `from()` in `market.js` sets the start elsewhere; it goes when the option is there.
- No part for a fold on every screen, for case cards or for several pictures under one heading: in `market.css`.

## Least sure of
- Length: 11 screens on the computer, 19 on the phone, folds closed.
- The gap part is still the hardest picture for the smallest answer.
- The figures check finds a wrong figure only if it stands nowhere in the claims named beside it: 9 of 10 spoiled figures were found (15 for 14 highs was not).
- Not tried: a real phone, Safari, a screen reader. Links to other pages have no target yet.

## Mended on 30 December (S371 to S377; table in `s371/final/market_mended.md`)
- The market is the Nifty Total Market. Counted again in `count/recount.py` (first on the Nifty 500: it gives the printed figures), written as claims in `src/facts_ntm.json` (`count/facts.py`), taken by `src/data.py` as `FACTS.N`. Build and figures: `bash count/all.sh`; sentences against the count: `count/check_ntm.py`; figures shared with Sectors: `count/pairs_sectors.py`; line lengths against the page before: `count/lines.js`; every view of the breadth picture: `count/views.js`.
- `breadth()`: 6 months to 3 years the Nifty Total Market, "Since 2009" the Nifty 500 with its own band. On the phone "record day" has a line of its own (14 px).
- "Above the 200-day average" is the site's count, from 160 closes (coordinator, 30 December: 38, not 37); the five sizes follow it now too.
- `spoil.sh`: 21 planted; `check_figures.js` sees 18, `check_ntm.py` the other three.

## Repaired on 30 December (statistician and critic; `s371/round/market_repaired.md`)
- **The day.** `market.js` changes the page's data before it draws (`?day=record`, `missing`), so an example goes the way of a real day. What has not arrived is read from the data (`MISS`); its sentences are written by `missing()`, with the figures of the day before (`FACTS.N.prev`, from `count/recount.py`). Words for a wait that is over: `theDay()`.
- **Pictures.** `held()` ends a line at the last figure held, `note()` says so under it, `safe()` draws each picture on its own. Labels in pictures come from the data. A year is open until no weekday is left in it (`OPENYEAR`).
- **Codes.** `count/recount.py` asks the lists of classes, values and profits under the old and the new code (`both()`): Gujarat Gas, HEG and ICICI Life had fallen out of the profits, Gujarat Gas also out of the industries.
- **New check:** `check_states.js days 390`, `days 1280`, `series`, `january`: other days, each series taken out, a made-up 4 January. Words that still hang on the day: `s371/round/market_sentences.md`.

## Corrected after the four experts (31 December 2026; `s371/round/market_experts_done.md`)
- New in `count/recount.py`: `since_september` (price and profit by size from the close of 30 September; the same function from 1 October is held against R4), `saving` (36 payments, the rate a year from their dates), `ten_on` (average of ten months on a day: the last ten month ends with the day as the tenth, as on Indices). Claims N4, N9, N18, NR in `count/facts.py`; `data.py` puts N4's rows in the place of R4's.
- `build.js` fills sentences from the claims (`NF`). `check_ntm.py` counts the new figures once more from the indices' own files. `spoil.sh`: 27 planted.
- 24.45 in the file is printed 24.4, as on Indices.

## The vote of 31 December (S371, check 5; `s371/round/market_vote_drawn.md`)
- Page and sources as they stood: `tmp/before_vote/`.
- `count/vote.py` (in `count/all.sh`): what the 750 are made of (claim NW), what all shares did beside the fallen ones (N6). `build.js` fills the sentences; the number of signs comes from R19. `count/check_vote.py` counts all three once more from the repository's lists and prices and looks for the sentences.
- The gap between index and middle share is a fold (`#gap`); "What changed in a month, in a year?" is open (`#changed`), its words in a `.rest` fold on the phone.
- The money picture's reading has no marks: both rows are ink and named at the row.

## What the 750 are made of, 31 December, later (D6; `s371/round/dashboard_next_done.md`)
₹55 and ₹4, "as the index weighs them": `count/vote.py` takes the units of the five sizes from NSE's closing levels since the review of 30 September (first day `REVIEW`; it stops when a review lies in between). The counts by founders' holdings (53) and by full value (45) stand beside it in claim NW. `count/check_vote.py` counts it again down a chain of other indices. Before: `studio/tmp/before_next/fin_market/`.

## One meaning of "usual range" (31 December 2026; `s371/round/usual_done.md`)
Every band here is 8 of 10 days and every "usual" the middle one: nothing to count again. One sentence takes the words of Indices ("Only the 250 small companies cost more than on their middle day ..."; `build.js`, and its form for a day without the figures in `market.js`). Before: `tmp/before_usual/`.
