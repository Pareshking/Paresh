# Stock page: what is typed by hand and hangs on the day (list for the builder, S371/S367)

Source: `work/fin_stock/src/words.js` (W, one block for each share; HUNDRED, PAID, MONEY, MIDDLE, RULES), `mk_body.py`, `stock.js`. One line is one rule: it covers all shares. "Today" shows Sai Life unless named. `code` = already filled by the page (rule in `stock.js` or `rules.py`), so only the words around it are typed.

## First screen
| Where (key) | Today's words | Hangs on | Opposite · none · all or a tie |
|---|---|---|---|
| Codes (`codes`) | SAILIFE, Healthcare, Nifty Smallcap 250 | code of today (`rules.new_code`), sector, smallest index | "in no index" · code changed: "until 26 Feb LTIM" |
| Headline (`h1`) | closed at ₹2,250.60. +1.5%, an ordinary day for it. | last close; its change against its own last 250 days: under 20 of 100 calm, to 80 ordinary, to 97 large, above a very large move | no price that day: "was not traded on 24 December; last ₹x on ..." · 0: "unchanged" · stuck: "is stuck at ₹x" (up: "at its highest allowed price") |
| Size (`intro`) | what it makes; costs ₹47,801 crore; ordinary day 1.3% | description list; value; middle move of 250 days | under 60 days: leave the ordinary day out |
| Rule line, held (`rule`) | has held it since 2 November, from ₹1,542: +46%. At its check on 30 December it sells below ₹1,800 (20% ...), ₹1,467 (both averages), or past 90th; now 4th | portfolio file: day, price; the two lines, the **higher first** (Kotak: averages first); next check; place | below a line: "₹x is below ₹y: at its check the test sells it" · on both lists: name both · no place: "it does not pass now" · 0%: "level" |
| Rule line, not held | does not hold it. It buys the 20 best ... line of ₹325; it closed at ₹296.50 | which of the two conditions fails | fails the 50-day only: "It closed below its 50-day average of ₹x" · fails both: both · passes: "It passes, 27th; the test buys only the 20 best, at its check on ..." · passes and among the 20: "It can be bought at the check" |
| Rule line, young | cannot hold it yet ... 45 sessions: first check at the end of April 2027 | sessions since the listing, 126, calendar | from 126 on: as above |
| Room (`room`) | code: can fall 20% to the line; looked at monthly / which of the three rules sells it | "monthly": the test's own calendar | - |
| Stuck band (`band`, `stuck`) | Stuck at its lowest allowed price since 23 December. ₹6.7 crore on the 24th, against 141 | data `stuck`: last day in the list; money traded; usual day before the fall | highest price: "Stuck at its highest allowed price: who wants to buy finds no seller" · trades again: band goes |
| Answer 1 (`k1`,`l1`) | Up 150% in a year. The Nifty Total Market fell 0.4%. It never cost more since it was listed. | change of 12 months; market; first day at this price; distance from the high | "Down 27%" · under 0.5: "level with a year ago" · under a year: "Up 9% since it was listed" · market "rose / level" · stuck: "at a stuck price" |
| Answer 2 (`k2`,`l2`) | Keeps ₹15 of each ₹100. For each share 30% more than a year before, July to September. | HUNDRED; last quarter and its twin | "Loses ₹13 on each ₹100" · under 1: "less than ₹1" · "18% less" · about the same (under 2%, or within rounding) · from / to a loss · not compared: amounts only · bank: the quarter first |
| Answer 3 (`k3`,`l3`) | 133 times a year's profit. A year ago 74. The middle healthcare company: 51. | price ÷ profit in **today's** shares; `part4_shown_750_fixed.csv` (one year, two, not shown and why); sector's middle | loss: "It made a loss: no times of profit" · not shown: the settled reason · stuck: "Not shown while stuck" · fewer than four quarters: "Cannot be said yet" |
| Answer 4 (`k4`,`l4`) | More went into plant than came in. ₹1,086 crore came in over three years, 1,142 went into plant. | three years of money | "A seventh goes into plant" (share of what came in) · nothing came in: "More goes out than in" · no years: "First whole year in May" · bank: not asked |
| Answer 5 (`k5`,`l5`) | ₹157 crore a day is traded. The founders hold as many shares as at the listing. | middle of 20 sessions; founders' shares now and a year ago | more / fewer / as many · no founder: foreign holders, Indian funds · stuck: that day against the usual day |

## Part 1, price and place
| Where | Today's words | Hangs on | Opposite · none · all or a tie |
|---|---|---|---|
| `h1a` | At its highest since it was listed. | close = highest | "4% below its highest close" · old low: "first this high in June 2017" · stuck: "It fell 42% in three sessions, and is stuck there" · young: up / down since the listing |
| `s1` | (ITC) 38% below its highest close, of September 2024. With ₹14.50 of dividends about −23.5%. | highest close and day; dividends of 12 months | no dividend: leave out · at the high: empty |
| `notes` | 18 December 2024: Listed ... (hotels split off × 0.919; one became five × 0.2; 7 new for 40 × 0.996; the fall, "six others") | actions file, factor of the price; same three steps that day | none: no list · count of others 0: leave out |
| `h3`,`s3` | Up 150% in a year. The market fell 0.4%. | as answer 1; ITC names the sector too: when share and sector move the same way | rose / fell / level, each for itself; "its sector" up while the share fell |
| `h5`,`s5` | 4th of the 210 that pass. 3rd of 67 in healthcare, where 44 pass. In 20 of 54 weeks outside 90 or did not pass. | place, count, sector, weeks | does not pass: "It has no place" · passed last week: "3rd a week ago, now not among those that pass" · 0 of 54: "Never outside 90" · 54: "On none of 54 weekly closes did it pass" |
| `lasts` | of the 100 best, 60 are still there a month later, 14 a year later | study, fixed | not passing: "262nd of all 750 by the same score; 11th of 43" |
| `back`,`backhead` | 40 in 100 were back within a year; −13% by 8 January, −8% by 25 January | study, fixed; its price a year back day by day | only 20 to 30% below the high; other depths have their own count · old prices rose: "the −27% grows even at the same price" |

## Part 2, results
| Where | Today's words | Hangs on | Opposite · none · all or a tie |
|---|---|---|---|
| `h2`,`s2` | In a year its business keeps ₹15 of each ₹100. A typical company keeps ₹8. | HUNDRED; middle of the companies that are not lenders | loss, or a part under 0: code writes it into `s6`, no picture · excise duty: only who pays it |
| `h6`,`s6` | July to September: 30% more profit for each share. As filed ₹4.63, up 15% from 4.01. (Ratnaveer: before tax an eighth less; tax 13 of ₹100, before 23) | last quarter, its twin; tax of both when they differ by over 5 | less / about the same / from a loss / to a loss / "as filed; not compared" · no twin: "Its first July to September here" |
| `h7`,`s7` | code: how many of the last four quarters beat the year before; other income less one-off costs | - | - |
| `when` | Reported 5 November, 49 days ago; next session +12.0%, the market +0.9%; next result around 5 February; not announced | filings, price, board meetings | "23 January, announced" · overdue: "was due by 14 February" · today: "today" |
| `rdhead` | The middle move is 4.5%, on an ordinary day 1.3%. | results days | fewer than four: "Only n results so far" |
| `roc`,`rochead` | ₹20 in the year to March 2026 ... Money raised for new plant lowers it | yearly table; the cause only when it raised money that year | loss: "It lost ₹x on each ₹100" · bank: not shown |
| ITC parts (`mk_body.py`) | 82 of each ₹100 it earned came from cigarettes ... July to September 72 | parts of the business | other companies: hidden |

## Parts 3 to 5
| Where | Today's words | Hangs on | Opposite · none · all or a tie |
|---|---|---|---|
| `h8`,`s8` | Over a year it earns 39% more. The rest is a higher price for that profit. | PAID | earns less, price rose: "all of the rise is a higher price" · earns more, price fell: "and yet costs less" · both level · two years, with the reason · Kotak "nearly all of the rise is profit" (within 3 points) |
| `h8b` | The middle healthcare company costs 51 times. | MIDDLE | fewer than 8 in the sector: leave out · bank: its own range since July 2025 |
| `small`,`divi` | With it, Sai Life costs 127 times · It paid ₹14.50, 4.9% | profit as filed; dividends, 12 months | the same: "nothing else to count" · under 2%: leave out · a special one: name it |
| `h9`,`s9` | ₹1,086 crore came in. 1,142 went into plant. (ITC: all the rest, and about ₹6,000 crore more, went to owners and lenders) | MONEY; what lenders and owners gave or got | rest larger than what was paid: "₹x stayed in the company" · they gave: "Lenders and new shares brought 481" · went out: "−₹48 crore" |
| `lend`,`lendhead`,`cashhead`,`bank` | Of each ₹100 it earned 7 went to lenders. Loans from ₹95 to 448 crore; ₹59 crore in the bank | interest, loans, bank at 30 September | under 1: "less than ₹1" · loss: "It did not earn its interest" · no loans: "It has no loans" · fell / level |
| `h11`,`s11` | The founders hold as many shares as at the listing. Funds went from 5.3 to 11.0 crore. | owners, two quarters named | more / fewer / a smaller part of more shares · no founder · no finer split |
| `h12`,`s12`,`t1` | It can be sold: ₹157 crore on a usual day, a year ago 19. Grew eightfold ... 41 in 100. · stuck: 40 cases before | usual day; growth of a year at least fourfold for the 41; `stuck_before.json` | under ₹5 crore: "Only slowly: ₹x crore" · stuck: "Hardly" · grew less: "The middle of the last 20 sessions" |
| `res`,`checks`, foot | Quarter to 30 September, reported 5 November; a close on every session of twelve months; prices of 24 December, profit to September | filings; checks of the prices | days missing: "n sessions without a price" |

## Dates and names in the code (`stock.js`, about 30) and the rules table
`2026-12-24` / "24 Dec" at the end of five pictures and in `render`, `traded`, `minis` (last session) · `2025-12-24` in `minis` (a year before) · "30 December" and "Before 30 December 2026 another rule" (next check; the second goes in January 2027) · "September 2026", "to Sep '26", "Mar 2026", 2024 to 2026 in `pairs`, `money`, `cash`, `hundred` (last results) · 6.7 crore in `traded`, `minis` (Ratnaveer, the day itself) · 58% more shares in `sharesC` · the sentences of `times()` for ITC, Kotak and Sai Life (why its times were too low) · `owners()` "It begins in December 2023" (ITC) · RULES: line and "passes / fails / crossed", all from the last close, each needs its opposite.

## The states that only sometimes apply (rows 2 and 54 to 59; `src/states.py`, `src/states.js`)
Already filled by rule for Gujarat Energy, Manipal Hospitals and Bayer CropScience: **every** sentence of theirs comes from `states.py` (its `words()`), so it is the pattern for filling the typed blocks above. Only what the company does ("It runs hospitals.") is typed.

| State | Words | Hangs on | Opposite · none |
|---|---|---|---|
| A changed code (`codes`, `intro`, `notes`) | until 30 June GUJGASLTD · Until 30 June 2026 it was Gujarat Gas, code GUJGASLTD; its older prices and results are counted here | list of changed codes: old name, old code, day; shown for twelve months | only the code changed: "code X until 30 June" · older than a year: goes |
| A part split off (`k3`, `h8`, `notes`) | Not shown: a part of it left the company in July 2026 · Older prices count × 0.868 | part 4's rule and its reason; factor of the ranking | the other reasons of part 4 stand in `WHY4` (loss, new shares, a one-off, one quarter, small profit) |
| Too new to be bought (`rule`, `h5`, `s5`) | cannot buy it yet. It buys only what has a one-year high of at least 126 sessions. This share has 98: the first check it can pass is at the end of February 2027 · 38th of all 405 by the score of the two periods it has | sessions since the listing; the exchange's holidays; next checks | from 126 sessions on: the usual line · under 63: "A place needs 63 sessions" |
| Too new: the rest | Up 20% since it was listed · The 200-day line begins after 160 sessions; it has 98 · We have three quarters in a row. Four make a year's profit | first close; quarters in a row | down · four in a row: the times |
| Off every list (`rule`, `h5`, `s5`, `madehead`) | does not hold it, and cannot buy it: it buys only from its lists. It left the Nifty Total Market on 30 September 2026 and is on none of our lists now · no score and no rank | changes of the index; the three lists | back on one: the usual line |
| Held, but off the index (`band`, `rule`, `room`, `h5`, `s5`, RULES) | It left the Nifty Total Market on 21 December. The test still holds it, but it is not ranked any more: at its check on 30 December the test sells it · On 18 December it stood 10th of the 272 that passed | portfolio file, index changes, last week with a place, next check | sold: the line of a share not held |
| No price that day (`h1`, `band`, `asof`, `k1` to `k5`, `lasts`) | was not traded on 24 December. Its last price: ₹303.90, on the 23rd · Every price, change and line here is of 23 December or before | last day with a close; all counted to it, the market, the sector and the middle company (38 times, not 37) too | several days: "since 21 December" · a price again: goes |
| Money in and out not read yet (`k4`, `h9`) | We do not have it yet. Its money in and out is filed twice a year | no row in our file | read: the usual part |
| Day of the report not known (`when`, `res`) | we do not have the day | no row in the filings | known: the day |
| Next result (`when`) | announced: "29 January, announced" · around the day of a year before · by 14 February (45 days after the quarter) | list of meetings, last year's day | - |
| A file not read (`band` and the part itself) | Not read today: the results, the owners. What rests on them is left out, or says so in its place · "Not known today" for the answer, "could not be read today" as heading, "comes back with the file" under it | which of the ten files is missing: prices, index, ranking, list of holdings, results, money in and out, owners, splits and dividends, dates of results, money traded | all read: nothing of this · prices missing: no headline price, no picture, no rules, no times; ranking and results stay |
| How old each figure is (`agesum`, `agpx`) | Prices to 23 December, profit to September · Close of 24 December 2026; not read: places and trading | the same | - |

## After the four experts (31 December 2026; T1 to T5)
All filled by code (`stock.js` with `rules.py`); typed are only the words around the figures.

| Where | Words | Hangs on | Opposite · none · all |
|---|---|---|---|
| Table "Up x% in a year", column Middle (`middleOf`) | Middle: the middle one of the companies that were in the index on the first day and still trade. | the index's members on the first day of **each** period (`list_middle`), codes followed | list of 405: "of today’s 405; those that fell out are missing, and only 365 have a year of prices": 365 counted; all have one: the last half sentence goes |
| Deepest fall (`c-falls`) | of those in the index then / of today’s 405 | the same members | - |
| Where ₹100 goes (`HUNDRED`) | Bayer: keeps ₹12, picture ₹12 | wear, tax, what is kept: each rounded for itself; running costs take the rest | loss: the first three in minus; rest as before |
| Can I sell? (`limitedLine`, behind `s12`) | The exchange has limited its trading since 14 May: every trade must be delivered, so it cannot be bought and sold on the same day. | the exchange's daily file: series BE or BZ on the last day, and the first day of that run | not limited: no line · longer than eleven months: with the year · stuck: the band says more, the line stays |
| State `?state=limited` | STL Tech, real: every sentence from `states.py` (`words()`) | as the other states | also new there: "from a loss" at a bar whose year before was a loss; "none passes" when no share of a sector passes |

## After the vote (31 December 2026; V4, V7, V18, V19, V20, one count)
Figures come from `studies.json` (`studies.py`, once a year), `rules.middle_times` and `twoProfits()` in `stock.js`. Typed are only the words around them.

| Where | Words | Hangs on | Opposite · none · all |
|---|---|---|---|
| Deepest fall, last line (`twice`) | Of 100 shares that had doubled in a year, 51 stood higher a year later, of all shares 50. But 65 once fell 30% from a later high, of all 56. Nifty 500 since 2010. | up 100% or more in twelve months, and a share of the 750 | under 100%, or in the list of 405 only: no line · "But" is typed: should the 65 ever lie under the 56, it becomes "And only x once fell" |
| Back at the high (`backfold`) | 40 in 100 were back within a year; of all shares, 43 rose as much. · That is no gain of the fall | 20 to 30% below the high | other depths: no fold · typed: should the 40 ever lie above the 43, "That is no gain of the fall" goes |
| First picture of results (`CHECKED` in `stock.js`) | Figures before March 2026 are not yet checked against annual reports. | the check of the annual reports; stands with the first company figure shown | all checked: goes · every file missing: no line |
| Last quarter, twice (`h6`, `s6`, `l2`) | Profit a share: 30% more without other income, 15% as filed. | the last quarter and its twin, both ways; within 2% "about the same" | "less" · from or to a loss · under ₹20 crore in rupees · bank: as filed only · not compared: "In all ₹x crore after y, spread over more shares" |
| Same place, still typed | Ratnaveer: the tax sentence (`s6x`). Manipal: "Its only result since the listing." (`l2x`) | tax of both quarters; number of results | taxes within 5 points: goes · second result: goes |
| Question 1 (`s1`) | We have no data on news or orders and do not know why it moved. | fixed, until such data comes | - |
| Owners (`s11`) | We have no data on pledged shares. | fixed, until such data comes | - |
| Middle company (`l3`, `h8b`) | code: the middle one of the sector, a loss as the dearest | fewer than 8 in the sector: leave out | - |
| Money (`k4`, `s9`) | It spent more than came in · It needs a seventh for itself · a company that is building can | into buildings and machines against what came in, three years | as before |
| How the price picture is read, stepped edge | This rule begins on 30 December 2026; until then the test sells by another. | the page's day before the 30th | after it: "Another rule was in force before 30 December 2026"; goes in January 2027 |
