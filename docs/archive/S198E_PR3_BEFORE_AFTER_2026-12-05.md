# S198 (e) PR 3: before and after, for the owner's preview (5 Dec 2026)

PR 3 changes wording and two plan rules on seven pages. It removes no section, figure, chart or control. Rows are
the page inventory's (`docs/PAGE_INVENTORY.md`, part files in `docs/archive/S238/`). A row not listed is unchanged;
`section_diff.mjs` is the check for that (run on the preview, see "Not yet done").

Each change happens on one of three triggers, with no code change after the 24 Dec freeze:
- **Names**: the night the first Ultra Nano Cap list is written (the 30 Dec sync, its `"rule": "ultra_nano"`). If
  that list fails, the pages keep "> ₹2,000 Cr".
- **D6 sells**: when a model-book holding is not on the list its next book is ranked on (the same day the record
  reads, `rebalance_calendar.member_day`). On every system.
- **D4 Combined**: from the 30 Dec check (no January book), then from 1 Jan (selector, address, Portfolio).
- **Portfolio's off-list holdings**: the day a book holds a stock the new list has dropped (on 31 Dec, 11 of Nano's
  20 holdings on the preview), until the fill sells it. One day a month at most.

## Weak points first

1. **Five Actions sections are not drawn on Combined at the 30 Dec check** (A7, A7.1-A7.3, A8, A9 with A9.1-A9.4,
   A10): they describe a rebalance Combined will not make. The preview showed them promising "could still change to
   a sale" and a fill on 31 Dec. Left out for that one state only; every other system and month draws them as before.
   **Owner decided, 5 Dec 2026: "Leave out + 750 link"**: under the subtitle, one line says the Nifty 750 does trade at
   the 30 Dec check, from its own book, not Combined's, and links to the 750's Actions page.
2. **Joiners and leavers that are not held are not handled.** Before the 30 Dec sync the page ranks December's list;
   a stock that joins on 30 Dec is not a planned buy until that night's list. The record does the same (it ranks on
   the list written that night), so the plan and the record agree after the sync; checked in rehearsal 1.
3. **Combined in December** (new, found while building): every December page on Combined showed a 30 Dec rebalance
   that the record will never make, because Combined has no January book. After: one line saying so. This is the
   only part visible before the switch (from the PR's merge, ~15 Dec).
4. **Seen on screen on a made-up list.** The preview's Ultra Nano Cap list is built by the real rule
   (`build_extra_universe.ultra_nano_list`) from the committed 4 Dec market caps: 231 stocks, 195 of December's 426
   leave for the Nifty 1000, none joins (the caps file holds only names already ranked), none is tracked. Its
   figures are not January's.
5. **S227's rename (SHUKRAPHAR's history moved to SHUKRAMED) is not built**, though the plan put it in PR 2/3. On
   Portfolio Nano's Sector exposure SHUKRAPHAR reads "Health Technology, 1 holding" (TradingView's word, because NSE's
   sector map has only the new ticker); main shows the same today, so this PR neither causes nor fixes it. It may also
   leave January's sector cap reading a different sector for it than the record does: checked in rehearsal 1, recorded
   in TODO S227.
6. **Two name styles in one table on the switch day.** A listed stock reads the name in the market-cap file (capitals,
   cut at 25 letters: "TOURISM FINANCE CORP. OF"); a stock that left reads NSE's index file ("Tourism Finance
   Corporation of India"). The 750 and the Nifty 1000 already read NSE's style. Kept: one day a month, and the longer
   name is the better one.
7. **"–" under vs 50D EMA and From 52W high for a stock that left.** The ranking no longer measures it; the note under
   the table now says so. Working them out from the stored closes is possible but would be a second formula beside the
   ranking's, for one day a month; not done.
8. **The A8 column still says "The rule it broke"** for an off-list sale, whose cell holds the list reason. The tile
   above it now says how many leave the list (A3); the column head is an approved template and is kept, owner to
   decide.

## Dashboard (part A)

| Row | Before | After |
|---|---|---|
| D11 H2 "What happens on 30 Dec" | Counts sells by the sell rules only | **Changed**: an off-list holding counts as a sell (D6). On Combined at the 30 Dec check the H2 is "Combined ends with December 2026, so there is no rebalance on 30 Dec. From 1 Jan the pages show the Nifty 750; its record stays on Portfolio." (the worst-faller line is not added then) |
| D12 Holding grid | An unranked holding was left out of the grid | **Changed**: an off-list holding is listed first, its reason in "Nearest rule", blank rank cells and no trail (the rank does not apply; "Out" would say it failed the filters), a Sell badge. Other rows unchanged. On Combined at the 30 Dec check the note drops "Checked at the Wed 30 Dec close, filled Thu 31 Dec." |
| D45 Breadth chart | "Nifty Total Market and the share of the > ₹2,000 Cr list above their 50D EMA" | **Changed** after the switch: "…of the Ultra Nano Cap list…" (the name only) |
| D40-D42 "Where the book is strong and weak" (head, chart, cards) | Would leave out a holding that left the list: on the preview 11 holdings, 53.4% of the book, and the head said "No sector the book holds is behind on both" while three of them were | **Changed**: such a holding takes Portfolio's sector (NSE's). Preview: "29% of the book is in sectors ahead of all ranked stocks over 6M and 1M; 13% is in 3 behind on both" (Weak 13.4%: Chemicals, Cons. Services, Durables). SHUKRAPHAR's "Health Technology" (5.3%) still has no sector reading (weak point 5). The readout above the chart, "Latest · the largest", named Textiles 15.0% (the largest *Strong* sector) while Capital Goods held 32.6%; it was so on main too (live Nano and Combined, 5 Dec), so the fix ships alone as S282 and this preview carries it: "32.6% Capital Goods, 6 holdings" |
| D1-D10, D13-D39, D43, D44, D46-D51 | – | Kept |

## Actions (part A)

| Row | Before | After |
|---|---|---|
| A1 h1 | "N sells and N buys at the 30 Dec check…" | **Changed** on Combined at the 30 Dec check only: "No trade at the 30 Dec check: the system's record ends with December 2026." Sell counts include off-list holdings |
| A2 sub | "What the model book would trade…" | **Changed** on Combined at the 30 Dec check only: the line in D11, then "The Nifty 750 does trade at the 30 Dec check. Its sells and buys are worked from the Nifty 750's own book, not Combined's." and the link "The Nifty 750's trades at this check, on Actions →" (opens the 750; owner, 5 Dec) |
| A3 tiles | Sell count, "break a sell rule at today's close" | **Changed**: the Sell count and amount include off-list holdings; with any, the words say how many: "6 leave the list" or "1 breaks a sell rule, 6 leave the list" (with none, unchanged). On Combined at the 30 Dec check, "Next rebalance" is blank with "the record ends with Dec 2026" |
| A7-A10 | Drawn on every system | **Left out on Combined at the 30 Dec check only (owner decided 5 Dec: left out, with the 750 link in A2)**: What could still change (A7-A7.3), Sell (A8), Buy (A9-A9.4), The book after the trades (A10). Hold (A11) and the qualified list (A12) stay |
| A8 Sell table | Rule breaks only | **Changed**: an off-list holding is a row, "The rule it broke" = its reason, Amount = the book's value (Portfolio's figure), as it is not in today's ranking; NSE's sector under its name |
| A10 The book after the trades | Would count an off-list holding as "Other" (53.4% on the preview) and so read Capital Goods +4.9 pts for what is a fall | **Changed**: NSE's sector, as on Portfolio. Preview: Capital Goods 32.6% → 22.2%, −10.4 pts; no "Other" row. Size table unchanged |
| A11 Hold table | An unranked holding read "Not ranked · No sell rule can be checked: the stock is not ranked today." | **Changed**: an off-list holding moves to Sell; any other unranked holding keeps that line |
| A0, A4-A6, A12-A13 | – | Kept |

## Configuration (part A)

| Row | Before | After |
|---|---|---|
| C4.5 System selector | Nifty 750 / Nifty 1000 / > ₹2,000 Cr / Combined | **Changed**: from 1 Jan, Combined is not offered. From the first Ultra Nano Cap list: "Ultra Nano Cap", caption "₹1,000 Cr or more outside the Nifty 1000 · N stocks · record from Oct 2026", help text names the system by its rule; "Combined ranks the 750 and > ₹2,000 Cr as one list" only while Combined is offered |
| C2 "In effect" Universe | "> ₹2,000 Cr list" | **Changed** after the switch: "Ultra Nano Cap list" |
| Other C rows | – | Kept |

## Portfolio (part C)

| Row | Before | After |
|---|---|---|
| P14 "Four systems, side by side" | On 1 Jan the code would show Combined with "–" since 1 Nov and, from February, "Oct 2026 · joins once January is frozen" (never shipped: the case starts 1 Jan) | **Changed**: Combined's row stays, sub-line "ended Dec 2026", month so far blank, its figures to December 2026; it neither sets nor waits on the common window. Heading and other rows kept |
| P14a note | "… – in Since 1 Nov: the system is too young (the Combined)" would have appeared | **Changed**: "Combined ended Dec 2026: its figures run to then, a shorter window than the others'." Combined is not named among the systems that traded the window |
| P3 Portfolio value tile, P6a "Holdings ₹… = portfolio value ₹…" | Main's code, on the switch day: the 11 holdings that left the list are sized from the page's prices, which lack them, so holdings read ₹93,64,294 against the record's ₹93,59,955 (switched preview) | **Changed**: those holdings are priced from the stored closes the record uses (`book_series.held_prices`): ₹93,59,955 + ₹10,580 not invested = ₹93,70,535, the record's figure and main's today. Only the book's own names are added; the rank trails and every pool keep today's list |
| P6 Current book: Company, Sector · size | Would read the symbol and "–" for a stock that left | **Changed**: NSE's sector (as the ranked names read), then the record's own group; the company name from NSE's index file or the list ("Raymond", "Capital Goods / Turning · Nano Cap"). The line under the sector no longer starts with "·" when the sector has no strength word (SHUKRAPHAR on the switched copy read "· Ultra Nano Cap"; now "Ultra Nano Cap") |
| P6 Current book: Rank 3M · 1M · now, the foot | Would read "Out" and count it past #40 | **Changed**: "Left" where today's rank goes, in red as the record sells it; 3M and 1M blank (the trail ranks today's list, which no longer holds it); not counted past #40 ("0 past #40"); the foot adds "11 left the list" under "20 holdings". "Out" stays for a stock that fails the filters |
| P6a Note | – | **Changed**, only when a stock has left: adds "“Left”: the stock has left the system’s list, so the ranking no longer measures it (no rank, and “–” under vs 50D EMA and From 52W high); the record sells it at the rebalance." |
| P7a Sector exposure now | Would read "–" for 11 holdings, 54.7% of the book | **Changed**: their sectors (no "–" row) |
| P9a Growth chart, P11 Day by day | Would halve the month's line until its last point (the live day valued without those 11) | **Changed**: the live day is valued as the record values it |
| P9e "How they move together" | Would leave out the stocks that left | **Changed**: reads all 20 holdings (average 0.08 on the preview) |
| P1, P2, P4, P5, P7b-P7d, P8, P9b-P9d, P9f, P9g, P10, P12, P13, P15 | – | Kept |

## Screener, stock page, Watchlist (part B)

| Row | Before | After |
|---|---|---|
| S7 Index pills, S9a "NSE index" cell | "> ₹2,000 Cr" | **Changed** after the switch: "Ultra Nano Cap" ("Nano Cap" for the Nifty 1000's other 250 kept) |
| S18 System footnote | "of the N stocks in the Ultra Nano Cap list (> ₹2,000 Cr until January)" | **Changed** after the switch: "of the N stocks in the Ultra Nano Cap list" (the bracket goes) |
| Stock page "Not in this ranking", W7 | "Not a member of the > ₹2,000 Cr list. It leaves out the Nifty 750's stocks." | **Changed** after the switch: "Not a member of the Ultra Nano Cap list. It leaves out the Nifty 1000's stocks." (also said for a 750 stock) |
| W5b plan column, Watchlist head | An off-list holding read "–" (unranked) or Hold | **Changed**: "Sell", and the head's "would sell" count includes it |
| Other S, P, W rows | – | Kept |

## Guide (part A)

| Row | Before | After |
|---|---|---|
| G3 "The five steps" | "the Nifty 1000 and the > ₹2,000 Cr list" | **Changed** after the switch: "the Nifty 1000 and the Ultra Nano Cap list" |

## Every page

| Item | Before | After |
|---|---|---|
| `?sys=combined` address | Opens Combined | **Changed** from 1 Jan: opens the 750 with one line, "Combined ended with December 2026; its record stays on Portfolio. The pages show the Nifty 750." shown once |

## Checks done (5 Dec)

- **section_diff** (`scripts/section_diff.mjs`), main's code with main's list (port 8701) against PR 3 on the switched
  copy (8702), Portfolio, Dashboard and Actions on Nano. No heading, section, table column, tile or control is missing.
  Every "−" line is the list changing (other stocks, ranks, sector words, headline counts) or the D45 name above:
  Portfolio 19 after the last edits (11 company names of stocks that left, now NSE's index-file style; 4 "Out" cells;
  3 sector · size lines, one of them main's "· Ultra Nano Cap"; the foot line, which now carries "11 left the list"),
  Dashboard 12 after the sector fixes (the headline counts; 8 rank trails of the 11 stocks that left; "Textiles, #
  holdings", which S282's readout now reads as Capital Goods; D45's two lines), Actions 15 (stock symbols).
  Glossary and number-format audits clean on preview Portfolio, Dashboard and Actions at 412 and 1400 px.
- **Three pages, one book**: Capital Goods 32.6%, Textiles 15.0%, Healthcare 10.0%, Financials 9.8%, FMCG 9.2% on
  Portfolio's Sector exposure, Actions' "The book after the trades" (Now) and the Dashboard's section 6.
- **Full checks** on the branch after the sector fixes: pytest 5404 passed, 3 skipped; ruff clean; doc references 0 broken; headless smoke PASS.
- **Screens**: 1400 px and iPhone 13, full page, no Traceback, "nan", "undefined" or page error. iPhone sideways
  scroll: Portfolio 1 px and Configuration 12 px, the same on main (TODO S281).
- **Outside source**: three closes of stocks that left, against BSE's bhavcopy settlement price (`SttlmPric`, UDiFF
  files of 3 and 4 Dec 2026):

| Stock | Page: price, today | Our stored close 3 → 4 Dec | BSE settlement 3 → 4 Dec |
|---|---|---|---|
| RAYMOND | 1,299, −1.2% | 1,313.90 → 1,298.50 | 1,313.92 → 1,298.50 |
| NITINSPIN | 736, −0.7% | 741.35 → 736.20 | 741.35 → 736.03 |
| TFCILTD | 175, 0.0% | 174.56 → 174.60 | 174.56 → 174.60 |

  The off-list reason "moved into the Nifty 1000" for all three: each is in NSE's Nifty 1000 file
  (`data/indices/ind_nifty1000_list.csv`, committed 21 Nov). The ₹1,000 Cr floor is not exercised: the preview's caps
  file holds only names already ranked, so no stock falls under it.

## Design and accessibility review (5 Dec)

- **Critique** (design:design-critique, on the 1400 px and 390 px screens of Portfolio Nano): the first build left the
  11 rows that left with blank rank cells and "–", which read as missing data, and the reason was only in a long note.
  Changed: "Left" in the rank cell and the count under the total. A first try put the count in the rank column's foot
  cell; its width pushed the 3M · 1M · now heads out of line over their figures, so it moved under "20 holdings".
  Kept: on a phone the rank is the last column, reached by the table's own sideways scroll, as every column past Qty
  is today; the foot's "11 left the list" shows on the first screen without it. A second pass on the final screens
  found SHUKRAPHAR's line reading "· Ultra Nano Cap" (no strength word for "Health Technology"): fixed, the "·" now
  goes only between a strength word and a size.
- **Accessibility** (design:accessibility-review, measured in the page): "Left" #A4441A on white 6.1:1, bold 12 px;
  the foot line and "Out" 6.4:1; both pass 4.5:1. "Left" is a word, not a colour alone (1.4.1). The rank head's
  accessible name is "Rank 3M · 1M · now" (Playwright's accessibility tree; its small 3M/1M/now labels are
  `aria-hidden`). A first reading of a duplicate came from `textContent`, which includes hidden text: not a fault.

## Not checked

- The market cap behind a "below ₹1,000 Cr" reason (none on the preview).
- Listed stocks' names on the switched copy are December's list names (NSE's market-cap file as of the 30 Nov sync,
  the real writer's source), not a fresh download: a company renamed since would read its old name here.
