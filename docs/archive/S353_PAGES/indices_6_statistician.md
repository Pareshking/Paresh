# Indices: Statistician of Indices (29 December 2026)

Own scripts from `data/`; the page opened once at 1440 px, all folds open, and read as text.

## The three points
**1. Profit sums: +31% is right. January to March 2026 at +8% is not the better figure.** My rebuild equals `profit_v2.parquet` in all 15,612 cells; the page's sums and middles hold for six indices, nine quarters (exceptions: 5). Nifty 500, last quarter: 30.9 (plain rule 30.4, as filed 27.4), 494 companies.
The +14 of the live page and the +8 here use the same members, the same losses, the same treatment of banks. **The mended tax rule alone makes the gap**, and four companies most of it:

| January to March 2026, Rs crore | A year before | Plain | Mended |
|---|---|---|---|
| NTPC | 4,804 | 9,176 | -274 |
| Power Grid | 3,843 | 4,304 | -125 |
| NHPC | 711 | 1,320 | -435 |
| LIC | 18,228 | 21,092 | 8,416 |

At the three power companies a tax credit and a fall in profit before tax of about the same size came in one quarter (NTPC: credit 9,062, fall 9,070). The mended rule drops the credit and keeps the fall, so it writes a loss where 10,615 was filed. With those three on the plain rule: Nifty 500 **+12**, Nifty 50 **+10** (page: +3). With LIC too: +15. The live +14 is near by luck: its base holds a tax gift of about 5,300 at Bharti Airtel.
**2. The falls.** Nifty 500 by days: -38.3%, 17 January to 23 March 2020, the deepest since February 2012. The 29% and 61% beside it are of **month ends**; see 2 below. Falls inside a year: 0 of 45 differ.
**3. Month ends.** No "worst", high or yearly fall comes from month ends, except in the ten-month fold. An opened row is drawn day by day. Only price to profit, to book and yield of the 141 are monthly: the line misses the highest day by over 15% in 6 of 114, 1 of 115 and 7 of 115. In 18 places it draws one odd day as a whole month (IT's yield in May 2024, media's price to book in March 2023): small, no sentence rests on them. The six by week leave out one day of the Midcap 150 at 10.9 times (lowest week 19.1), most likely a fault.

## Findings
| # | Where | Now | Print | |
|---|---|---|---|---|
| 1 | Did the companies earn more | "The two part because a few large companies weigh most in the sum." False: the 20 largest earners grew 26%, all others 36%; in all nine quarters the large ones grew less | "The sum runs ahead because of oil and metals: those 39 companies earned 73% more and made nearly half of the rise. Without them the sum is 20%, close to the middle company." | **must** |
| 2 | Ten-month fold | "The worst fall was 29% for the rule and 61% for staying, both since 2000 ... since 2012 the deepest was 38%." Month ends and days in one sentence; by days staying fell 64% and the rule 34% | "By month ends the worst fall was 29% for the rule and 61% for staying. That rests on two great falls: since 2012 it was 22% against 30%. (By days the Nifty 500 fell 38%, from 17 January to 23 March 2020.)" | **must** |
| 3 | Quarter by quarter, January to March 2026 | Nifty 500 +8, Nifty 50 +3, Total Market +9 | Put NTPC, Power Grid and NHPC on the plain rule: +12, +10, +13. Until decided, under the picture: "January to March 2026: +8% by this count, +14% by the plain one; tax credits at NTPC, Power Grid, NHPC and LIC make the difference." | **must** |
| 4 | Every index since the record | "55 of 104 indices have set a record since the Nifty 500 did"; "None since the market's: 49". 78 have: 23 made theirs a day later, 27 September 2024 | "55 of 104 indices have set a record since September 2024"; "None since 27 September 2024: 49" | **must** |
| 5 | Quarter by quarter | ICICI Prudential Life falls out (new symbol ICICILIFE), HEG too (HEGAM). Midcap 150 sales: Sep 2025 +10, Dec 2025 +12, Mar 2026 +14; profit Mar 2026 +15 | Follow the renames in `index_membership_history.json`: +8, +14, +12; +14. The last quarter does not change | should |
| 6 | Each size, year by year, last line | A fall over New Year is cut in two, unsaid | Add: "A fall that runs over New Year is cut in two: from 26 September 2024 to 28 February 2025 the Nifty 500 fell 19%; the table shows 11% and 13%." | should |
| 7 | Quarter by quarter, small text | "banks and lenders as reported": insurers are not (LIC, SBI Life and others) | "banks and lenders as reported, insurers without other income" | should |
| 8 | Same | A sum reads as firm as a middle | "The sum swings with a few companies; the middle one is steadier." Exchange's own review, filed profit: see below | should |
| 9 | Price to profit, the 141 | Figures give highs of all days, the line month ends | "Highest and lowest are of all days; the line may miss them." | could |
| 10 | Opened row of the Nifty 500 | "Rs 31 in finance" (31.4, right by our weights) while Sectors has 27% (full value) and 30% (30 September) | Keep; on Sectors name what is weighed | could |

## Second source
The exchange's review (filed profit), Nifty 500: middle company, June 2026: 18.8, mine 18.8. Sums: March 2025 9.5, March 2026 15.3, June 2026 11.1; mine as filed 15.5, 25.4, 8.7 (Vodafone Idea alone is 12.6 points of the 25.4). The middle is proven; a sum is not, to within some points.

## The profit rule
Rebuilt for all companies: 1,260 reported September 2026, 1,272 September 2025; none differs from v2. The mended formula applies to 91 and 112 of them and moves 74 and 94 by over half a crore. Of the twelve it moves most it describes the business better in nine: Suzlon (operating profit level; plain -71%, new -8%), Embassy (+13%; plain +351%, new +13%), Adani Power, Ambuja, ACC, Swan Corp, Swan Defence, Veranda, Tata Motors cars. Worse in two: Grasim, whose tax of 62% is just over the edge (operating +27%; plain +4%, new +83%), and NLC (operating -2%; new -66%, plain +156%, both wrong). Adani Green: neither. So the rule is right against tax gifts, wrong where the same event lowers profit before tax (tariff power companies, March 2026), and it has a cliff at 60%. Keep it, with the power exception; the latest quarter hardly moves.

## Right
List: 147 indices x 9 columns, 1,323 figures, 0 differ, first days included; ten rows also read on the page. 89 usual ranges, 0. Styles against their own index: worst, dates, years, 0. Six sizes, five spans; best and worst three; 121 with twelve months; 28 older than the file; ten-month money 13.1 and 18.4, 68 of 100, next months 1.9, 1.0, 0.0, 1.5.

**Strongest:** the list and the year-by-year table; every figure stands.
**Weakest:** the reasons given for profit sums; the figures were checked, the explanation was not.
**Not checked:** why the tax credits came (no filings read; that customers get them back is my reading of the figures); blind lists, waits of the 27, dividends of the 24 (taken from approved.json); readings by touch; 390 px; the drawn states `?season`, `?missing`, `?late`.
