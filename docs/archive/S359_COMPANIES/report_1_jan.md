# S359: money, loans and owners on the stock page. Report of 1 January 2027, 00:40 IST

In the building branch since 1 January, 01:30 IST. Nothing written to R2 or data/ by it.

## Weak points first

1. **Loans have the rent in them.** The page's "Borrowings" are loans and lease liabilities together. PVR Inox: 6,779 Cr, of which 6,020 are leases.
   The page says "Loans, with leases" and cannot part them.
2. **Three things the approved drawing shows are not on the company page:** money in the bank, cash of the half year to September, the number of shares.
   The page says "we do not have it"; the owners stand "of 100 shares", not in crore shares. With S389's share counts in `Inputs.counts` the crore shares
   and "as many shares, but a smaller part" come by themselves (tested on made-up counts only).
3. **"Founders" is the wrong word** for a parent company or the State (ABB, Siemens, HDFC Life). The page's word was approved, so it stays: your decision.
4. **Interest is what was charged, not what was paid.** Vodafone Idea: its interest of three years was 71,804 Cr and 49,527 came in, so much of it was not paid; the page does not say so.
5. **Whole crores.** Fine from about 8 Cr of quarterly profit (S364 below); the site's rule of no per cent under 20 Cr stays.
6. **Read badly by the rules:** IndiGo (rents its planes, so its loans and interest are mostly rent), Siemens (18-month year and a part that left: one period only),
   Vedanta and Tata Motors PV (a part left: own older years dropped, cash of three years still has it), Sigma Advanced (sold machines; year changed),
   ABB (two years of cash, a one-off gain), PVR Inox (counts of 30 September and 1 October side by side).
7. **Not asked at all of brokers, exchanges, depositories and payment companies** (Angel One, BSE): customers' money. My rule, by the exchange's industry names; confirm.
8. **Not checked:** loans of 30 September, foreign and fund holdings, investments, "earned on each 100" (the source's own count), 37 of the 42 companies' accounts.
9. **The pages' copy goes into the public repository** as the quarters' does: about 3 MB for 1,290 companies. The full history goes to R2 only. Confirm.

## What is built

- Reader (`src/loaders/screener_company.py`): five tables, one row a date. Banks, companies alone, 18-month years, years of the company alone inside a group's page,
  no owners for a new listing. An unknown row is left out and counted. 42 companies: no unknown row, no missing table, 992 rows.
- Store: a figure that changed keeps its first reading with the day it was replaced; each row has the day it was read.
- Job (`scripts/screener_companies.py`, five steps at the end of `screener_earnings.yml`): the tables of the week's pages, and from 9 January every company once.
  It stops at the first refusal and stays stopped until a person starts the workflow with "go_on"; it goes on where it stopped; it stops too when the page has another form.
- Page: money, year by year, loans, what lenders took, earned on each 100, owners, and answers 4 and 5. Nothing added or removed in its looks.
- Older years (up to twelve) in the profit picture, from the company's own yearly table.

## The five comparisons (annual report 2025-26, filed with BSE; page numbers in docs/archive/S359_COMPANIES/checks.md)

| Company | Loans: page / filed | Cash from operations | Founders |
|---|---|---|---|
| Sai Life | 288 / 288.5 (95 without leases) | 509 / 509.1 | 34.61 / 34.61 |
| Ratnaveer | 335 / 335.0 | -48 / -48.4 | 42.74 / 42.74 in the filing; the report's own note adds up to 44.17 |
| Kotak Bank | 95,394 / 95,393.5 | 41,727 / 41,726.5 | 25.87 / 25.87 |
| ITC | 2,399 / 2,399.1 | 18,464 / 18,464.3 | none / "Nil" |
| PVR Inox | 6,779 / 6,779.1 | 2,160 / 2,160.3 | 27.53 / 27.53 |

Founders of all 42 against NSE's filings: 335 company-quarters, none over 0.02 apart.

## S364, exact crores

BSE's API has each filed quarter in Rs million with two decimals, with other income and tax (address in checks.md). Growth without other income, whole crores against filed:
Ratnaveer 39.5 / 38.5%, Spectrum 154.7 / 155.4, Shree Ji -21.3 / -21.0, Cupid 104.3 / 101.8, Hma Agro 24.2 / 24.5. No reader of it is built: about 1,250 requests a quarter.
Open: Sigma Advanced, September 2025: profit 4 on our page, 0.56 filed.

## The rules

docs/archive/S359_COMPANIES/rules.md: 41 rules in five tables, each with an example company, for a second reader. The ones to read first: M4 to M8 (the answer),
M9 (what became of the rest), L2 and L3 (other income left out), O3 (a smaller part is not called a sale).

## The full read

About 1,290 companies, 1 to 1.1 pages each, 1.5 s pause and about 1 s of answer: 55 to 60 minutes on 9 January, 100 at the most, the Nifty Total Market first. Tonight: 40 pages in 169 s,
never faster than one in three seconds, no refusal. It needs nothing but the job's own keys. The chart of a company appears after its row is in the repository's copy and the site has taken it.

## What the merge must watch

1. **When:** after the read of 5 January and before Saturday 9 January, 09:53 IST. It is a data job.
2. **Conflicts with build9** (S393): two in `src/newlook/figures/stock.py`: the import line, and FILES; keep both sides. `company.FILE` must stay in FILES, or the night job does not see new tables.
   None with build10 as of 00:20 IST.
3. `docs/DATA_DICTIONARY.md` has its two rows already ("not yet written"), so the first commit of the job does not turn the checks red.
4. The weekly job now commits twice (earnings first, tables after); the test that allowed one commit step was changed for this workflow only.
5. TODO S359, S364, CHANGELOG and HANDOVER are not touched. The leases and Ratnaveer findings need an F-number in DATA_FINDINGS (not given here: build10 may add some).
6. The Data page's list (`src/core/datasets.py`) does not name the new store: a wish, because today's pages may not change.
7. Screenshots: kept outside the repository (eight companies, 390 and 1280, day and night).

## Tests

Whole suite as CI runs it (two processes, 1 January 00:43 IST): 7,132 pass, 3 fail, all three by files of the reading branch I merged, not mine:
`company_pages_once.yml` and `screener_pages_keep.py` are not in the publisher's list (`test_s264_c12_015`), the same workflow sets APP_PACK_OFF (`test_s264_x00_014`),
and `newlook_browsers.yml` names the new look (`test_s388_newlook_frame`). Ruff passes.
