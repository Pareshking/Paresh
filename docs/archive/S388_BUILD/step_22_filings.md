# The parts of each quarter's profit as the companies filed them (S398, S363, S364), 1 January 2027

**State: built and tested on the first half of the filings:** 4,738 of about 9,500, of 694 companies. They are the larger ones: 689 of the 746 companies of the
750 with a result for September 2026 are in it; the 57 that wait are at the end of the alphabet (UltraTech, Vedanta, Wipro, Zydus). The second half comes
from GitHub run 53065940162. The figures below are of the first half and will be made again on both.

## Weak points first
- **57 of the 750 and most smaller companies are still counted from our one line.** The Screener ("How old each figure is") and each stock page say so, by
  themselves, until it is all of them.
- **Whose the other income is no filing prints.** It is shared by the owners' part of the whole profit. Greaves comes to 84 times; its notes say 85 to 88.
- **A one-off's tax is taken back whole or not at all**, as the quarter's tax is nearer to. About one large one-off in ten lies between (Glenmark, September 2025).
- **A one-off inside a company held in part stays in** (Bajaj Auto, March 2026: 1,195 Cr from KTM).
- **Two quarters are set side by side by one way of counting.** The filings begin in March 2025, so twelve months against the twelve before use our own file
  until the December results; on the stock page one quarter of the year before may still be ours.
- Not used, because they do not tell the quarter we hold: government banks, Nestlé (the group against the company alone), Timken, Manorama, Aegis Vopak,
  Ambuja and others, Grasim's March 2026 (restated). There our file stands, as before.
- A new filing counts only from the day our file holds that quarter too (Saturdays).
- "A gain on paper" is said only where the cash flow names it. Of the 119 companies with a quarter or more of other income the kind is said for 59.
- Edelweiss now reads "not clear" where it read 15.6 (see below). BlueStone, Puravankara and Jaiprakash Power became "not clear" too: their tax is odd.

## What is in
| Part | Where |
|---|---|
| The file, its reader, its maker | `data/reference/nse_result_parts.csv`, `src/loaders/result_parts.py`, `scripts/collect_result_parts.py` |
| The night that carries it on | two steps in `results_calendar.yml`; one question for the list, then only what is new; no answer leaves the file as it was. Tried against NSE with two filings: the same rows as from GitHub |
| The rule | `profits.py`, `price_to_profit.py`: one-offs out, their tax back only where the tax shows it; part-held companies and regulators' entries in; the owners' part |
| A wrong owners' line | One filing in fifty has another figure there (Kirloskar Brothers, PI Industries). The profit a share times the shares finds it |
| S364 | No per cent where a year ago was under ₹30 Cr and only whole crores are known: "too small"; "about" is gone |
| S363 | "31% of this profit is other income, mostly from a business sold or split off"; "mostly a one-time gain"; "mostly interest and investments"; "mostly a gain on paper: what it holds rose in price" |
| Holding companies | By what they live on: less than a third from customers. Choice, JM Financial, Edelweiss and Religare are none; Bajaj Finserv is a lender |

## Checks
| Check | Asked | Found |
|---|---|---|
| Tata Power, four quarters | about 4,480 | 4,485 |
| NTPC, July to September 2026 | 7,002 | 7,002 |
| Grasim, Greaves | as filed 41; 85 to 88 | 40.5; 83.9 |
| 30 by lot (seed 398, of 650 without lenders) | 26 within 3% | 26 of the 27 with four filings here; the old rule 20. AXISCADES: it filed January to March with a business it later sold (sales 273); our file has that quarter as told again without it (109). Like with like needs ours, so ours stands |
| The filing adds up | | pbt − tax + part-held + sold + regulator = net in all 4,068 quarters used |
| Coverage, companies a quarter | | 635 (March 2025), 648, 662, 677, 681, 683, 683 |
| No rank, list or price moves | | Read by `profits.py` alone, and that by the new pages alone. Portfolio and Actions: not one figure differs |

Edelweiss (results of 13 November 2026, note 3): a gain of ₹453 Cr before tax on selling Nido Home Finance stands in its other income. JM Financial (5 February
2026, note 7): ₹112.80 Cr of its other income is interest on a tax refund.

## Old against new (first half)
| Page | Old | New |
|---|---|---|
| Times of profit, the middle of the 750 | 37.7 | 37.5 |
| With a figure | 664 | 667 |
| Market, earned more | 72 and 76 in 100 | 73 and 76 |
| Market, middle growth | 19 and 22% | 19 and 23% |
| Dashboard, list's middle times: 750, 1000 | 83, 93 | 80, 87 |
| Dashboard, list's middle growth: 750, 1000, Smaller | 62, 62, 62% | 62, 62, 62% |
| Indices, Nifty 50 together, March, June, September 2026 | 9.6, 10.9, 25.2% | 6.9, 10.6, 25.6% |
| Sectors: Construction Materials, Power, Capital Goods | 44.0, 29.1, 46.1 | 40.2, 28.4, 47.7 |

The ten largest changes in times of profit:

| Share | Old | New | Why, from the filing (₹ Cr, four quarters) |
|---|---|---|---|
| Biocon | 120 | 176 | One-offs of −394; outside owners bore most of December’s 293, so less comes back to a share |
| Sudarshan | 86 | 55 | One-offs of −113, of which 83 in September brought no tax back; part-held +34 |
| NLC India | 19 | 13 | 758 of its other income is the regulator's entry |
| Apollo Tyres | 14 | 19 | A tax credit of 469 in January to March had counted as profit of the business; now the usual tax |
| Precision Wires | 38 | 50 | Our file had no other income; the filing has 61 |
| National Fertilizers | 12 | 8 | 138 is its part of a company held in part |
| Indraprastha Gas | 41 | 29 | 253, the same |
| NHPC | 28 | 21 | 1,167, the regulator's entry |
| IRCON | 53 | 42 | 20 part-held; 368 of other income, not 413 |
| Gabriel | 90 | 71 | 91 part-held |

## The small companies in a middle figure
A company too small for a per cent of its own still counts in the middle of many, by whole crores, and none is left out. Without them the middle moved for
that alone, for they grow fastest:

| September 2026 on 2025 | Companies, small ones | Old rule, all | New rule, all (shown) | New rule without the small | Old rule on the same |
|---|---|---|---|---|---|
| Smaller companies, the list | 8, 3 | 61.8% | 61.8% | 37.7% | 37.7% |
| Smaller companies, all ranked | 190, 76 | 24.9 | 24.9 | 8.9 | 8.9 |
| 750, the list | 18, 1 | 62.4 | 61.8 | 59.5 | 61.5 |
| 750, all | 671, 14 | 22.4 | 22.9 | 22.3 | 21.4 |
| Nifty 1000, the list | 18, 2 | 62.4 | 61.8 | 59.0 | 60.1 |
| Nifty 1000, all | 874, 136 | 23.0 | 23.1 | 20.6 | 20.2 |

Is the roundness harmless? 66 small companies with exact filings: middle 84.8%; the same lines rounded to whole crores 83.9%. Of 20 drawn companies with six
small ones the middle is off by less than 1.4 points in nine draws of ten; of 20 small ones by 1.9 usually, under 6.6 in nine of ten.

## Left
The second half: make the file again, count once more what stands here, the last run of all tests, a last look in the browser.
