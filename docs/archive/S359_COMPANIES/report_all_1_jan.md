# S359: all 1,538 companies read. Report of 1 January 2027, 02:20 IST

Branch `s359-companies` with claude/amazing-hopper-kwcpmz merged in. Nothing pushed, nothing on R2, the site not asked again.
(The first report, build_companies.md, holds the five annual reports, S364 and the merge notes.)

## Weak points first

1. **R2 before Saturday.** The first filling is in the repository's copy, not on R2. The weekly run would find no store: it now stops with an error instead of
   taking 1,500 companies off the page, but it does not do its work. Publish the store that `build` makes from the unpacked pages as `fundamentals/screener_companies` before 9 January.
2. **21 companies have accounts that stopped** because their group has no subsidiaries any more and only the group's page was read: ALIVUS, AUBANK, CIGNITITEC, CMPDI, DCW, EIHAHOTELS, FACT,
   GIPCL, GSPL, GTLINFRA, GVT&D, HATSUN, ICICIAMC, JAIBALAJI, JAYNECOIND, JPASSOCIAT, KALAMANDIR, KOVAI, PRAKASH, SANGHIIND, UEL. The old ones say "We do not have it"; nine show the years to March
   2025, with that date. The first Saturday asks for their own page (21 requests). ALIVUS is held today.
3. **254 companies have no quarters in the repository** (5paisa, Amrutanjan, Dhanlaxmi Bank): the page has their years, money and owners, and "No results here". The same kept pages hold their
   quarters: `screener_earnings.py build` on them would fill them at once, but it also changes today's pages. Your decision. **Answered 1 January, 07:50 IST: yes (S399).** All are in January's Ultra Nano list, so the ordinary Saturday job of 2 January reads them by itself (its own choice of pages, tried with that date: 254 of 1,538, 253 of them new); no index has one of them, so no index growth moves. The kept pages are the way back if the site refuses.
4. **"Into buildings and machines" is too narrow for some:** the accounts count brands, software and radio waves too (Tilaknagar: 3,533 Cr for a brand; Vodafone Idea). Approved wording, so not changed.
5. **Lenders the exchange files as "other financial services"** (Fibe, Kissht) are asked about their money as if they traded: "More goes out than in" is their lending. No rule tells them safely.
6. **Not checked against filings:** the figures of the 1,533 companies outside the five, except the main owners' part (below). That our store equals the page is proved; that the page is right is not.
7. Number of shares (S389) and the owners' part come from two files. Where they do not fit, the page says "of 100" (148 of 1,528 with owners).

## 1. Counts

| | Companies |
|---|---|
| Pages read by the parser | 1,644 of 1,538 companies; 106 have two |
| Rows with an unknown name | **none** (a second reader, with an HTML library, listed every name on every page) |
| Cells compared with that second reader | 610,507, all alike |
| No loans / cash flow / yearly results / owners | 1 (TATAMTRDVR, a share class) / 3 (+ IGLSPIRITS, JKSHAH: new) / 1 / 3 (BAGMANE, BIRET, EMBASSY: trusts) |
| Banks and lenders / insurers / holding companies / customers' money (brokers, exchanges, payments) | 102 / 13 / 29 / 33. A bank's page names no money lent; none of the 177 is asked about its money |
| Year not to March | 22: December 19, June 2 (Accelya, Kennametal), September 1 (Siemens Energy) |
| A year of another length somewhere | 75; it is the last one of 3 (Siemens 18 months, IGIL and KWIL 15) |
| Group / company alone | 1,279 / 258; 369 have older years of the company alone before those of the group |
| A year missing in between | 130: the years before it are not shown beside the others |
| Balance sheet: both sides, and each side's parts | 17,562 dates, none off by more than rounding (4) |
| Cash flow: three parts to the net | 15,828 years, none off by more than 3 |
| Profit before tax from its parts | 16,106 years, none off by more than 4 |
| Owners to 100 | 16,410 counts; 4 companies are 0.6 to 1.0 short on the page itself (Sundaram Finance, E2E, Macpower) |
| Four quarters against the "twelve months" column | 1,085, all alike |
| Main owners against NSE's filings | 4,236 counts of 966 companies, 11 apart by more than 0.05 |

## 2. The oddest figures, each looked at on the page

None is a fault of the parser. "Own": the source shows it so, and it follows from the figures beside it.

| Table | Figures | Verdict |
|---|---|---|
| Results | Tax 7,250% (Bosch HCIL), 1,208 (MSPL), -2,156 (Prism Johnson): profit before tax of 0 to 3. Other income 826 on sales of 2 (MMTC), 1,671 on 10 (GOCL), 3,890 on 74 (McNally). Profit 412 after 117 before tax (TSF: its share in others) | own; not used: tax out of 0 to 60 is not counted with |
| Results | Profit a share 1,181,900 (Vedanta Aluminium), -288,200 (Vedanta Iron), 121,310 (SKF Industrial), 58,140 (GSPL Transmission) | own, and useless: **left out by a new rule (Y4)**, in some 75 companies with years before they had their owners |
| Loans, balance | Loans 15 times all it owns (Tata Teleservices), 4 (Alok, MTNL); 3,095 to 98 in a year (McNally), 2,650 to 126 in six months (Grand Oak), 0 to 15,217 (Vedanta Iron) | own: old losses; settlement, merger, demerger |
| Cash | 4,555 in on sales of 840 (Kiri: likely its court award, not looked up), 3,875 out (Meesho), 4,591 from land (Bombay Dyeing), 3,533 spent (Tilaknagar) | own |
| Earned on 100 | 197 (APPL), 164 (Sun Pharma Advanced: a one-off), -279 the year before | own |
| Owners | 0 to 60 (RBL Bank), 0 to 28 (Sammaan), 26 to 0 (EPL), 0 to 92 (Onix) | own: new owners |
| Owners | MSPL 42.34 where the filing says 33.48, POCL 48.90 / 45.14, Avalon 38.35 / 40.35, KRN 70.79 / 69.62 | **the source is wrong or later than the filing**; 11 of 4,236, left as they are |

## 3. Repaired, each with a test

| Fault | Now |
|---|---|
| A group that ended years ago was read as the company's accounts | the page of the company alone is asked for, and of two pages the later one stands |
| 12 lenders without quarters (Dhanlaxmi Bank, PTC India Financial) were asked about money as traders; so was an insurer with old quarters | known by the yearly accounts and the exchange's list |
| "The founders hold more shares": Paushak 8 times, Belding 8, Algoquant 18: splits no file here has | no number of shares, "of 100"; also where all shares changed and the part did not (SMS Pharma, Kingfa) |
| The lenders' picture and its sentence used two rules (Hma Agro) | one rule |
| "0 of 100 shares", 1.34 beside 1.35, "came in in the year", a label over the scale | "none"; one rounding; "over the year"; moved |
| Without a store a weekly run would shrink the page's file | it stops |

The page was made for all 1,538: no error. All 178 kinds of sentences were read once on a real company, and all 40 shares now held.

## 4. Files

`data/reference/screener_companies.csv`: 3.4 MB (0.8 packed), 35,265 rows, made by `screener_companies.py build` from the kept pages, committed. `screener_companies_read.json`: the 21 of above.
Store: 1.3 MB, 35,266 rows. Looked at in light and dark, 390 and 1280: Canara Bank, Ola Electric (loss), JSW Dulux (new owner), Tata Teleservices (debt), MMTC (no loans), Amrutanjan (small): no script error, nothing over the edge.

## 5. Wording for you and the user

"Founders" is now **"the main owners"** in one constant (`OWNERS`): true of people, parents, funds and the State; under 10 of 100 "the owners it names in its filings"; of the 12 public sector banks "the Government".
Which kind an owner is stands in no file here. A: keep it. **B (advised): "the founders", "its parent company", "the Government", each where known; needs the exchange's shareholding file of each company, about 1,500 files once.**
C: "the promoters", explained in the Guide. Rules with examples: docs/archive/S359_COMPANIES/rules.md.

## 6. Tests

Whole suite with two processes, 02:22 IST: 7,321 pass, 5 fail, all in `test_s389_*` (they look for a log line, "could not be read"); the same files alone pass, 32 of 32, so the order of
the tests matters there: S389's helper should look. After it only one line of the profit a share and its test changed. `ruff check` passes.
