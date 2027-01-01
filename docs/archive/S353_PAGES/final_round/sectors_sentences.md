# Sectors: what is still typed by hand (for January; 30 December 2026)

Everything not named here is filled by code since today. Names: K = the ranked sectors by six-month lead (`sectors.js`), all other names from `data_sectors.json`. "Small" words (company, sector) follow `adj()` and `low()`; was / were follow `was()`.

## Rules that cover several lines
- **R1 rose / fell / level:** `rf(v)`: under 0.05% "stood still". Exists.
- **R2 how many:** none "None"; all "All N"; below a third "Only"; else the number. Exists for the map; use it wherever a count opens a sentence.
- **R3 dates:** every "23 November", "24 December" from `HELD.now`, M1, M3, M6, Y1 (`data.py`, first lines; the four days are typed there too: they are the last trading day on or before the same day 1, 3, 6, 12 months earlier).

## Sentences and headings
| Where | Today | Hangs on | Opposite; none; all or tie |
|---|---|---|---|
| Headline (`#h1`) | Over six months healthcare led, then automobiles. Construction came last. | K[0], K[1], K[last] (plural names: "led" fits both) | A tie at the first place (same whole point): "healthcare and automobiles led". All ranked behind the middle one cannot be |
| Kicker | 750 companies; the 18 sectors with ten or more are ranked | `all.n`, K.length | The number moves when a sector passes ten companies (telecom, textiles, building materials have 12) |
| Map heading | …now and on 23 November | R3 | – |
| Map, picture and reading | "23 Nov", "on 23 Nov" (five places in `drawMap`, `mapTip`, its table) | R3 | – |
| List, Breadth | "Bar: 24 December. Upright hollow mark: 23 November"; head "On 23 November, and on 24 September" | R3 | – |
| List, head of "Largest" | The sector in 2026, and without its largest | year of `y26` + 1 | On the first trading days of a year: "since 31 December" |
| List by Strength, line under it (31 December) | "How sure? The two ends hold. If the companies were dealt out blind, the best of 18 would still lead by about 11 points: do not read an order into the middle." | **filled** from `HELD.deal` (`data.py`: 5,000 blind deals, sectors and industries each) | only the first or the last holds; neither ("Not even the two ends are sure", industries today); not shown under Breadth, Largest, Fell 15% |
| Under the headline (vote, V12) | "As a sector index, a year's lead lasted no better than a coin toss: ahead again in 51 of 100." | **filled** from `HELD.again` (`data.py`): ten sector indices, calendar years since 2013, ahead of the Nifty 500, and the year after | once a year; above 55 of 100 the words "no better than a coin toss" go and only the count stands |
| List, foot (vote) | "It describes; it does not say who leads next." | fixed | - |
| Does a lead last?, "How sure?" (vote) | "By all 66 monthly starts since 2021 ... 55 of 100."; "Bought as a sector index ... in 30 of 59 cases." | **filled** from S5 and `HELD.again`; "66" is typed: one more each month | without the figure the sentence goes |
| Map, "How to read" (vote) | "Building materials, telecom and finance moved most since then." | **filled**: the three longest ways of the picture | - |
| Opened row, last line (vote, V3) | "Price for a year's profit: 53 times its middle company ... sure to within 48 to 65. Sectors differ always; low is not cheap." | **filled** from `pe` in `data.py`, each evening | where the span is wider than threefold: "unsure ... somewhere from 41 to 229 times"; fewer than ten companies with a profit file: no line |
| My share, by its name (vote, V14) | "+149.9% over the year. The middle healthcare company +19.8%, the middle one of all 750 ..." | **filled** | less than a year on the exchange; its sector not drawn; no such name; several names |
| Opened row | heads "23 Nov"; "on 23 November", "on 24 September"; "since 24 December 2025" (twice) | R3 | – |
| By value, the choice of company | "Construction …; without Larsen & Toubro" (figures and verbs are filled) | the sector ahead only through its largest (`alone`), the largest gap first | None through one company: "By value 14 of 18 sectors did better than their middle company"; none ahead either: "By value and by the middle company the sectors tell the same" |
| By value, foot | 2026 to 24 December; each a member on 31 December 2025 | `y26`, `now` | – |
| Lifting: title, foot | since 30 September; from 30 September to 24 December | S30 in `data.py`: the end of the last quarter | On 1 January it becomes 31 December: 1 to 5 trading days are no story; keep the old quarter for the first month |
| Lifting, "How to read" | points of the Total Market's **rise** | sign of `lifted[0]` | "fall" |
| My share, heading and "How sure?" | Mostly the share. The sector explains about one eighth | `tells[1]` = 12.2 of 100 | under 5 "almost nothing"; 5 to 9 "less than a tenth"; 10 to 15 "about one eighth"; 16 to 22 "about a fifth"; 23 to 30 "about a quarter"; above 50 the heading turns: "Mostly the sector" |
| My share, sentence | down 15% … is among the worst in healthcare, and better than most in construction | share of each sector's `yr` below −15: lowest (13 of 100) and highest above 50 (building materials 73, technology 69, construction 68) | "among the worst" up to 20 of 100; none above 50: "nowhere better than half". Today the most extreme is building materials, not construction |
| My share, years since 2011 | between 3 and 24 of 100, usually 14 (twice) | approved S4: 16 years, once a year | add 2026 when the year is over |
| Profit, heading | most companies earn **more in every sector counted** | `pf`: earned more ÷ counted, above half in all 18 (thinnest: textiles 7 of 13) | "in all but one (textiles)"; "in N of 18"; exactly half is not "most" |
| Profit, line under the heading (31 December) | "Counted from the record of 26 September 2024, when prices were dear." | price to profit of the market on the record day against its usual: 28.2 against 23.7, dearer on under 1 of 100 days | not dear on that day: leave out the second half |
| Profit, all of it | Since September 2024; 26 September 2024; September 2026; June 2024 | record day of the market; last quarter with results | A new record: the comparison starts anew, the whole part waits until a quarter has passed |
| Profit, foot | Media had too few | ranked or small sectors with fewer than eight profits then | none: leave out |
| Does a lead last?, heading, "How sure?" | It once did. Since 2021 about as often as not; eleven half-years | approved S5: 9, 7, 5 of 11; monthly starts to November 2026 | From June 2027 a twelfth half-year. 8 or more: "Since 2021 it did again"; 3 or fewer: "Since 2021 the leaders mostly fell behind". The statistician: 5 of 11 is the lowest of six ways to cut the years (others 6 to 8) |
| Months, line under the title | twelve whole months and December so far | `months` | on a month's last day "thirteen whole months"? no: "twelve whole months" |
| Falls, texts | the crash of 2008 is not in it; **Four** began later | `falls`: start after March 2012 | – |
| Falls | "in only N bad spells": cases under 200 days apart count as one (rule new today, gives the approved five) | `spells` | one: "all in one bad spell" |
| Falls, closed line | "Since 2012 state-owned banks fell ..." | first day of the file (21 February 2012) | fixed |
| Falls, who held up (31 December) | "Technology also fell alone: 44% to 1 July 2026, the Nifty 500 1%." | **filled** from `HELD.alone`: a sector named before it whose deepest fall was 20% or more while the Nifty 500 was down 5% at most | rose / stood still; none: the sentence goes |
| Falls, foot | Banks, private and state-owned banks overlap | fixed | – |
| "How old each figure is" (six rows), page head "Thu 24 Dec 2026", "Prices of 24 December 2026", "Quarters to 30 September 2026" | R3 and the last quarter | – |
| Axes: week by week 2024, 2025, 2026; twelve months Jan, Apr, Jul, Oct | typed as day marks in `leadLine`, `yearLines` | first year of `wk`; the four quarter starts inside `days` | – |
| "Since 2012 or before" for an index, "21 February 2012" | first day of the held file | fixed | – |
| Example days `?late`, `?missing` | "The closes of 28 December have not come in"; "12 of 750 companies" | the day; the count of members without a close | one: "1 of 750 companies has"; none: no box |

## Typed names, no figure
Order of the three companies in "Over the last year too" (healthcare, medicine, technology) and consumer durables as the second example: chosen by hand, the figures and verbs are filled. More than three exceptions turn the sentence into a count. "Media" in the band shows its lead only when a small group stands above the first ranked sector.
