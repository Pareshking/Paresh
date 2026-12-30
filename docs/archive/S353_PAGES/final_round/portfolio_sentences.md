# Portfolio: words typed by hand that hang on the day's data (list B, 30 December 2026)

For the builder. Source: `work/fin_portfolio/src/build.js` (B) and `portfolio.js` (P). TM: Total Market, S: Smaller companies, N: Nifty 1000. Pictures are done: every label, total, date and scale in them comes from the data (`other_data.js` tries it).

## Rules that cover many lines
- **R1 ahead / behind**, two results: more than 1.0 point: "ahead of", "behind"; within 1.0: "level with". One word for heading, card and spoken label.
- **R2 finished months**: k of n ahead. 0: "Behind in all n" (2: "both"; 1: "in its one finished month"); all: "Ahead in all n"; else "Ahead in k of n finished months".
- **R3 running month**: "In [month] so far it is ahead / level / behind"; on the month's last close the clause goes and the month joins R2.
- **R4 rose / fell**: "n have risen, m have fallen"; n = 20: "All 20 have risen"; n = 0: "None has risen"; no change: "k are level"; no price: "[name] has no price".
- **R5 gave / took**: points above 0 "brought" or "gave", below 0 "took" or "cost", within 0.05 "neither gave nor took".
- **R6 day**: every "24 December", "24 Dec" = last close; "1 December" as list day = last list.

The limits (1 point, 2, 10, 45 to 55 of 100) are my proposal, no approved rule: the statistician should confirm them once.

## Line by line
| Where | Today | Hangs on | Else |
|---|---|---|---|
| TM h1 | "Level with the market since it went live." | P1 live, R1 | "Ahead of / Behind the market since it went live." |
| TM h1, second half | "The big gain was worked out afterwards." | Jan–Sep; fixed | stays; once live is above +44.4%: "The first big gain" |
| Live card, `t-live` | "Behind in both finished months. In December so far it is ahead." | R2, R3 | R2, R3 |
| Same | "Too short to judge." | live months < 12 | from October 2027: drop |
| Live card, three small figures | "24 December", "December so far", "Below its high of 18 Dec: 1.1%" | R6, P18 | at the high: "At its highest close"; list day: first day of the new month |
| `t-line` | "No share is past a selling line." | count over all three lines | one: "One share is past a selling line: [name]."; several: "[n] shares are past a selling line."; no price: as `?day=missing` |
| Dark card | "Ahead of the index in 26 of 48 months" | fixed | – |
| Under the cards; S, N under the card | "To December: earned under the old selling rule." | list day 30 December | from January's first finished month add: "From January 2027: the new one." |
| `months` line | "Live since 30 September: +7.0%." | P1 | sign; the first quarters fixed |
| `who` h2 | "The 20 it holds brought 12.7 points. The 19 it has sold took 5.1." | P4, both counts, R5 | none sold: only the first sentence |
| `who`, next line | "That is built in: it keeps what rises and sells what falls." | held > sold | held ≤ sold: "This time what it sold did better than what it kept." |
| `who`, computer; `turn` | "healthcare gave 6.1 points and capital goods took 3.1" | first and last sector, R5 | all gave: "the least came from …" |
| `few` line | "live, five of 39 more than all of it"; "the other 34 together lost"; "22 of the 39" | P6 | less than all: "[x]% of it"; "the others together gained"; total below 0: "it lost; the five best softened it" |
| `turn` | "What put it behind, and back?"; "To 25 November −0.3%, the market +8.2%. Since then …" | day of the widest gap (the script finds it; `sectors_two_parts` must be cut on the same day), R1 | gap widest today: "What put it behind?", one stretch |
| `others` | "A mix … lost 1.5%; the list made 7.0%"; "made by its largest companies: the Nifty 50 rose 11.8%" | P23, R1 | lost / gained; if the Nifty 50 is below the market: "not by its largest companies" |
| `days` line | "In the last five trading days −0.8%, the market −1.5%." | P22 | figures only |
| `days` | "ahead on 28 of 58 live days: a coin's toss" | P27 | 45–55 of 100: "a coin's toss"; else "more / fewer than half" |
| `days` | "0.6 points ahead, over five days 0.7, over twenty 8.4" | P27, R1 | "behind"; mixed signs: name each |
| `four` | figures since 2 November; "one portfolio with a finished month … One month cannot tell" | P29, P30 | "[n] months cannot tell" to 11 |
| `hold` h2 | "20 shares. The five it has held longest were bought before it went live." | purchases before 30 Sep | one: "The one …"; none: "All were bought live." |
| `hold` line | "Bought between 2 March and 1 December; 0.1% is cash. 16 have risen and 4 have fallen." | first, last purchase, cash, R4 | R4 |
| `hold` side | "84% of the money is now in small and micro companies, 35% in January; in the market 15%. So the market is not its only fair yardstick" | P21 | within 10 points of the market: drop "So …" |
| `t-near` | "Sigma is nearest: a fall of 4.5% would take it to the 20% line." | smallest distance to any line | name the line; past it: as `t-line` |
| `all`, Place | "today Sigma and Shyam Metalics, just below their 50-day averages" | held, below the 50-day, above the 200-day average | none: end after "200-day average." |
| `trades` | "24 of 64 …; 2 of 7; 10 of the 15 others"; "All 86 … 52, 31, 3" | P28 | the 64 and 15 fixed; from 31 December a second sentence for sales under the new rule |
| `trades` | "of the 20 it holds, 16 are up" | R4 | fewer than half up: drop "So the count …" |
| `sectors` h2 | "Healthcare is far ahead over six months, and gained more in the last month. Capital goods are behind." | the list's largest sectors, P9 | ≥ 10 points "far ahead"; 2–10 "ahead"; ±2 "level"; "gained / lost ground in the last month" |
| `sectors` line | "rose 22 points more …, over the last month 8 more" | P9 | "less" |
| `t-not`, `notheld` | oil and gas 6.2%, software 6.0%, metals 4.1% (now by code); "Property … ahead, construction … behind" | sectors without a share, by size | none: "It holds a share in every large sector." |
| `mix` | "No. Finance was 40% in January and none in April"; "capital goods … 13% now; healthcare … 23% now" | P10 | "now" from the last day; pictures hold twelve lists of 2026: January needs a year in the label |
| `together` | "about as much as any 20 shares"; 0.14, 0.16 | P31 | difference > .05: "more / less than" |
| `lines` h2, line | "from April to August"; "The other four months together lost 9%" | fixed | – |
| `falls` | "Once with the market. Once with most other shares. The deepest was mostly its own" | the three falls | a new fall of 10% or more: new row; index fell ≥ ⅔ as much: "with the market"; else the average share ≥ ½: "with most other shares"; else "mostly its own" |
| `below` | "Now 1.1%. Live it was at most 12.6%" | P26 | 0: "Now at its highest close" |
| `bumpy` | "about one and a half times"; worst day, worst month | P26 | .9–1.1: "about as much as"; a new worst |
| `later` | "From 30 October +11.8% …, from 30 November …"; "no pattern" | P14 | a row a month; the four newest |
| `luck` h2, reading | "Live it beat about 9 in 10 random lists" | P13 | ≥ 95 of 100: "nearly all"; 45–55: "about half"; < 5: "almost none" |
| `luck` | 62 of 100, fewer than 1 in 100 | fixed | – |
| `sell` | "About ₹21 to 30 crore …"; "4 to 5 days"; Madhya Bharat, ₹10 to 14 crore | P12, thinnest share | two within 10%: "Two thin shares decide"; both windows the same: one figure |
| `alone` | "since then +7.7%, the rules +7.0%" | P6b | years fixed |
| S, N h1, card | "behind its index in one of two finished months"; "One finished month, and behind in it."; "Ahead in October, behind in November." | P32, P33, R2, R3 | R2, R3; from the fourth month only R2 |
| S, N facts | ₹5.4 crore, 19 days; ₹20 crore; "14 of 20"; "It shares none of its 20" | P12, both lists | one: "It shares one"; "hardly a second opinion" only from 10 of 20 |
| S, N "What has to wait" | the three lines | live months | from 12 months: drop lines 1 and 2 |
| Foot | "One date for the whole page: 24 December." | all prices of one day | as in `?day=missing` |

**Filled by code since today:** next check, recorded months and days, running month in `made`, young lists' shares past the 20% line, the foot of each list.

## After the four experts (31 December 2026; P1 to P10)
Filled by code (`build.js`, `portfolio.js` from `trading.py`, `weights.py`, `recount.py`); only the words around the figures are typed.

| Where | Words | Hangs on | Else |
|---|---|---|---|
| Line over the headline, four lists (`FEE`) | After 0.3% to buy and sell, before tax, no dividends on either side. | the cost named in the record's own README | - |
| `check` line, `later` (`ATLIM`) | at 4 of 44 live trades the share closed at its limit, at 3 of them it stood there all day, so nobody could be sure to deal. Done one session later, those four trades would have cost about 0.6 points: more than the whole live lead. | the close is the most (bought) or the least (sold) it may be that day; all day: high = low; the next close | all of them all day: "stood at its limit all day" · within .05 of the lead: ": the whole live lead" · none: the sentence ends after "close" · one: "that trade" · they would have gained: "brought" · less than the lead: ", of a live lead of x." · 0.0: left out |
| `t-near` (`NEAR`, `LIM`) | Sigma ... of 4.5% ..., trading limited since 11 Dec | smallest distance; series BE or BZ on the last day | not limited: nothing |
| List of the 20, smaller companies | price stuck | high = low = lowest allowed price on the last day | nothing |
| `sell` (`THIN`) | just under ₹10 to 14 crore a day | the thinnest share, 20 and 60 days | "about", or the plain figure |
| `t-not`, `notheld` | Large sectors it does not hold | the market by the shares that trade, floor 5%, members of the day; 4% or more without a share | none: "It holds a share in every large sector." |
| Sector table, words (`recount.py`) | ahead, level, behind; gained, steady, lost | from one full point either way, as on Sectors | - |
| Bars of the holdings, phone | held | fixed | - |
| `one day` fold | From 30 December it checks a day earlier; that this did better may be luck. | fixed: a decision of the test | goes when a year of checks has run |

## After the vote (31 December 2026; V5, V8, V15, V16, V17 and the fourth trade)
Filled by code from `approved.json` (`weights.py`, `wait.py`, `trading.py`); typed are only the words around the figures.

| Where | Words | Hangs on | Else |
|---|---|---|---|
| `luck`, line with the bar (`WAITS`) | A rule truly 5 points a year better is still behind after one year in 4 of 10 cases, after five in 1 of 4. | the swing of the monthly lead, all finished months since November 2021 (P36) | the nearest plain part: 1 of 10, 1 of 5, 1 of 4, 3 of 10, 1 of 3, 4 of 10, half |
| `luck` (`ALONE.line`) | January’s list left alone did better in 2023, 2024 and 2025, worse in 2022 and from January to September 2026 (+6.6 against +44.4%); live about level. It pays no costs in this count. | every period of P6b, none left out | none better: "did worse in …" · live: within 1 point "about level", else "better", "worse" · "the rules" pay their costs: said by the last sentence. January 2027: a new list of January begins; the old periods stay |
| `alone`, line and first sentence | Of 49 one-year stretches the rules were ahead in 17. · To 30 September 2026 +6.6%, the rules +44.4%; since then +7.7%, the rules +7.0%. | P6b | - |
| Over the three boxes (`t-old`) | All of this was earned under the selling rule that ends in December. | the page's day before 31 December, when the first list under the new rule is bought | from then: "To December, all of this was earned under the old selling rule." (so in `?day=january`) · the lists of 1 October and 2 November keep their own line |
| `hold`, side | in the market 15% | the small 250 and the micro 250 by the shares that trade (P21) | - |
| `sectors`, now a fold | Healthcare is far ahead over six months, and gained more in the last month. Capital goods are behind. | as before (line `sectors` h2 above) | - |
