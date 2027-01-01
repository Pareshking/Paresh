# Ten pages side by side: figures and words (S371, step 7, first reader)

Read: all 12 pages, 1280 wide, folds open, default state; also the first screens at 390, the other two lists on Dashboard, Portfolio, Actions and Screener, the Guide's ten answers, seven opened Screener rows. Numbers after a page are lines in `work/together/text/<page>.txt`. Register: `work/together/register.json` (13,805 lines with a figure; `same_measure` holds 39 measures across pages). **R** = repair, **Q** = the owner approved it, so ask.

## 1. Clashes, the most misleading first
| # | One page | The other | Right, and my count | Smallest change | |
|---|---|---|---|---|---|
| 1 | Guide 356-357: "costs **87** times its profit" (as filed) | Dashboard 515: "**92** times its yearly profit without other income, against 37" | 92 and 37. Count: list 91.9 (as filed 85.9), the 750 37.1 (30.9), a loss counts as dearest. Two other ways give 92 to 96, and 38: it stands | Guide: 92, "without other income, a loss counts as the dearest"; the fold's heading too | R |
| 2 | Screener column "Times of profit" is as filed and does not say so: Shreeji 99, Anand Rathi 91, PVR 26 | Dashboard table "Price in times of profit": 125, 139, 49 | Both are true counts of two profits. The owner's rule is without other income | Best: the column takes the count without other income. Least: "as filed" in the Screener's header, "without other income" in the Dashboard's | Q |
| 3 | Screener, opened row: "NN without it, **as on its own page**": Greaves 21, Amber 28, Adani Green 49, Grasim 49 | Stock page's count: 51 (the Dashboard too), 101, 143, 30 | **Neither is settled.** Market value over the whole group's profit gives 142, 146, 118, 18. 44 of 675 companies differ by more than 1%: 35 of them have no comparison on the Stock page, mostly after new shares; the widest gaps come from quarters with hardly any profit | Now: delete "as on its own page". Then one method for all three pages; where two methods are far apart, "not clear" instead of a figure (Greaves on the Dashboard first) | R, method Q |
| 4 | Screener 373: "20 shares, **in equal parts on the day of the list**" | Actions 386-388, Guide 281-283, Backtest 119-121: a newcomer gets an equal part of what the leavers free, at most 5% | The three. On 1 December each newcomer got 4.67% | "20 shares; a new one gets at most 5%; equal parts again in March and September; at most 40% in one sector" | R |
| 5 | Portfolio 1270-1289, the list since 30 Sep: 1 Oct −0.4, 5 Oct 0, 2 Nov −4.5 | Dashboard 111-131: −0.7, −0.2, −4.6 | Dashboard: counted from the shares bought, 2 Nov is −4.6. 18 days differ by 0.1 to 0.3. Portfolio's own line falls 12.74% in October, its words say 12.6 | Portfolio reads the Dashboard's line (`facts_i.json`) instead of `daily_value.csv`. "28 of 58 days ahead" stays | R |
| 6 | Portfolio, the market: 21 Dec +7.8, 22 Dec +7.2, 15 Oct +0.3 | Dashboard: +7.7, +7.1, +0.4 | Dashboard: 7.7458, 7.1452, 0.3526. Portfolio rounds twice | Keep four decimals in Portfolio's `approved.json` | R |
| 7 | Backtest 742, heading: NSE's Momentum 30 "made **16.9%** a year since August 2020, the Nifty 500 **16.5%**" (ahead) | Indices 252: **−0.1** points a year since 25 Aug 2020 (behind) | Six days turn the sign: from 31 Aug 16.85 / 16.54; from its first public day, 25 Aug, 16.09 / 16.23 | Backtest counts from 25 August: "16.1% ..., the Nifty 500 16.2%: level" | R, tell owner |
| 8 | Backtest 685: the older rule "beat 62 of 100" random lists | Portfolio 1571 adds "From 2022 to 2025 together it beat fewer than 1 in 100" | Never one without the other (README point 5) | Add that sentence to Backtest | R |
| 9 | Market 2405, 2408: "**66** in 100 were free the next day" | Guide, Watchlist, Actions: 32 (one price all day); 68 (at the limit, but moved) | 66 mixes both kinds; README point 4: not to be used | Draw 32 and 68, drop 66 | R |
| 10 | Stock 162-164, "the middle healthcare share": +5.8, +5.3, +14 | Sectors 131-133: +5.5, +5.1, +13.5 | Sectors: 5.47, 5.06, 13.48. The Stock page counts Sudeep Pharma, which the ranking calls chemicals (`fin_stock/src/rules.py`, `_K`; CMPDI is wrong there too) | Take the ranking's labels: +5.5, +5.1, +13 | R |
| 11 | Portfolio 1538: "In 2025 the same rule lost **27.9%**. The index gained 6.0%" (Guide too) | Backtest 251: "In 2025 it was **−14.5%** against +6.7%" | Both: other shares (750 / Nifty 500) and other selling rule. Backtest does not say it there | Backtest 251: "On the 750, with the older rule: −27.9%, see Portfolio" | R |
| 12 | Portfolio 990: sector weights "by the shares that trade, **as the index weighs it**" | Sectors: "by our own weights, not the exchange’s" | Sectors. The weights are our estimate (finance 30.5; daily moves say 30.9 ± 1.0) | "Market: our estimate, without what founders hold" | R |
| 13 | Dashboard 986: a gap this wide "about 1 day in 100 since October 2021" | Market 901-902: "Five such gaps have closed" | Both: the 750 0.6 in 100; the Nifty 500 since 2010 9.2 in 100 | Dashboard: add "in the Nifty 500 since 2010 about 1 day in 11" | R |
| 14 | Screener 37: pass the filters "210, usually **283**" | Actions 393: "**280** passed in the middle" | 280 at the 61 checks (daily 287, month ends 277) | 280 | R |
| 15 | Portfolio 495: "the Dashboard counts some of these from 1 October" | Dashboard starts at the close of 30 September | No longer true | Delete the clause | R |
| 16 | Indices 49, 76: ten largest ₹**53** (Nifty 50), ₹**29** (Nifty 500) | – | Low. From daily moves 54.6 ± 0.9 and 31.0 ± 0.7. Finance ₹38 and ₹31 hold (38.3, 31.6) | "about ₹54", "about ₹30" | R |
| 17 | Backtest 78: "a share **stuck** at its price limit now waits"; 126, 817 "locked" | Everywhere else "stuck" = one price all day at the lowest allowed | Backtest means "closed at its limit" | Write that | R |
| 18 | Backtest's sales by sector (fold, "Group by: Sector"): Financial Services, Information Technology, Consumer Durables, Oil, Gas & Consumable Fuels; Portfolio 989 "software and IT" | Other pages: Finance, Technology, Household goods, Oil and gas | The short set (README point 2) | The short set on both | R |
| 19 | Backtest 78, 835: **23.5%** a year since the end of 2009 | Backtest 774, 1155: **23.4%**, same rule, same span | By month ends 23.37; 23.5 is a run begun anew at the end of 2009 | One figure; keep 23.5, or say how 23.4 is counted | R |
| 20 | Market 2281, Portfolio 992: sectors "with eight companies or more" | Sectors 17: "ten or more" | Today 18 with ten, 19 with eight (Media) | Ten everywhere | R |
| 21 | Greaves' profit −81% (Dashboard, per share) | "about −70" (Screener, the company) | Two counts; the Dashboard says so, the Screener not. Welspun and Sigma differ in words too | Follows row 2 | Q |
| 22 | Guide 340: "50 largest" | Others: "Nifty 50" | Nifty 50 (S377) | Rename | R |

## 2. The open list
| # | State | Use |
|---|---|---|
| 1 | Done (Dashboard 30, Guide, Backtest 216) | 37% since October 2021, 67% since July 1999 |
| 2 | **Open:** Backtest, Portfolio 989 | Row 18 |
| 3 | Done: 747 companies a year ago on Market and Sectors, my count too | – |
| 4 | **Open:** Market, Backtest | 32 and 68. Rows 9, 17 |
| 5 | **Open:** Backtest | Row 8 |
| 6 | **Open.** Thick coloured underline = colour key in the headlines of nine pages; on the Screener it marks a button | Q: the Screener's buttons get another mark (a small arrow) |
| 7 | **Not checked by me** (contrast) | For the second reader |
| 8 | **Open.** "No real money" in full on the first screen: Dashboard, Stock, Backtest, Guide. Only "on paper": Actions, Portfolio, Screener, Watchlist. Sectors marks "the model’s 20" and never says paper | "On paper, no real money" on those five |
| 11 | Suzlon agrees (₹417). Embassy ₹689 on the Screener; Data only says "its high is wrong", without a figure | – |
| 12 | Done, but row 14 | – |
| 13 | Done; one sentence left | Row 15 |
| 14 | Done: "4 of 44, 3 of them all day" on both | – |
| 15 | Dashboard, Stock, Indices, Sectors done. **Open:** Guide, Screener | Rows 1 to 3 |
| 16 | Done: 54.6 / 11.7 / 19.3 / 10.5 / 3.9 on all three; mine 54.59 / 11.72 / 19.27 / 10.50 / 3.92. Still our estimate: sector weights and the ten largest | Rows 12, 16. "8% of the market" may stay |

## 3. Words: one thing, one name
| Thing | Used now | Keep |
|---|---|---|
| The 20 shares | the list (Dashboard, Portfolio, Guide); our list (Screener, Stock); paper list (Dashboard, Watchlist); the model (Actions, Sectors 68 times); the book (Backtest) | **the list**; once a page "paper list, no real money" |
| What chooses them | the rule (Backtest, Portfolio, Dashboard); the test (Screener 35, Stock 10, Guide 10) | **the rule**. **Q:** "the test" stands in approved texts |
| The two selling rules | "Rules from January 2027 / until December 2026" (Backtest); new and old lines (Actions); old selling rule (Dashboard, Portfolio); "in force from the check of 30 December" (Guide) | **the new rule (from the check of 30 December 2026)**, **the old rule**. **Q** for Backtest's switch |
| The day | the check; check day; list day, next list (Dashboard, Portfolio); month’s end (Backtest) | **the check** |
| The record | live, recorded / worked out, replay, practice | **live** and **worked out**. "Replay" (Dashboard 16, Guide 6) and "practice" go |
| The middle one | middle; typical (Guide 7, Indices 4, Stock 1) | **middle** |
| High | one-year high; high of one year, year’s high (Indices, Sectors); highest ever; all-time high (Data) | **one-year high**, **highest ever** |
| Averages | 200-day average; average of 200 days; 200-day line (Stock) | **200-day average** |
| Fall | deepest; worst (Dashboard, Indices) | **deepest fall** |
| Money | Cr; crore (Stock 29, Portfolio 7, Guide 6, Dashboard 5) | **Cr** (owner, 23 Nov, GLOSSARY 5) |
| Passing | pass both filters; meets both conditions (Guide); buying rules (Stock) | **pass both filters** |
| Indexes | Nifty200 / Nifty 200, Nifty500 / Nifty 500; "Total Market" alone (Indices) | **Nifty 200 Momentum 30**, **Nifty 500 Momentum 50**, **Nifty Total Market** (GLOSSARY 1) |
| Usual, usual range, stuck, strong shares | one meaning everywhere, but row 17 | as they are |

**Colours.** Orange is our list or rule on every page. Blue is not always the market: on Indices it is also "an index alone in its picture"; on Sectors a sector, a company of it, and the price of a sector's middle company (2504). Smallest change: ink there. **Q**. Ink for the company or the reader's own holds on Stock, Watchlist, Guide.

## 4. The owner's rules
- Kept: each list against its own index (three lists, three pages); the market = Nifty Total Market; the disclaimer at the foot of all 12; no advice found. No price source we may not name (own search over all 12). TradingView (licence line, Guide) and a broker's order file (Actions) are named: allowed, as I read the rule.
- Not kept everywhere: growth without other income (rows 2, 3, 21); "no real money" on the first screen (point 8).

## 5. Agree to the last digit, by my own count
Index returns since 30 September, in December, over 12 months; 27 calendar years on three pages; breadth (38 and 33 of 100, highs 14, lows 47); the middle share's fall from its high; places, returns and weights of the same share on five pages (314 pairs); October −4.3 and November +8.5; the two other lists; foreign money January to November.

## 6. Not checked
Contrast (point 7); the tab "The test's rules" of the Screener; Backtest under "until December" beyond its first table; dividends, costs and tax only for agreement between pages, not counted again; history before 2009 on Backtest. Greaves' −81 and −70 were not counted again. The estimates in rows 12 and 16 carry the error shown.

**For the owner:** the Screener's profit count, and one method for it (2, 3, 21); "the test" or "the rule"; the name of the two selling rules; the underlined words on the Screener; blue on Indices and Sectors.
