# The parts of each quarter's profit as the companies filed them (S398, S363, S364), 1 January 2027

Both halves of the filings are in: 9,474 results of 1,456 companies, January 2025 to September 2026 (GitHub run 53065940162),
858 of them in a later version read on 1 January (below).

## Weak points first
- **Whose the other income is no filing prints.** It is shared by the owners' part of the whole profit. Greaves comes to 84 times; its notes say 85 to 88.
- **A one-off inside a company held in part stays in,** as the rule asks: Welspun Corp, April to June 2026, 621 Cr where 90 is usual; Bajaj Auto, January to
  March, 1,195 Cr from KTM. Both look cheaper for it (Welspun Corp 28 times, was 41).
- **A one-off's tax is taken back whole or not at all**, as the quarter's tax is nearer to. About one large one-off in ten lies between (Glenmark, September 2025).
- **Two quarters are set side by side by one way of counting.** The filings begin in March 2025, so twelve months against the twelve before use our own file
  until the December results; on the stock page one quarter of the year before may still be ours.
- **313 of 8,152 quarters are not used,** because filing and file do not tell the same quarter: government banks, Nestlé (the group against the company alone),
  Timken, Manorama, Ambuja and others; quarters told again later (Grasim, AXISCADES). There our file stands, as before.
- **The times and the four quarters under them are two counts.** Where a quarter's tax is odd the times take the usual tax, the quarter's bar its own. Added up, the
  four bars are over 2% off the year's profit behind the times for 124 of 919 companies, over 5% for 86. By the old rule it was 140 and 101: better, not gone.
- **Our file has the company alone where a group files,** with another profit, for seven companies; one is in the 750: Vedanta Power, July to September,
  +51 Cr on our page, −340 Cr for the group. Found on the way, not touched.
- A new filing counts only from the day our file holds that quarter too (Saturdays).
- **R2 `fundamentals/nse_result_files` still holds the first versions** of those 858. Making our file again from it alone would bring them back: the cleaned copy
  of S406 has to take the later ones in.
- L&T, Balaji Telefilms and Uniparts, January to March 2025: NSE lists a later version and has no file for it (404). The first stands.
- Of the 116 companies with a quarter or more of other income the kind is said for 62. "A gain on paper" only where the cash flow names it.
- Eleven stock pages had times of profit and have none now, as "not clear" or a loss: Bannari Amman, BlueStone, Edelweiss, Hikal, Inox Green, Jaiprakash Power,
  Navneet, Puravankara, Ramco Systems, WeWork, Symphony (its loss). Eleven have them for the first time, Tata Power and NTPC among them.
- Sigachi has four filings, and no quarter in our file: its page has years alone. The filings are not read where our file has no quarters.

## What is in
| Part | Where |
|---|---|
| The file, its reader, its maker | `data/reference/nse_result_parts.csv`, `src/loaders/result_parts.py`, `scripts/collect_result_parts.py` |
| The night that carries it on | two steps in `results_calendar.yml`; one question for the list, then only what is new; no answer leaves the file as it was. Both steps ran on GitHub on 1 January (run 53119661180, by a file since taken out; nothing written to main): 177 filings in six minutes, the twelve taken out came back the same, the commit went through |
| The rule | `profits.py`, `price_to_profit.py`: one-offs out, their tax back only where the tax shows it; part-held companies and regulators' entries in; the owners' part |
| A wrong owners' line | One filing in fifty has another figure there (Kirloskar Brothers, PI Industries). The profit a share times the shares finds it |
| S364 | No per cent where a year ago was under ₹30 Cr and only whole crores are known: "too small", 10 of the 750; "about" is gone |
| S363 | "31% of this profit is other income, mostly from a business sold or split off"; "mostly a one-time gain"; "mostly interest and investments"; "mostly a gain on paper: what it holds rose in price" |
| Holding companies | By what they live on: less than a third from customers. Choice, JM Financial, Edelweiss and Religare are none; Bajaj Finserv is a lender |
| How many filings are read | Screener, "How old each figure is": said while one is missing, gone now, back by itself in the next weeks of results. Stock page, "What is counted": for a company with a quarter that is not counted line by line |

## Checks
| Check | Asked | Found |
|---|---|---|
| Tata Power, four quarters | about 4,480 | 4,485 |
| NTPC, July to September 2026 | 7,002 | 7,002 |
| Grasim, Greaves | as filed 41; 85 to 88 | 40.5; 83.9 |
| 30 by lot (seed 398, of 650 without lenders), counted again from the raw lines | 26 within 3% | **29**; the old rule 23. AXISCADES: it filed January to March with a business it later sold (sales 273), our file has that quarter as told again without it (109) |
| Five small companies read on 1 January | growth as filed | Ratnaveer 38.3 (filing 38.5), Nucleus −42.2 (−42.2); SBC, Wakefit, Hind Rectifiers "too small": no filing of one of their two quarters fits ours |
| The filing adds up | | pbt − tax + part-held + sold + regulator = net in all 7,303 quarters used (lenders left out) |
| No rank, list or price moves | | Read by `profits.py` alone, and that by the new pages alone. Portfolio and Actions: not one figure differs |

The 30 share their arithmetic with the rule, not its code; where a year is counted at once instead of by quarters, 25 agree (odd taxes).
Edelweiss (results of 13 November 2026, note 3): a gain of ₹453 Cr before tax on selling Nido Home Finance stands in its other income. JM Financial (5 February
2026, note 7): ₹112.80 Cr of its other income is interest on a tax refund.

**Coverage.** Companies with a filing: 1,251 for March 2025, then 1,286, 1,317, 1,345, 1,356, 1,406, and 1,436 for September 2026. Of the 746 of the 750 with that
result all but six: Abbott India, MCX and Timex (NSE lists no filing of them; NSE seems only to permit their trading) and three property trusts (Bagmane,
Brookfield, Embassy). Of our 1,287 companies 27 have none; the others are Bayer CropScience, Cockerill, Deccan Gold, Goodyear, Grauer & Weil, Kirloskar
Ferrous, KPL, Maharashtra Scooters, Pashupati, SEIL, Sika, TCI Express, and nine that are gone.

## Old against new
| Page | Old | New |
|---|---|---|
| Times of profit, the middle of the 750 | 37.7 | 37.4 |
| With a figure; moved by over 5%; over 10% | 664 | 666; 74; 34 |
| Market, earned more, March, June, September 2026 | 70, 72, 76 in 100 | 70, 73, 76 |
| Market, middle growth | 18, 19, 22% | 19, 19, 23% |
| Dashboard, the list's middle times: 750, 1000 | 83, 93 | 80, 87 |
| Dashboard, all ranked: 750, 1000, Smaller | 38, 36, 35 | 37, 35, 34 |
| Dashboard, middle growth of the lists | 62, 62, 62% | 62, 62, 64% |
| Indices, Nifty 50 together, March, June, September | 9.6, 10.9, 25.2% | 6.9, 10.6, 25.6% |
| Indices, Total Market together | 12.7, 11.7, 31.0% | 11.8, 11.4, 31.1% |
| Indices, price of the Total Market, the middle one; together | 37.7; 25.7 | 37.4; 25.1 |
| Sectors, the largest: Construction Materials, Consumer Goods, Capital Goods | 44.0, 41.7, 46.1 | 40.2, 40.2, 47.7 |
| Guide, the list's times | 83 | 80 |

Why so little moves on Market and Dashboard: of 745 companies of the 750 the growth of 90 moves by over 5 points, 42 up and 48 down. Dashboard's middle times of the
list fall with two shares that stand near the middle: Greaves 91 to 84, Sona Comstar 95 to 91. Its largest moves in growth are Greaves (−22 to −32%), Glenmark (−64 to
−77) and PVR Inox (189 to 201). Smaller companies: 62 to 64 on the same eight; on the seven that are not small 53 to 53 (the last table).

March's fall for the Nifty 50 is NTPC and Power Grid: a tax credit they hand on to their customers had counted as profit.

The ten largest changes in times of profit:

| Share | Old | New | Why, from the filing (₹ Cr, four quarters) |
|---|---|---|---|
| Biocon | 120 | 176 | One-offs of −394; outside owners bore most of December's 293, so less comes back to a share |
| Sudarshan | 86 | 54 | One-offs of −113, of which 83 in September brought no tax back; part-held +34 |
| NLC India | 19 | 13 | 758 of its other income is the regulator's entry |
| Apollo Tyres | 14 | 18 | A tax credit of 469 in January to March had counted as profit of the business; now the usual tax |
| Welspun Corp | 41 | 28 | 860 is its part of a company held in part, 621 of it in one quarter |
| Precision Wires | 38 | 50 | Our file had no other income; the filing has 61 |
| National Fertilizers | 12 | 8 | 138 is its part of a company held in part |
| Indraprastha Gas | 41 | 29 | 253, the same |
| NHPC | 28 | 21 | 1,167, the regulator's entry |
| IRCON | 53 | 42 | 20 part-held; 368 of other income, not 413 |

## All stock pages, and S404
Made again on 1 January with the later versions in, S400 and S404 joined, against 0cdc0c21 (the branch before S398). Every page: what is in the table above and the
Sectors' medians; Portfolio, Actions, Watchlist and Data differ in nothing. All 2,686 stock pages: none left out, none with an error; times of profit in both 1,010, of
which 118 moved by over 5%; the year without other income moved by over 3% for 281 of 1,531. Largest outside the 750: Rane Holdings 8 to 31, Delta Corp 94 to 41,
Universal Cables and Vindhya Telelinks 39 to 19, Rustomjee 72 to 36. The picture of
what is paid, now and a year before, is there for 23 more and gone for 13 (672 in both).

After account B's mends (S404) joined: what one share earned comes from the filing; where there is none, by S404's number of shares; what stands as filed is the filed
figure everywhere.

| Share | What its page says now |
|---|---|
| Adani Green, October to December 2025 | −₹1.05 a share from the business, −₹0.25 as filed (by our file alone −₹1.62; before S404 +₹12.86) |
| Delta Corp, July to September 2026 | ₹0.60 from the business, −₹3.97 as filed: the filing has the one-off of 137 Cr on its own line, so the quarter is compared again (−24%) |
| Eternal, July to September 2026 | ₹0.13, as filed and not compared: its tax was over 60 of 100. Its business made a loss over the year, so no times |
| Sigachi | years alone. To March 2023: ₹1.25 a share on 38 Cr, where our file has 0.00; to March 2026 −₹2.14, as filed |

## The small companies in a middle figure
A company too small for a per cent of its own still counts in the middle of many, by whole crores, and none is left out. Left out, they would move the middle
for that alone, for they grow fastest:

| September 2026 on 2025 | Companies, small ones | Old rule, all | New rule, all (shown) | New rule without the small | Old rule on the same |
|---|---|---|---|---|---|
| Smaller companies, the list | 8, 1 | 61.8% | 64.0% | 52.7% | 53.3% |
| Smaller companies, all ranked | 191, 24 | 24.9 | 23.6 | 18.6 | 17.7 |
| 750, the list | 18, 0 | 62.4 | 61.8 | 61.8 | 62.4 |
| 750, all | 671, 10 | 22.4 | 22.9 | 22.3 | 21.4 |
| Nifty 1000, the list | 18, 0 | 62.4 | 61.8 | 61.8 | 62.4 |
| Nifty 1000, all | 875, 22 | 23.0 | 23.3 | 23.1 | 22.6 |

With the first half of the filings alone the list of the Smaller companies went from 62 to 38: three of its eight were left out (37.7 by either rule on the other five).
Is the roundness harmless? 262 small companies with exact filings: middle 41.4%; the same lines rounded to whole crores 43.6%. Of 20 drawn companies with six
small ones the middle is off by less than 2 points in nine draws of ten; of 20 small ones by 2 usually, under 6 in nine of ten.

## Later versions of a filing
A company that sends a result again gets no broadcast time from NSE, and the one-time read, started before the script knew that, took the first version. The trial of
the night showed it. Of two versions the later counts now, and a test holds it. Where its dates are wrong (CG Power, Venky's, March 2025) the figures of the first stay.

| | |
|---|---|
| Results with a later version | 858 of 9,474; 223 with other figures, about 125 of them for a half-year in the quarter's column, which the rule already took apart |
| In use with the first version | 675; 155 with other figures, 62 of them in the 750 |
| Quarters in use | 7,839, now 7,856: 21 new, 4 gone (Ajmera, Innova Captab, Rajesh Exports, Ravindra Energy: filed again after our file's figures) |
| Times of profit in the 750 | none moves by 1% (Coromandel 41.05 to 41.01); the middle 37.4 |
| Times outside it | Orchid Pharma 134 to 288 (its first version had sales of 238 Cr, the later 368, as ours); Ravindra Energy 74, had none |
| Growth in the 750, September 2026 | WABAG 30 to 55%; KMEW 34 to 37; CG Power 47 to 48; Share India 12 to 11; the middle 22.9 |
| June 2026 | Balaji Amines 143 to 149%; the middle 21.1 |
| March 2026 | Coromandel −42 to −28% (its first version was a hundred times too small); Asahi India 47 to 48; the middle 20.6 |
| Growth outside it, March 2026 | Orchid Pharma 118 to −1%; Ethos −29, Park Hotels −47, Vadilal 157, had none |

## Not checked
- The stock pages were looked at for Hindustan Unilever, Welspun Corp, Rane Holdings, Choice, Adani Green and Delta Corp, at 390 and 1280 px; the rest by their figures alone.
