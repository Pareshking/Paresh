# S359: what the stock page says of a company's money, loans and owners

Written 31 December 2026 for a second reader: check a rule against its example, on the company's own page and in its accounts. The code:
`src/newlook/lib/company.py` (figures), `src/newlook/lib/stock_words.py` `_money` to `_owners` (words), `tests/test_s359_words.py` (each rule with its
opposite). Examples are of the 1,538 companies read on 1 January 2027.

## 1. What is read, and what is never said

| # | Rule | Example |
|---|---|---|
| R1 | Five tables of the company's page: yearly profit, what it owns and owes, cash, ratios, owners. A row the reader does not know is left out and counted in the run's log, never guessed. | 1,644 pages: no unknown row |
| R2 | The group's accounts where the page has them, else the company's alone. Years on another basis, or before a missing year, do not stand beside the others. | Ratnaveer: alone; Anand Rathi: a year missing |
| R3 | Accounts that ended over 27 months ago say nothing: the page says "We do not have it". | DCW (its group's accounts end in 2015) until its own page is read |
| R4 | No table: "We do not have it". No file at all: "Not here yet". | Embassy (a trust: no owners) |
| R6 | A group that lost its last subsidiary goes on alone: where the group's accounts ended over 15 months before the newest quarter, the page of the company alone is read, and of two pages the one with the later year stands. | 3M India; AU Bank and 20 more wait for the next run |
| R5 | Never said, because the page does not have it: money in the bank, cash of the half year, the number of shares, bad loans of a bank. The first line of the fold says so. | every company |

## 2. Is the money there?

"Came in" is cash from operations. "Into buildings and machines" is that less the page's free cash flow, so what was bought less what was sold. The
accounts call it fixed assets: brands (Tilaknagar's, 3,533 Cr in 2026), software and radio waves (Vodafone Idea) are in it too, and the page cannot part them.

| # | Rule | What it says | Example |
|---|---|---|---|
| M1 | The last three years together; fewer where there are fewer. | "over three years" | ITC; ABB (two) |
| M2 | A last period that is no year of twelve months stands alone; the years before such a period are not added. | "over 18 months" | Siemens |
| M3 | Not asked of a lender, an insurer, a holding company, or a broker, exchange, depository or payment company: other people's money goes through their accounts. | "Not asked of a lender" | Kotak Bank, HDFC Life, Bajaj Holdings, Angel One; Dhanlaxmi Bank, known by its yearly accounts while no quarters are here |
| M4 | The business used up money, or it spent at least twice what came in. | "More goes out than in" | Swiggy, Hma Agro, Ratnaveer |
| M5 | It spent over 1.02 times what came in, under twice. | "It spent more than came in" | Sai Life, Cupid |
| M6 | Else the part it spent, as the nearest plain part; under 7.5% "very little", over 95% "all of it", none "nothing". | "It needs a seventh for itself" | ITC, Laurus Labs, TCS |
| M7 | Interest of a fifth or more of what came in is counted into that part, because what came in is before interest. | "a quarter for itself and its interest" | IndiGo, PVR Inox |
| M8 | With it, more than came in. | "Too little came in for its interest" | Vodafone Idea, The Leela |
| M9 | What it did not spend: compared with what went to (or came from) lenders and owners together. Within 5% of all of it: "The rest went to". More: "All the rest, and … more". Less: both amounts. | "Of the rest, ₹1,736 Cr went to owners and lenders" | ABB; TCS; ITC |
| M10 | It brought money in instead. | "The rest, and ₹… from lenders and new shares, it kept, or put into investments" | Manipal, Sona |
| M11 | It spent more than came in: what lenders and new shares brought, or, if they brought nothing, "came out of what it had". | "Lenders and new shares brought ₹…" | Sai Life; Greaves |
| M12 | Three good years with a last one in which the business used money up: said. | "In the last of these years …" | Ratnaveer, MBAPL |
| M13 | A part left the company inside the years shown. | "The part that left in April 2025 is counted in until then." | Siemens, ITC, Vedanta |
| M14 | The third bar (lenders and new shares) is drawn when it is a tenth of the longest bar or more. | a bar | Swiggy |

## 3. Loans, and what they cost

"Loans" are the page's borrowings, which have the leases in them; the page writes "Loans, with leases". Not said where M3 applies.

| # | Rule | What it says | Example |
|---|---|---|---|
| L1 | Interest, of profit before interest and tax, last four quarters. | "Of each ₹100 it earned …, 19 went to its lenders" | Reliance |
| L2 | Other income over half of what it earned is left out first. The picture's column follows the same rule. | "its business earned …, without other income" | Hma Agro, ABB |
| L3 | L2 and nothing, or less than the interest, is left. | "Without its other income it did not earn its interest" | Vodafone Idea, IndiGo |
| L4 | A loss before interest. | "It did not earn its interest" | Swiggy, Ather |
| L5 | Interest over all it earned. | "Its interest was more than it earned" | TMPV |
| L6 | A year in which it earned nothing has no column in the picture, a dash instead. | "–" | Vodafone Idea 2018 on |
| L7 | Loans of the last half year's end against six months before; under 5% or ₹1.5 Cr is "about as much". | "rose from ₹… to …" | Ratnaveer (fell), Reliance (as much) |
| L8 | No loans and no leases. | "It has no loans" | LMW |
| L9 | A part left between the two days. | "A part of it left the company in between." | Vedanta |
| L10 | Earned on each ₹100 in the business: the page's own ROCE, in whole rupees. New money of a tenth or more of all that is in it: "New money lowers it until it works." | "₹30 in the year to December 2025" | ABB; Manipal |

## 4. Who holds it?

**Decided 1 January 2027, 07:50 IST:** the user chose way B below ("Yes for above"): the founders, the parent company by name, the Government, a fund, each where the exchange's file says so; "the main owners" stays for the rest. Built as S400, rules O10 to O19 under the table.

| # | Rule | What it says | Example |
|---|---|---|---|
| O1 | Those the company files as "promoters". They may be founders, a parent company, a fund or the State: O10 to O19 say which. Where the company's own filing does not, they are "the main owners", a word true of all. From 10 of 100; under that "the owners it names in its filings". | "The main owners hold 53 of 100 shares" | Titan; Zee (4 of 100) |
| O1b | Of a public sector bank it is known, filing or not: the State. | "The Government of India holds …" | Canara Bank |
| O2 | Against the quarter end a year before; under half a share of 100 is "as a year ago". Both parts get a decimal where they would read the same. | "a year ago 51" | Ratnaveer |
| O3 | A smaller part, without the number of shares: not called a sale. | "That alone is no sign of a sale: new shares make their part smaller too." | Gland, Vedanta |
| O4 | With the number of shares (S389): more, as many or fewer shares, and the part. "As many" is within 1%, or within what a hundredth of a per cent can hide of a small part. | "as many shares as a year ago, but a smaller part" | India Cements |
| O4b | All shares grew by 1.3 times or more in a quarter while everybody's part stayed within 1 of 100 (a split or free shares the site has no word of), or by 2.2 times with any parts, or by 1% while the main owners' part is the same to 0.02 (the two files are not of one day): no number of shares is said, only "of 100". | "hold 67 of 100 shares, as a year ago" | Paushak (eight for one); Piramal Finance |
| O5 | No founders: foreign holders and Indian funds stand first. | "No founder controls it." | ITC, HDFC Bank |
| O6 | A change under one share of 100 of the other holders is "much as". | "much as a year ago" | TCS |
| O7 | The Government, from 5 of 100, is named; it is counted with all others. | "The Government holds … of 100" | Vodafone Idea |
| O8 | Listed for less than a year: the first count, or the oldest one by its month. | "This is the first count we have" | Manipal |
| O9 | "All others" is a hundred less the three; never a figure of the page. | the picture's last part | all |

### What kind of owner: the company's own filing (S400)

Every quarter a company files who its "promoters" are, by name, part and kind, and who stands behind a holding company or a trust (its "significant
beneficial owners"). `scripts/build_owner_kinds.py` reads the newest filing by these rules and keeps one line a company
(`data/reference/nse/owner_kinds.csv`); `src/newlook/lib/stock_words.py` `_main` has the words. "All" is the part of all promoters together.

| # | Rule | What it says | Example |
|---|---|---|---|
| O10 | **The Government**: over two thirds of all is filed as the Central or a State Government's; or the filing calls the company a public sector one and no people stand in it. India or the state by the line's own words. | "The Government of India holds", "The Government of Tamil Nadu holds" | NTPC, State Bank of India; Tamil Nadu Newsprint |
| O10b | The same through another company: only where the filing says public sector. Which government is read from that company's own filing, or a document says it (`KNOWN`: four port authorities hold Dredging Corporation). Else the other company is a parent like any (O12). | "The Government of India, through Oil & Natural Gas Corporation, holds" | Hindustan Petroleum; not SBI Cards: "Its parent company, State Bank of India" |
| O11 | **"Founders" and "the founding family" are never read from the filing, nor from the company's name**: neither says who founded anything, and a family may buy a company and give it its name. Said only where a document of the company says it, listed with its sentence in `known_owners.md` and in `KNOWN` (`src/loaders/owner_kinds.py`). Else O13 to O14b. | "The founding family holds" | Muthoot Finance, Dixon; not Poonawalla Fincorp, which was Magma until the family bought it |
| O12 | **A parent company, by its name**: one company (or companies of one name) holds over half of all, and is listed, or nobody of the file's people stands behind it and people hold at most a third of all. "Parent" where it holds 50 of 100 shares of the company or more, companies of its name counted in; with fewer "its main owner". | "Its parent company, Unilever, holds"; "Its main owner, Tata Sons, holds" | Hindustan Unilever; TMPV (43 of 100) |
| O12b | A listed company is named even where a family stands behind it. | "Its parent company, Grasim Industries, and others with it hold" | UltraTech |
| O12c | The name as the exchange writes it, without "Limited", "PLC" or "AG", unless it would then read like the company itself. Of two foreign companies of a group the one that bears the company's name. | "Siemens AG", "Kennametal Inc" | Siemens, Kennametal India |
| O13 | **A family**: people hold over 60 of 100 parts of all (or half, and no other holder a third of theirs), and one name is borne by two thirds of what they hold, or most of it lies in trusts called a family's. A holding company or trust with people behind it is theirs; so is an unlisted company of India filed beside them, or one that bears their name; one abroad only with people of India, or promoters, behind it. Words such as Kumar, Singh or Devi are no family's name. | "The family that controls it holds" | Dixon (trusts), Reliance (holding companies), Poonawalla Fincorp |
| O14 | People of several names, or none that two share. | "The persons who control it hold" | Asian Paints before O11; Silver Touch |
| O14b | One person, and nobody of his name filed with him. | "The person who controls it holds" | Sun TV |
| O15 | Somebody abroad named behind a company abroad heads a parent company; he is not "the family". | "Its parent company, Elantas GmbH" | Elantas Beck India |
| O16 | A trust nobody is named behind. A fund, only from a document (`KNOWN`). | "A trust, …, holds"; "A fund of Blackstone holds" | –; Mphasis |
| O17 | The named one holds under 95 of 100 parts of what all promoters hold: the others are in the sentence, because the count is of all. | "… and others with it hold" | Chennai Petroleum (a company of Iran holds 15) |
| O18 | **Two owners side by side**: together nine tenths of what all promoters hold, each a fifth of it or more: a family and a company, a State and a company, two companies. Companies of one first word are one; a State's own company is the State. Three to five companies, and no people: their number. Three with a family among them, known by a document: each by its name. Not where a company abroad bears the company's own name beside people: it may be theirs. | "The Government of Tamil Nadu and Tata Sons together hold"; "Four companies together hold"; "The Labroo family, AGC and Maruti Suzuki together hold" | Titan, Nitta Gelatin (Kerala), Adani Total Gas; Petronet LNG; Asahi India Glass |
| O18b | **Nobody has a large part**: all promoters together hold under a tenth, and so does each other holder the filing names. A tenth, because the listing rules let a promoter who holds no more stop being one (SEBI, 31A(3)(b)(i)). Where somebody else holds more, O1 as before: "the owners it names in its filings". | "No one owns a large part of it." | Axis Bank (LIC 7.9), Zee (4.3); not Max Financial, of which a Japanese insurer holds 22 |
| O18c | **One group under several names** (a parent's other companies, a family's holding companies): only by a document, in `KNOWN`; the group or family then stands for all promoters. With a "+" in `KNOWN` others stand beside it, who are not its own. | "Its parent company, Procter & Gamble, holds 75"; "Its parent company, The Indian Hotels Company, and others with it hold 63" | Gillette, Nestlé India, Bajaj Auto; Benares Hotels |
| O19 | None of these. | "The main owners hold" | Manipal Hospitals (seven companies, people behind some of them) |

Private people are never named on the page, and their names are not in the file. A count older than 15 months says nothing.

## 5. Its own older years

| # | Rule | Example |
|---|---|---|
| Y1 | Years before those counted from the quarters come from the company's own yearly table, up to twelve; profit a share is set to today's number of shares by the splits and bonuses the site knows. | Reliance |
| Y2 | A year of another length is left out. A company that lost a part has its years from after that day only. | Siemens; Vedanta |
| Y4 | No profit a share of a year with fewer shares than a fiftieth of today's: the business stood in an empty company until its owners got their shares. | SKF India Industrial (121,310 rupees a share in 2025), Vedanta Aluminium |
| Y3 | Profit without other income by the site's one rule (`price_to_profit.without_other_income`). Of whole crores, so a small company's per cent is rough: under ₹20 Cr of profit none is given (S364). | MBAPL |

## 6. The word for the owners: the three ways put to the user (O1)

| | Word | True of | What it needed |
|---|---|---|---|
| A (until S400) | "the main owners" everywhere, "the Government" for the 12 public sector banks | every company with 10 of 100 or more | nothing |
| **B (chosen 1 January 2027)** | "the founders" for people, "its parent company" with its name, "the Government", "a fund", each only where it is known | each | the exchange's shareholding file of each company |
| C | "the promoters", as filed, explained once in the Guide | every company | nothing; a word many beginners do not know |
