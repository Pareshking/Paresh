# Which findings are real

Prices to 24 December 2026. I wrote my own test for each claim before opening anyone's script. Ready-to-print facts and picture series: `approved_facts.json` (41 facts). Code: `scripts/`.

**Three words.** *Live* = really happened after the list was published. *Rebuilt* = worked out afterwards. *Replay* = the rule run on old prices, chosen knowing how they ended.

## 1. The ten facts most worth a place on the first page

| # | Sentence (tested) | How sure |
|---|---|---|
| 1 | Since 30 September, when its live record began, the Total Market list is up about 7%, level with the Nifty 500. Three months is too short to say whether the rule works. | Exact: +7.1% (+6.9% after December's costs) against +7.2% |
| 2 | Nothing between lists. The next list is ranked at the close of Wednesday 30 December and bought at the close of Thursday 31 December. | Dates are fact. Do not promise "no changes" (see 4.1) |
| 3 | The Nifty 500 is 3% below its record, but the middle share in it is 21% below its own one-year high; more than half are down 20% or more. | Exact. So wide a gap: 1 day in 9 since 2010. No forecast |
| 4 | The index fell 1.9% in four sessions; weeks this bad come about eight times a year. After a week down 3% or more it was higher a year later about 3 times in 4, the same as after any other week. | 67 such weeks but only about 13 separate years. A rough guide |
| 5 | Expect deep falls. Run on past prices, this rule lost more than a third between October 2024 and March 2026, while the Nifty 500 lost 13%. | Two separate replays: 36% and 38%. Small rule changes: 27% to 40% |
| 6 | Since 2010, 26 of every 100 shares that were 40% or more below their one-year high lost another 30% within a year; of shares near their high, about 10 did. The chance of a 30% gain was the same: about one in three. | 16 of 16 starting years. Failed just before the 2008 crash |
| 7 | Since the record of September 2024 the Nifty 500 is down 3% while the profit behind it is up about 23%. You now pay 22 times yearly profit instead of 28. | Company filings agree: the middle company +24% |
| 8 | A year ago 19 of the 50 top-ranked shares were financial companies and 1 was healthcare. Today it is 3 and 14. | Sure of the change, by two methods. No forecast |
| 9 | In three months the 50 largest companies rose 10% while small and micro companies fell 2% and 7%. Only 206 of 500 shares rose. | Exact |
| 10 | Buying the Nifty 500 on any day since 1999, you were at a loss after one year in 1 case of 4, after three years in 1 of 10. | One year: 27 separate years, 6 losses. Five years: only 5 separate ones |

## 2. Verdicts

A = use as is. B = use with changed wording (the sentence is in the JSON under the id shown). C = context only. X = strike.

**Data scientist**

| Claim | Test | Verdict |
|---|---|---|
| Index near its peak, most shares not | Same figures. "Only 2.7% of days" counts days within 5% of the record. Four earlier spells, all since 2018 | B `index_hides_the_middle_share` |
| "After each spell the index averaged 7.4% lower" | Four cases, two in one slump, one is Covid | **X** luck cannot be ruled out |
| Beaten-down shares fall another 30% far more often (25.6% v 9.5%) | Exact match. 2010-17: 27 v 11. Since 2018: 24 v 8. Likely gap 9 to 23 points. Holds among calm and jumpy shares; companies that vanished do not change it. **But** 1999-2008: 30 v 17, and for starts in 2007 and 2008 near-high shares fell *more* (48 v 29, 45 v 26). Average result a year later was the same (+18% each), and 3 in 4 beaten-down shares did not fall another 30% | B `beaten_down_shares` |
| "Very sure"; "no better chance of a big gain" | Not true for calm shares: 39% rose 30% when far down, 28% when near a high | **X** those words |
| Leaders have changed (24 to 4 financial, 1 to 15 healthcare) | By the ranking's own recipe: 19 to 3, 1 to 14. "Most any sector has held since 2010": false by both my measures | B `leadership_changed` |
| The three healthiest sectors keep winning (70% of months) | I get 67%; since 2018 57% and +1.3 points, range -0.4 to +2.9 | **X** as an edge |
| Price flat, profit up 22.6% | Holds | A `profits_caught_up` |
| "Total profit up 27%" last quarter | **Leaves out Tata Motors PV.** With it +7.5%, without 28% | **X**; use the middle company, +18% |
| Third-longest wait for a record (819 days) | Right, but only three cases | C |
| Largest carried the rally | Right. "Widest gap since 2021" only; small companies trailed by more in 2018 | A `giants_carried_the_rise` |
| Halved shares: 42% back in three years | Counts some falls twice, against a lowered target. Counting each once: 10% in one year, 36% in three, 48% in five (22% early, 48% later) | B `halved_shares` |
| Foreigners bought Rs 1.56 lakh crore in November; old record December 2023 | Dates are a session late. By trading day: 1.62, and November 2020 | B `who_bought` |
| Flows say nothing about next month | Holds in both halves | A |
| 165 companies: profit up, price down | Right for today's members, but next year's evidence is one year | C |
| Strongest 50 beat the index 98% of two-year spans | Right; 8 separate spans. Say 13 of 17 years, before costs | B `strongest_shares_history` |
| Winners fell 30% on the way (43 of 50) | Right, but so did 93% of all shares | B `winners_fall_too` |
| Single-share odds (43% beat, 32% lost) | Right | A `odds_of_one_share` |
| Next month's range, 5% fall 8% of the time | Right at month's end; it *touched* -5% in 14% | B `next_month_range` |
| Small companies dear | Exchange says 32 times, profit -4% in two years; filings say profit +30%. They cannot both guide a reader | **X** until explained |

**Strategist** (portfolio figures: section 3)

| Claim | Test | Verdict |
|---|---|---|
| Two live months: +3.9% v +10.5% | Right on 30 November; now level | B, always with today's figure |
| "A gap this wide is rare: 3 of 201" | That is for 50 shares. For lists of 20: 12 of 201, about 1 in 17 | **X** |
| Strong shares trailed in 14 of 20 surging months | Right in both halves (6 of 8, 8 of 12) | C |
| Middle share of 2026 -4.7%, 44% rose | Uses today's members, which flatters. With the companies there on 31 December 2025: **-8.8% of the 750 (-8.6% of the 500), 40% rose** | B `middle_share_2026` |
| Usual year +14.7%, usual fall 14.6% | Pulled up by 2003-09. Since 2010: +11% and 13% | B `a_usual_year` |
| After bad weeks | Right. In 2000-09: 64% v 75% | A `bad_weeks_are_normal` |
| Valuation "cheaper on 16% of days" | Right, but 26% then 7% in the two halves; one cycle | B `data_valuations` |
| Sector leaders do not persist (1.2 of 3) | Agree there is no usable edge | C |
| Results move a share 4% | Right; ordinary days 2%. One season | C |

**Quantitative manager**

| Claim | Test | Verdict |
|---|---|---|
| Live +7.1% v +7.2%; rebuilt +44.4% v -7.7% | Exact | A |
| Failing names 82% sold, passing 8% | My replay: 85% and 8% | A |
| Fell 37.5%, old rule 41% | Mine: 35.6% and 37.7% | B `expect_a_deep_fall` |
| "Ahead": 61, 77, 88, 95% over 1, 12, 24, 36 months | Mine: 60, 76, 88, 99%. Three-year figure moves from 85% to 99% with small rule changes; 5 separate spans. Total Market since 2024: 36% of one-year spans | B: "ahead in 12 of 16 calendar years" |
| Trading a week late costs 0.4 to 2.6 points a year | Shifting the day by 5, 10, 15 sessions gave 22.9, 21.5, 22.7% against 24.2%, with no order to it | **X** as a cost |
| Selling at +30%: no case | They point opposite ways in two tests | C |
| After 10% down, 8 of 12 higher | Too few to teach anything | C |
| One holding in five loses 8% in a month | 21% of 1,220 | A |
| Four changes a month | Median 4 to 5, usually 2 to 7 | B |
| Ratnaveer, Pashupati, Sigma stuck | Exact in the exchange file | A `stuck_shares` |
| Best month, five names made 57% | Rebuilt | **X** for the first page |

**Data expert.** All traps I retested hold. "After weak breadth: next 12 months +27.8%": **X**. It rests on about 12 spells since 2010; in 1999-2008 the same reading was followed by -38%, -8%, +54%, +45%, -43%. Weight of the ten largest (22%, about 35% in 2020): C, the 2020 figure misses about 35 companies. New listings below first close: 61% by my count: C.

## 3. Corrected December figures (Total Market list)

| Strategist said (November's shares) | On the shares really held |
|---|---|
| Next list Friday 1 January | Ranked 30 December, bought 31 December |
| Since 30 November +4.5% | **+3.1%** (index -3.0%); since the 1 December purchase **+2.6%** (index -2.4%) |
| 30 September to date +8.5% | **+7.1%** (index +7.2%) |
| 2026: +50.0% to November | +54.7% to 24 December (index -1.0%), of which live +7.1%; never print it alone |
| Last changes 7 and 9 | 1 December: 6 of 20 |
| 10 in today's top 20, 5 below 40th | **12**, and **4** (Shyam Metalics 58, Allied Blenders 52, Sigma 50, Welspun Living 45) |
| Four sessions -1.1% | -1.1% (index -1.9%) |
| SG Mart in trouble | Sold on 1 December. Weakest now: Shyam Metalics, Sigma |
| Profit fell at 2 | **3**: Anand Rathi -11%, Shreeji -14%, Greaves Cotton (a loss). Middle growth 58%, not 80% |
| Founders' stake fell over a point in 9 | 8 |
| Middle share costs 81 times profit | **87** (19 with a profit; the 750: 31) |
| 90% small and micro, 30% healthcare | **84%** and **23%** (market: 16% and 8%) |
| Only one share trades under Rs 37 crore a day | Four under Rs 30 crore: Madhya Bharat Agro 9.7, Sigma 14, Shyam 28, Pearl Global 29 |
| None has a results date | Kotak Bank, 23 January |

Other lists since 1 December: Nifty 1000 -1.0%, smaller -0.5%. Live: +7.1% since 2 November (index +6.4%); -7.3% since 1 October (index +8.3%).

## 4. Where the reports disagree

1. **"0 of 20 meet a selling rule."** `facts.md` says a share is sold when out of the 90 best *that pass the filters*, and the 50-day average is a filter. Read strictly, Shyam Metalics (0.3% below it) and Sigma (0.4%) are sales. Only the owner can settle it. In the replay the strict reading earned less (19.9% a year against 24.2%).
2. **Is the list behind or level?** Both: 6.6 points behind on 30 November, level on 24 December.
3. **Avoid fallen shares, or do not fear falls?** Fact 6 is about buying one share because it fell. The rule already sells such shares. For the whole index a fall says nothing either way.
4. **November flows.** Use trading days: 1.62 lakh crore.
5. **Profit growth.** Use the middle company everywhere.
6. **Fresh lows.** 43, not the 47 in the breadth file: two recounts agree.

## 5. Five additions nobody proposed (in the JSON)

1. `three_months_say_little`: after three months the rule was usually between 5 points behind and 13 ahead, with no link to the next year (-0.03). About five years are needed to tell skill from luck.
2. `middle_share_2026`: 39% of the companies in the index when 2026 began are up; the middle one is down 9%.
3. `how_many_shares`: one random share trailed the index by 10 points in 45% of years, five in 30%, twenty in 19%.
4. `ranking_turns_over`: of 20 top-ranked shares, 9 remain after a month, 4 after three, 1 after a year.
5. `sector_index_is_not_the_sector`: the financial index rose 13% in three months; the middle financial share fell 6%.

## 6. Looks wrong in the data

- The smaller list's October record (-5.7%) is 0.9 points better than its own holdings before costs (-6.6%).
- Bosch moved +19.5% and then -11.3% on 23 and 24 December, after its 1-to-20 change. The exchange file shows it; check with another source.
- Smallcap 250: price/profit history and company filings contradict each other.
- Greaves Cotton: a loss in net profit, a gain in earnings per share. Sigma: founders' stake up 31 points.

## 7. Not tested

- Any outside source: agreement here means consistent, not proven.
- Smaller-list history: past membership is not held.
- After-tax returns, order-sheet sizes, gains on closed holdings: no figure from me, so not in the JSON.
- How many ideas each colleague tried. The data scientist listed 11 dropped; the more tried, the more a weak survivor should be doubted. The one survivor that failed since 2018 (sector leaders keep winning) is struck.
