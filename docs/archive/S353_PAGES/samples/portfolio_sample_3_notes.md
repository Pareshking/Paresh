# Portfolio, sample 3: the shares do the talking

**Idea.** The first screen puts three results (live, worked out, the bad year) beside the 39 shares that made the live one: 20 held, 19 sold, each by name with its points. Then: what the shares have in common, how the result came about, what speaks against it. One rule for every picture: **filled or solid = live, hatched or dashed = January to September, open with a dashed rim = the years before**; the less a figure was lived through, the smaller it stands.

**Where I left the idea.** The shares cannot open the page alone: that the held ones rose and the sold ones fell is built in (57 of 59 stretches), so the result stands left of them and the warning under them.

Tabs: Shares, Sectors, Record, Doubts.

| Question (row), user's part (U) | Where | Picture; what touching gives |
|---|---|---|
| 1 return since 1 January, two parts (U) | first screen; Record, first | table of three; two line pictures on one scale with a double line between; date, list, index |
| 2 months ahead, two parts (U) | under the same two pictures; sentence on the first screen | a box and the points per month; "Figures" |
| 2 the 50 months before | folded, Record | bars; month, points, both results |
| 3 the bad year 2025 | first screen, third row; Record, open | four pairs of bars, then a double line; year, both |
| 4 who did the work | first screen | 39 named bars, held and sold; share, points, sector, bought on |
| 5 behind, then back | open, Sectors, first | two bars a sector; both parts and the sum |
| 6 a few shares | open, Shares | five best, 82 thin lines, five worst; share, both kinds |
| 6b January's list left alone | folded, Shares | pairs of bars, no touch |
| 7 falls | open, Record | three rows, three inks; dates, both, day it was back. October beside others: bars |
| 8 the 20: since when, what price | open, Shares (13 behind a button on the phone) | table with a line a share: dashed before 30 September, solid since |
| 9 sector strength, 6 months and 1 (U); gaining or fading, by holding (U) | open, Sectors | table with bars and two words; the holdings named in each row. Sectors not held: folded |
| 10 character | open, Sectors | six strips, twelve lists; month, its three largest |
| 11 costs and tax | open, Doubts | three bars of ₹100 |
| 12 days to sell the least traded (U) | open, Doubts | two facts; bars for twelve lists; list, ₹ crore |
| 13 luck | open, Doubts | five strips; year, lists beaten, middle one |
| 14 other start | folded, Record | table |
| 15 other lists | line above the headline | words |
| 16 check, 17 cash | folded, Doubts | words |

**The switch** works for the first screen (`#smaller`, `#n1000`; `shots/*_smaller.png`, `*_n1000.png`): two or one months as rows, twelve boxes with the empty ones shown, what can be said, what has to wait.

**Left out**
- Any 2026 total: the bar "2026 to November +50.4%", the +54.5% of row 6b, the 54.3% of row 13. In the strips the 2026 mark still stands near +54: hide the scale there, or accept it.
- "It is only level because ...": the statistician has no answer. The strongest-sector place ("first over six months"): Media has too few companies.
- The one-day limit share by share.

**Unchecked, or to decide**
1. The statistician says ahead, level, behind and gained, steady, lost; I print strong, level, weak and gaining, steady, fading (the user's words).
2. The smaller list's sum since its start (−7.4% on the Dashboard) is not in approved.json, so only its two months are shown. Its October index is +0.2%, the Total Market's −0.8%: another start day, by the Dashboard.
3. Short company names and sector names ("Everyday goods", "Household goods") are mine; the Dashboard says "Everyday consumer goods".
4. Not looked at: night. At 320, 768 and 1024 px only that nothing is too wide.

**Least sure of.** Length: 9,200 px, 14,100 on the phone; I would fold row 10, then row 11.

`src/build.js` builds, `src/shoot.js` takes the pictures, `src/check.js` looks up every printed figure in approved.json (0 differ), touches each chart.
