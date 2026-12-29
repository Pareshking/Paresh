# Portfolio page: what a person needs in order to hold it through a bad stretch

Fund manager, 29 Dec 2026. Prices to 24 Dec 2026. "The portfolio" = the one picked from the Total Market. "Market" = Nifty Total Market; "Momentum 50" = Nifty500 Momentum 50. No dividends anywhere.
**Worked out afterwards** = January to September 2026. **Recorded** = October and November. December is running.
**My rebuild** = the same rules run by me on the held closes, members of each date, December 2021 to December 2026 (60 months, about five separate stretches of 11 months). It is a rough copy: 18 of 20 December names match, monthly results move with the record (0.91), but January to November gives +36% where the record gives +50%. Use it for the size of things, not for a figure on the page until the site's own engine has run the same years.
**Correction, later on 29 Dec:** a closer rebuild (eng.py, a5: the site's ranks reproduced, 229 of 240 names of the record matched, 0.15% a side) replaces the first one in items 1, 2, 7 and 14. Items 8, 10, 12 still use the first.
Scripts: now, gates, sim, s1-s5, r1-r7 (.py) in this folder. Order: best first. In each item the heading is point 1, the question; points 2 to 6 follow the brief.

## 1. How bad does this get, and how long must I sit through it?
2. **Today:** 1.1% below its high. Two real falls this year: **-13.4%** (29 Jan to 23 Mar, back on 22 Apr, 55 sessions; worked out) and **-12.7%** (7 to 23 Oct, only 11 sessions down, back on 2 Dec, 38 sessions; recorded). Below an earlier high on 79% of days. What stood at Rs 10 lakh on 7 October stood at Rs 8.73 lakh on the 23rd.
   **But the record starts late in the method's worst fall.** The closer rebuild fell **36% (old rule) to 38% (new rule)** from the second half of 2024 to 23 March 2026 (market about -11% from July 2024), stood 29 to 30% below its high on 31 December 2025, and is back within 2% of it today. NSE's own Momentum 50 fell -31.8% (27 Sep 2024 to 7 Apr 2025), was still -18% on 31 Dec 2025, and is -14% today. A momentum portfolio from the Nifty 500 in our monthly file since 2010: -35% (Jul 2024 to Mar 2026), -29% (2018 to 2020, 27 months to recover).
3. **Normal:** the market's deepest fall this year was -14.9%, since 2021 -19.0%. In the 2010 file the portfolio is under an earlier high in two months of three.
4. **Not told:** eleven months contain no fall of the size this method has had. -13% is not its worst, only the worst since January.
5. **Show:** a line of "how far below its high" with the market beside it, and one sentence under it: "The record begins after a long fall it does not show." Daily; the sentence stays.
6. **Sure:** 95 on the two falls (`detail/daily_value.csv`); 85 that a fall of 30% or more belongs in the reader's head (`momentum_and_broad_indices.csv`, `momentum_factor_monthly.csv`); 75 on the exact 36 to 38%.

## 2. When it fell, was it the market or the portfolio itself?
2. **January to March was the market:** portfolio -13.4%, market -10.6%, Momentum 50 -10.1% on the same dates. **October was its own:** portfolio -12.7%, market -3.1%, Momentum 50 -8.5%. Day by day it moves about one for one with the market (0.98) but swings more: 22% a year against 15%; eight days worse than -3%, the market had two. On the market's ten worst days it lost 2.8% on average, the market 2.3%.
3. **Normal:** in my rebuild the 2024-26 fall was mostly its own: about -36 to -38% while the market lost about 11%.
4. **Not told:** why this kind of share fell; only that it did, together.
5. **Show:** a small table, one row per fall over 10%: dates, portfolio, market, Momentum 50, sessions to get back. Changes a few times a year.
6. **Sure:** 95. `detail/daily_value.csv`.

## 3. What have people had who joined on a given date?
2. Value on 24 Dec from each start (portfolio / market): 1 Jan **+54.5 / -0.6**, 1 Apr +67.8 / +13.5, 1 Jul +21.3 / +2.2, 1 Sep +8.2 / +1.1, **1 Oct +7.4 / +7.7**, 2 Nov +12.0 / +6.2, 1 Dec +2.6 / -2.4. From the 7 Oct high: +2.5 / +6.7. All of the lead comes from the worked-out months: +43.8% against -7.6% to 1 Oct; the two recorded months gave **+4.7% against the market's +10.3%**, December so far +2.6% against -2.4%.
3. **Normal:** over 11-month windows my rebuild ran from -34% to +116% and was behind the market in about half (only about five separate windows). In the 2010 file it lost money in 22% of 12-month windows and was behind the Nifty 500 in 22%.
4. **Not told:** three months, good or bad, say nothing about the next three. The start is luck.
5. **Show:** a table of start dates, or the value line with a movable start; worked-out part drawn differently. Monthly.
   **From 1 January 2027** the record passes one year: 9 months worked out, 3 recorded. Print both parts beside the year, never the year alone. The second practice portfolio starts at zero; it can be compared from the end of January, but not judged for a year or more.
   *Others:* Nifty 1000: one recorded month, +8.2% against +9.7% (Nifty 500). **Smaller companies: two recorded months, -5.7% and -1.9%, together -7.5% against +11.6%**, and -0.5% in December so far.
6. **Sure:** 95. `detail/daily_value.csv`, `record_*.json`.

## 4. Can these shares be sold, and with how much money does it stop working?
2. If one takes at most a tenth of a normal day's trading, the portfolio can be sold in one day up to about **Rs 21 crore**; the thinnest share decides (MBAPL, Rs 9.7 crore a day). At Rs 50 crore three shares need up to 3 days; at Rs 100 crore six shares, up to 5 days. **This is the total of everyone who follows**, because all buy the same names at the same close. The limit moved between Rs 19 crore (Aug, QUESS) and Rs 104 crore (Mar) this year as small companies replaced large ones: large 30% of the weight in January, 5% in November.
3. **Normal:** the middle share could take Rs 150 to 180 crore; the limit is always one or two names. *Others:* Nifty 1000 about Rs 20 crore (KPL). **Smaller companies about Rs 5 crore** (KABRAEXTRU, Rs 3.1 crore a day); at Rs 10 crore three shares need more than a day, at Rs 100 crore sixteen, up to 19 days.
4. **Not told:** trading dries up when a share falls, so days in a bad week are longer. The tenth is a rule of thumb.
5. **Show:** one sentence with the limit and the thinnest share; in the holdings table a column "traded a day, Rs crore". Monthly.
6. **Sure:** 85 on the values, 65 on the tenth. `traded value` in the raw file (last 20 and 60 sessions, holidays removed), weights drifted to 24 Dec (`gates.csv`).

## 5. What if a share falls and nobody will buy it from me?
2. It is happening now in the smaller-companies portfolio. **RATNAVEER**, 5.9% of it on 1 Dec, closed at 514.55 on 21 Dec, then 411.65, 329.35, 296.45. On 23 and 24 Dec it had **one price all day, the lowest allowed**; Rs 6.7 crore changed hands on the 24th against Rs 156 crore on the 22nd. It has cost the portfolio about 2 points, and the rules can sell only at the 31 Dec close.
   In the Total Market portfolio, 12 such days in 5 shares this year. **On 2 November the record sold STLTECH and HFCL at a price at which they were locked all day** (783.30 and 219.73); next day they closed 3.0% and 1.1% lower. On 1 October it bought SIGMAADV locked at the day's highest price. Seven of the shares held this year were for a time in the exchange's restricted segment (no same-day buying and selling).
3. **Normal:** 3 locked trades in about 190; the harm was small this time, about 0.2 points. In smaller companies it can be the whole story of a month.
4. **Not told:** the order book: who stood in the queue.
5. **Show:** a mark in the holdings and trades tables: "locked at the day's limit; this price could not be had". Daily while it lasts. If nothing is locked, show nothing.
6. **Sure:** 90 (day's high = low = close, with the fall at the limit; raw daily file). Cause of RATNAVEER's fall: not checked.

## 6. What will trading and tax take from me?
2. The record charges 0.3% for a purchase and its later sale together, 0.15% a side (its own lines confirm it; the first note given to me said otherwise and is corrected). At the same trades: 0.15% a side **+54.9%**; 0.3% +52.6%; 0.5% +49.7%; 1.0% +42.5%. About 40% of the money is sold at each check (22% to 70%).
   **Tax:** every gain so far is short-term (nothing has been held a year). On Rs 10 lakh put in on 1 January: about Rs 0.7 lakh of losses realised to March, about Rs 3.5 lakh of gains since, Rs 2.8 lakh of gains not yet taken. At 20% plus 4% cess that is about Rs 0.58 lakh so far, and as much again if all is sold: **+54.5% becomes about +49%, and about +43% after selling all.**
3. **Normal:** someone who holds an index fund pays nothing until selling. In my rebuild each extra 0.1% a side cost about 0.8 to 1.2 points a year; under the new selling rule less (26% of the money a month instead of 44%), but still only 1% of holdings last a year, so the tax stays short-term.
4. **Not told:** the reader's own broker, other gains and losses. Tax rates are from my own knowledge, not a file: have them checked.
5. **Show:** a three-step line: before costs, after costs, after tax; the cost written as "0.15% each time it buys or sells". Monthly.
6. **Sure:** 90 on the 0.15% to September (October and November match only to 0.25 points), 75 on the tax sum, 60 on tax rates. `rebalance_lines.csv`, `daily_value.csv`, closes.

## 7. What must I do, and how often?
2. Once a month: list at one close, trade at the next. So far **86 sales and 86 replacements in 11 checks, about 8 of each**, least 4 (September), most 14 (April). Until November every share was also set back to 5%, so all 20 were touched; since December only the changed ones. **Next: list after the close of 30 December, trades at the close of 31 December**, then 28/29 January.
   If the check had been on 24 December: **new rule 0 sales; old rule 4** (ABDL and WELSPUNLIV by rank, SHYAMMETL and SIGMAADV under the 50-day average).
3. **Normal:** the closer rebuild, 59 checks: 8.8 changes a month under the old rule, 5.2 under the new; in the first one a holding stays 2 months on the old rule, 3 on the new (middle one); 42% were sold after one month, now 17%. Results of the two rules are too close to call (21% and 22% a year). *Others on 24 Dec:* Nifty 1000: 2 new (FILATEX, RAYMOND), 8 old. Smaller companies: 3 new (RATNAVEER, RAYMOND, SPECTRUM), 6 old. There only 100 of 405 shares pass the filters, so "out of the best 90" hardly sells anything: the price rules do the work.
4. **Not told:** what tomorrow's list will be; two more closes count.
5. **Show:** a box with the next two dates and "last time: n sold, n bought"; the old and new rule in one sentence until March. Monthly.
6. **Sure:** 95 on counts, 85 on the 24 December test (rank on that evening's list, my own averages). `trades.csv`, `rankings/*`.

## 8. How badly can one share hurt?
2. 240 holdings-months this year: 9 fell 20% or more within the month, in 6 of 12 months at least one did. The worst cost the whole about **1.4 points** (ASHOKLEY, -29% in March), then VOLTAMP 1.3, IOC 1.2, EMIL 1.2, E2E 1.2 (the last two in October, recorded). Two fell about 20% in one day: VOLTAMP on 5 May, SGMART on 25 Nov.
3. **Normal:** same in my rebuild of 60 months: 3 to 4 in 100 holding-months fell over 20%, at least one in about 4 months of 10; worst single cost 2.2 to 2.7 points (ADANIENT, February 2023, -28% in one day). So: expect a -20% share about every second or third month. It is the price of the method, not a fault in it. *Smaller companies:* RATNAVEER -33% in December, 2.0 points.
4. **Not told:** which one is next.
5. **Show:** one sentence beside the holdings: "In a normal year four or five months bring a share that loses a fifth." Yearly; the year's list of worst holdings, monthly.
6. **Sure:** 90. `rebalance_lines.csv` with adjusted closes.

## 9. Most trades lost. How can the whole be up?
2. Of 86 closed trades **36 gained, 50 lost**; middle one -3.1%, but the winners made +33.7% on average and the losers -10.7%. Three shares made 44% of the whole gain (STLTECH 19%, CUPID 15%, SANSERA 10%), five made 60%, ten 96%; of 92 shares 45 helped. In an average month the shares **kept** rose 6.3%, those newly bought 2.5%, those just sold 0.5%.
3. **Normal:** in the good years of my rebuild the top three made a quarter to a half of the gain too. So leaving out a share by taste is the real danger: a follower without those three had little more than half.
4. **Not told:** bought against sold is not proven: better in 5 of 11 checks only (chance would do as well).
5. **Show:** bars of each share's part in the gain, best to worst, one bar per share. Monthly.
6. **Sure:** 90; 40 that the replacements earned their cost. `trades.csv`, `rebalance_lines.csv`.

## 10. What have the weights become since they were set?
2. On 24 Dec the largest is SAILIFE 6.5% (5.5% on 1 Dec), the smallest SHYAMMETL 4.1%; the top five hold 29%. Four pharma and health shares make **22.7%** (LAURUSLABS, DIVISLAB, SAILIFE, GLAND), cars 16%. The shares move little alike (average link 0.13 over 120 sessions).
3. **Normal:** until November all were reset to 5%. Now winners run, up to 15%. In my rebuild with the new rule the largest is 7% at the middle check, 12% at most, top five up to 36%. Industry was more lopsided before: 40% financials in January and February, 40% capital goods May to July (the cap). *Smaller companies:* SETL 7.0%, top five 31%.
4. **Not told:** what falls together in a bad week; quiet links tighten then.
5. **Show:** bars in the holdings table: weight now, a tick where it was set; industry sums under it. Daily.
6. **Sure:** 95 today, 65 on the future range. `holdings_december_2026.csv`.

## 11. Which of my shares is closest to being sold?
2. How far each could fall before a price rule (20% below its one-year high, or its 200-day average) sells it: SIGMAADV 5%, CUPID 7%, SHYAMMETL and WELSPUNLIV 12%; the middle one 17%. Lowest ranks: SHYAMMETL 58, ABDL 52, SIGMAADV 50, WELSPUNLIV 45; the line is now 90.
3. **Normal:** a new holding has at most 20%. On the old rule the 50-day average was only 2 to 5% away for many; the room is new. So is what it costs: a share may now fall further before it is sold. *Nifty 1000:* RAYMOND is already past the line. *Smaller:* RATNAVEER, SPECTRUM, RAYMOND.
4. **Not told:** nothing is sold between checks, however far it falls.
5. **Show:** a column "room" in the holdings table, short bars, smallest first on demand. Daily.
6. **Sure:** 85 (`gates.csv`).

## 12. I cannot trade on that very day. What do I lose?
2. The year's own lists carried out late: same close +54.9%, one session later +53.8%, two +55.7%, five +59.3%, ten +51.0%. **No sign that a few days' delay hurts.**
3. **Normal:** my rebuild over 60 months: between -0.5 and +5 points a year for one to ten sessions late, on both rules; no pattern, so chance.
4. **Not told:** a fast week can go either way; one year.
5. **Show:** one sentence near the dates: "A few days late has not mattered so far." Yearly.
6. **Sure:** 75.

## 13. It bought back what it had just sold, and dearer. Is that a fault?
2. 14 times in 11 checks, **every time at a higher price, 24% on average** (ATHERENERG sold at 1,406 on 1 Oct, back at 1,775 on 2 Nov; SIGMAADV sold at 901, back at 1,024).
3. **Normal:** it can only buy back what has risen, so "dearer" is built in. The fair count is all 86 sold shares: 48 stood higher on 24 Dec than when sold, the middle one +4.5%. The sales as a whole were no better than a coin. The new rule aims at this.
4. **Not told:** whether the new rule cures it; only from about June 2027 with some 30 sales.
5. **Show:** a mark "held before" on a new purchase with the old sale price. Monthly.
6. **Sure:** 90 on the figures. `trades.csv`.

## 14. Skill of the rules, or a lucky year for this kind of share?
2. 1,000 random portfolios of 20 from the 50 best-ranked shares that pass the filters, same months, same number of changes, same costs: middle +33%, nine in ten between +19% and +49%, 4 in 100 reached the record's +50% (closer rebuild). From all that pass: middle +11%, none reached it. Market +2% (Nifty 500, to 1 Dec).
3. **Normal:** so about two thirds came from being in the strongest fifty at all; the rest from the very top of the list, with three big winners.
4. **Not told:** one year. The same rules lost 23 to 25% in 2025 in my rebuild (market +6%, Momentum 50 -8%). And the rules were chosen by people who knew January to September.
5. **Show:** a strip of the random results with the portfolio's mark. Once a year.
6. **Sure:** 70: the site's ranks reproduced; my copy of the rule gives +56% to 1 December, the record +50%.

## 15. How little money is enough?
2. About **Rs 5 lakh**: then all 20 can be bought and each is within about 2% of its size. At Rs 2 lakh one share cannot be bought at its size (DIVISLAB, Rs 12,929 a share), at Rs 50,000 five cannot, and the others miss their size by a quarter.
3. *Others:* Nifty 1000 the same; smaller companies work from Rs 2 lakh.
4. **Not told:** fixed charges per sale, which weigh on small amounts.
5. **Show:** one sentence by the holdings. Monthly.
6. **Sure:** 90. Last closes and weights.

---
## A reader would ask, our data cannot answer
- What did a real person get? No real order, no price paid, no queue at a locked price.
- Dividends received, tax for the reader's own case, the broker's charges.
- **Why** a share fell (RATNAVEER, SGMART): we have the price and the board meeting dates, not the reason.
- What the "all combined" portfolio holds in December and how it has done: only November's names are here, no record.
- How many follow, and with how much money: item 4 depends on it.
- How the site's own rules did in 2024 and 2025. This is the most useful missing piece: the engine could run it.

## Tried and failed
- Showing that the monthly replacements pay: bought minus sold is +2 points a month, but better in only 5 of 11 checks.
- Showing that the new selling rule is better: 22% against 21% a year in my rebuild, one path, no proof. It surely trades less.
- Finding a cost of acting late: none.
- Reading the record's October and November costs exactly: 0.25 points stay unexplained.

## Not checked
- The `portfolio` column of the 2010 monthly file is not explained in the README; I read it as a momentum portfolio from the Nifty 500 (it moves with the record, 0.93).
- My rebuild against the site's engine beyond 2026; size of its error in 2022 to 2025. No industry cap in it. The ten largest one-day falls in it were checked against the printed prices: all real.
- Tax and duty rates (from memory, no web). The day's price limits per share (inferred from one-price days).
- Trades, costs, delays and locked days for Nifty 1000 and smaller companies: no trade file for them.
- Whether the closes on 2 November were auction or last-trade prices.
