# S359: the company tables against what the companies filed

31 December 2026. Screener.in's page (read 31 December; ITC, Ratnaveer and Sai Life 29 December) against the annual report for 2025-26 as filed with
BSE. PDF page numbers. ₹ crore; the page has whole crores.

| Company | Figure | Page | Filed | Where |
|---|---|---|---|---|
| Sai Life (group) | borrowings, 31 March | 288 | 288.5 = loans 95.1 + leases 193.3 | report p.279 |
| | cash from operations | 509 | 509.1 | p.281 |
| | bought less sold machines | 592 | 592.4 | p.281 |
| | founders, 31 March | 34.61% | 34.61% | p.173 |
| Ratnaveer (alone) | borrowings | 335 | 335.0 | p.99 |
| | cash from operations | -48 | -48.4 | p.101 |
| | bought less sold machines | 107 | 107.0 | p.101 |
| | founders | 42.74% | 42.74% in the exchange filing; the report's note 15.3 adds up to 44.17% | p.120 |
| Kotak Mahindra Bank (group) | borrowings | 95,394 | 95,393.5 | p.62 |
| | cash from operations | 41,727 | 41,726.5 | p.64 |
| | founders | 25.87% | 25.87% | p.366 |
| ITC (group) | borrowings | 2,399 | 2,399.1, leases in it | p.254 |
| | cash from operations | 18,464 | 18,464.3 | p.258 |
| | founders | none | "Shareholding of Promoters: Nil" | p.293 |
| PVR Inox (group) | borrowings | 6,779 | 6,779.1, of which leases 6,020.5 | p.239 |
| | cash from operations | 2,160 | 2,160.3 | p.241 |
| | founders | 27.53% | 26.80 + 0.73 = 27.53% | p.115 |

Founders of all 42 companies against NSE's shareholding filings (the founders' file of the index rebuild): 335 company-quarters, none more than 0.02 apart.

**What was found**

1. The page's "Borrowings" are loans and lease liabilities together. For a company that rents (PVR Inox, IndiGo, Sai Life) most of it is rent to come. The
   stock page therefore writes "Loans, with leases".
2. Ratnaveer's report contradicts itself: one line of note 15.3 has 0.94 million shares as 2.82% and 28.12 million as 41.36%. The exchange filing stands.
3. Not checked: loans of 30 September, foreign and fund holdings, investments, the page's ROCE (its own count), the figures of the other 37.

**Exact crores (S364).** BSE's API has every filed quarter in ₹ million with two decimals, other income and tax included:
`Corp_detailedResult_Transpose_ng/w?Scrip_cd=543978&Qtr=131.00` (the company alone) and `Corp_BSEDnBResults_SEBI_Consolidated_Res_ng/w` (the group; `type1=c`,
`strtype` the quarter, `strscripcd`). 131.00 is July to September 2026, one more for each quarter. It has no cash flow and no balance sheet.
July to September 2026 against a year before, profit without other income:

| Company | From whole crores | From the filing |
|---|---|---|
| Ratnaveer | +39.5% | +38.5% |
| Spectrum | +154.7% | +155.4% |
| Shree Ji | -21.3% | -21.0% |
| Cupid | +104.3% | +101.8% |
| Hma Agro | +24.2% | +24.5% |

~~With a profit of ₹8 Cr and more a quarter the two are within 3 points of each other.~~ (Corrected 1 January on 360 pairs: from ₹30 Cr a year ago; from 8 to 15, half are off by more, `../S387_ONE_PROFIT/filings_1_jan.md`, 2.) Below that no per cent holds: Sigma Advanced had 4 with an other income of 4 in
the page, 0.56 with 3.61 in the filing (that the profit itself differs is not explained yet).
