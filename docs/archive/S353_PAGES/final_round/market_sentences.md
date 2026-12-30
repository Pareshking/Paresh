# Market: words typed by hand that hang on the day (list B, 30 December 2026)

For S367: code fills each of these. "→" gives the other words. Done already and not listed: labels inside pictures, the heading over the third picture by size, "6 months / 12 months / 3 years", the hatched year, the headline and heading of the wait when a record is set, every sentence for a reading that has not arrived (`theDay()`, `missing()` in `src/market.js`). `data-t` names stand in brackets where the code can already reach the words.

## Rules used by many lines
- **a. Dates.** "24 December", "23 November" (a month back), "24 December 2025" (a year back), "23 December" (the day before): the last close and the same day before it. All stand typed.
- **b. rose / fell / did not move** (under 0.05%). "down x%" → "up x%" → "level".
- **c. below its record** → "at a record".
- **d. fewer / more / as many as usual**; "less than usual" → "more than usual" → "about the usual" (within a tenth of the usual).
- **e. n of m**: none "no share", one "one", all "every".
- **f. A number of words** ("27 months", "ten companies", "Four in ten", "a third", "a quarter") is typed: take it from the count.

## Header and foot
| Where | Today | Hangs on | Else |
|---|---|---|---|
| Bar | "Prices to the close of Thu 24 Dec 2026" | last close | rule a |
| Foot, ages | "Prices: 24 December 2026", foreign money the same, "Days to 22 December, months to November", "Quarter to 30 September 2026" | the last day of each source; each its own | a source a day behind: its own date |

## Today
| Where | Today | Hangs on | Else |
|---|---|---|---|
| Line above the headline [kick] | "stood 3.4% below its record at the close of" | Total Market against its record | c: "closed at a record on" |
| Headline [headline] | "The Nifty 500's last record is 27 months old. Only two waits since 1999 were longer." | months since the last record; number of longer waits | done for "set a record on"; "No wait since 1999 was longer."; "Only one"; under 12 months: "The Nifty 500's last record is of {date}." |
| First sentence [dayline] | "fell 0.9%: 224 of its shares rose, 526 fell" | day's change, shares up and down | b; when index and shares disagree: "rose 0.2%, though more of its shares fell: ..." |
| [above] | "Of the 750, 38 in 100 are above their 200-day average; 55 is usual since October 2021" | count | figures only |
| under the headline (vote) | "The Nifty Total Market began in October 2021; for older years we show the Nifty 500." | nothing: stays | |
| last line (V22) | "None of the eight signs we tried says which way the market goes next. Prices only, without dividends." (the number **filled** from the claim R19) | signs re-run once a year | one holds: "Of the eight signs we tried one told the same in both halves: ..." |
| [highsLine] | "14 closed at a one-year high and 47 at a one-year low; on a usual day since then it is 24 and 6" | highs, lows | "none closed at a one-year high" |
| Case 1 | "24 of 100 shares fell further"; "About one share in four did worse, three in four did better" | share below −25% | f: one in five, one in three, "half" |
| Case 2 | "+6.3%", "after three years"; "About 4% a year, because the money went in month by month" (**filled by `build.js`** from the claim N9; below 0 "A loss of about"); "Less than usual"; "gave 24%; 18 in 100 gave less than now" | three years of saving, its place | d; below 0: "A loss." |
| Case 3 | "How deep was the fall of 2026?" "−14.8% at its worst, on 30 March", "A usual depth" | year's deepest fall | from February the new year: "How deep is the fall of 2027?"; "A mild year so far" / "A deep fall"; under 5% "Hardly a fall so far" |
| [yearTo] | "The year so far: −0.9%." (**filled**, last row of R8b) | year's change | "level"; a whole year: "The whole year: −0.9%." |
| Wait, heading [waitHead], question [waitAsk] | "A long wait. The two longer ones went far deeper." | length and depth of this wait | under a year: "A short wait so far."; if this one is the deepest: "The deepest of the long waits." |
| Wait, sentence | "At the lowest point of this wait, on 28 February 2025, ... 18.8%"; "In the two longer waits, from 2000 and from 2008, 68% and 64%" | lowest close of the wait; longer waits | new low: new date; over: "of that wait" |
| Wait, others [waitOthers] | "the Nifty 50 on 2 January 2026, the 150 middle-sized last on 13 August, the 250 micro on 23 September. The 250 small ones have waited since 23 September 2024." (also in "Which sizes led?") | last record of each size | "None has set one"; "All have set one since" |
| Wait, sure | "Six waits of a year or more" | number of waits | a seventh |
| Profit, question and heading | "Prices stood still. Did profits?" "The price stood still. Profit grew by about 23%." | price and profit since the record | price over ±5%: "The price rose by x%" / "fell by x%"; profit "fell", "stood still too"; at a record: count from the new day |
| [profitSay] | "down 3.4%. It cost 28 times ... then and costs 22.2 times now" | same | b; "costs more now" |
| Sure | "when prices were dear" | price for profit on the record day against its usual | leave out when it was usual |
| What changed: answer, table, words | "a month ago it was 44, a year ago 41"; "3.8% above its average of ten months, but no higher than a year ago"; "rose 9.5 points more than the Nifty 100 ... A year ago it was 14.4 behind". The rows on the average of ten months and on the price for ₹1 are **filled** from the claim N18, each for the day in its column | each row's three figures | b; "above ... and higher than"; "behind ... A year ago ahead" |
| Same, open since the vote (V21) | heading and its first sentence [changedLine]; the rest of the words in a fold on the phone | as above | |
| Same, foreign money | "In November alone ... more than twice any other month since 2016, and ₹20,500 Cr more by"; "on opposite sides in 9"; "Newspapers ... ₹32,000 Cr for December"; "begin on 26 November" (also in Money) | last whole month, month so far, 12 months | "sold"; "and sold ₹x of it by"; without a largest month: no comparison |
| Earning more | "76 of 100 are, the most in the nine quarters"; "earned 22% more"; "weakest fifth lost 40%, the strongest gained 10%"; "The more profit grew, the better its price held" | quarter's count, its rank; order of the five groups | "fewer than a quarter ago"; "the fewest"; order broken: "Profit and price did not go together." |
| Same | "The next results come on 12 January 2027; in 2026 half ... by 31 January" | calendar of results | after the season: next date |
| Dear or cheap [dearAnswer, dearSay] | "Only the 250 small companies cost more than usual"; "... micro companies cost less for a rupee of profit; for the micro ones that count is unsure" (31 December) | sizes above their usual; the second half stands whenever micro companies are named | none, two, all: the code for a missing day has the forms |

## Money
| Where | Today | Hangs on | Else |
|---|---|---|---|
| Heading | "Since the record foreigners sold and Indian institutions bought. In November they swapped." | signs of both since the record and in the last month | "In {month} too"; "both bought"; "both sold" |
| Sentence, side | "sold ₹3.89 lakh Cr more than they bought ... put in ₹13.3"; "Indian institutions sold in November for the first time since July 2023" | same | sign turned: other verb; "for the second month running" |
| Table | row names "December, to the 24th" [flowMonth], "November", "12 months to November", "October 2024 to November 2026", all ten figures | months | a month closes: every row moves on; "to the 22nd" for Indian institutions |

## Shares
| Where | Today | Hangs on | Else |
|---|---|---|---|
| Heading, sentence, both averages | "38 of 100 ... On the record day it was 82"; "44 a month ago and 41 a year ago" | count | figures only; at a record: "On the last record day before" |
| [breadthSpell] twice | "It fell below 40 on 8 October and has not been back at 55 since: 54 trading days so far. In eight earlier spells" | spell | none runs: "The last spell below 40 ended on {date} after n trading days."; still above 40: leave out |
| [fiftyMore] | "It was 37 the day before" | day before | figure only |
| Only mine: heading, sentence | "No: 24 of 100 shares fell further, 76 did better"; "fell 0.4% ... its middle share 9%"; "23 in 100 gained 20%"; "the 747 companies ... on 24 December 2025" | 12 months | under 5 of 100: "Nearly alone"; b |
| What the 750 are made of (V5) | "Of ₹100 in the 750, ... ₹53 is the Nifty 50, ₹4 the 250 micro companies (24 December)" (**filled** from the claim NW, `count/vote.py`) | values of the companies and the founders' part, each evening | figures and date only |
| Come back (V7) | "40 of 100 ...; of all shares, 43 rose as much" (**filled** from the claim N6); "A fall of 20 to 30% gave no extra chance" | once a year | if the fallen came back more often than all: leave the first half of the sentence out (`check_vote.py` stops) |
| Come back | "33 in 100 now stand at or above ... the middle one is 20% lower" | counts since the record day | b |
| Gap, folded since the vote (V23): question, answer, sentence [gapSay] | "The index is far ahead of its middle share"; "18 points apart, where 11.7 is usual"; "Five such gaps have closed. In two the middle share caught up."; "Now, since 20 Nov 2026 ... still open" | gap against its usual; number of closed gaps | gap below 15: "The last gap closed on {date}: the middle share caught up / did worse"; usual: "The index and its middle share are as far apart as usual." |
| Highs or lows [highsAnswer, highsWeek] | "New lows: 2.4 more of 100 shares in the last five trading days"; "more ... a one-year low than ... high" | sign of the net count | "New highs"; 0: "As many of each"; record counts 158 and 272 can be passed |
| By size, heading | "In 2026 only the Nifty 100's shares held up." | sign of the middle share of each size in the year | "In {n} of 5 sizes the middle share rose"; "In no size"; "In every size"; new year: starts again |
| By size, sentence (and one phrase in "one month to five years") | "To 24 December the middle share of the Nifty 100 rose 0.3%, that of the other 400 fell 11.2%"; "The index hides it: that of the 250 small rose 7.1%, while their middle share fell 11.2%" | same, small index against small middle share | same sign: leave "The index hides it" out |
| By size, side | "better in 7 of 17 years, worse in 10: no more than chance"; "6 of the 7 years in which the Nifty 500 rose 15% or more ... 9 of the other 10"; "Nine of the 17 years are too close" | finished years | from January 18 years: count 2026 as whole |
| One month to five years | "40 of 100 shares beat the index ...; 43 is usual"; "fell 0.4%, its middle share 9.0%"; table's 4 rows and dates | windows | d; middle share ahead: "The middle share did better than the index, which is rare" |
| Large companies: question, heading, sentence | "From 30 September to 24 December large companies did the lifting. Did they earn it?" "Only in part. Most of their rise is a higher price for the same profit."; "Since 30 September the Nifty 50 rose 11.8%, the yearly profit behind it 5.1%. In the four other sizes profit rose more than the price" (**filled** from the claim N4: the size that led, fell / did not move, "in two of the four", "in no other size"); "ten companies made more than half" | price and profit by size since the close of 30 September | another size leads: name it; profit above price: "Yes. Their profit rose more than their price."; n of the other sizes |
| Same, heads of pictures 1, 2 | "Only among the largest did price outrun profit."; "Over three months the largest led, over twelve the micro companies." | same | same size both times: "Over three and over twelve months the {size} led." |
| Same, sure | "58 trading days and one season of results" (days **filled**) | days since 30 September | from 12 January a second season begins |
| Which sizes led | "Over 12 months the micro companies led; since 30 September the Nifty 50." (the second name **filled**); "about 10% ahead; the Nifty 50 worst, about 3% behind"; "8 of 14 years since 2013 (2026 to 24 December)"; "62 of 100 small companies fell, though their index rose 7.4%" (twice); "ten companies made all of the gain" | 12 months by size | names from the ranking; "and" for "though" when signs agree |
| Sectors (31 December: "sectors", as on Sectors) | "Medicines, by price. Their index's profit fell because of two large companies"; "up 38% ... fell 8% ... earned 20% more"; "rose in 4 of the 18 sectors ...: healthcare 20% (72), textiles, automobiles, capital goods"; "30 of 67 healthcare ... none a low; of 23 power companies none made a high and 8 a low" | ranking of industries | none, one, all; another leader |
| 100 strongest | "Worked out, before costs: against the average share their lead is at its best now, against the Nifty 500 2% below its best"; "at the end of November it was 1.1% short"; "18 trading days of December"; tables to November; Dashboard's line "By 24 December ... 3.4% below" | lead against its best | "x% below its best" (picture does it already) |
| Small companies | "about one small company in four" (2020, fixed); "Over the last 12 months 62 of 100" | 12 months | b |

## Years
| Where | Today | Hangs on | Else |
|---|---|---|---|
| Ten falls: heading, sure, table | "Ten times it stood 15% below its record. Twice ..."; "The last bar belongs to today's wait"; "not yet" | number of falls; wait open | record set: "The last bar belongs to the wait that ended on {date}." |
| Every year, quick fall | "in 2026 it was 14.8%, on 30 March" (twice); "Of the 22 full years ... 16 still ended higher" | year's fall; full years | from January 2026 is a full year: 23, and 16 stays (it ended lower) |
| Monthly saving: question, heading, table | "Three years of monthly saving, almost nothing?" "gave 6.3%. The usual three years gave 24%."; column "Now" | three years of saving | below 0: "a loss?"; above the usual: "more than usual?" |
| Gold | "Since the record, yes. From 2008 gold is ahead on price, about level once dividends are counted."; "gained 61% ... lost 3%"; "now 30% below its own high of 29 January 2026" | since the record; since 2008 | order from the figures; "at a record" |
| Signs | "None of eight"; one line per sign | re-run once a year | n of eight |
| Start, kept, companies of 2010, how often you look | "After seven, none so far"; "39 ... 27 ... 20"; "44, 25, 1" | re-run once a year | figures only |

**Captions typed by hand:** "3 months: from 24 September" and "to 24 December" (second picture by size); "since 24 December 2025" (sizes over 12 months, medicines); "The last point is 24 December" (100 strongest); "on 26 September 2024" (record day); the fall box's example "4.1% in four trading days".
