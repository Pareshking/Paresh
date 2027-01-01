# Which findings are real, round two

Prices to 24 December 2026. My own test came first, then the author's script. Facts to print: `approved_facts_round2.json` (36). Code: `scripts/`. *Replay* = the rule run on old prices, knowing how they ended.

## 1. The ten new facts most worth a place, ranked

| # | Fact (id) | How sure |
|---|---|---|
| 1 | The jumpiest shares lost 30% in a year in 28 of 100 cases, the calmest in 6. A 30% gain was as likely: 27 (`jumpy_shares`) | Very. 27 of 28 starting years |
| 2 | The list's rule once trailed the index for 19 months, by up to 30% (`long_waits`) | Replay |
| 3 | Investing on each year's worst day since 2000 still earned 11.8% a year; monthly 13.3% (`day_you_invest`) | One long rise |
| 4 | Fear index 12.7: about 3.7% either way in a month; holds 7 times in 10 when this low (`fear_index_range`) | Size only |
| 5 | How bad is this fall? Words worked out from the closes (`how_bad_is_this_fall`) | 17 years |
| 6 | When the index falls 5% in a month, 16 to 18 of the 20 strongest fall too (`one_bet_in_a_bad_month`) | Very. 44 months |
| 7 | Six of 20 changed on 1 December; the new rule usually changes five (`how_many_change`) | Replay |
| 8 | A strong-share index made 4.7% since 30 September; the list 7.1% (`strong_share_index`) | Exact, too short |
| 9 | When the index was back at its 2008 peak, 1 share in 3 was (`recovered_index`) | 15 recoveries |
| 10 | On results day 1 share in 6 moves over 5%; on other days 3 in 100 (`results_day_jolt`) | Very |

## 2. Signals

**One reading, not four. True of strong shares, small, and acting on it since 2010 did not pay.**

| Question | Answer |
|---|---|
| Foreign buying | **STRIKE "Better months for momentum next".** The coordinator is right. Against the average share the gap is -0.38 to +0.05 points a month, cut six ways; one month (May 2020) decides the sign. The pass came from smaller companies beating the size-weighted index. Sentence: *"Heavy foreign buying has told us nothing about whether strong shares will beat other shares next month."* |
| The other four | **They stand, as one** (overlap 0.66 to 0.87). Error ranges redraw whole spells. Index above its 200-day average, strongest 100 less the average share: **+1.0 point a month, likely 0.5 to 1.6**, 19 weak spells since 2010. The others +0.9 to +1.0 (0.2 to 1.7). Luck 0.3% to 2%; 2% to 13% after seven tries. The shifting test flattered a little |
| 2000-09, never tuned on | Same direction in all four; the 200-day reading alone +0.8, range **-1.5 to +2.1**, 7 weak spells. All years: +1.0 (0.5 to 1.5) |
| Outside evidence | American shares 1929-95: +0.93% a month after rising markets, -0.37% after falling (Cooper, Gutierrez, Hameed, *Journal of Finance*, June 2004; search summary read, not the paper) |
| Twenty shares? | In the Nifty 500, yes: +1.8 (0.7 to 3.0). **In the list's own pool it does not show:** since December 2021 the replay led by 1.5 points after strong months, 1.3 after weak. Say "strong shares", never "the list" |
| Did acting pay? | Since 2010, no: held 23.5% a year, deepest fall 35%; in cash after weak months 20.3% (22.1% if cash earned 6%), fall 32%. Worse in both halves before interest; with it, level in 2010-17. **In 2000-09 it helped** (fall 49%, not 72%), so date the sentence |
| One line? | Fair, from one reading. A count is not: today the index is above both averages while only 39% of shares are above theirs |

**Approved** (`trend_line`), low on a page, all or nothing: *"Since 2010, after months when the Nifty 500 ended above its 200-day average, the strongest 100 shares beat the average share by about 1 point the next month. After other months they had no lead. Moving to cash in those months did not pay: on past prices this list's rule made about 20% a year that way and about 23% without. The rule does not use this reading."*

## 3. The fund manager's seven counts

| Item | Verdict |
|---|---|
| 1. Momentum index | **Approved, changed.** Nifty 500 Momentum 50 +4.7% v list +7.1%: prices without dividends; list after costs to November (6.9 after December's). **Struck for the smaller list:** +2.3% is an index of larger companies. Use its own pool |
| 2. Live fall | **Approved.** -12.6%, 7 to 23 October (index -2.9% then, -3.8% at worst); now 1.1% below |
| 3. Long waits | **Changed.** His figures are exact for the 50 strongest (19 months, 16%, now 8%). For the list's rule the wait is alike, the depth nearly double: January 2025 to August 2026, 19 months, **30%**, now 4%. Old rule: 27 months, 35%. New rule in the Nifty 500: 32 months (26%) and, in 2018-20, 25 months (23%) |
| 4. "Four or five of 20" | **Only under the new rule.** New: usually 5, middle half 3 to 6 (60 replayed lists; Nifty 500: 4). Old: 8 to 9, middle half 6 to 10; really 7, 9 and 6 |
| 5. Healthcare 23% v 8%, limit 40% | **Approved.** The limit binds only on list days |
| 6. "Never fewer than 11" | **Struck.** His month is September 2026: 6 of his 20. The replayed rule had 11 (new) and 8 (old); by the site's score the lowest is 10. The number depends on the ranking. "Usually 16 to 18" stands |
| 7. 8 of 9 worked out, 0 of 2 live | **Approved.** Never add them up |

## 4. Verdicts on the two reports

A = use as is. B = changed wording (in the JSON). C = context only. X = strike.

| Claim | My test | |
|---|---|---|
| **Historian** 1 jumpy | 6 v 28, gains 27 v 27; calm 13 v 28 before 2010. Middle result +10% v -7% by month, -1% from Decembers | A |
| 2 recovery | Same in all 15 | A |
| 3 best days | Exact. 18 of the 20 best are before 2010, on the unofficial index | A |
| 4 one bet | See section 3 | B |
| 5 two shares | 19 of 27; without two, **14**, not 11 (13 by another ranking). Random twenties: 58%, then 30% | B |
| 7 fear index | 74% held; **only 69% when as low as now** | B |
| 8 best sector | Led again 2 of 28; better half **12**, not 14 | B |
| 9 day hardly matters | Rates exact. **In money it matters:** Rs 1 lakh a year became 279 lakh on best days, 221 monthly, 170 on worst | B, heading X |
| 12 index beats most | **18 of 27.** 1999 has no index before June | B |
| 13 20% below | 18% and 45%. "1 in 7" uses a narrow set: X; keep "1 in 9" | B |
| **Analyst** 1 share issues | 63 v 25 lost money, 14 of 14 starts. **Vodafone Idea did not "halve": Rs 38 to Rs 11**; halved only for those who paid for new shares | B |
| 2 missed deadline | 18 v 11 (his 23 v 13), 17 of 18 seasons. First time late: 15. Missing from the file means nothing | B |
| 3 early reporters | 70 v 61, 9 of 9; Nifty 500 alone 8 of 9 | A |
| 4 fall of 10% | 234 cases, 32 v 45. Just clear of luck | A |
| 5 small to giant | 1 or 2 of 250; half left | B |
| 6 changing list | Exact | A |
| 8 new issues | 27 v 15 lost half. Since 2018: 9 v 4. "53 lower after a year" needs its partner: 51 of any share | B |
| 9 results day | 17% and 43% exact. **Ordinary day is 3 in 100, not 1:** his count included non-members; raw exchange file agrees with me | B |
| 12 delivery only | 22 v 16, but equally jumpy shares 19 | C |

**Quick look, one test each.** Agree: historian 6 (38 v 44), 11; analyst 7, 10, 13, 14. Historian 10: I count four rises, then three: C. Historian 15: **X**. Shares under Rs 50 lost more (22 v 8) but also gained 30% more often (41 v 28) and doubled more (17 v 4). **Not tested:** historian 14, 16, 17, 18; analyst 11; both "myths" boxes.

**Luck.** The historian made 48 claims about the future, the analyst 116. Multiplied by those counts, the jumpy-share, late-results and share-issue facts stand easily; the 10% fall, founders' sales and the trend line sit near the edge. I used one definition per claim, two for the lists of 20.

## 5. The dropped ideas

| Idea | |
|---|---|
| Days most like today; one sector crowding | Agree; not rerun |
| Under 20% of shares above average | Agree, a caution. But "8 of 8 higher" hides two that were flat (+0.2%, +0.5%) |
| After +10% in a month | Agree, useless: +7.9% v +3.8% |
| Month of the year | Agree, dead (link 0.12) |
| First close above the average | Agree, the opposite stands |
| Calm shares earn more | Agree, dead as a gain |
| Last month's losers; three-year losers | Agree, dead |
| Drift after results | Agree: +2.7 points a season (1.6 to 3.8), 43 of 54. **All from the bad side**; I find nothing on the good side (-0.2, he has +1.2) |
| Fast profit growers | Agree, cannot be known; not rerun |
| Founders raise; founders cut | Agree: dead; fading (-13, then -3 points) |

## 6. For the designer

| | Answer |
|---|---|
| a | **Nifty 500 Momentum 50**, chosen before I saw its result: strength only, 50 shares, widest pool. +4.7% |
| b | Six on 1 December; usually five under the new rule |
| c | *"The live result since 30 September was earned under the old selling rule. The new one decides for the first time on the list of 30 December, so it has no live record yet."* |
| d | The average share each list can choose from. Nifty 1000 list +7.1% v +2.2% (since 2 November). Smaller list -7.3% v -3.4% (since 1 October). Not side by side |
| e | **Yes, held.** The column "Rank (-1M)" is 23 November; my own ranking agrees (0.998). All 60 are in the JSON |
| f | 13 of 17 right; 8.6% v 7.5% over two years. From January 2025 it is 5 points *behind*: say 2025 far behind, 2026 ahead |

**Fall test, Nifty 500.** Print the sentence of the worse label (in the JSON).

| | Ordinary | Bad | Rare | Extreme |
|---|---|---|---|---|
| One day | under 1.5% (1%: 29 a year) | 1.5 to 3% (15 a year) | 3 to 5% (29 days since 2010) | 5% (8 days, 4 of 17 years) |
| Four days | under 3% (2%: 13 a year) | 3 to 5% (7 a year) | 5 to 7% (2 a year) | 7% (6 times) |

The list swings more (1.6 times the index's daily move) and has its own cut-offs. In 1999-2009 a 3% day came 12 times a year.

## 7. Not tested, and what looks wrong

- No outside price source. After-tax results. Whether a fund copies the momentum index. Pool averages use today's members.
- Six in ten filings match a share we hold prices for: the late-results figure misses many tiny companies.
- Nothing new looks broken in the data; the known faults (results times 2013-18, old names) hold.
