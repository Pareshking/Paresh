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
| 9, 10, 23 | fold "What changed in a month, in a year?" |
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
| 38 | `?day=missing` |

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
- `?day=missing` keeps the third size picture at 24 December and says so.
- Not tried: a real phone, Safari, a screen reader. Links to other pages have no target yet.

## Mended on 30 December (S371 to S377; table in `s371/final/market_mended.md`)
- The market is the Nifty Total Market. Counted again in `count/recount.py` (first on the Nifty 500: it gives the printed figures), written as claims in `src/facts_ntm.json` (`count/facts.py`), taken by `src/data.py` as `FACTS.N`. Build and figures: `bash count/all.sh`; sentences against the count: `count/check_ntm.py`; figures shared with Sectors: `count/pairs_sectors.py`; line lengths against the page before: `count/lines.js`; every view of the breadth picture: `count/views.js`.
- `breadth()`: 6 months to 3 years the Nifty Total Market, "Since 2009" the Nifty 500 with its own band. On the phone "record day" has a line of its own (14 px).
- "Above the 200-day average" is the site's count, from 160 closes (coordinator, 30 December: 38, not 37); the five sizes follow it now too.
- `spoil.sh`: 21 planted; `check_figures.js` sees 18, `check_ntm.py` the other three.
