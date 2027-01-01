# Sectors: what our data can answer (market data expert, 29 December 2026)

Prices to 24 December 2026. "Sector" is the exchange's own grouping, as it stands today. Two ways to read one: its **index** (a few large companies, the larger the heavier) and its **middle company** (all its companies among the 750 of the Total Market, each counted once). They often disagree, so each figure names which. Working files: `t*.py`, `sectors_today.csv`.

---

## 1. Which industries are strong, and is it the industry or one big company?

1. **Question.** "Healthcare is up, IT is down: is that all of them?"
2. **Today (12 months to 24 Dec 2026).**

| Sector (companies in the 750) | Its index | Its middle company | Companies up | Largest company's share of the sector |
|---|---|---|---|---|
| Healthcare (68) | +29% | +27% | 79% | 13% |
| Capital Goods (121) | from June 2026 | +15% | 55% | 9% |
| Automobiles (49) | 0% | +1% | 49% | 21% |
| Oil and gas (19) | -8% | -1% | 42% | 58%, Reliance |
| Consumer goods, FMCG (43) | -14% | -7% | 35% | 30%, ITC |
| Financial Services (117) | +3% | **-9%** | 38% | 19% |
| Consumer Durables (40) | +2% | -11% | 28% | 31%, Titan |
| Metals and Mining (27) | **+6%** | **-14%** | 30% | 19% |
| Realty (20) | **+4%** | **-16%** | 35% | 14% |
| Telecom (12) | from June 2026 | -14% | 17% | **73%, Bharti Airtel** |
| Cement (12) | from Feb 2026 | -22% | 25% | 38% |
| IT (40) | -19% | -24% | 20% | 27% |
| Construction (24) | from June 2026 | -26% | 25% | **84%, Larsen & Toubro** |

   Healthcare is strong and IT weak whichever way you look. In metals, realty and finance the index is up while most companies are down. Over three months finance is the widest: index +13%, middle company -6%.
3. **Normal.** The middle of all 750 is -4.8% for the year. A gap of 10 points or more between index and middle company stands in 5 of the 11 sectors whose index is a year old.
4. **Does not tell.** Today's members carried back one year: companies that fell out of the 750 are missing, so the middle figure is a little kind.
5. **Show.** Two marks per sector on one line (index, middle company), sorted; touch for the companies. Changes daily, matters monthly.
6. **Sure: 88.** Our price file, `classification`, `sector_to_index`; shares of the sector are value less the founders' stake.

## 2. If a sector is leading, will it go on?

1. **Question.** "Should I move into the industry that is winning?"
2. **Today.** Leading over a year: Pharma; before it Metals (6 months), public-sector banks (7), finance (7).
3. **Normal.** Ten sector indices with dividends since Feb 2012. We ranked them by the last 1, 3, 6 and 12 months and held the best three for the next 1, 3 or 12 months: twelve combinations. The order before and the order after have almost nothing in common (link -0.05 to 0.13 on a scale to 1). Best three by the last year, held a month: 0.3 points ahead of the Nifty 500 a month, ahead in 55% of 166 months: too little to pay the costs. Held a year: ahead in 6 of 13.
   The leader changes about every four months (41 leaders in 167 months). In every year since 2013 the best sector beat the worst by 43 to 117 points, and it is a different one nearly each time: the prize is large and cannot be named beforehand.
4. **Does not tell.** Sector indices only. Single strong shares are another matter (the Dashboard tests that).
5. **Show.** A grid, years across, sectors by rank, one colour per sector the reader picks. Changes monthly.
6. **Sure: 88.** `idx_tr.parquet`; whole periods, not overlapping.

## 3. Which industries are dear, and which are cheap, against their own past?

1. **Question.** "Is IT cheap now? Is pharma too expensive?"
2. **Today (price to a year's profit, index).** Dearest against itself: **Healthcare 51.5, usual 37.6, above all but a few days since April 2021**; Pharma 50.6 against 33.7. Cheapest: **IT 19.3 against 27.3 (lower on 5% of days)**, FMCG 33.4 against 41.9 (5%), Consumer Durables 57.1 against 66.5 (8%). In between: Banks 13.9 against 16.1, Finance 16.6 against 17.7, Autos 30.5 against 30.3, public-sector banks 7.9 against 8.3.
   A year ago Healthcare stood at 37.0: it rose 29% and the price for a rupee of profit rose 39%, so profits of its large companies did not carry the rise. IT went from 27.6 to 19.3.
3. **Normal.** Compare a sector only with itself: 8 for public-sector banks and 60 for durables have been usual for years.
4. **Does not tell.** Cheap can get cheaper: under six years, one cycle. Metals (4.8 to 35.7), Realty, Media, Oil and Autos swing with profits or one company's loss (Realty's figure once read 23,308): for these leave price to profit out, or use net worth, from Oct 2023 only.
5. **Show.** One line per sector: its own range since April 2021, the usual, today. Touch for the date of each end. Changes slowly.
6. **Sure: 85.** The exchange's daily figures. **Trap:** six headline sector indices began in June 2026, Cement in Feb 2026, Chemicals in March 2025: no past to compare with; print "too new".

## 4. Is my share falling because of its industry, or because of itself?

1. **Question.** "My cement share is down. Is it the whole industry?"
2. **Today (2026, week by week, 485 companies of the Nifty 500).** For the usual company 31% of its weekly moves come with the whole market, another 7% with its industry, and **62% are its own**. The industry matters most in IT (28% on top of the market) and cement (24%), then metals (13%), power and healthcare (11% each). In finance, chemicals, capital goods, telecom and construction it adds 1 to 7%: there "the sector" explains almost nothing.
3. **Normal.** Since 2016 the industry's part was 3% to 7% every year, the market's 17% to 40% (highest in 2020), the company's own 55% to 79%. This year's 7% is the most of the eleven.
4. **Does not tell.** Sectors are the exchange's 22 broad groups; a finer group (private banks, hospitals) would explain more. Companies gone since are missing in the early years.
5. **Show.** For a share the reader picks: three slices, market, industry, own. Changes slowly; quarterly.
6. **Sure: 82.** Long price file, dated members, today's grouping; 17 sectors with eight or more companies.

## 5. How long can one industry stay down?

1. **Question.** "My sector has been weak for two years. Is that long?"
2. **Today.** From their own record closes: Media -56% (record of Jan 2018), IT -31% (Dec 2024), FMCG -28% (Sept 2024), Realty -20% (June 2024), Energy -20% (Aug 2024), Metals -17% (May 2026), public-sector banks -7%, Autos -6%, Finance -3%, Pharma -1%. IT was 44% down on 1 July 2026 and FMCG 36% down on 23 Oct 2026, its deepest since at least 2012.
3. **Normal.** Far longer than for the market. Longest wait for a new record since 2012: Media 107 months and still waiting, public-sector banks 95, Pharma 73, Realty 57, Autos 47, Metals 39, IT 35, Energy 31, FMCG 27, Banks 25, Finance 20. The Nifty 500's present wait of 27 months would be ordinary for a sector.
   And they do come back: Pharma waited six years, then became this year's leader.
4. **Does not tell.** One history each. Realty's record before 2012 (the 2008 high) is not in our file, so its wait is longer than shown.
5. **Show.** One line per sector: months since its record, with its own longest wait as a mark. Changes slowly.
6. **Sure: 90.** `all_nse_indices_history` + `recent`, price only.

## 6. Which industries hold up when the market falls?

1. **Question.** "Where is it less painful in a bad spell?"
2. **Answer.** The Nifty 500 fell 10% or more 14 separate times since Feb 2012 (last: 2 Jan to 30 March 2026, -15%), by 15% in the middle case. Pharma fell less than the market in 12 of the 14, FMCG in 11, IT in 10, Energy in 9. Realty never did: 0 of 14, usually -27%. Public-sector banks and Media 3 of 14, Finance 4.
   The price of shelter: in the 14 rises between, Pharma, FMCG and IT each beat the market only 3 times; Realty, Finance and public-sector banks 11 times.
3. **Normal.** The same in both halves: of the first seven falls Pharma held up in 5, FMCG 6, IT 7; of the last seven 7, 5 and 5. This time was partly different: in 2026 IT fell 24%, more than the market; Pharma 2%.
4. **Does not tell.** Falling less is still falling: 11% in the middle case for all three, and 23 to 32% in 2020.
5. **Show.** A small grid, falls across, sectors down, filled where it fell less than the market. Changes about once a year.
6. **Sure: 90.** Sector indices and the Nifty 500, price only; a fall counts from a high to a low at least 10% below, and ends after a 10% rise.

## 7. Do profits decide which industries and companies do well?

1. **Question.** "Is my sector down because its profits are?"
2. **Today.** Last four quarters against the four before, middle company of the 750: Chemicals +29%, Realty +25%, Metals +23%, Consumer Services and Capital Goods +21%, Autos and Finance +19%, Healthcare +17%, FMCG and Power +13%, IT +12%, Telecom +6%, Construction and Cement +1%. In the September quarter alone 88% of financial companies earned more than a year earlier, 80% of IT, 42% of cement.
   Prices followed only partly: Realty's middle company earns 25% more and costs 16% less than a year ago; IT earns 12% more and costs 24% less.
3. **Normal (members of the starting day, two separate years).** Among companies the link is clear but loose. Sorted by profit growth into five groups, the middle price change was -19, -16, -4, 0 and +14% this year, and -20, -14, -5, 0 and +2% the year before. Among 18 sectors the link is no stronger (0.27 and 0.37 on a scale to 1).
4. **Does not tell.** Two years only. Same-time, not a forecast: the profits of a year are known only at its end.
5. **Show.** A dot per sector, profit growth across, price change up; touch for its companies. Changes four times a year.
6. **Sure: 83.** `quarterly_results` (to 25 Nov 2026), long price file. **Trap:** with today's members the sector link falls to 0.03 and looks like "profits do not matter for sectors": an effect of the list, not of the market.

## 8. Right industry or right company: which matters more?

1. **Question.** "Do I need to get the sector right?"
2. **Today (2026).** Between the best and worst sector (middle company, 17 sectors with ten or more companies) lie 51 points. Inside a usual sector, between its good tenth and its poor tenth, lie 60. In the best sector, healthcare, 13% of companies still did worse than the middle of the market; in the worst, construction, 25% did better.
3. **Normal.** The spread inside a sector was the wider one in 8 of 11 years since 2016 (inside 52 to 101 points, between 48 to 93). Even in the best sector of a year 0% to 27% of companies lagged; in the worst 9% to 29% led.
4. **Does not tell.** Which company. And both spreads are seen only afterwards.
5. **Show.** One strip of dots per sector, each dot a company, the middle marked; touch for its name. Changes monthly.
6. **Sure: 87.** Dated members of the Nifty 500, today's grouping; companies that stopped trading kept at their last price.

## 9. Which industries have grown, and which have shrunk, inside the market?

1. **Question.** "What is the Indian market made of now?"
2. **Today.** Of the value of the Nifty 500: finance 26.8%, capital goods 8.1%, healthcare 8.0%, autos 7.6%, oil and gas 7.2%, IT 6.6%, FMCG 5.4%, metals 4.7%.
3. **Normal.** Slow, large changes. Finance 14% at the end of 2010, 22% in 2018, 27% now. Oil and gas 14% to 7%. IT 10% in 2010, 14.7% in 2013 and 13.6% in 2020, now 6.6%, its lowest of the year ends we looked at. FMCG 10.1% (2018) to 5.4%. Capital goods 2.9% (2020) to 8.1%: nearly three times. Consumer services 0.4% to 4.0%: a sector that hardly existed.
4. **Does not tell.** A share grows by new companies as well as by price (banks, insurers, internet firms were listed on the way). The 2010 figures miss 9.6% of value whose sector we do not know (2016: 5%, 2022: 2%).
5. **Show.** Bands across the years adding up to 100; touch a year. Changes yearly.
6. **Sure: 80** before 2016, 90 since. Share counts x printed closes, dated members, today's grouping.

## 10. Which sector figure can I trust, and is there enough in it to choose from?

1. **Question.** "Is there really a 'Telecom sector', or is it one company?"
2. **Today.** Three sectors are one company by weight: Construction (Larsen & Toubro 84%), Telecom (Bharti Airtel 73%), Oil and gas (Reliance 58%). Their middle company tells another story from the headline. Choice is wide in Capital Goods (366 listed, 176 trading above Rs 10 crore a day), Finance (247, 126) and Healthcare (167, 94); narrow in Telecom (24, 15), Cement (35, 12) and Media (44, 9; two thirds of them trade under Rs 1 crore).
   How far back each headline sector index goes in our file: **Feb 2012** Finance, Autos, FMCG, IT, Metals, Realty, Media; **2020** Oil and gas, Consumer Durables, Healthcare (Pharma: 2012); **2025** Chemicals; **2026** Cement, Capital Goods, Consumer Services, Services, Construction, Power, Telecom. Textiles, Utilities, Forest Materials and Diversified have none.
3. **Normal.** These do not change from month to month.
4. **Does not tell.** What each sector index holds: we do not have their member lists.
5. **Show.** A quiet line under each sector: "24 companies, one is 73% of it, index since June 2026". Yearly.
6. **Sure: 85.** `classification` (today's grouping; 487 of 2,676 listed companies have none), last 21 sessions of trading, value less founders' stake.

---

## A reader would ask; our data cannot answer

- Which companies are in a sector index, and with what weight.
- Which sectors foreign or domestic institutions are buying: flows are held for the whole market only.
- Orders, prices, rates, rules: why a sector moved. We hold no news and no industry figures.
- A sector's profits before Sept 2023, so no profit cycle.
- How a sector did in 2008: sector indices begin in 2012 here.
- What a company was before it changed its business: one grouping, today's, for all years.

## Tried, and failed or too weak

- **Moving into last month's, quarter's or year's leading sector:** twelve versions, none worth its costs (item 2).
- **"Profits do not matter for sectors":** true only with today's members; wrong with the members of the day (item 7).
- **New companies crowd into hot sectors:** 2021 to 2025 arrivals are 23% to 42% of every large sector; no sector stands out.
- **Price to profit for Metals, Realty, Media, Oil and Autos as a line:** breaks on single results, not usable.
- **Industry part of a share's moves by finer groups:** not run; the 183 fine groups hold too few companies each.

## Not checked

- The grouping against the exchange's own list, company by company; and whether any company changed sector since 2010.
- Sector weights against the exchange's: value less founders' stake is our estimate (it reproduced the broad indices' last three months within 1 point, not tested by sector).
- Healthcare's price to profit against the profits of its members one by one.
- Splits after 25 Nov 2026 do not matter here (total profits used, not per share).
