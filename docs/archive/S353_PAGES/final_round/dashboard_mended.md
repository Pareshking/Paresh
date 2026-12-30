# Dashboard: mended, 30 December 2026

`work/fin_dashboard/dashboard.html`. New figures: `facts/facts_i.json`, written by `src/count_index.py` beside the older facts, which are untouched. Each method first ran on the Nifty 500: 612 approved figures, 0 different.

| Where | Before (Nifty 500) | After | Counted |
|---|---|---|---|
| First screen, Total Market list | +7.2%, Dec -3.0 | **the market +6.6%**, Dec -2.9; "level with" stays | index closes from 30 Sep |
| Nifty 1000 list | +6.4 | +6.2, and "until the Nifty 1000 has a history of its own (January 2027)" | from 2 Nov |
| Smaller companies | +8.3, Dec -3.0, day -0.9 | **Nifty Microcap 250 -5.0**, Dec -1.8, day -0.3, "the nearest there is ..." | from 1 Oct |
| Widest gap | 9.2; 4.4; 20.0 (26 Nov) | 8.5; 4.1; 6.0 (12 Nov) | daily lines |
| Months | Oct -0.8, Nov +11.4 (9.7 from 2 Nov) | Oct -1.2, Nov +11.1 (9.4); smaller -7.8, +5.0. Last line of the table: "Nifty 500, as recorded: ..." | |
| Falls of 2%, 3% in four days | 13 and 7 a year | 11 and 7, since October 2021 | each fall once |
| Its worst fall, index | -2.9% | -3.1% | 7 to 23 Oct |
| Middle share below its high; usual | 21%; 18% | 23%; 19% (8 to 27) | 739 shares |
| Above the 200-day average; usual | 39; 55 | 38; 55 (31 to 84) | 160 closes, `ma_warmup`: 279 of 743 |
| Dots | 494 shares, 257 below 20% | **739, 420**; three rows to 5% on the computer, same height | |
| Beat the index | 157, 190, 152 of 500 | 205, 263, 200 of 750; 12 months 40% | members of the first day |
| Average share; middle share since 30 Sep | +0.1; -1.7 | **-2.3**; -4.0; 12 months +2.4; -9.0 | |
| Times yearly profit | 22.1, usual 23.8, lower on 16% | 22.2, 23.7, 17%, since October 2021 | weekly |
| Deep fall, index | -10%, Rs 90,000, worst -19% | -11%, Rs 89,000, -19% | same days |
| The rule's longest wait | 26 months | 26 months, against the Total Market | same replay |
| January to September 2026 | -7.7 | -6.8 (Nifty 500, as recorded: -7.7) | |
| "50 largest" | | "Nifty 50" | S377 |
| Anand Rathi, to its lower average | 15.5% | **16.6%**, as on Portfolio; on the Nifty 1000 list it now stands after Greaves | `with_exit_average`; the other 58 rows agree to the digit |

## What turned round
1. **Smaller companies:** "far behind the market" (15.4 points) is now "behind its index" (2.1). Its heading "Far behind the market since 1 October" is "Behind its index in November, ahead so far in December".
2. **Index and middle share:** a gap this wide came on 1 day in 9 (since 2010); in the 750 on about **1 day in 100** since October 2021 (12 of 1,279).
3. The average share since 30 September: from level to a loss. "Just over half" 20% down is "more than half" (57%).

## "Stuck", day by day since 1 December
One price all day at the limit: Ratnaveer 23 and 24 Dec, Raymond 15 Dec. Only closed there: Ratnaveer 22, Raymond 14 and 16, Sigma 10, Kabra 21, Shukra 2 Dec. So Sigma, Kabra and Shukra lose the cross in the dots and are named as closed at the limit; 22 December reads "at its limit"; Pashupati was stuck on **10** of its next 20 days, not 13.

## What stays with the Nifty 500, always named
A year after a fall, and Rs 1 lakh a year (since 2000; reason said here, once); rare and extreme falls (since 2010); two shares carry a year; the best three of a month (replay on its shares); shares back at an old high; "a bargain?"; bad months (since 1999); the 50 strongest, and the picture of waits (2010 on); **31 and 24 months** under water; moving to cash; the jumpiest; one share at random; results days (since 2019; it said "the market"); the recorded months.

## Checks on the final build (sha256 1b61421c, 30 December, 19:25 IST)
- Figures 17,175, days 326, missing close: 0 different.
- `full.js` (light, dark, opened; 3 lists): all 9 states at 1280; 3 states at 390, 768, 1200: no word cut or over another; one sentence of 29 words, as before.
- Sideways scroll, 315 looks: 0. Jump 0 (320, 390, 1280). Press: 1280 0; 390 1 of 42, "Show all 20 shares", below.

On the build before (875d90c9); since then only the first table's letters changed ("Microcap 250" ran into the next column, 768 and 1200 to 1408 px):
- `full.js`, all 9 states at 320, 360, 390, 1440. `spoil.js`: 34 spoilt figures, all caught.
- First screen and live line, 8 states, 3 lists, 390 and 1280, counted again from closes: 288 of 288. One mended: example evening -2.3%, exactly -2.4%.
- Words over dots, header 0. Controls: 1, as before (the test wants 12 menu pages, there are 11).
- Market's sentence on the Dashboard's line (50 strongest, Nifty 500, September 2026, best lead) holds.

**"Show all 20 shares"** (phone): 15 rows open above it, so the button goes down with them; holding it would pull away the rows being read. Mended beside it: the choice of order appears above the rows and pushed them down by 56 px; now 0.

## Seen and left alone
1. On the computer the box "Is a share this far down a bargain?" covers the counts of the 40% and 50% lines (now 73 and 22). As before.
2. Phone: "Middle share below its one-year high" is pulled apart across the line. As before.
Pictures: `shots/mended_*.png`.
