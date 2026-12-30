# Watchlist, Data, Guide: notes after the second repair (30 December 2026, prices of 24 December)

`watchlist/`, `data/`, `guide/`: one HTML each. States: Watchlist `?state=empty|typed|missing|old`, `?visit=2026-12-02`, `?add=ITC,SUZLON`; Data `?state=late|unchecked`, `?owner`; Guide `#word`, `?from=`. The first round (S1 to S24, K1 to K23) stands, but for what is named here.

## Critic
C1 One search on the three pages: exact code, ranked or not; exact name; begins with it; old names; a later word. Never across two words.
C2 First today's price, then "On 23 December your app showed −94%; its owner gained 19.5% that day". Without a split: the price and "No known fault", or its fault.
C3 The reading line follows the order printed. C4, S6 No fault box while a split waits for its check.
C5 "In the last week", tab "Week", until a visit is more than a week back. C6 "None of your 5 needs a look this week."
C7 A word without an answer takes the old answer's place; picture and sum keep their room, so nothing moves.
C8 Rows of 72 px; the blue ends under the last; "How to read it" stands there, the opened share beside both.
C9 BLS E-Services: your sentence. C10 "the exchange's price", "ours, splits taken out" in the first line.
C11 "stuck" and "delivery only" lead to their word, and back. C12 "place 14" finds what a place is.
C13 "We do not know '500325'." "bob" and "lic of india" are found. C14 Both lines end on 24 December: 233 and 159.
C15 The plan's note only with an orange dot. C16 The ring stands beside the orange dot. C17 "Divided" only where something was.
Data on the phone: the picture begins at 529 px (was 800); the share's story, "How sure?" and the ten days come under it. A missing day stays above. The four faults: lines. The Guide's 36 rows stay.

## Statistician
S1 Share and market from the first close: Hero Motors +4.7%, market +2.7% since 23 Sep. A short blue mark in the row is the market from that day. "Since …" stays behind every mark.
S2 "About 180 are kept; about half had failed." 94 under a tenth of their high; today's members make most of the gap, the failed ones about 2 points. My words, your counts; not counted again.
S3 At least 97; 149 touched, 1,006 without a known fault; Morepen, GE Power show theirs.
S4 "Of this about 0.22% goes to the state and the exchange." S5 "after three, about half", and whose count.
S7 Genus Power: split off on 6 February, not taken out (1.9%). S8 Three names, each with its figure; from four on "and one more".
S9 53 steps: 23 and 30; 36 corrected, 17 real. S10 Goldiam 315.38; "3 became 4".
S11 "One offer, 25 August: under half a point", both pages. By the same rule Dalmia Bharat Sugar has one on Data: a split-off, 31 October 2025.
S12 "No price after 10 December; a part was split off on the 11th." S13 "Of the 750". S14 "Since its first day" (144 shares under two years).
`?owner`: splits 28 December.

## Places
Nothing on these pages came from `rows_405.json` or `rows_1000.json`. The Guide's "121st as the rule counts" is my own count and already leaves out a held share over 20% below its high.

## The index (first round): every sentence with the Nifty Total Market
**Watchlist:** headline line · edge · reading line · how to read · year line · year picture, Figures · empty page · "Blue". **Guide:** "Is the record real?" (+7.0 / +6.6; 2025 +6.0; the months of 2026 stand against the Nifty 500 in Portfolio's table) · "before October 2021" (+61, +59%). **Data:** "Where does the history begin?" · companies that are gone: Nifty 500, with the reason.

## Checks on the final pages (`sh src/all_checks.sh`)
- **New, `check_search.js`:** your eleven searches and eight more on Watchlist and Data: 38, 0 faults; an answer that is missing moves nothing.
- **New, `check_figures.py --young`:** all 60 shares under a year old, read from the page: change, market and day from the first close, 0 wrong.
- Theme 0 · 2,969 printed figures counted a second time, 0 wrong; 156,675 values behind the pictures, 0 wrong; 12 spoilt, 12 found · changed data followed.
- 320 to 1440 px, eight widths, every state, ten searches on Data, nine young shares on Watchlist (1,401 looks): 0. It found the market's flag cut at 360 px and two marks of the scale touching at 1024; mended.
- Putting in a list: 67 steps at 320, 390, 1280 px, the order of the tabs with it: 0. Every share opened (1,157) and looked up (1,155; 750), phone and computer: 0.
- 99 links, four of them back from the Guide: 0 · 54 pictures by finger, mouse, keys: 0 · 162 things pressed, 23 pictures read: 0 moved.
- Words a phone screen: Watchlist 110, Data 119, Guide 78; Dashboard 106.

## Least sure of
Approved words not counted again: 180 companies, falls of 41 and 37%, tax 20.8%, "14 of 100". Chromium only, no real iPhone. The Backtest page is not here yet.
