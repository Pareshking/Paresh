# Backtest: sentences typed by hand, and the opposite case (30 December 2026)
Seen on six copies with changed data (`bt_x/sp_*.html`, `spoil.py`, `spoil2.py`) and in `say.js`, `pics.js`, `tool.js`, `backtest.body.html`. "Copy" = I saw it print the wrong words.

## Wrong as soon as the data change
| Where · words | Hangs on | The opposite |
|---|---|---|
| Falls · "from March 2000 to September 2001, and was whole again in January 2005" | deepest fall's dates | Copy, new deepest fall of 72%: the old dates stay under it |
| Falls · "The last fall took .., from September 2024 to March 2026; after .. months it was whole again" | last fall, its low, its end | Copy: "72% ... after 30 months it was whole again", while the table says "not yet". "Whole on {date}" / "not whole yet" |
| Cash · "By the end of September 2008 two fifths were already lost; in March 2020 the whole fall came first"; "Cash came twice, and late"; "+40.0% and +41.5%"; the Spared / Missed picture | months with a fifth in cash | Copy, no month in cash: "No. It was never a fifth in cash", then "At 0 of 330 month ends ... at most 0% in June 1999", and all the old sentences. Hide the fold's body |
| Years · 1999 and 2026 are the only part years | years in the data | Copy, January 2027 added: "In 8 of 27 whole years ... last in 2027": one month counts as a year. Part = fewer than 12 months |
| Months · squares to 2026 (`y<2027`), "329 months" | months | Copy: 2027 has no row; "331 months, 203, 126" do not add up |
| Long line, falls, lead · last day fixed (`T1`), "to November 2026", "30 November 2026" (10 places), "27 years", "three years" from 1 December 2023 | last day | Copy: the line's reading says 26.7% a year, every sentence 27.1% |
| Momentum 30 · "A ready-made list ... was level with the market" | 16.9 against 16.5 | Copy, 12.0 against 16.5: still "level". Needs "behind the market" |
| Tool · "“Best mix” is practice, on paper. It was picked from many mixes" | any set without a result | Copy, Middle exit without a result: it gets Best mix's words |
| Tool · a change without a row | a test that is missing | Copy: the script stops, the answer before it stays on the screen. "Not tested." |
| Tool · "Inside the striped band it says nothing" | return only | Copy, a change that passes: under "Better, on paper." |
| Lead by start year · "points a year ahead, on average" | sign | Copy: "−15.1 points a year ahead" |
| Sum · "₹.. crore" | under one crore | Copy: "₹0.17 crore": lakh |

## True today, no branch
| Where · words | Hangs on |
|---|---|
| Line · "opened only in December 2026", "the rules were put together on these years", "The first six months alone made" | rule shown; before or after tax |
| Strong shares · "+1.7", "0.0", 193, 136, "1.1 against 0.6", "too small to tell", "they were level", "helped before 2010 and hurt afterwards" | difference and its error |
| Still · "About 15 points a year either way" (my count: 14 from these 36 months, 18 from all 329) | spread of the gap |
| Two years · "+32.4%", "+24.4%", "+1.9%", "Two years, two answers" | last twelve months |
| Start · "five bad spells and one single month"; "55 months"; "After five years no start stood at a loss"; "27, nine and five spans" | starts |
| Calendar · "No pattern that chance could not make" · Risk · all seven rows, "25.4%, 23.7%" · Five blocks · all ten figures | the run |
| Luck · "Among ten thousand"; "strong shares were known to have led" | count of tries |
| Orders · bars by number of orders, "Only four of the 16", "After the bad months: the loss was there before", "January 2025: 30 orders, −16.0%" | the run |
| Selling · "It cannot be told ... in either half"; "the mark lies inside it both times" | both differences inside their band: test it |
| Purchases · "The best tenth gave nearly all the gain" | 96 of 100 points net; 61 of all gains |
| Before you change · "The twenty that looked worst stayed among the worst"; "Four of the ten are one idea"; "The 165"; "none passed" in the last fold | the changes |
| Dividends · 31.9, 17.1 · Months of rise and fall · 148, 97, 84 with their averages · Starts at a loss · six counts | checked by `data.py` at the build or typed there |
| Trust · "Three gaps are open", "Five checked, three soft spots, two not checked", "Twelve ideas: ..." | the lists under them: count them |

**Right in the opposite case:** headline, "In {n} of {n} years", "Leaving paid" / "Staying paid", "did better than most afterwards", "More / Less is left", "Better, on paper."
