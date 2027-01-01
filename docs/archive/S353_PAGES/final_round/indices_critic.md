# Indices: the new critic (30 December 2026)

**First ten seconds:** the market stood still for a year, the smallest shares gained, and lately it turned round. True to the page. Opened: the six sizes, Pharma, Healthcare, Waves, Railways, Defence, Retail, PSU Bank, High Beta, Alpha; two styles; every fold.

## Findings, worst first
1. **A touch on a name answers for another index. MUST.** "Smallcap 250" (the very one in the heading "Dear or cheap") gives Microcap 250; "Alpha 50" gives Momentum 30. In the six pictures with one index a row, 31 of 67 names are wrong on the phone, 54 of 75 on the computer. Cause: `theme.js` line 61 takes the nearest mark, sideways too. Change: in row pictures only the height counts. Shared file: look at the other pages.
2. **Years printed on top of one another. MUST.** "Dear or cheap", index picker: for 62 of 146 indices (all young: Retail, Cement, Railways) 2022 to 2026 stand in one heap at the left. Change: only years inside the line; under two years, months.
3. **A figure under the wrong date. MUST.** Opened size, phone: "+5.6% on 23 / November +6.3%". I read +5.6% on 23 November; it is today's. The same missing stop: "31 months ago longest wait so far 31". Change: "+5.6%; on 23 November +6.3%", the second part on its own line.
4. **Figures without figures. MUST.** Phone: five tables under "Figures" show names or years only (104 indices, longest wait, best and worst, clever indices, five best of a year). They look empty; nothing says swipe. "Each size, year by year" shows one index of six. Change: numbers first, long names wrapped or last, "swipe" where columns are hidden.
5. **Price to profit without the price. SHOULD.** Opened in the list, Healthcare: "Price to profit: **usually 35.7 to 40.3**". I took that for today's; it is 51.5, in a column out of sight. Change: "51.5 times; usually 35.7 to 40.3".
6. **What is in it? SHOULD.** No opened row of the 147 says what the index holds. Waves is among the three worst: no word. Alpha, High Beta, MQVLv, MAATR neither. Change: one line each ("Waves: ...").
7. **Back loses the place. SHOULD.** After a tab, then a link ("see them"), Back goes to the top of that tab, 600 px off; after a touch on the date at the top right, 6,000 px. Without a tab it is right. Cause: `common.js` line 70 jumps on every change of address.
8. **Dates that cannot be. SHOULD.** "24 Dec 2026 ... -3.3% since 24 Dec": say 2025 (all opened rows). "Its price to profit since 2021" stands at 70 indices born later (Retail: June 2026). "October 2021, the Microcap 250's in May": of 2021, so say it.
9. **The phone loses explanations. SHOULD.** "level" and "200 days: recent days count more" stand only in a fold; "With the best three it is 6 of 13" is hidden under "And the styles"; "Own shares? Own a fund?", the most useful line of the first screen, in another fold.
10. **"Half of them did: 12 of 24." SHOULD.** Four of the 12 lead by 0.1 point a year, with dividends we estimate; by price it is 9. Change: "Eight of 24 did, four are level".
11. **Pale squares. COULD.** The 49 without a record: 2.5 to 1 by day, 3.0 by night. A shade stronger. On the phone the name "Pharma" stands over Healthcare.
12. **Small. COULD.** The bars of the first table look alike for -1.0% (day) and +9.6% (three months); the reason stands below. The year of a size has no value at the side, and its second line across has no name. At 768 px the styles' numbers touch ("-3.2-3.0"). List and opened row differ by 0.1 at three (Defence, PSU Bank, Momentum 30). The dark part begins with a third of the air of the others.

**Told twice:** averages and high (table, picture, opened row); "4 of 13"; the wait of 31 months twice in four lines. "That is where the sizes and styles stand" says nothing.
**Long:** the wait of 27 indices, two screens; it opens on Momentum 30, the second shortest.

## Contrast, measured
All 30 tables, all folds and Figures open, by day and by night, at 390 and 1440 (night also at 320): about 5,000 texts each time, **none under 4.5**. Every table also looked at by day (phone) and night: no dark ink on dark ground. Marks: all sampled ones at 3.2 or more, except 11. Tracks and bands (1.1 to 1.4) are grounds only.
**320, 768:** nothing cut or wider than the page.

## Beside the Dashboard
The same site at once. Plainer: one blue throughout, no large figure on the first screen; the "20.6 times" shows how good one looks.

## Known already
Links to unbuilt pages lead nowhere; "its place is weak" (notes, mended). `check_touch.js` touches places, not names: so 1 stayed unseen. 2 to 5 I did not find there.

**Strongest:** the six sizes, five periods, one screen; then "shall I follow it?".
**Weakest:** the opened row of the list: a line, but not what it is.
**Not looked at:** a real phone, Safari, a screen reader, keyboard, the saved file, the made-up days, whether the figures are right; the statistician's note was not read.
