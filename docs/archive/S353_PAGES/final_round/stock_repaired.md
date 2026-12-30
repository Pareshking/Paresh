# Stock, repaired (30 December 2026)

Page `work/fin_stock/stock.html`; before: `tmp/before_round/`. B = `stock_sentences.md`. Rules: `src/rules.py`; tried: `src/try_other.py`.

## Statistician
| # | Result |
|---|---|
| 1 | **Mended:** "The change is on the same quarter a year before." |
| 2 | **Mended:** "For each share, as filed. Three years are shown." |
| 3 | **B**, grouped by rule, with opposites. Until filled, Kotak at 434 still says 510 |
| 4 | **Mended by rule:** "a loss of ₹1,134 crore, a year before 1,151"; from or to a loss: amounts, no per cent |
| 5 | **Mended by rule:** all three selling rules, the nearest is named: "Below both its averages: the test sells it at its next check" (tried at 434 and 95th) |
| 6 | **Mended by rule:** tax under 0 or over 60 of 100, in the quarter or its twin: "as filed; not compared". On the page: Sai Life April to June 2025, Ratnaveer January to March 2025 |
| 7 | **Mended by rule:** profit in today's shares. **5 of 750 lines changed**, in `part4_shown_750_fixed.csv` beside the page, the old list untouched: Tech Mahindra 39 to 29; Bosch 62 to 80 and Choice 98 to 74, not shown before, now over one year; Sapphire and Inox Wind only in their oldest year. Shown over one year 511, two 25, not 214 (509, 25, 216) |
| 8 | **Mended by rule:** the last week with a place or no picture |
| 9 | **Mended by rule:** a place but under 12 months (17 of the 750; tried on SEDEMAC): only the periods it has |
| 10 | **Mended** as printed, by rule: a quarter without a twin is not counted; "clearly" where rounding could decide |
| 11 | **Mended:** "Before tax, on the same count, about an eighth less for each share: tax took 13 of ₹100, a year before 23." See below |
| 12 | **Mended:** "other income less one-off costs"; no per cent under 0, over 100 or in a loss |
| 13 | **Mended by rule:** no picture, "It loses ₹16 on each ₹100 it sells." |
| 14 | **Mended** as printed |
| 15 | **Mended** as printed; "to owners and lenders" in the bar only when at least 90 of 100 of the rest was paid out |
| Could | **Mended:** the phone says "Nifty 500" when it is that |
| Healthcare | **Mended:** 21 → **19.8** (72 shares, my count too). Same count: everyday goods −11.3 (44), finance −9.4 (110) |
| Stuck | My count: **40 cases, 33 stuck again, middle −38%, 6 higher**, as the page said. It now says among which: every share of the exchange that traded ₹5 crore or more on a usual day, since January 2010. His 47: another group |
| Promised | Rows 2, 54 to 59 and the reasons of the 214: words in **B**; drawing them: **for the owner** |

**11, "about a quarter, 24%":** printed is an eighth. 24% comes from dividing by the results file's own share count (8.36 crore, the quarter's end). The page's 2.58 and 2.61 stand on the quarter's average (7.44, a year before 5.33). On that base, without other income: before tax 22 crore = ₹2.96, before 18 = ₹3.38: **12.5% less**; after tax 1% less. On the file's count: 24% and 13% less, and "about the same" would be false. The check keeps its limits and gained one for after tax.

## Critic
| # | Result |
|---|---|
| 1, 2 | **Mended:** light ink in that table and in the bar at the top |
| 3 | **Mended:** a thin edge by night |
| 1 to 3 | Then measured, every word and mark: 15,660 words, 3,940 marks, none under 4.5 and 3 to 1. Paler or edged for it: old bars by night, ITC's last parts, "2024" on the money bars, Ratnaveer's yellow bar. Left out: pale squares, tints between lines |
| 4 | **Mended:** "What the price did the day after each result"; readings say "in its price" |
| 5 | see 10 above |
| 6 | **Mended:** "The test (rules on paper, no real money)"; Ratnaveer "at a stuck price" |
| 7 | **Mended:** only the test and owners hold; else "we do not have it"; a quarter "includes" a one-off |
| 8 | **Mended:** "210 of the 750 pass" everywhere; the rule line says "now 4th" |
| 9 | **Mended:** "It can be sold: ...", "Hardly: ..."; "else" only where the test holds it |
| 10 | **Mended:** the first is in the fold; "under the stepped edge the test would sell: 20% below the one-year high or, if higher, the lower of the 50- and 200-day averages" |
| 11 | **Mended:** 168 presses at 320, 390, 1280, none moves |
| 12 | **For the owner:** a heading for years, ITC's 2017 label over one year, "8.4 crore shares", the fold's second sentence; part 4's sums told four times |

## Checks, final build
`check_figures.py`, sources read again: 490 figures in the words, 17,016 in pictures and tables, 0 wrong. Made wrong on purpose: words 398 of 398 caught, readings 366 of 400. `theme_check` 0. `jump_page` 8,889 readings, 0 move. `press.js` 168 presses, 0. Layout 320 to 1440: 395 looks, 0. Links 317, touch: 0. Nine other shares: no script error. All five states looked at, 390 and 1280.

## Not checked
Cash, loans, bank and ITC's parts against the filings; Kotak's one-off is a likeness only; night by eye only where something changed; keyboard, screen reader, Safari, print. About 34 in 400 wrong readings would slip through. Typed headlines and dates are right for 24 December only.
