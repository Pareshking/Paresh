# Step 23: what kind of owner each company has (S400)

State of 1 January 2027, 11:10 IST: the rule, the loader, the words and the nightly step stand; **332 of about 1,900 companies are filled** (the 260 largest
or so, and 65 that file at BSE only). The rest says "the main owners" as before. NSE's files (run 53076537566) had not come.

## Weak points first

1. **Filled for 332 companies.** `build` has to run on all filings when they are on R2. Without it the nightly step fills 60 a night, about a month.
2. **"Founders" is known for 49 companies only**, each by a sentence of its own report (`../S359_COMPANIES/known_owners.md`). All others led by people say "the family that
   controls it" or "the persons who control it". A rule that read it from the company's name was built and taken out: a name does not prove who founded. Of the 100 largest,
   these still have no sentence in their reports of 2025-26: Mahindra, Divi's, Eicher, Grasim, Hindalco, IndiGo, Motherson, Laurus Labs, Varun Beverages, Marico (Vedanta Aluminium's was not read).
3. Two owners side by side are named (rule O18), a family only as "a family". Where the filing shows more than two with people among them, it stays "the main owners" (Manipal Hospitals).
4. A parent or owner abroad has the name it files under, which a reader may not know (BCP Asia II Holdco VII of Aadhar Housing, Two Seas Holdings of Juniper Hotels, Behryanda of
   Cohance). Those read in a report are in `KNOWN`.
5. One group under several names is known by a document only (rule O18c). Cohance (two sister companies of one group), Aegis (one person behind two foreign companies), Ipca and
   Star Health say "its main owner, ..., and others with it": true, and less than could be said.
6. `renew` was tried against a made-up exchange only; the first real night has to be read (`nse_reference_sync`, step "What kind of owner each company has").
7. The filings also give pledged shares; the page still says "We have no data on pledged shares". An idea for a row of its own.

## Counts (332 companies, as the page says them)

A family 126, a parent company 77, the Government 44, a main owner with less than half 28, several persons 24, owners side by side 10, no promoter 10, one person 6, nobody with a large part 3, a fund 1, unknown 2. Of the people's companies 49 are their founders' by a document.
Left unknown: Manipal Hospitals, Camlin Fine Sciences.

## The companies checked against a document

Annual report 2025-26, page of the file at BSE, unless another is named. Percentages are the report's.

| Company | The page says | The document |
|---|---|---|
| State Bank of India | the Government of India | p. 178: "President of India 55.03" |
| NTPC | the Government of India | p. 85: "President of India 4,95,53,46,251 51.10" |
| Hindustan Petroleum | the Government of India, through ONGC | p. 280: "Oil and Natural Gas Corporation Limited ('ONGC' or 'the Holding Company') holding 54.90%" |
| Tamil Nadu Newsprint | the Government of Tamil Nadu | p. 260: "Governor of Tamil Nadu on behalf of Govt., of TamilNadu ... 35.32%" |
| Gujarat Mineral Development | the Government of Gujarat | p. 81: "The Government of Gujarat, the Promoter, holds 74.00%" |
| Hindustan Unilever | its parent company, Unilever | p. 155: "Unilever PLC, UK, the Holding Company" |
| ABB India | its parent company, ABB Asea Brown Boveri | report 2025, p. 246: "ABB Asea Brown Boveri Limited - the holding company ... 75.00%" |
| Abbott India | its parent company, Abbott Capital India | p. 101: "Abbott Capital India Limited, UK Holding 50.45%" |
| Bayer CropScience | its parent company, Bayer | p. 27, 43: "Bayer AG, the ultimate Holding Company" |
| Sagility | its parent company, Sagility B.V. | p. 70: "Sagility BV (Promoter and Holding company of Sagility Limited)" |
| TCS | its parent company, Tata Sons | p. 110: "Tata Sons Private Limited is a holding company" |
| UltraTech | its parent company, Grasim Industries | p. 171: "Grasim Industries Limited Holding 56.11" |
| Hindustan Zinc | its parent company, Vedanta | p. 401: "Vedanta Limited is holding 60.71% in HZL" |
| Dixon | the founding family | p. 61 the founder, p. 348 the family's trusts |
| Muthoot Finance | the founding family | p. 4: "Our founder, the late Shri M. George Muthoot"; p. 266: "Promoter Muthoot Family" |
| Reliance | the founding family | p. 41 "Founder Chairman"; p. 110 the holding companies (Srichakra Commercials LLP 10.93) |
| Ambuja Cements | the family that controls it | p. 250: Holderind is held by "an entity of Adani family" |
| Poonawalla Fincorp | the family that controls it, not "founding" | p. 38: "Following its acquisition by Rising Sun Holdings"; renamed from Magma Fincorp on 5 August 2021 (NSE's list of name changes) |
| Cupid | the family that controls it, not "founding" | p. 6: incorporated in 1993; 2023: "the strategic investment by Mr. Aditya Kumar Halwasiya and Columbia Petro Chem Pvt. Ltd." |
| Max Healthcare | the family that controls it, not "founding" | report 2020-21, p. 36: "Mr. Abhay Soi is the Promoter"; p. 44: "The merger resulted in Radiant promoters taking control" |
| Titan | the Government of Tamil Nadu and Tata Sons together | p. 7: "the Tata Group and TIDCO came together"; p. 121: TIDCO "the co-promoter" |
| Petronet LNG | four companies together | p. 184: "Promoters' holding", four of 12.50 each |
| Adani Total Gas | the Adani Group and TotalEnergies together | p. 8: "JV with TotalEnergies" |
| Gillette India | its parent company, Procter & Gamble | p. 28: "a subsidiary of The Procter & Gamble Company, USA", 75.00% "Indirect through its subsidiaries" |
| Axis Bank | no one owns a large part of it | the filing of 30 September 2026: LIC 7.86, the largest other holder 6.0 |
| ITC | nobody | p. 193: "Shareholding of Promoters: Nil" |
| HDFC Bank | nobody | p. 67: "does not have an identified promoter" |
| Larsen & Toubro | nobody | p. 535: "The Company's Promoter shareholding is Nil as at 31-3-2026" |

## The 84 with no filing at NSE since October

65 have one at BSE and were read there. 16 are no longer listed (in BSE's list of delisted companies, such as Piramal Enterprises and JB Chemicals). Three are
trusts that own property (Bagmane, Brookfield, Embassy): no table of promoters. FACT is listed at BSE, whose list has no filing of it.

## How it is carried on

`nse_reference_sync` (nightly): one request for the list of filings; a filing is opened only where the promoters' part moved by 0.1 of 100, the company is new, or after a
year; at most 60 a night, ten of them at BSE. Nothing else to do by hand; a new founder or parent needs a line in `KNOWN` with its sentence.

## Looked at in the browser

390 and 1280 px, whole, no error, nothing cut: State Bank of India, Hindustan Unilever, Dixon, TCS, Poonawalla Fincorp, ITC (and Hindustan Petroleum at 1280).

## Tests

The whole folder after the merge with the building branch (1 January, 11:06 IST): 7,631 passed, 3 skipped, and six of `tests/test_nse_prices.py` without their file:
they read the published NSE closes, which `scripts/fetch_nse_closes.py` fetches. On GitHub that runs first, and all six pass there (run 53091311352).
The guard of the new look (`test_s388_newlook_frame`) found that the nightly script leaned on the pages for its names; both now ask `src/core/company_names.py`.

## Not done yet

`build` on all filings, with the largest unknown and the joint holders looked at again; the founders' sentences of the other large companies; the documents for weak point 5.
