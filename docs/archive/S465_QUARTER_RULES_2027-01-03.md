# Quarterly results from XBRL to clean rows: one rule book (for S465, earnings momentum by SUE)

Written 3 January 2027 from the owner's two filing projects (the owner, that day: "Standalone, Consolidated, other income and so on, reading XBRL, their
units etc, ask Financials repo as it have many learnings"; "Insider-V2 ... also have data cleaning rules"). Nothing was asked of an exchange.

**Since then:** C3 (a bank's associates) and C4 (a filing in another unit) are mended in Paresh, with their tests (S461).

**Where a rule comes from**
- **F** = Financials repo at commit 3452880. `X201 l.193` means entry X201, line 193 of its `docs/references.md`.
- **I** = Insider-V2 repo at 2c68933. Lines are of `docs/DISCLO.md`. **P** = Paresh, checkout `mend_bt` at b2e7e628.

**How sure**
- **[code]** I read it in the code. **[doc]** the repository's document says it; I did not see the code or the proof.
- **[here]** I measured it for this report on 10,167 real NSE filings already on disk: 1,456 companies, quarters March 2025 to September 2026, all in the newer form. Nothing measured here covers the older form.

**Words**
- *Group* = consolidated. *Own* = standalone. *Owners' profit* = the group's profit less the minority's part.
- *Newer form* = SEBI's integrated filing, quarters from 31 March 2025 (tags `in-capmkt`). *Older form* = quarters of 2018 to December 2024 (tags `in-bse-fin`). *Old page* = the HTML results of 2005 to about 2018.

**Four facts that shape the SUE study**
1. Eight year-on-year changes need **12 quarters** of EPS on one basis (13 if the quarter itself is left out of the spread). The newer form holds 7. So the older form, and for anything before about 2018 the old pages, must be read too.
2. No results XBRL carries the year-ago figures (rule 15). The year-ago EPS is a separate filing and needs the same checks.
3. The mistake that hurts most is a mixed pair: group against own, before against after a split, first filed against restated. Each makes a large false surprise with no error in any single file.
4. Quarterly **group** accounts may begin only in June 2019. ITC's list has group quarters from June 2019 on, and one before (March 2016) [here]. From general knowledge, not checked: SEBI made them compulsory from April 2019. A group score with eight changes then starts about March 2022; earlier scores need own accounts throughout.

## A. Rules

### A1. Which accounts

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 1 | A company files twice a quarter, own and group; the two are different profits | Group where the company files group accounts; own where it files only own. Read the basis from the file (`NatureOfReportStandaloneConsolidated`), not from the file name | File's basis = the list's basis | 0 of 10,167 disagree [here] | F X6 l.25 [code]; I D50 l.1228 [doc] |
| 2 | The group series has holes, the own series does not | Choose **one basis for the whole EPS series**. Group lacks a needed quarter and own has all: use own for all | Count the quarters on each basis in the window before choosing | 59 of 1,456 companies have quarters on both in Paresh's file, March 2025 to September 2026 [here] | F `fundamentals.py` l.1161-1280 `resolve_scope` [code] |
| 3 | The quarter is group, the year-ago quarter is own (first subsidiary bought, or the last one sold) | Never pair them. Both on own, or no score | basis(q) = basis(q-4), for all quarters in the window | Differs in 39 of 1,322 (Sep), 31 of 1,287 (Jun), 29 of 1,254 (Mar) [here] | F invariant on scope [code]; P `result_parts.py` l.111-131 [code] |
| 4 | The accounting rules change under one name (insurers from IRDAI to Ind AS 117; small companies from the SME template to Ind AS) | The series breaks there. No change across it | Template (namespace) of q = template of q-4 | Go Digit, Star Health: half year less first quarter is meaningless. Here Star Health and Niva Bupa, June 2025 | F X90 l.113 [code] |

### A2. Units

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 5 | The file says "Lakhs" or "Crores", so one multiplies | In XBRL **the amounts are always full rupees**. "Level of rounding" says only how the company rounded. Divide by 10,000,000 for crore; never multiply by the level | Amounts are multiples of the level (1e5, 1e6, 1e7) | Lakhs 4,841, Crores 3,095, Millions 2,231 [here] | F X4 l.23 [code]; I `units.ts` [code] |
| 6 | The `decimals` attribute looks like the unit | Ignore it: it differs inside one file | none needed | | F X5 l.24 [code] |
| 7 | "Actual" or "Rupees" as the level | Plain rupees | as 5 | 23 of 1,502 annual files | F X150 [doc] |
| 8 | The company typed its usual numbers under the wrong level: **every amount is 10, 100 or 100,000 times off, and all sums inside the file still hold**, EPS included (paid-up capital slips too) | Only facts outside the file can show it. Compare (a) paid-up capital with neighbour quarters, (b) paid-up ÷ face with the shares of the shareholding pattern, (c) EPS × those shares with the profit | The same factor k (10, 100, 1,000, 1e5) in two of the three, and none reads 1. Tolerance: (a) 2%, (b) 2%, (c) 10% | 4 of 9,294 [here]: IMPAL Jun 2026 sales 2.34 for 234 crore, METROBRAND Sep 2025 6.51 for 651, NAVNETEDUL Mar 2026 4.30 for 430, MARKSANS Mar 2025 70.8 for 708 | F X201 l.193, `level_slip.py` [code] |
| 9 | A jump of ×12 to ×37 is real (a holding company's dividend quarter) | A jump is a reason to look, never a reason to divide. Factor against the median of the four nearest quarters, then rule 8 | ratio within 5% of 10/100/1,000/1e5 and rule 8 agrees | Real: BAJAJHLDNG Sep 2025. Error: COROMANDEL Mar 2026 ÷100, three times | I C34 l.2573, C45 l.2584, C65 l.2604 [doc] |
| 10 | Amounts **and** EPS in the wrong unit | EPS over 1,000 × face value: set the file aside | EPS ÷ face > 1,000 | GICL Sep 2025: EPS 61,000 for 0.61 (×1e5) | F X333 l.228, `igaap_corp.py` l.160 [code] |
| 11 | Numbers written as "1.83025364E+15" | Read exponents exactly | parse, no text match | 3 files | I C16 l.2555 [doc] |
| 12 | Old pages (2005 to about 2018) are in **lakh of rupees**, EPS in rupees; "-" and "-999.00" mean missing | Read the unit line of the page ("Amount(Rs. in lakhs)"); multiply amounts only | Net profit ÷ (paid-up ÷ face) = EPS within 5% after scaling | ITC Dec 2005, 2010, 2014 pages read: EPS 1.43, 1.81, 3.30 [here] | three pages read [here]; neither repo reads them |

### A3. Names of the lines

The names are the same in the older and the newer form (I `results.ts` [code]). **Choose the table by the file's template, not by the company's sector.**

| Family | Sales | Other income | One-offs (+ raises profit) | Before tax | Profit of the period | Owners' profit | EPS basic |
|---|---|---|---|---|---|---|---|
| Industrial and NBFC (Ind AS) | `RevenueFromOperations` | `OtherIncome` | `ExceptionalItemsBeforeTax` | `ProfitBeforeTax` (before one-offs: `ProfitBeforeExceptionalItemsAndTax`) | `ProfitLossForPeriod` | `ProfitOrLossAttributableToOwnersOfParent` | `BasicEarningsLossPerShareFromContinuingAndDiscontinuedOperations`; also `…FromContinuingOperations` |
| Bank | `InterestEarned` | `OtherIncome` | `ExceptionalItems`, `ExtraordinaryItems` | `ProfitLossFromOrdinaryActivitiesBeforeTax` | `ProfitLossForThePeriod` (**before** associates and minority) | `ProfitLossAfterTaxesMinorityInterestAndShareOfProfitLossOfAssociates` | `BasicEarningsPerShareAfterExtraordinaryItems` |
| Life insurer | `NetPremiumIncome` (all: `Income`) | `ShareholdersAccountOtherIncome` | none | `ProfitLossBeforeTax` | `ProfitLossAfterTaxAndExtraordinaryItems` | same | `BasicAndDilutedEPSAfterExtraordinaryItemsNetOfTaxExpenseForThePeriodNotToBeAnnualized` |
| General insurer | `PremiumEarned` (also `OperatingIncome`) | `ShareholdersAccountOtherIncome` | none | `ProfitOrLossBeforeTax` | `ProfitLossAfterTax` | same | as life insurer |
| Insurer on Ind AS 117 | `InsuranceRevenue` | | | `ProfitLossBeforeTax` | `ProfitLossForPeriod` | as industrial | as industrial |
| SME and older rules (not Ind AS) | `RevenueFromOperations` | `OtherIncome` | `ExceptionalItems`, `ExtraordinaryItems` | `ProfitBeforeTax` | `ProfitLossForPeriodBeforeMinorityInterest` | **`ProfitLossForThePeriod`** (after minority) | as bank |

Diluted EPS: the same names with `Diluted`. Associates: `ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod`, bank `ShareOfProfitLossOfAssociates`. Discontinued: `ProfitLossFromDiscontinuedOperationsAfterTax`. Sources: F parsers `indas_corp`, `igaap_bank`, `irdai_insurance`, `igaap_corp` [code]; X58 l.81, X62-X64 l.85-87, X331 l.226.

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 13 | `ProfitLossForThePeriod` means "before minority" in the bank form and "after minority" in the SME form | Map per template. Short names of the old rules are allowed only in those templates, or when all sums hold | The sums of rule 20 | Main Board companies on the SME template: 13 filings (Aarti, KIMS, MRPL, L&T …), 12 filed again; L&T March 2025 never | F X89 l.111, X330 l.225; I `results.ts` `isOldGaap` [code] |
| 14 | An NBFC leaves `RevenueFromOperations` out | Sum its parts (interest, fees, dividends, rent, gains on fair value) | sum = `Income` - `OtherIncome`, within rounding | 717 of 10,167 are NBFC files [here] | F X55 [doc]; I `results.ts` l.79 [code] |

### A4. The period

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 15 | One looks for last year's figures in the same file | They are not there. `PY_I` holds only last year's opening cash | | 0 of 74,571 files have them | I C55 l.2594 [doc]; F X2 l.21 [code]; agrees [here] |
| 16 | The file has the quarter and the year so far side by side | Take the column of **80 to 100 days that ends on the quarter's date** (usually `OneD`; `FourD` = year so far) | length of the column | No such column in 243 files, 2.4% (half year only 151) [here] | P `result_parts.py` l.56 [code] |
| 17 | The year-so-far column has the quarter's dates on it | A `FourD` with a quarter's dates is the year so far unless it equals the quarter | Compare with the earlier quarters' sum | 20,437 of the older files. Newer form: year column a copy of the quarter in 7 (TECHM, AJAXENGG, KWIL, AYE, CONFIPET Dec 2025; EMUDHRA Sep 2025) | I C29 l.2568 [doc]; F X173 l.191 [doc], [here] |
| 18 | The fourth quarter seems to need "year less nine months" | In the newer form the March file nearly always has its own three-month column: use it. Subtract only as a last way out, mark it, and only when year and nine months are on one basis | Subtracted = filed within max(rounding, 0.5%) | Present in about 2,850 of 2,950 March filings [here] | F X80 l.103, `fundamentals.py` l.561 [code]; I forbids subtraction: D169-D170 l.1347 |
| 19 | The quarters do not add up to the year so far | A difference means a restatement or a wrong column. Keep the quarters, mark the year | \|Σ quarters - year so far\| ≤ max(rounding, 0.5%) | Off in 114 of 5,004 (2.3%), over 20% in 40 [here]. F: 64 of 132 breaks were restatements, 5 errors | F X80, X202 l.194 [code] |
| 20 | A figure of another period, or a typing error, sits in the right column | Check the sums: income - costs = before one-offs; + one-offs = before tax; - tax (+ regulatory) = continuing; + discontinued + associates = profit; owners + minority = profit | each within half a rounding unit × number of terms; owners 3 units | **The sums can hold and still be wrong**: Muthoot Finance own, Sep 2026, carried last year's tax, profit 3,186 for 2,977 crore. Only its EPS (74.14, right) showed it. So rule 32 is always run too | F X9 l.28, X42 l.65, X94 l.117, `money.py` [code] |
| 21 | Wrong dates in the file (day and month swapped, last year's dates left in) | The list's quarter decides. Use the file's first column when it ends on that date, then rule 19 | declared end = column end = list's quarter | HDFCLIFE and ICICI Prudential Life Dec 2025 (10 January for 1 October); SIEMENS Mar 2025 and Dec 2025 | F X104 l.127; I C64 l.2603 [doc] |
| 22 | The file's content is another quarter altogether | No line ends on the quarter: no row. Look for an earlier version of the same quarter | count of profit lines ending on the quarter ≥ 1 | 5 [here]: SIEMENS Dec 2025, MMTC and AARTIDRUGS Jun 2025, CGPOWER and VENKEYS Mar 2025 | I C60 l.2599 [doc]; P `latest()` l.74 [code] |
| 23 | Half-year dates on a real quarter | Rename it to a quarter only if earlier filed quarters + it = the year so far | within ₹1 lakh | COFORGE Mar 2025 (3,410 crore) | I C62 l.2601 [doc] |
| 24 | The company changed its financial year (15 months; "fifth quarter") | A quarter is still three calendar months: compare by calendar. Use no year-so-far check there; a first period over 12 months is never added to anything | year-so-far column starts 1 April (or the company's own start) | SIEMENS, Oct 2024 to Mar 2026 | F X82 l.105, X87 l.112, X337 l.249 [doc] |
| 25 | A context is used but never defined in the file | Take the quarter; treat the year as missing | every `contextRef` exists | 2,812 March 2022 files | I C4 l.2543 [doc] |

### A5. The owners' profit

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 26 | The owners' line says 0, or is left out, while there is a profit | 0 with a profit is "not filed". No minority: owners = the profit. Otherwise EPS × outside shares decides | owners + minority = profit | Of 8,161 group filings: 0 in 15.5%, left out in 13.5% [here]. NESTLEIND, APLAPOLLO Sep 2026 | I log 394 l.3208; F X48 l.71 [code] |
| 27 | The owners' line holds the total comprehensive income or the other comprehensive income | Same test; take the candidate that the EPS supports | candidate ÷ shares = EPS within 0.5% | = total comprehensive 156 (1.9%), = other 28 [here]. DELHIVERY Sep 2026, ADANIPORTS Mar 2026 | F X56 l.79, X84 l.107, X214 l.262 [code] |
| 28 | Owners and minority swapped, minority sign turned, minority = the whole profit | Same test; if nothing fits, leave owners empty and mark | as 26 | GLENMARK Mar 2026, ZYDUSLIFE Mar 2025; sign turned 9 [here] | F X85 l.108, X91 l.114, X95 l.118, X86 l.109 [code] |
| 29 | A bank's `ProfitLossForThePeriod` leaves the associates out | Owners = profit + associates - minority. For a group take that line | the sum, within rounding | Kotak Sep 2026: 5,634 and 5,645 crore | F X58 l.81 [code]; checked [here] |

### A6. Profit per share

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 30 | EPS of a quarter looks annual, or needs dividing | It is **not annualised**. Never multiply by 4 | EPS × shares = owners' profit | | F X53 l.76 [code]; old pages say "not annualised" [here] |
| 31 | EPS is 0 although there is a profit | 0 is "not filed". Use owners' profit ÷ shares, mark as computed | EPS = 0 and profit ≥ ₹10 lakh | 23 of 9,919 [here]: BDL Sep 2025 0 → 5.89, BAJAJHFL Mar 2026 0 → 0.80, EXIDEIND Dec 2025 | F `quarterly.py` l.265 [code] |
| 32 | EPS typed wrong: double, half, sign lost, the year's figure in the quarter | Typed EPS is accepted only when owners' profit ÷ shares agrees. Shares from outside the file | same sign, and gap ≤ 5% or ≤ ₹0.50 (F). For SUE I suggest ≤ 5% or ≤ ₹0.05 | Sign against the profit in 35 of 9,684: SWIGGY Jun 2025 +5.04 on a loss of 1,197 crore, TATACHEM Dec 2025. Double: 3MINDIA Sep 2025, MANAPPURAM Mar 2026 [here] | F X53 l.76 [code] |
| 33 | Shares = paid-up capital ÷ face value, but these two lines are often wrong | Do not rest on them alone; take the shares from the shareholding pattern or the exchange | paid-up ÷ face = outside shares within 2% | Odd face value in 160 rows, 108 companies (KOTAKBANK 994.79, TITAN 0, RATNAVEER 6,567.97); paid-up ×1e5 in FIVESTAR, KAYNES, AVANTEL [here] | F X61 l.84, X188 l.257 [code] |
| 34 | A split or bonus halves the EPS | Bring all quarters to one share count: old EPS ÷ factor. The **filing date**, not the quarter's end, decides whether EPS is already on new shares; some filings still use the old count | EPS × outside shares before / after the event: which gives the profit? | Filed EPS ÷ today's EPS is 2 in 102, 5 in 53, 10 in 32 of 8,263 [here]. BLSE Sep 2026 already new; its refiled Mar 2025 still old | F X187 l.256, X211 l.259 [doc] |
| 35 | Rights issue: old EPS is not comparable, by a few per cent | Same way, with the bonus part of the rights (ex-rights value ÷ close before) | factor ≤ 1; issue at or above the market price: 1 | | F `docs/references.md` l.240-241 [doc] |
| 36 | Total EPS includes a sold business or a large one-time gain | Keep both EPS lines. For SUE use the continuing EPS where filed on both sides, or mark | continuing + discontinued = total | Discontinued not nought in 322 of 9,907, over 10% of profit in 107; one-offs over 10% in 1,145 [here]. TMPV Sep 2025: -17.5 continuing, 206.70 total | F X53 l.76 [code] |

### A7. Versions, hour, identity

| No | The trap | The rule | How to test | How often; example | Stands in |
|---|---|---|---|---|---|
| 37 | The company files the quarter again; the list and the page show the last | Keep **all** versions. The study uses, at each date, the newest version visible at that date | key = company, basis, quarter, hour sent | 693 of 9,474 quarters have two versions; EPS changed in 49, profit in 24 (half within 12 days). RATNAVEER Jun 2026 10.36 → 2.61; 3MINDIA 339.70 → 169.85; INDIQUBE -238.83 → -1.13 [here] | I C41 l.2580, D48 l.1226 [doc]; F `architecture.md` §6.3 [doc] |
| 38 | A corrected row in NSE's list has no broadcast time | Use `creation_Date` there; visible = the later of the two | hour never empty | On exactly the corrected rows | F X83 l.106; I C5 l.2544; P `collect_result_files.py` l.56 [code] |
| 39 | The time in the file's name | Never use it: a 12-hour clock without AM or PM | name time = broadcast, or 12 hours off | 7,552 of 7,646 | F X83 l.106 [doc] |
| 40 | The data file is hours or days later than the news | Hour known = **first announcement of the result**. After the close counts for the next session | told ≤ file's hour | Median 2 hours later; over a day in 727, over 30 days in 358 of 9,429 [here] | P `data/results_told.csv`, F107 [code] |
| 41 | The same bytes under several rows | One file can be several rows; count it once | hash of the file | Star Health, 5 rows | F X83 [doc] |
| 42 | The file names another company | Order: company whose list linked the file, its ISIN, last the symbol inside | symbol of list = symbol in file, else ISIN | COFORGE Dec 2025 says NUCLEUS; Gillette Jun 2025 gives P&G's ISIN. So neither ISIN nor symbol alone | I C61 l.2600; F X81, X88, X101 [doc] |
| 43 | Renamed companies lose their past | One permanent number per company with its old symbols and dates | quarters before and after the change join without a hole | 79 quarters of 9 companies (LTI, ADANITRANS, MOTHERSUMI) | I C59 l.2598 [doc] |
| 44 | Merger or demerger: the later filings restate, the earlier are never refiled as XBRL | No pair across the scheme's date: no score for the four quarters after it, and the broken changes stay out of the spread. Continuing EPS on both sides may stand in, marked | rule 19 fails or discontinued ≠ 0, and a scheme in the last 5 quarters | Tata Motors Sep 2025; GABRIEL, COHANCE, GUJENERGY changed later [here] | F X106 l.129, X108 [code] |
| 45 | A missing quarter is filled in | A hole stays a hole: no score, no interpolation, no subtraction without a mark | 12 quarters in a row by calendar | | I D170 l.1348; F `fundamentals.py` `ttm` [code] |
| 46 | Waiting for audited figures | Reviewed ("unaudited") quarters are the news. Keep the word, do not filter on it | | March files are often "audited" for the year only | F X46 l.69 [doc] |

### A8. The container

| No | The trap | The rule | Example | Stands in |
|---|---|---|---|---|
| 47 | BSE's results file is a web page with tags in it (inline XBRL); `scale`, `sign="-"` and Indian commas change the number | value = shown number × 10^scale, with the sign. "true/false" is the text shown, not the format's name. A "<" inside notes breaks the page | Same facts as NSE's XML where both were read; scale 7. NBFC files at BSE are plain XML | F X265 l.171, X280, X283, X285, X313, `ixbrl.py` [code] |
| 48 | Empty or cut files with answer "200" | Size > 0 and the last tag closed; ask again later | SOFTTECH Sep 2026: 0 bytes | F X322 [doc] |
| 49 | No XBRL, PDF only | Not a number until two separate readings agree and rule 20 holds. Otherwise missing | 333 of F's open findings need the PDF | F X107, `open_findings.md` [doc] |
| 50 | Companies that file at BSE alone are not in NSE's list | Ask BSE, or name them as not covered | Abbott, MCX, Bayer, Hawkins, Goodyear | F X166 l.159 [doc] |

## B. The order of the checks

| Step | Check | If it fails |
|---|---|---|
| 1 | File whole, not a copy of one already read (41, 48) | **Drop the file**, use the version before |
| 2 | Company (42, 43) | **Drop the row** until ISIN or the list settles it |
| 3 | Template known; right one for the company (13, 4) | Use the refiling on the right template; none: **drop the row** |
| 4 | Basis (1) | **Drop the row** if the file does not say |
| 5 | Quarter column present and dated right (16, 21, 22, 23) | Half year only: use the other basis if it has the quarter; else **drop the row**. Wrong quarter: version before, else **drop** |
| 6 | Unit (8, 10), against shares from outside | Two witnesses for one factor: correct and **mark**. One witness: **drop the row** |
| 7 | Sums of the profit statement (20) | EPS and owners' profit agree: **keep but mark**. They do not: **drop the row** |
| 8 | Owners' profit (26-29) | Settled by EPS × shares: keep. Not settled: owners empty, **keep but mark**; typed EPS only if step 9 holds another way |
| 9 | EPS against owners' profit ÷ shares (31-33) | Computed value in place of the typed one, **mark**. Neither sure: **drop the row** |
| 10 | Quarters against the year so far (19) | **Keep but mark** "restated"; factor of 2 or more: look by hand |
| 11 | Version and hour (37-40) | No hour: the announcement's; none of both: **drop the row** for a dated study |
| 12 | The pair q and q-4, then the whole window: basis, template, share count, structure (2-4, 34-36, 44, 45) | Group has holes and own is whole: **take own for the whole window**. Else **no score** |

Three notes on the score itself (my suggestions, in neither repository):
- A spread near nought makes any change a giant. Ask for a floor (for example 1% of the price or ₹0.05) and fix it before the run.
- Count how many companies lose their score at each step, by size and year. A step that removes mostly small or failing companies bends the result.
- Look by hand at the 50 largest scores up and down before any test. Most unit, split and sign faults end up there.

**Which version for the year-ago EPS?** The one visible on the day of the new result. That is a fair "what people knew", and it is what the files allow.

## C. What Paresh's readers do otherwise today

Read in the checkout `mend_bt` at b2e7e628 and run on the stored files. That checkout moved on while I worked; line numbers are of that commit.

### Real

**C1. Only the last version of a quarter is kept.** `scripts/collect_result_files.py` l.60 (`drop_duplicates … keep="last"`) and `src/loaders/result_parts.py` l.74-88 (`latest`).
- For the pages this is right. For SUE it is wrong: 693 quarters have an earlier version, the EPS changed in 49.
- The stored hour `filed` is the correction's hour. PRAJIND March 2026 shows 13 July 2026.
- Needed: collect every version for the study, apart from the page's file.

**C2. No usable first-filed EPS is at hand.** `LINES` in `result_parts.py` l.30-36 has no EPS line, so `data/reference/nse_result_parts.csv` has none. The page's EPS comes from Screener, brought to today's shares and restated.
- Same basis, 8,263 quarters: filed and Screener's EPS are within 3% in 87.7%; most others are splits and bonuses.
- Profit differs by over 1% (and 1.25 crore) in 190 of 9,092.
- No wrong figure on a page follows. But SUE from Screener's EPS uses numbers nobody had that day. The EPS lines are in the raw lines file kept in R2.

**C3. A bank's profit leaves out its associates.** `result_parts.py` l.35 takes `ProfitLossForThePeriod`; `src/newlook/lib/profits.py` l.155 puts it in place of our quarter's profit.
- Kotak Mahindra Bank, September 2026: page growth 26.72%, with associates 26.34%. Profit 5,634 against 5,645 crore, the company's own group figure.
- Axis 0.07 low, Federal 0.08 high, ICICI 0.01 low. All other lenders: 0.00. Small, but a wrong figure.
- Fix: for the bank form, profit = `ProfitLossForThePeriod` + `ShareOfProfitLossOfAssociates`.

**C4. The newest filing is shown with no unit check.** `src/newlook/figures/stock.py` l.805-822 (`newest_filed`, used at l.955) gives profit and sales straight from the filing when our quarters do not have that quarter yet. `agree` (l.111) never sees it.
- I ran that function as if our quarters ended in March 2026: IMPAL answers "sales 2.34 after 196.69 crore"; the truth is 234. Likewise NAVNETEDUL March 2026: 4.30 after 433.78.
- **No page is wrong today**: only BFUTILITIE has such a filing, and it is sound. The window is open each season between a filing and Screener's update, and again a year later through the year-ago figure.
- Fix: hide the line, or ask for a second source, when sales are under 1/5 or over 5 times the year-ago or last quarter.

**C5. Group or own is chosen for each quarter by itself.** `collect_result_files.py` l.60, `result_parts.py` l.88.
- The pages guard it (`agree` l.124-126; `newest_filed` says it in words). A SUE series built from the same file would pair group with own in 29 to 39 companies a quarter.

### Looked at, no fault found

| Point | Finding |
|---|---|
| Owners' line 0 or wrong | `price_to_profit.py` l.227 `owners_part` settles it by EPS × shares |
| Unit slips in counted quarters | `agree` refuses all four; our quarter stands |
| Half-year-only files | `days` and `quarters_alone` handle them (subtraction, but only when it then equals our quarter) |
| Hour of the result | First announcement: better than both other repositories |
| COFORGE filed as NUCLEUS | Right: the list's symbol is used |
| L&T March 2025, wrong template | Refused: 5,497 against our 6,156. In that template the same name is the owners' profit, not the group's (rule 13) |
| SME template's own name for a closed business is not mapped | 33 files, no harm seen |
| Insurers | None of their lines is read (79 files): their pages rest on Screener. SUE needs the names in A3 |

**A lead, not proven:** LLOYDSENT December 2025, EPS on the page -0.06, filed 0.29, profit 37.9 crore. No PDF was looked at.

## D. Open points, and where the two contradict each other

**Open in Financials** (`docs/open_findings.md`, [doc]): 770 findings. 333 wait for a results PDF, 142 for an annual PDF, 130 for the next annual report. 197 year-so-far figures do not equal their quarters. 47 owners' splits unexplained. L&T March 2025 is in no readable quarterly file.

**Open in Insider-V2** ([doc]): owners' profit of GLENMARK, SAIL, MEDANTA, MAZDOCK, AIIL for September 2026 (G16 l.443); insurers and MCX before March 2025 (G19 l.446); SIEMENS and CGPOWER March 2025.

| Subject | Financials | Insider-V2 | What I would take |
|---|---|---|---|
| A quarter by subtraction | Allowed inside one year | Never (D169, D170) | Filed column first. Subtract only marked, and not for a first SUE |
| Proof that a jump is real | Inside the file nothing proves it; shares from outside needed (X201) | Profit ÷ (paid-up ÷ face) = EPS within 2% clears it (C65) | Financials. IMPAL June 2026 passes Insider's test and is 100 times off: 21.7 lakh ÷ (12.48 lakh ÷ 10) = 17.39 = its EPS |
| Tolerance of the sums | From the file's rounding | Fixed ₹1 lakh | From the rounding: a file in crores cannot hold to a lakh |
| Banks | Group | Own | Group for SUE, as for the others; own if the group series is short |
| Which version | The newest visible on the day | The newest | The newest visible on the day |
| EPS of 0.00 | "Not seen" (X53) | | It exists: 23 rows [here] |
| Owners' line 0 | "1 of 54" (X48) | 69 companies (log 394) | Common: 15.5% of group filings [here] |
| Insurers before 2025 | Older list with `index=insurance` (A7) | "Not available" | Try Financials' address first; I did not |
| NSE's list from GitHub's machines | Answers (A19) | Refused 7 of 7 (C54) | Test before planning |
| BSE | Results answer from GitHub with full browser headers (A16-A18) | Another BSE address refused, 403 (l.1377) | No real conflict: two addresses, two sets of headers |

## E. How far back, where, how fast

All [doc] except where marked. I asked no exchange.

**NSE, newer form**: quarters from 31 March 2025.
- List: `https://www.nseindia.com/api/integrated-filing-results?index=equities&symbol=X&page=2`. 20 rows a page; page until `totalCount`; from/to dates are ignored (F A7 l.463). Paresh asks the same address with `period_ended=all`, `type` and `size=5000`: seven requests give the whole market [code].
- Write `M&M` as `M%26M`. NSE is moving to `nseindia.in`; the archive gives the same bytes on both (F A13 l.464, A19 l.475).

**NSE, older form**: XBRL from 2018 to December 2024.
- List: `https://www.nseindia.com/api/corporates-financial-results?index=equities&period=Quarterly&symbol=X`; `index=insurance` for insurers.
- Insider-V2 saw INFY's list reach 2005, XBRL from about September 2018 (log 319 l.3135). It loaded files from April 2021 only. Financials reads nothing before March 2025 by decision.
- ITC's list, already on disk: 107 rows, June 2005 to December 2024. 50 link an XML file, the first for the quarter to **March 2018** (sent 8 June 2018), earlier than Insider's "about September 2018"; 56 have only an old page, 1 neither [here]. I did not open the 2018 files.
- **Trap:** old rows can carry the hour of later paperwork (ITC January to March 2016 says 4 October 2016), and the 2005 rows have none. Take the hour from the announcements where they reach.

**Old pages**: `archives/financial_results/financial_res_<SYMBOL>_<number>.html`, 2005 to about 2018, in lakhs. Neither repository has a reader for them. Three ITC pages read here show three layouts.

**BSE**: how far back was **not established** by either. Financials has files of March 2025 to September 2026 only.
- List: `https://api.bseindia.com/BseIndiaAPI/api/Corp_FinanceResult_ng_new/w?SCRIP_CD=<code>&FlagDur=6&HFQ=&ISUBGROUP_CODE=&segment=C`, also `FlagDur=7` (F X247 l.169).
- Files: `XBRLFILES/IFIndasDuplicateUploadDocument/…_IFIndAs.html` (inline) and `XBRLFILES/IFNBFCDuplicateUploadDocument/…_IFNBFC.xml` (plain).
- It asks for `Origin` and `Referer` of bseindia.com and a current Chrome's headers.

| Host | Pace that was accepted | Source |
|---|---|---|
| NSE archive (files) | 12 a second, tested to 16. Insider: 8 side by side, 4,152 files, none refused | F X354 l.239; I D124 l.1302 |
| NSE list | 2 a second, 3 in flight: 900 of 900. Insider, from Cloudflare: 300-400 a minute, about 0.3% refused | F X354; I |
| BSE | one every 2 to 3 seconds: 40 of 40 | F X354 |
| Paresh today | one file every 1.5 seconds, stops at the third refusal | P `collect_result_files.py` l.35 [code] |

## What was not checked
- No PDF was opened. "Wrong" above means: against the file's other lines, its other version, or Screener's figure.
- The older form was not measured here; its counts are Insider-V2's.
- Not read in Financials: `architecture.md` in full, the ratio catalogue, tag registry, `staging_clean.py`, `corp_actions.py`, hand corrections under `ops/live`. Not read as code in Insider-V2: `load.ts`, `basis.ts`.
- Screener's figures are not an independent witness: it reads the same filings. They show difference, not truth.
