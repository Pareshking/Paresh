# Market, repaired (30 December 2026)

Page `work/fin_market/market.html`; before: `work/fin_market/tmp/before_round/`; list B: `market_sentences.md`.

## Statistician
| No. | | Before → after |
|---|---|---|
| 1 | mended | 31 of 35 pictures gone, no bar, no tabs → all drawn; "The Nifty 500 set a record on 24 December. The wait lasted 27 months." See `?day=record` |
| 2 | mended / B | Labels in pictures, "6 months", month labels, hatched year follow the data. "this year's fall" → "the fall of 2026"; "Since 1 January it is" → "In 2026, to 24 December, it fell"; "In 2026 so far" → "In 2026"; "December so far" → "December, to the 24th". Sentences: B |
| 3 | mended | 56, 45, 37, 36, 34 "now" → 64, 45, 39, 37, 35 "23 Dec"; the heading is held against them |
| 4 | mended | "0%", "−100%", broken bar → "The figure of 24 December has not arrived; the last one is of 23 December", with that day's figure, for index, count, highs, profit, price for profit, foreign money, gap. One alone: `?day=missing&only=flow` |
| 5 | mended | as printed |
| 6 | mended | "66 if it only closed at its limit" → "68 if the share still moved that day"; inside 32 first (1,155 shares, since April 2016), then why the picture says 66 |
| 7 | mended | "55 is usual since October 2021"; 24 and 6 "since then" |
| 8 to 12 | mended | as printed |
| 13, 14 | mended | "on average over the last 21 trading days"; "In the last five trading days" |
| 15 | mended | 58 → 57 trading days; "Three years: every end month since June 2002" |

## Changed codes
No price fell out. Three companies had no profit under their old code: **Gujarat Gas** (GUJENERGY), **HEG** (HEGAM), **ICICI Life** (ICICILIFE); Gujarat Gas also had no industry. The count now asks under both codes.
- Oil and gas: −3.0% of 18 companies → **−4.8% of 19**. "4 of the 18 industries" stays.
- Price by growth of profit, groups 2, 3, 4: −28.2, −18.4, −0.7 → **−27.9, −18.6, +0.8%** (654 companies, not 652). −40% and +10% stay.
- Middle company's profit, by quarter: five of nine move by 0.1 to 0.3 points; no printed bar figure changes; 76 and 22% stay.
- Ten companies' part of the gain: 750 instead of 749 counted, still over half.
- Nothing else moves. Sectors: 45 shared figures, 0 differ.

## Critic
| No. | | |
|---|---|---|
| 1 | mended | phone, first screen: "their 200-day average, their average price over the last 200 trading days" |
| 2 | mended | "From 1 October to 24 December large companies did the lifting." |
| 3 | for the owner | |
| 4 | for the owner | |
| 5 | mended | see 6 above |
| 6 | mended | the date at the top opens "How old each figure is" |
| 7 | mended | "touch the bars until your own figure stands above"; savings the same |
| 8 | for the owner | |
| 9 | mended | "Since the end of 2009"; the caption says on every screen that this view shows the Nifty 500 |
| 10 | mended | "were back at it within a year"; "New lows: 2.4 more of 100"; fear index and filters explained |
| 11 | not a fault | repetition ("could") |
| 12 | mended | 768: shorter heads; 320: "fell further than 25%" in two lines, "₹25,600 Cr" whole; "Which sizes led?": the figure beside its name, 0% written |

**Found on the way:** "last year half the companies had reported by 31 January" meant January 2026 → "in 2026". One picture that fails no longer stops the others: its place says so.

## For the owner
- **Phone, "In 2026 only the Nifty 100's shares held up"** (critic 3): bring back "The index hides it: the 250 small +7.1%, their middle share −11.2%"? It went into the fold on 30 December to save words.
- **Phone, first screen** (critic 4): one more line, "The Nifty 50 has set one since, on 2 January 2026"?
- **Phone, choice of a year** (critic 8): the strip of years above the picture it changes? That changes the order.

## Checks, final build
Build 73319835. Figures 12,223, dates 3,723, 0 not found; by size and year 2,170, 0; 31 sentences against the count, 0; 21 planted faults, all caught (18 by one check, 3 by the other). New `check_states.js`: 24 pages of other days (12 days, 390 and 1280 px), 0 wrong; 47 series taken out one by one, 0 (the place says so); a made-up 4 January and 31 December, 0; on the page as it was it finds 243. Widths and days 17, all clean; choice of a year 204, 0; touch 64, 0. jump 96 pictures, 0 (`missing` and `record`: 128, 0); press 25, 0; theme 0. Looked at: today at 320, 390, 768, 1280; missing and record at 390, 1280. `shots/` shows the new page; `shoot.js` cleared the morning's pictures.

## Not checked, not done
- Sentences of list B keep the words of 24 December on any other day; on `?day=record` they stand under "From here on the figures are real ones".
- `missing` empties the index, not the closes of the shares: figures from closes (12 months, by size) stay at 24 December.
- Since 1 October by size, medicines, 100 strongest: when empty, the picture says so, the sentence does not.
- 32, 68 and 1,155 are taken over, not counted again. A real phone, Safari, a screen reader.
