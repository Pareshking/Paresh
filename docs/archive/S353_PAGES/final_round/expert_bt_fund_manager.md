# Backtest, read by a fund manager (31 December 2026)

390 and 1440 px; 14 changes and sets, both rules, one "Not tested", searches with and without a hit. Counts: `x_bt_fund_manager/a*.py`. **M** must, **B** better.

## 1. What misleads
1. **M**, phone, first line: "20 shares, picked once a month by rule". No list named. Who comes from Dashboard or Portfolio takes 27.1% for the live list; that is the Total Market, 84% small and micro. Only a closed fold at the foot says so. Print: "**20 of the Nifty 500, monthly, by rule**".
2. **M**, "About 106 orders a year". The evening-out twice a year is left out in small print: 15.5 kept shares, 55 times, up to **31 orders more a year**. Print: "About 106 orders a year, 31 more to even out. They follow the fall." Also at "It took".
3. **M**, "Could these shares really be bought and sold? Mostly." Only the price limit was tested, never the size. Print: "Only the daily limit was tested, not the amount traded: 60 of 2,910 orders had to wait."
4. **M**, set "Like a momentum index": 27.0% a year. Hurried: buy that index fund. Since August 2020 the real one made 16.9%, this set 27.9% (counted). Print it under the name; "Each part can be set by hand from January 2027" goes.
5. **B**, "more than 20% below its one-year high" reads as a stop at 20%. In the run's own 661 such sales the middle share stood 25% below, one in ten 37% (closes). Add: "by then usually 25%".
6. **B**, "₹1 lakh would have become ₹7.2 crore ... before tax". Nobody keeps that. Print: "₹7.2 crore, after tax ₹3.1 crore (index ₹30 and ₹26 lakh), for someone who added nothing and never stopped for 27 years."

## 2. What is missing
- **Our own alarm.** "Does it still work? Nobody can tell yet" hides that we set one on 24 December: the lead of 36 months over the same list held equally. It rang at once for this rule on this list: −2.5 points a year, limit −1.2 (`BACKTEST_RECORD.md`, line 185; `S329_RESULTS`, line 120). With nothing wrong it rings 3 times in 10 within five years. In today's run I get +1.7 (one buying day, costs in): **one count first, then print it.** For it goes "Is there a month that is always good?".
- **A small account.** With ₹1 lakh a place is ₹5,000: since 2020 one share alone cost more in 31 of 345 purchases. A fixed fee per sale (about ₹15, from my practice, no source here) takes 0.8% a year. For it goes the cost picture in "When is there most to do?"; the tool has it.

## 3. Take away
"What if January's list had been left alone?": an empty fold. Bring it when it has a figure.

## 4. New idea: how much money could have followed the rule?
One order, a twentieth of the account, against a normal day's trade in that share (middle of 20 sessions), all 2,910 orders. **Over a tenth of the day's trade, of 100 orders:**

| Account | 1999-2009 | 2010-19 | since 2020 |
|---|---|---|---|
| ₹10 lakh | 12 | 1 | 0 |
| ₹1 crore | 35 | 8 | 0 |
| ₹10 crore | 68 | 41 | 2 |

Reader learns: size is no obstacle to him today, but the 25% a year before 2010 was for small sums only. Files: `3_trades.json`, the traded values of the two long price files (both exchanges before 2008, NSE after). Check: the record's line 124 calls ₹10 crore "too much" for 2010-15; its share for the thinnest tenth is 34 to 42%, mine 52 to 95% by the way of counting: a statistician first.

## 5. The same fact, told differently
| Backtest | Elsewhere |
|---|---|
| Rules until December: "Worse ... Clearly behind: 2.6 points a year" | Guide: "On equal days neither rule was clearly better." True for the Total Market since 2021; the Guide must say so |
| "the luckiest of 1,000 random picks, 21.9%" against 27.1% | Portfolio: "From 2022 to 2025 together it beat fewer than 1 in 100 of them". Other list, other years, old rule; neither page says it |
| By buying day "25.7% to 28.3% a year" | Portfolio: "One day changes much ... 24.6% a year instead of 18.5%" (five years) |
| "When have strong shares led?": near the record; "Since 2010 the difference is too small to tell" | Dashboard, same title: above the 200-day average; since 2010 "about 1 point the next month" |
| Waits of 27 and 25 months | Dashboard, Nifty 500 since 2010: "31 and 24 months" |
| "below its 200-day average, when also below its 50-day" | Guide, Actions, Portfolio: "below both averages, of 200 and 50 days": take this one |

## 6. Vote
**Not yet:** four sentences (1 to 4). No picture and no figure is wrong; it is the most honest page of the site.

**Counted again, right:** 27.1/13.2, 24.1/11.8, 12.0/10.7; ₹7.2 crore; 2,910 orders, 106 a year; 48 of 100, −0.8, +51, −14; 2025 −14.5/+6.7. **Not checked:** tax, random picks, the odds, the old rules' evening-out; no real phone.
