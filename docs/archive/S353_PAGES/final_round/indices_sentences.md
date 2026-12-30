# Indices: every sentence, heading and date typed by hand (list B, 30 December 2026)

For the builder: each line is filled from data in January. Not here: what `indices.js` already fills (pictures, their scales, labels and dates, readings, tables, opened rows, the picked index, marks * and †, "the 121 indices", "Twelve of 24 did ...", days and places). Words: **D** the day of the prices, **M** a month ago, **M3**, **Y** a year ago = `HELD.base`; six = the six sizes.

**Rules used below**
- **R1 change:** rose / fell x%; under 0.05: "stood still". In a list of several: rose / fell / mixed.
- **R2 count n of N:** 0 "none of the N", 1 "only {name}", N "all N", N-1 "all but {name}", else "n of the N".
- **R3 months:** "1 month", "n months"; 0: "stands at its best now".
- **R4 tie** (same figure after rounding): "{a} and {b} alike".
- **R5 missing close:** the figure is a dash and the sentence leaves that index out; without the Total Market the headline takes the Nifty 500 and names it.

## Today
| Where | Today's words | Hangs on | Opposite, none, all, tie |
|---|---|---|---|
| line over the headline | "about 1.3 points a year to the Nifty 50, 0.7 to the small sizes" | mean yield of one year: Nifty 50 1.29; Smallcap 0.70, Microcap 0.67 | figures only; counted again after a change of the yield's count (October 2026) |
| h1 | "In a year the Nifty Total Market lost 0.4%. The Microcap 250 gained 9.3%." | six, year; the second is the size furthest from the market | R1 each; both the same way: "gained 5.0%, the Microcap 250 9.3%"; all six within 1 point: "All six sizes moved alike" |
| intro, 1 | "On 24 December all six sizes fell, the Nifty 50 most." | six, day | R2 with fell / rose; mixed: "n of the six rose, {name} most"; R4 |
| intro, 2 | "Over three months the order turned round: the Nifty 50 rose 9.6%, the Microcap 250 fell 6.7%." | six, three months against the year: first and last change places | no turn: "Over three months the order was the same: ..." |
| intro, before it (31 December) | "But its middle share fell 8%: 39 of 100 rose." | **filled by `indices.js`** from `HELD.mid` (`data.py`): the size the headline names; the word "its" needs the headline to name that same size | "Its" when index and middle share go the same way; "stood still"; "almost none / all rose"; no figure: the sentence goes |
| under the six (31 December) | "Own a few shares? In a year the middle small one lost 11%, the middle micro one 8%." | **filled** from `HELD.mid`, Smallcap and Microcap 250 | gained / stood still; both alike: "... both lost 8%"; one missing: the other alone |
| h4 of the six | "change in price to 24 December" | D | |
| under the six | "month: from 23 November" | M | |
| ten years (vote, V10) | "In each of the last ten years, 2026 so far included, ... usually by 10 points. Not so for the large." | **filled** by `indices.js` from `HELD.hab`: how many of ten, the middle gap; the last sentence only while the large were ahead in two years or more | on 1 January: "2027 so far included" |
| who left (vote, V11; fold) | all three sentences | **filled** from `HELD.left`; "because they had fallen" only while their middle share fell and stood below the others | |
| records, now a fold's name | "55 of 104 indices have set a record since September 2024" | I8, counted each evening | R2. When the Total Market sets a new record itself, the base day and this whole part start anew: "n of 104 set a record with the market or after it" |
| records, line | "the market's last record. 31 stand higher today." | I8 | R2; from the market's new record on: "its record before the last" |
| bands (`indices.js`) | "October 2024 to December {year}", "None since 27 September 2024" | the base day, 26 September 2024 (typed) | moves with the base day |
| a size opened (`openSize`) | "₹38 in finance, the ten largest companies: ₹53" (Nifty 50); "₹31 ... ₹29" (Nifty 500) | I13, our weights of 24 December | figures; without weights the line goes |
| styles, h2 | "No style leads over one, three and twelve months at once" | `sty.vs`, first index of each | one: "{style} leads over one, three and twelve months"; two: both names |
| styles, line | "Of the two momentum indices one is 4.0 points ahead ..., the other 3.6 behind." | `sty.Momentum`, 12 months | both ahead / both behind: "Both momentum indices are ahead, by 4.0 and 1.2"; under 0.05: "level" |
| "How long can a good one stay behind?", line and phone text | "largest 31 months ago at Momentum 30, and 80 months ago at Quality 30 and Low Volatility 30" | I11 | R3; two that differ: each its own number |
| same fold | "The longest wait of 27", "the 24 of ... and three older" | number of rows in I11, I4 | counted |
| same fold, foot | "Every one of the 27 with five years ... once waited 29 months or longer. The best lead of quality and low volatility fell on 15 April 2020, just after the crash." | shortest longest wait in I11; `best_lead_on` | a new best lead: that half of the sentence goes |

## All 147
| Where | Today's words | Hangs on | Opposite, none, all, tie |
|---|---|---|---|
| h2 | "Pharma (medicines) rose 38% in a year. State railways fell 28%." | first and last of the list, 12 months | R1; last one rose too: "gained least, 3%"; names from `PL` (three typed: what the index holds) |
| line | "change in price since 24 December 2025" | Y | |
| "A description, no signal" | "ahead of the Nifty 500 again the year after in 4 of 13 years" | I6 | R2; more than half: "in n of N, about as often as a coin" up to 9 of 14 |
| tab, fold, box | "All 147", "Every index: all 147", "147 indices" (found) | length of the list | counted |
| funds | "About 65 indices have a fund; 9 have one that trades more than ₹10 crore" | I9, by hand, December 2026 | its own date beside it, or counted each month |
| note under the list | "28 indices are older than that", "The file begins on 21 February 2012" | first day = 2012-02-21 | counted |
| own past, now a fold's line | "Five of the six stand lower than a month ago" | `six.now`, `six.ago`, distance from the high | R2 lower / higher |
| own past, line | "Only the Smallcap 250 is nearer its high of one year, and further above its 200-day average, than on 23 November." | same, two measures, M | R2; the two measures disagree: say each |
| how it is counted (vote, V2; fold) | "The middle one of the 750 companies costs 37 times ... 24", the note | **filled** from `HELD.cost` and the exchange's figure of the day | |

## Dear or cheap
| Where | Today's words | Hangs on | Opposite, none, all, tie |
|---|---|---|---|
| h2 | "Of the six sizes, only the Smallcap 250 costs more than usual" | today's figure over the upper end of the usual range (`use[1]`): 32.3 over 32.1 | R2: "none of the six costs more than usual"; and cheaper: "n cost less than usual" |
| line under it (31 December) | "Below usual is not the same as cheap." | nothing: stays | |
| "What it cannot say" | "The Microcap's place is weak: its profit jumped by a quarter in a day, five times." | `mark.nifty_microcap_250` | under five: the sentence goes |
| fold, yield | "On 9 October the Total Market's yield went from 1.02% to 1.28% in a day." and the days of `BRK` | history; a new change of the count is typed by hand | |
| profit, h2 | "The middle company of the Total Market earned 22% more than a year ago" | `ern`, last quarter | R1: more / less / as much |
| profit, line | "In a year, July to September 2026 against the same quarter of 2025 ... All its companies added together earned 31% more." | `qend`, `ern` | more / less; sum and middle on different sides of nil: "yet all together less" |
| why | "The sum runs ahead because of oil and metals: those 45 companies earned 73% more and made nearly half of the rise. Without them the sum is 21%, close to the middle company." | `WHY` in data.py | only when the sum is 5 points or more over the middle company and these two make a third of the rise; otherwise the two sectors that made most, or no sentence |
| why, fine | "By the exchange’s count a whole year’s profit grew 10% in twelve months, and about 23% in the 27 months since September 2024" | **filled** from `HELD.yp`, D (31 December) | grew / shrank / stood still; months counted |
| how it is counted | "as at NTPC, Power Grid and NHPC in March 2026", "left out of three quarters", "the next results come from 12 January" | the profit rule; first result day | date from the calendar of results; past it: the sentence goes |
| `?season` | "94 of the Total Market's 750 companies have reported. The middle one ... 18% more" | made up, marked Example | real count; under 30 companies: only the number |

## Which one
| Where | Today's words | Hangs on | Opposite, none, all, tie |
|---|---|---|---|
| clever, line | "None has led by more than luck could explain." | I4: years public against years needed | R2: "{name} has" |
| clever, fine | "Three more are older than our file ...", "By price alone 9 of the 24 are ahead." | I4 | R2 |
| best, h2 | "It seldom paid: ahead again in 4 of 13 years" | I6 | a third or less "seldom", to a half "less than half the time", more "about as often as a coin" |
| best, line | "ended 5 points behind the Nifty 500" | I6, middle year | ahead / behind / level |
| best, how sure | "best three 6 of 13, best ten 5"; "2026 to 24 December" | I6, D | counted; whole year from 1 January |
| styles by year, line | "None led the index it picks from in every whole year." | `cal` | R2 |
| measure, line | "In 2023, 95 of 100 lists ... In 2018 almost none did." | I5: best and worst year | R4; 0 "almost none", 100 "almost all" |
| measure, usual fall | "In the four years 2022 to 2025, all without a crash, ... 10%, 18% and 19%. Since 2000 ... about 15%" | `fall.same`, `usual` | years counted; "all without a crash" only while no fall of 30% lies in them |
| sizes by year, fine | "from 26 September 2024 to 28 February 2025 the Nifty 500 fell 19%; the table shows 11% and 13%" | history, stays | |
| ten months, line | "a smaller worst fall, and less money" | I10 | smaller / larger, less / more |
| ten months, text | "68 of 100 months", "13 times against 18", "29% and 61%", "22% against 30%", "1.9% to 2012 and 1.0% since 2013 ... 0.0% and 1.5%" | I10, each month end | figures; "turned round" only when the signs do |

## Dates outside the parts (`build.js`)
"Thu 24 Dec 2026" at the top right, "Prices of 24 December 2026", the seven dates of "How old each figure is" (D, M, M3, last quarter end, last month end), `?late`: "Thu 24 Dec".

## Series that stand still
`approved.json` was counted once: **I2** (levels), **I4, I5, I6, I8, I10, I11, I12**. The page draws them; none moves by itself. They need the same step as `data.py` each evening (I5, I6 each year; I10 each month). Places, usual ranges, marks, falls against the Total Market and all of the list already come from `data.py`; its own dates (`NOW`, `Y1` ...) and the years 2017 to 2026 are typed there.
