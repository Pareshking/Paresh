# How far the new pages have drifted from the Dashboard (S365, 30 December 2026)

User, 30 December: "One more check for all pages, how much we drifted vs dashboard page design". Measured on the finished pages in a browser, computer 1440 px and phone 390 px, folds closed: `node docs/archive/S354_THEME/drift.js /absolute/page.html` prints any page beside the Dashboard.

| | Dashboard | Market | Portfolio | Actions | Indices | Sectors |
|---|---|---|---|---|---|---|
| Style file (colours, letters, sizes, parts) | the source | same file | same file | same file | same file | same file |
| Coloured part of the page, % | 2.5 | 1.2 | 1.1 | 0.5 | 0.2 | 0.0 |
| Pictures over the whole width | 4 | 0 | 4 | 1 | 0 | 1 (a list of bars) |
| Headline, px | 75 | 75 | 75 | 58 | 75 | 75 |
| Words a screen, phone | 106 | 139 | 135 | 120 | 136 | 125 |
| First real picture, phone, px down | 993 | 1,336 | 717 | 263 | 2,736 | 2,383 |
| Small grey question above a heading | 0 of 24 | 11 of 18 | 8 of 10 | 0 of 9 | 7 of 11 | 4 of 8 |

**Kept everywhere:** header, tabs, letters, four grounds from light to dark, orange for the list, "How to read it", folds, "Figures", the last line of a part, the foot.

**Drifted:**
1. **Colour fades from page to page.** Cause: a rule that grew stricter ("blue is the Nifty 500 only"). The Dashboard itself draws groups of market shares in blue ("The leaders keep changing", the wall of shares, "Large companies did the lifting"); Sectors draws the same groups in grey ink.
2. **The large scenes are gone** on Market and Indices. The Dashboard's wall of shares running into the dark landscape is what one remembers of it.
3. **Actions' headline** is one step smaller, to fit its picture on the first screen.
4. **More words** on the phone: 13 to 31% a screen.

**Recommended, approved by the user on 30 December ("Yes for all"):**
- **One rule for blue on all pages:** the market and its parts. Strong blue the Nifty 500 or the whole, a lighter blue its parts (a sector, a size, an index), at 3:1 or more. Indices and Sectors redrawn by it; figures and content stay.
- **One large scene each** on Market (the wait since the record, since 1999), Indices (104 indices and their records) and Sectors (the map), over the whole width, from what already stands there.
- **Actions' headline** at full size; explanations on the phone's Market, Portfolio and Indices shortened or folded to about 115 words a screen.
- **The small grey questions stay:** they help where a heading is an answer. Not added to the Dashboard.

The stock page is drawn with these rules from the start (its brief, "Stay close to the Dashboard"); Screener and the four small pages get them at step 6.

## After the mends (30 December, morning)

| | Dashboard | Portfolio | Actions | Indices | Sectors | Market |
|---|---|---|---|---|---|---|
| Coloured part, computer, % | 2.5 | 1.1 | 0.6 | 1.6 (was 0.2) | 1.7 (was 0.0) | 2.0 (was 1.2) |
| Pictures over the whole width | 4 | 4 | 1 | 1 (was 0) | 2 (was 1, a list) | 1 (was 0) |
| Headline, px | 75 | 75 | 75 (was 58) | 75 | 75 | 75 |
| Words a screen, phone | 106 | 123 (was 135) | 120 | 114 (was 136) | 113 (was 125) | 120 (was 139) |
| First real picture, phone, px | 993 | 717 | 263 | 948 (was 2,736) | 2,039 (was 2,383) | 1,180 (was 1,336) |

Sectors' map comes late on the phone because the list of all 18 sectors, with its bars, stands before it; folding 13 of them was tried and taken back. The selling line by averages names both averages on the Dashboard, Actions and Portfolio. Configuration is gone from the menu of all six finished pages (S366).
