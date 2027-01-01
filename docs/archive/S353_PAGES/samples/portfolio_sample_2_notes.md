# Portfolio, sample 2: one strip of time

**Idea.** Every month since November 2021 stands on one strip as points ahead of or behind the Nifty 500, and the three kinds of result lie on three grounds: dark (before the record, open bars), pale green (January to September 2026, hatched), white with a rim (live, solid). Each answer on the first screen runs down into its own stretch. The page then opens the strip backwards (live, the shares held, January to September, the years), each part on the ground of its stretch, under a small copy of the strip.

The figures did not speak against the idea, with one limit: money is never drawn as one line, only each month's lead.

Open = seen at once; fold = closed on both widths, its line gives the answer.

| Row, or part of the user | Stands | Picture |
|---|---|---|
| 1 Return, live and worked out (user) | first screen; again in Jan–Sep | three cards; daily lines in two pieces, each from zero |
| 2 Months ahead, split (user) | first screen; the split 18 of 25, 10 of 25 in a Years fold | the strip |
| 3 The bad 2025, four years, −41.0% | first screen (card and strip); Years, open | pairs of bars, the fall under them |
| 4 Held and sold | Live, open; sectors fold | 39 columns; bars |
| 5 Behind, then ahead | Live, text by row 4 | none |
| 6 Five shares | Jan–Sep, open | 92 columns, two inks |
| 6b January's list left alone | Years, fold | bars, 2022 to 2025 |
| 7 The two falls | October: Live, open; both in Jan–Sep | four bars; two bands |
| 8 What it holds | Shares, open | a bar from each purchase to today |
| 9 Sectors, 6 months and 1 month; gaining or fading (user, two parts) | Shares, open, holdings named; sectors not held in a fold | two bars a sector, words |
| 10 Its character | Shares, fold | small columns, 12 lists |
| 11 Trading, tax | Jan–Sep, open | three bars of ₹100 |
| 12 Days to sell the thinnest (user) | Shares, open | 20 dots |
| 13 Skill or luck | Years, open: it is "how far can I believe it" | five strips |
| 14 Another start | Live, fold | table |
| 15 Other lists | line under the strip; the switch | first screen of Smaller (`sample.html#smaller`) |
| 16 Can I check it | Years, fold; the five versions by the +44.4% | none |
| 17 Cash | Years, fold | none |

**Left out:** "2026 to November" of row 3 and the rules' 54.5% of 6b: each is one figure for 2026. Live day by day has no picture of its own: the Dashboard has it. The Nifty 1000 view is not drawn (the switch shows Total Market).

**Touch.** Strip: month, list, index, points, kind. 2026: day, both lines, counted from when. 39, 92 and 20 shares: name and figures; holdings: price paid, close, change, weight. Years, random lists, twelve lists: their row. All nine keep one reading line, filled at rest.

**For a portfolio with two months of record** the empty stretches keep their place with a dashed rim; tabs Jan–Sep and Years go. Its October index is +0.2%, not −0.8%: counted from 1 October, the day of purchase (my reading of the daily series), said on the page.

**Least sure of.**
- Three grounds, three fillings and dashes may be more signs than needed; ground and filling alone could do.
- In the strips of random lists the mark for 2026 stands at the place of a joined figure. It is not printed, but the axis lets one read it.
- The −41.0% runs from before the record into the live months: one dashed line across all three kinds, as the engine gives it.
- Months are against the Nifty 500, years against the Nifty Total Market, as in the file; both named, still easy to miss.
- "Gaining, fading" are the user's words; the statistician says gained and lost ground.
- `approved.json` says media has eight companies in the caution and seven in the row: I print neither.
- Looked at only on the first screen: night colours, 320 and 768 px. Not tried: a screen reader.

Check: `node check_figures.js`. Build, inside `src`: `python gen_body.py`, `node build.js`, `shot.js`, `join.py`, `touch.js`.
