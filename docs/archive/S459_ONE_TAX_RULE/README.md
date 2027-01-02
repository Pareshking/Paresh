# S459: one tax rule for a stock's "times of profit" and its charts

2 January 2027. The user, on question 3 of `S421_QUESTIONS_2027-01-02.md`: "You decide logically I am ok with your decision". Decided: one rule.

**What was wrong.** A quarter's tax can be a credit, or 90 of 100. The charts, the growth of profit and the middles of indices counted the usual 25 of 100 for such a quarter
(under 0 or over 60); the times of a year's profit counted the tax as it was. Madhya Bharat Agro stood at 50 times above a chart that made 62.

**What is done.** `price_to_profit._business` takes each quarter with an odd tax from `profits.without_other_income`, the rule of every other place. The second way of counting
stays as the test of whether the figure is clear: 1.5 times apart or more is "not clear", as before.

**Why the charts' way and not the other.** NTPC's tax in January to March 2026 was a credit of ₹2,249 crore, left after what it handed on to its customers; the other three
quarters paid 22 to 33 of 100. Nothing in them evens it out, so it is no profit of the business. 10.9 times counted it as one; 12.7 does not.

**Between 35 and 60 of 100** the two differed as well (Raymond Lifestyle: 470 on top, 239 by the chart). One rule there too. More shares move than the 74 told before
(138, half of them by less than 5 of 100), and the top and the chart now part only by what outside owners hold and by the number of shares: 66 of 912 pages say so in
words, before 149.

| On 1 January's prices, 1,211 companies | Number |
|---|---|
| Figure changes by more than 1 of 100 (`old_new.csv`) | 131 |
| by more than 5 of 100 | 65 |
| Figure goes, "not clear" with its reason; the one as filed stays | 9: Biocon, Embassy Office Parks, GMR Airports, JSW Energy, NHPC, Prime Focus, Ramky, Raymond Lifestyle, Shalby |
| Figure comes | 2: Eveready (23.1), Symphony (39.5) |
| Middle of the 750 (Total Market) | 37.0, 37.5 |
| Sectors whose middle moves by more than 1 of 100, as on Sectors | Construction 21.3 to 24.1, Media 67.8 to 54.8 (8 companies), Property 70.9 to 73.8, Power 28.2 to 28.7 |

No rank, no portfolio and no record reads this figure.

**Counted again from the two raw files by plain arithmetic** (twelve shares, none of the program's own functions):

| Share | By hand | New | Before |
|---|---|---|---|
| NTPC | 12.6 | 12.7 | 10.9 |
| DLF | 76.4 | 73.8 | 67.2 |
| Madhya Bharat Agro | 62.0 | 62.3 | 49.8 |
| Ganesh Housing | 23.6 | 23.5 | 19.4 |
| Thermax | 84.0 | 82.7 | 90.7 |
| Tube Investments | 68.1 | 66.2 | 58.2 |
| Symphony | 36.1 | 39.5 | loss |
| Texmaco Rail | 34.4 | 34.3 | 31.5 |
| Avantel | 190.8 | 190.7 | 167.0 |
| Suprajit | 38.6 | 38.7 | 36.1 |
| ISGEC | 38.6 | 36.4 | 34.1 |
| S H Kelkar | 32.2 | 32.6 | 29.9 |

DLF's quarter with a tax of −1 counts as 0 here and as 25 by hand. Tube Investments and ISGEC have outside owners, whose part the plain count takes at each quarter's own
measure. Symphony's December quarter is counted from our file here and from its filing by hand.

**Found beside it, mended:** Symphony's chart showed a loss of ₹4.74 a share for January to March 2026, where its business earned ₹4.25. Its filed quarters came to a loss together (a
one-off of ₹209 crore), and then a quarter of everything was given to outside owners that the company does not have (`price_to_profit.of_one_share`).

**Not checked:** days before 1 January 2027, and whether a tax between 35 and 60 is better counted as it was or with 25 for the other income; that would change growth and the charts on
every page and is no part of this.
