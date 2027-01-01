# The drawn pages, faster to draw (S388) — 31 December 2026

**State:** Market, Portfolio, Actions, Indices, Sectors, Backtest, Stock, Screener are built, in place and checked. Watchlist, Data, Guide (their builder) and the Dashboard only measured. Open: a second measurement of Stock, Screener, Backtest on a quiet machine.

## Times: first screen / whole page / longest task, ms; median of 5, from the script's start
| Page | Phone 390, slowed 4× | Computer 1280, slowed 4× | Phone, full speed | Elements |
|---|---|---|---|---|
| Market | 8519/15480/8335 → **297/1692/179** | 8250/17187/8007 → **343/1601/198** | 1744/3318/1680 → **103/247/43** | 4,690 |
| Portfolio | 3507/3995/1988 → **439/1321/246** | 3409/7910/1997 → **414/1451/263** | 792/804/422 → **107/231/45** | 5,939 |
| Actions | 833/834/542 → **334/481/205** | 790/785/495 → **343/467/205** | 185/137/114 → **83/77/30** | 1,190 |
| Indices | 1753/3014/1576 → **259/606/141** | 1819/3156/1613 → **249/629/140** | 422/678/388 → **88/97/32** | 1,594 |
| Sectors | 1524/2381/1359 → **383/798/197** | 2399/3607/1364 → **467/776/266** | 352/340/312 → **103/134/44** | 2,024 |
| Backtest ¹ | 19704/20485/10106 → **1387/3824/586** | 20949/21145/9959 → **999/3799/492** | 2824/5276/2517 → **510/1475/91** | 8,090 → 8,039 |
| Stock ² | 2439/6050/2272 → **583/2111/364** | 2439/4491/2086 → **579/2323/470** | 441/775/380 → **120/225/60** | 1,434 |
| Screener ² | 1023/1819/800 → **1141/2031/628** | 994/1626/736 → **872/1350/501** | 218/348/172 → **169/253/97** | 3,631 |
| Dashboard | 1930/3007/1678 | 3233/4306/1970 | 554/659/423 | 3,978 |
| Watchlist | 672/1005/518 | 1357/2453/1164 | 152/125/115 | 616 |
| Data | 1578/2635/1439 | 2446/3572/1386 | 391/659/351 | 1,777 |
| Guide | 1282/2094/1138 | 2145/3460/1264 | 287/425/243 | 1,536 |

¹ Before, slowed: three runs of the morning, with its drawing-in; the rest without. ² **Noisy:** others used the machine; "Screener now, slowed" ran from 589 to 1385. Single quiet runs: Screener about 620/950/390, Stock 420/760/250–430, Backtest 650 (tab bar settled at 1150)/2200/300–400. Elsewhere mostly 5–20%.

## What was slow, what was done
- **All pages:** each chart laid out every reading (up to 1,465) to keep its room, and again when the letters came. Now a few dozen, the same room. Pictures wait their turn, top down, in short tasks; a jump, fold, print or visit to a part draws what it needs first. Theme version 3: `theme_ready.md`.
- **Indices, Sectors:** row pictures drawn together. **Portfolio:** the long tables wait. **Backtest:** the kept room under the rule (245 cases) is measured in a hidden copy, in short stretches. **Stock:** four readings' rooms in one go. **Screener:** the folds at the foot wait; two more lists are not put together at the start.
- **Address of the list:** `total`, `nifty1000`, `small`; old words understood (`anchors.md`). Stock's links to the Dashboard keep the old words until that page knows the new ones.

## The visible changes (wished), Sectors only
- Computer: the two paragraphs stand under the map; it begins at 616 px, not 801 (its reading line). The heading keeps every word and has two lines at 1280, three at 1024.
- "about 40 times … not firm: 33 to 46"; the page's own check knows it.

## Proof that nothing else changed
- Whole page, 320, 390, 768, 1280, day and night, folds shut and open: markup, words, boxes, pixels **the same**; also 26 other views (`?day=`, `?list=`, other shares). Named exceptions: Backtest, one sentence 1 px lower at 320 and 768 (the old page shows it so too once laid out anew); a shut Market picture at 320 was drawn 322 wide.
- Touch and keys, before against now: 4,462 readings, 0 different. `jump_page.js`, `press.js`: 0 moved. Own figure checks: 0 wrong on all eight.
- Visits to 174 parts at 390 and 1280: the same place, or nearer the meant margin (Stock, Market, Portfolio `most`: the old page slid 20 to 80 px, once 560). Less shifting on every page.
- Printing at once: all pictures there, same sheets. Search finds words of the pictures.

## Still slow, and why
- **One task over 200 ms, slowed:** the script itself on Backtest, Stock, Screener (0.5 to 1 MB of data in the page, read in one piece; splitting it did not help); just over on Portfolio, Actions, Sectors (computer).
- **Backtest, whole page:** 2.2 to 3.8 s.

## Not checked, not mine
- No real phone, no Safari or Firefox. Planted faults not run again. `looks.js` (Backtest) stops on the old page too.
- Faults that were there before: Market at 320, two labels touch in `c-stuck`; at 390 a touch on the name "Automobiles" on the Sectors map reads Healthcare.
- Fonts late or missing: only what the pages' checks cover.

Back to before: `lighter/before/`, `src_before/`, and `*_before_lighter.html` in each page's `tmp/`. All edits: `lighter/edits/`, `v3/`, `build.sh`. **Edit a page's source now, not through `build.sh`: it starts from the copies of 31 December and would undo later changes.**
