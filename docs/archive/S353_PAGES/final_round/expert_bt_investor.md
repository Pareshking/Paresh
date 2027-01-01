# Backtest: the private investor (31 December 2026)

Seen at 390, then 1440. Pressed: 10, 15 and 30 shares, two months, twelve months, cost 1.0%, two changes ("Not tested."), a stop, Middle exit, December's rules as a set; both switches. Scripts, pictures: `x_bt_investor/`.

**Ten seconds:** "very good on paper, lately nothing special, nobody held it". Honest; I would read on.

## 1. What misleads
| | Words | A hurried reader takes away | Better | |
|---|---|---|---|---|
| 1 | Phone, first line: "20 shares, picked once a month by rule" | This is the list on the Dashboard. It is not: that one is picked from 750, this test from the 500. Only two folds hint at it. On the 750 the old rule lost 27.9% in 2025, here 14.0%; 2022 to 2025 it made 28% (market 61), here 54% (market 59) | "From the Nifty 500, not our list's 750" | **must** |
| 2 | Switch on "Until December 2026", then any change under "All other rules" | The change was tried on December's rules. The page has gone over to January's (place 40 became 90) with no word, and "Back" stays there | Above "Changed": "Tried on the rules from January 2027." "Back" returns to December | **must** |
| 3 | "Once it lost 67%, the index 68%. It was whole again after 58 months." | One freak, long ago. It lost more than half twice; 2008 stands in a fold. And who is "it"? | "Twice it lost over half: 67% and 56%, the index 68% and 64%." | better |
| 4 | "₹1 lakh would have become ₹7.2 crore, in the index ₹30 lakh, before tax" | 27.1 against 23.2 sounds as if tax took little. It took 57 of every 100 rupees at the end | "... ₹7.2 crore, after tax ₹3.1 crore; in the index ₹30 lakh and ₹26 lakh" | better |
| 5 | "opened only in December 2026" (line, Luck) | Opened? A market, a fund? | "first tested in December 2026" | better |

## 2. What is missing
1. **The last three years after tax.** The first screen says 12.0 against 10.7: a little ahead. After tax the lead is gone: 7.5% a year with all tax paid, 9.6% without the tax of April 2024, the index 9.4%. "After tax" shows an empty box there. Print: "After tax about level: 7.5 to 9.6% a year, the index 9.4%." Goes: the box's "Not counted after tax ...". (My sum; the statistician should look: a start in November 2023 was not run.)
2. **The fall after tax: 70.6%, deeper than the index.** The run holds it; with "After tax" pressed the part on falls still says 67%, unmarked. Goes: one of the repeats of "the Nifty 500 lost 68%".

## 3. Take away
The fold "What if January's list had been left alone?", until it has figures: an empty drawing. Next, if one more: "Is there a month that is always good?" (answer: no).

## 4. One new idea
**"Half win" is not every second one.** Beside "No, about half": "Not evenly: from May to November 2008, 46 of 50 shares sold had lost money." Since 2010 the worst such stretch: September 2024 to June 2025, 37 of 51. The reader learns what following it feels like, and when he would have stopped. From `3_trades.json`, by month of sale, before costs; whole months until 50 sales are reached. Proof: anyone can count it in the page's own file of purchases.

## 5. Told differently
| Here | Elsewhere |
|---|---|
| "In 2025 it was −14.0% against +6.7%" (until December) | Portfolio: "In 2025 the same rule lost 27.9%. The index gained 6.0%." |
| "Once it lost 67%" | Dashboard: "On past prices this rule once lost more than a third." The Guide has both, with their lists: the best of the three |
| "compare 27.1% a year with the luckiest of 1,000 random picks, 21.9%" | Portfolio: "From 2022 to 2025 together it beat fewer than 1 in 100" random lists |
| December's rules: "Worse. Behind in both parts" | Actions: "No claim that the new lines are better: on equal days there is no clear winner." Guide: "neither rule was clearly better." |
| January's list left alone: "No figure yet" | Portfolio: "In 2023, 2024 and 2025 it did better than the rules, in 2022 worse." |

All five have one root: two lists of shares. No. 1 above mends the first three; the fourth needs "on the Nifty 500" beside "Worse" and "on our list's 750" on the other two pages.

## 6. Vote
**Not yet: two small musts (name the list on the first screen; no silent change of rules). With them, yes: the most honest backtest I have been shown.**

## Counted again, from `bt_step2/data2`
Right: the three pairs (27.13/13.24, 24.08/11.82, 12.04/10.68); 1,445 sold, 48 of 100 won, +51.1% and −13.6%, middle −0.8%; falls −67.1 and −56.0, index −68.0 and −64.3; ₹7.2 and ₹3.1 crore. Not checked: the 750's figures (Portfolio's own), the odds, prices, a real phone.
