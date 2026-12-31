# One count of price to profit (S387)

Code: `work/one_profit/one_profit.py` (`one_profit(ticker, day)`), checks `check.py`, every company old and new `old_new.csv`, the ten by hand `by_hand.txt`. Prices of 24 December 2026. No page was edited.

## 1. The recipe
**The price of one share, over what it earned for its owners in the last four quarters filed by that day, in today's shares. "Without other income" is the same, less those quarters' other income after tax. A loss is "loss". Where two fair ways differ 1.5 times or more: "not clear", and why.**

**Why a share, not the whole company.** The group profit in our file includes what belongs to outside owners. Profit a share times shares, against group profit, four quarters: Grasim 45 in 100, Bajaj Finserv 49, Vedanta 69, PFC 79, Cholamandalam Holdings 44, EID Parry 31, L&T 85, Godrej Industries 62. The gap is what outsiders own of their listed companies (PFC: ₹7,149 Cr missing, REC's outsiders ₹7,151 Cr). Market value over group profit is wrong there.

| Event | A share | Whole company |
|---|---|---|
| New shares | Each quarter on its own shares: fits | Too dear: new money has not yet earned a year |
| Free shares, splits | Old quarters divided by the same number | Unmoved |
| Merger paid in shares | Profit and shares arrive together | All the shares, part of the profit |
| Part split off (over 10%) | No figure for four quarters | The same |

New shares, tested on 149 company-years with over 10% more: profit a share in the next year was 1.18 times this count, 1.25 times the count on today's shares; 1.14 where no shares were added.

| Case | Rule |
|---|---|
| Tax on other income | The quarter's own rate, 0 to 35; else 25 |
| Outside owners | Other income counts in their proportion (owners at least half); where the group lost and the owners earned: three quarters |
| Odd tax | Evens out over the year (0 to 35): left alone. Else a credit, or over 35, is set to 25 if that lies nearer the company's usual quarter |
| One-offs | Other income in our file, plus or minus, so they go out with it |
| Bank, lender, insurer, holding company | As filed: it is their business. Brokers, fund managers, exchanges: taken out |
| Quarter missing, last results late | No figure |
| Before listing | That quarter's profit over today's shares |
| Results after 15:30 | Count from the next day |
| Middle of a list | A loss is the dearest; an unclear one keeps its first count |

**The 1.5 test needed changing.** Whole company against a share trips 16 of 701, all because of outside owners, with a sound figure filed. The code compares fair ways of the same thing: who owns the other income, which tax, which shares.

## 2. Old against new
| Page | Had a figure | Moves over 1% | Over 10% | Now "not clear" |
|---|---|---|---|---|
| Screener, as filed | 701 | 27 | 8 | 1 (RBL Bank) |
| Screener, without | 675 | 134 | 53 | 15 |
| Stock page | 687 | 132 | 49 | 19 |
| Dashboard, 41 companies on three lists | 39 | 13 | 6 | 1 (Raymond) |
| Guide | 1 | 1 | 0 | 0 |

Of the 750, 21 are unclear without other income: 10 by tax or one-offs, 7 by outside owners, 2 by new shares, 2 with hardly any profit left.

| Middle | List, old → new | All, old → new |
|---|---|---|
| Total Market | 92 → **93** (92 to 96, as Greaves is counted) | 37 → **38** (37 with the unclear left out) |
| Nifty 1000 | 77 → 91 | 36 → 36 |
| Smaller | 59 → 55 | 33 → 33 |

As filed: list 88, the 750 32 (31 without the losses, as the Screener counts).

## 3. Sentences that change
**Dashboard**
- "costs 92 times ... against 37" → "93 times ... against 38". "fifth cost 40 times, the others 33" → "40, the others 35". "Seven cost over 100" and "Only two" stay.
- Nifty 1000: "77 ... 36", "Seven", "two" → "91 ... 36", "Six", "three". Smaller: "59 ... 33", "Six" → "55 ... 33", "Five".
- Table, picture, spoken text: Greaves 51 → 93, MBAPL 57 → 46, Sigma 187 → 165, Allied Blenders 93 → 96, Welspun 65 → 67, Shreeji 125 → 126. Raymond 394 → "not clear".
- Table head: "Price in times of profit" → add "without other income".
- "Greaves is drawn by profit per share; the group as a whole lost ₹30 Cr last quarter." → add "outside owners bore that loss: each share earned 21 paise."

**Stock page**
- "The middle healthcare company costs 51 times" → 53. "everyday goods costs 37 times" → 41 (38 without one unclear company: a thin middle).
- Sai Life 133 and 127, ITC 22 and 20, Kotak 24: stay.
- New, where unclear: "Without other income: not clear. {Why}. As filed: 457 times."

**Screener**
- Head: "price in years of profit" → "as filed, price in years of profit".
- "The price of the whole company in years of its profit: its worth over the profit of four quarters ... as filed" → "The price of a share over what it earned for its owners in four quarters ..., as filed". "The company's price over its profit" → "A share's price over its profit".
- Opened row, "21 without it, as on its own page" → "93 without it, as on its own page": now true. Unclear: "without it: not clear, {why}".
- "Without other income it made a loss": 23 → 21 (out: Cohance, Swan, Zee; in: HCC).

**Guide**
- "“87 times its profit”: which profit?" → "“93 times its profit”: which profit?"
- "“Times its profit” uses profit as filed ... costs 87 times" → "Both leave out other income; a loss counts as the dearest. ... costs 93 times its profit; 88 as filed."

"38% of this profit is other income": take it from the same function (1 less without over with), so all three figures agree.

## 4. The ten
Profit a share, Oct-Dec / Jan-Mar / Apr-Jun / Jul-Sep, ₹; other income after tax in brackets.

| | As filed (other income) | Year | Price | As filed | Without |
|---|---|---|---|---|---|
| Greaves | 1.10 (−0.27), 0.97 (−0.07), 1.11 (0.27), 0.21 (−0.53) | 3.39; 3.99 | 371.15 | 109 | **93** |
| Amber | −7.74 (−9.09), 38.04 (9.93), 6.31 (−8.62), −22.73 (2.64) | 13.88; 19.03 | 6,342 | 457 | **not clear**, 270 to 410 |
| Adani Green | −0.25 (0.80), 2.41 (0.53), 5.13 (0.91), 4.09 (1.03) | 11.38; 8.12 | 1,072.20 | 94 | **132** |
| Grasim | 15.23 (0.35), 27.86 (0.78), 31.53 (1.73), −3.44 (−2.05) | 71.18; 70.38 | 3,123.40 | 44 | **44** |
| Bosch, ÷20 | 9.03 (2.54), 9.66 (1.85), 13.79 (2.98), 14.25 (2.89) | 46.73; 36.48 | 2,900 | 62 | **80** |
| Tech Mahindra, ÷2 | 5.72 (−1.11), 6.91 (−0.80), 7.47 (−0.40), 8.09 (−0.03) | 28.20; 30.52 | 890.70 | 32 | **29** |
| Choice, ÷2 | 1.28, 1.35, 1.24, 1.50 | 5.38 | 366.15 | 68 | **68** |
| Shreeji | 1.99 (0.41), 2.47 (0.81), 2.72 (0.38), 2.26 (0.37) | 9.44; 7.46 | 938.30 | 99 | **126** |
| PVR Inox | 9.75 (−0.73), 19.01 (24.12), 5.75 (1.99), 26.79 (2.60) | 61.30; 33.33 | 1,617.60 | 26 | **49** |
| Anand Rathi | 6.02 (0.71), 6.21 (3.03), 9.80 (5.23), 5.36 (0.59) | 27.39; 17.82 | 2,480 | 91 | **139** |

**Greaves: 21, 51 and 142 are all wrong.** 21 scales January to March (97 paise) by a group profit of ₹2 Cr and makes ₹11 of it; 51 mends two quarters, not the rest; 142 divides by the whole group at 25% tax, though its losing parts bring no tax back.

## 5. Not settled
- **Need the filing:** Amber (who bore the one-off ₹48 and ₹75 Cr); Greaves (whose the ₹22 Cr is: 88 to 98); Grasim (62% tax July to September; UltraTech and AB Capital were normal, so it is Grasim's own: 36 to 44); Choice (9% of profit does not reach the shares: 62 to 74); Adani Green (132 to 144).
- **"Other income" in our file is a mixed bag:** also profits of part-held companies and, it seems, power regulators' entries. So NTPC and Tata Power are "not clear"; NHPC (27) is weak.
- **I set the tax rule while looking at cases** (NTPC, Shreeji, Amber); it has no fresh test. 1.5, 35, half and three quarters are judgement.
- The results file is one source; no filing was read.
- ITC two years ago: 30 on the page, 33 by the price printed then. The page's price leaves out the hotels, its profit does not.
- The growth rule has the same tax weakness (DLF, Greaves: −81 a share, −70 the group, −22 by this recipe). Left alone.

**Growth of profit, 31 December (last mends).** 41 shares stand on the Dashboard; 35 have a growth on both the Dashboard and the Screener and all 35 agree: 34 the company's profit, Greaves a share's (−22%, 74 paise after 95). For the rest the Screener and the stock page keep their own way, because the count above, quarter by quarter, goes wrong for growth where a tax credit fell (Adani Green +5% instead of +440%). Open, for the filings read before the build: where outside owners hold a part, a second fair way differs by more than a tenth for 17 of the 750 (Adani Enterprises +352% or +26%).
