# Stock, repaired, with its states (30 December 2026)

Page `work/fin_stock/stock.html`; before: `tmp/before_round/`. B = `stock_sentences.md`. Longer: `work/fin_stock/notes.md`.

## Rows 2 and 54 to 59: drawn (not in the switch; add to the page's address)
| Address | State | Share |
|---|---|---|
| `?state=renamed` | code changed on 1 July | **Real:** Gujarat Energy, was Gujarat Gas |
| `?state=new` | too new to be bought: 98 of 126 sessions | **Real:** Manipal Hospitals |
| `?state=left` | on none of our lists | **Real:** Bayer CropScience |
| `?state=unranked` | held, not ranked: sold at the next check | **Made up** out of Sai Life: all 60 holdings are ranked |
| `?state=noprice` | no price on 24 December: all is counted to the 23rd, sector and market too | **Made up** out of ITC: every ranked share has one |
| `?state=missing` | nine files not read | **Made up** out of ITC: all files are there |
| `?state=missing&file=results` | one file, or several with commas: `price index rank book results cash owners actions calendar traded` | the same |

Also there: `bank`, `young`. We hold no money in and out for the three real ones, and no results days of Bayer: the page says so. Their sentences are filled by rule.

**Mended on the way:** two notes on neighbouring days hid each other (ITC's over all years touched too); a falling last bar lay on its month; a picture with one count of owners spoke of several (also `young`); `young`: April to June was set against a quarter that is not the one before.

## The 34 slipped readings
**Why:** a line's figures were looked up in a bag of all figures allowed in it, so a wrong one passed when it equalled a neighbour, or lay within a loose rounding. **Now** (`src/readings.py`) each line is built again from the files, words, signs and days too, and each figure has one right value. Labels and scales, never tried before, are in. Every figure of every line made wrong once: **68,246 of 68,456** caught (last digit), 68,429 of 68,456 (first).
**Cannot be closed:** 157 lie on the half, so both roundings are true; 63 are days changed to another day with the same figures; 17 are a price scale with one mark, still a round figure (₹400 to ₹500).
**It found** in the new states: ₹3 where 2.495 is right (rounded twice), and 136.51 beside 136.54 for one figure. In the approved ones: nothing.

## Statistician
| # | Result |
|---|---|
| 1, 2, 14, 15 | **Mended** as printed |
| 3 | **B**. Until filled, Kotak at 434 still says 510 |
| 4, 12, 13 | **Mended by rule:** losses as amounts, no false per cent, no picture of a loss |
| 5 | **Mended by rule:** all three selling rules, the nearest named |
| 6 | **Mended by rule:** tax under 0 or over 60 of 100: "as filed; not compared" |
| 7 | **Mended by rule:** 5 of 750 lines changed, `part4_shown_750_fixed.csv`: over one year 511, two 25, not 214 |
| 8, 9 | **Mended by rule:** last week with a place; only the periods a share has |
| 10 | **Mended:** no twin, not counted; "clearly" where rounding could decide |
| 11 | **Mended:** "about an eighth less" (12.5%) on the page's own count; agreed |
| Could | **Mended:** "Nifty 500" on the phone |
| Healthcare | **Mended:** 21 to 19.8 |
| Stuck | Own count: 40 cases, 33 again, middle −38%, 6 higher; it says among which |

## Critic
| # | Result |
|---|---|
| 1 to 3 | **Mended**, then every word and mark measured |
| 4, 6 to 10 | **Mended** in words |
| 5 | see 10 above |
| 11 | **Mended:** no press moves anything |
| 12 | **For the owner:** a heading for years, ITC's 2017 label over one year, "8.4 crore shares", the fold's second sentence; part 4's sums told four times |

## Checks, final build, all twelve states
Build md5 cb8a07a9. Nothing wrong in any of these:
- **Figures:** words 490, headings 213, folds and rules 185; pictures 13,557 lines with 66,607 figures, 89 scales; 116 sentences of the new states. `young` is made up and held against no file.
- **Layout** 320 to 1440: 1,040 looks. **Links:** 817. All addresses open: no script error, no empty part, no "NaN".
- **Jump** 320, 390, 1280: 17,196 readings, none moves. **Press:** 362, and 372 under the price picture.
- **Touch** 390, 1280: 176 of 176 pictures answer. **Contrast** day and night: 31,590 words, 7,172 marks.
- **Theme:** `theme.js` of Indices taken over; `theme_touch` 30 touches, `theme_back` right at both widths.
- **Against the approved build:** Sai Life, ITC, Ratnaveer and the bank the same in every reading, row, label and word; `young` differs in the two places above.

## Not checked
Cash, loans, bank and ITC's parts against the filings; Kotak's one-off is a likeness; `young` is made up; keyboard, screen reader, Safari, print. Typed headlines are right for 24 December only.
