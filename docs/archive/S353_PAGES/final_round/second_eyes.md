# Second eyes on the seven mended pages (S371 step 7, 31 December 2026)

**Most is mended. Four repairs broke something: 1 to 4, before the build.** Work: `second_eyes/`.

## Faults, by harm
| # | Page | Seen | Right, smallest repair |
|---|---|---|---|
| 1 | Dashboard, Nifty 1000 and Smaller | "Every change … on Actions" and "The record … on Portfolio" always open the **Total Market** list. From Smaller one reads "none of the 20 would leave"; for that list Actions says "three would leave". New: they led nowhere before. Actions' closing link too | Pass the list on: `actions.html?list=small#tonight`, `portfolio.html?list=small#result` (`n1000` likewise). `#moves` and `#months` are not shown for these lists |
| 2 | Portfolio | **Every link from another page to one of its parts lands past it**, by 370 to 2,300 px, at 390 and 1280 (from Sectors, Dashboard, Backtest). Before: right | Delete `portfolio.js` line 359 (new: `'load' … scrollIntoView`). Tried on a copy: all land right |
| 3 | Indices, Sectors, by night | "**Dark** bar: the middle company", "the two **dark** pieces", key "**Dark:** a company": by night these marks are **white**. 3 sentences on Indices, 21 on Sectors. "Strong blue" was true day and night | Indices: "Filled" again. Sectors: "in the letters’ colour" |
| 4 | Dashboard, price and growth | New: "Both **without other income**. Greaves −81%, 93 times". The −81% is 21 paise against ₹1.12, **as filed**. Without other income: 74 against 95 paise, −22% | Draw −22% (headline stays). Or: "Greaves’ −81% is as filed" |
| 5 | Backtest | Heading: Momentum 30 "level" (against the Nifty 500, to 30 Nov). "How we worked it out": two of three momentum indices "**have led** their own index by 0.6 and 0.7" (to 24 Dec). To 30 November, the page’s date: +0.5, **−0.1**, and the third −6.0, not −4.7 | "To 30 November, each against its own index: +0.5, −0.1, −6.0 points a year" |
| 6 | Market, phone | The fold "How many above average? Do signs help?" gives no answer when closed. Behind it: "None of the eight signs … says which way the market goes next", and why the heading says Nifty 500 and the next line Nifty Total Market | Answer in the line: "38 of 100; 55 is usual. No sign says what comes next." Put "began in October 2021; for older years the Nifty 500" beside the first sentence |
| 7 | Dashboard, first screen | "Next **check**", "its trades": the page never says what the check is. "Ranked … and bought" did | "The next check, when the rule ranks again, is at the close of Wed 30 Dec; it buys and sells at the close of Thu 31 Dec" |
| 8 | Dashboard, Portfolio | "earned by the rules until December 2026" (was: "under the selling rule that ends in December") reads as a span of time; **selling** is lost. "The selling rule is new" became a bare "The rules from January 2027 / They decide for the first time on 30 Dec" | "earned by the old rules for selling, in force until December 2026"; "New rules for selling, from January 2027". **Question** |
| 9 | Actions, "Clear it" | One press, no way back: every tick and count of shares on all pages goes. It says "Your list is empty now"; the Watchlist still shows nine. So "one list on every page" is not exact: only what is ticked as held comes over | "Forget what I hold, on every page", with "Undo"; "You hold none now. The shares stay on your Watchlist." |
| 10 | Links to a page’s top (L5, half) | Backtest "The live trades …: Portfolio"; Sectors "Every index, with its price to profit"; Market "Which shares they are" (14 highs → all 750), "How each figure is worked out, in the Guide". Portfolio’s two other lists have no way on (L6) | `#trades`, `#price`, the Screener’s filter, `#words`; the closing line there too |
| 11 | Backtest, 1280 | Title four lines, "Far ahead" alone on the first; the index’s own line leaves the first screen | Three lines: about 58 px, or a wider column |
| 12 | Sectors, 1280 | "Our list of 20 is on paper": no list is spoken of there; two lines of small print above the title now (L11) | Below the title, as on the phone |
| 13 | Sectors, Power | "unsure: 20 to 62" became "29 times, **sure to within 23 to 65**"; not in the builders’ note | "about 29, weak: 23 to 65" |
| 14 | Words | Dashboard "Nifty500 Momentum 50", "874 crore"; "the file does not say"; Market "−14.8% by 30 March", "17 in 100 times it lasted"; Backtest "counted inside the long run", "Can it be trusted?" under the tab "Trades" (L4); Portfolio "a share stayed down to 40th place" | "Nifty 500 …", "Cr"; "the results do not say"; "at its deepest, 30 March", "in 17 of 100 cases it lasted"; "the years since 2010 of the run from 1999"; "was kept down to" |

## The fault tables, these seven pages
Mended, seen on the page: F2 (but 4), F5, F6, F7, F8, F9, F11, F12, F13, F15, F16, F17, F18, F20; L1, L3 (but 9), L8, L9, L12 to L15, L18 to L20, L23; point 8. **Half:** F19, L4, L5, L6, L10, L11, L17. **Worse:** 2, 3.

## Counted again, from the data
- **93:** 92 by a simpler way of my own; **38:** 38 (53 losses). Nifty 1000 89 and 36 (page 91, 36), smaller 55 and 33. The 20 single prices within 1, but Allied Blenders 111 (page 96), Greaves 89 (93). Fastest fifth 40, others 35. All together 26.
- **Portfolio:** from the shares held, −0.7, −0.2, −4.6 hold (moves between purchases within 0.01); 28 of 58 days, −12.6%; market 7.7, 7.1, 0.4.
- **32 and 68:** mine 34 and 67 (today’s shares only); 17 and 10 agree; "7 five or more" gave 4 on my shares.
- **16.1 and 16.2:** 16.09, 16.23.
- Ten largest 53.5 and 29.8, finance 38, 31; 4 of 18 sectors. Sectors’ prices agree by the same function; by my way building materials 38 (43): weak.

## First screens
Calmer: Market, Indices, Portfolio, on the phone. Same: Actions, Dashboard. Busier: Backtest and Sectors on the computer. Text by day and night (390 px, not in pictures): none under 4.5.

## Questions for the owner
8; 9 (may one press empty every page’s ticks?); 11.

## Not checked
The five other pages; "about 1 day in 10"; the odds; the "own test"; a real phone; L22 (seen in the code only). In the drawings most names open Sai Life’s page.
