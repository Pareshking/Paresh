# Screener: the data expert sees the finished page (30 December 2026)

## 1. What misleads
1. **must. The search denies known companies.** "Not on the exchange’s main list, or there under another name" is the answer to **Infosys Ltd, Larsen and Toubro, Mazagon, Zensar Technologies**. "L&T" offers a hospital ("Hospita**l & T**rauma"), not Larsen & Toubro. Typed with "Limited", 1,191 of 1,205 fail; "and" for "&": 43 of 44. Drop Limited, Ltd and The, take & as and, search the legal name too. Print: "**We do not find this name. Try its first word, or its symbol.**"
2. **must. Old names.** TATAMOTORS, LTIMindtree, Adani Wilmar, Gujarat Gas, Shriram Pistons: the same denial. Of 133 renamed since 2015 to something quite different, 125 get it, 31 of those renamed in the last two years. The fold says "58 of the 750 once had another symbol; the old one finds them too": it is **152**, and most are not found. `namechange.csv` and `symbolchange.csv` (`data/reference/nse/`) hold all. Print: "LTM, was LTIMindtree until 17 April 2026".
3. **must. Bajaj Nivesh:** "in none of our lists ... not among the companies worth ₹2,000 crore". It is Maharashtra Scooters, renamed 8 December, 168th of 405 here under its dead name. Print: "Bajaj Nivesh, until 8 December Maharashtra Scooters: 168th of 405". Its worth (₹14,436 Cr) is of 7 December, unsaid; now 14,602. Money traded ₹3.1 Cr, not 2.5.
4. **must. New companies.** The same sentence for Oravel Stays (OYO, ₹30,427 Cr), Encube, Carlsberg India: **23 of the 1,450 are worth over ₹2,000 Cr**; 16 were listed after the list of 30 November. For HEG it is false even on that day (₹10,200 Cr). Print: "**Listed on 18 December, after our last list was made.**"
5. **must. "Not on our list yet"** (Nifty 1000: Sai Life). On Total Market it is orange: "On our list since 2 Nov". So for 6 shares there and 6 of Smaller. Print: "**not on the list of the Nifty 1000 yet**".
6. **must. No trade, no word.** Reliance Infrastructure had no close on over 75 sessions of the year, Swan Defence on over 30: they traded once a week for months. The file says "Filled closes 30.5%", the card nothing, though table row 31 promised a mark. Print: "**Traded once a week until August: on 3 days in 10 the price before stands.**" On 30 October five shares had no close; the file's "Prices of" would still give that day to all.
7. better. "Vedanta": Vedanta Power comes first. The exact name first (also Borosil, SKF India).
8. better. "Zensar Technolgies", "Mazagoan Dock": print Technologies, Mazagon.
9. better. "Splits and free shares taken out": add "rights and split-offs".

## 2. What is missing
In the file: **which list** ("Place 4" of what? Only the file's name says `tm`) and **the quarter** of the profit. "Your own order", empty unless set, can go for it. Outside the 750 "Times of profit" is blank without a reason: "counted for the 750 only".

## 3. What I would take away
The second search box in "My share is not here". Two boxes answer differently (SBI: SBI Funds above, not below). Let the first say why; keep the sentence.

## 4. One idea: "When does it get a place?"
In the search's answer: "**Jio Platforms: 41 closes, a place needs 63: on 27 January.**" OYO: 19 March at the earliest. From the first close in the daily file and `holidays.csv`. The reader learns when to look again. True if the shares that got their first place this autumn got it on their 63rd close.

## 5. Vote
**Not yet.** The figures are ready; whoever types "Infosys Ltd", "TATAMOTORS" or "L&T" does not find his share. Items 1 to 6 mended, I say ready.

## Three tasks
- **(a)** Phone and computer: 12 shares, Sai Life first. Nowhere stuck. On the phone the profit I asked for is not in the first view (touch Growth); "Healthcare" brings a laboratory chain too, the search word "Pharmaceuticals" is finer.
- **(b)** Stopped at TATAMOTORS. With "Vedanta" I touched the first answer and read Vedanta Power's card. After that: clear, both reasons with their distance.
- **(c)** Kept, came back, link copied, on both: nowhere stuck.

## Recounted from the raw files
| | Result |
|---|---|
| Closes, 1,209 shares | all equal the exchange's; one under its new code |
| Money traded, middle of 20 sessions | 1,208 equal, one not (3) |
| 6 and 12 months, 1,124 shares, my own factors | 1,104 within 0.3; the rest have rights, split-offs or splits my list lacks (Bosch by hand: +43.7, right) |
| Krishana (Nifty 1000), SBC Exports (Smaller), 6 months | +68.4, +90.6: right |
| Bosch, times of profit after the split 1 to 20 | 62.1: right |
| Two lists, 946 pairs | prices, changes, profits, flags equal; only places and "ours" differ |

Late day: true and plain. Flags: right where I looked (Vedanta, HEG, Tata Motors). Not checked: profit marks one by one, BSE.
