# S359: what the stock page says of a company's money, loans and owners

Written 31 December 2026 for a second reader: check a rule against its example, on the company's own page and in its accounts. The code:
`src/newlook/lib/company.py` (figures), `src/newlook/lib/stock_words.py` `_money` to `_owners` (words), `tests/test_s359_words.py` (each rule with its
opposite). Examples are of the 42 companies read by 31 December; "none yet" means that only a made-up company in the tests has shown it.

## 1. What is read, and what is never said

| # | Rule | Example |
|---|---|---|
| R1 | Five tables of the company's page: yearly profit, what it owns and owes, cash, ratios, owners. A row the reader does not know is left out and counted in the run's log, never guessed. | all 42: no unknown row |
| R2 | The group's accounts where the page has them, else the company's alone. Years on another basis, or before a missing year, do not stand beside the others. | Ratnaveer: alone; Anand Rathi: a year missing |
| R3 | Accounts that ended over 27 months ago say nothing: the page says "We do not have it". | none yet |
| R4 | No table: "We do not have it". No file at all: "Not here yet". | none yet |
| R5 | Never said, because the page does not have it: money in the bank, cash of the half year, the number of shares, bad loans of a bank. The first line of the fold says so. | every company |

## 2. Is the money there?

"Came in" is cash from operations. "Into buildings and machines" is that less the page's free cash flow, so what was bought less what was sold.

| # | Rule | What it says | Example |
|---|---|---|---|
| M1 | The last three years together; fewer where there are fewer. | "over three years" | ITC; ABB (two) |
| M2 | A last period that is no year of twelve months stands alone; the years before such a period are not added. | "over 18 months" | Siemens |
| M3 | Not asked of a lender, an insurer, a holding company, or a broker, exchange, depository or payment company: other people's money goes through their accounts. | "Not asked of a lender" | Kotak Bank, HDFC Life, Bajaj Holdings, Angel One |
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
| L8 | No loans and no leases. | "It has no loans" | none yet |
| L9 | A part left between the two days. | "A part of it left the company in between." | Vedanta |
| L10 | Earned on each ₹100 in the business: the page's own ROCE, in whole rupees. New money of a tenth or more of all that is in it: "New money lowers it until it works." | "₹30 in the year to December 2025" | ABB; Manipal |

## 4. Who holds it?

| # | Rule | What it says | Example |
|---|---|---|---|
| O1 | "Founders" are those the company files as promoters. A parent company or the State is one too: the word is wrong for them (open, see the report). | "The founders hold 75 of 100 shares" | ABB (its parent) |
| O2 | Against the quarter end a year before; under half a share of 100 is "as a year ago". Both parts get a decimal where they would read the same. | "a year ago 51" | Ratnaveer |
| O3 | A smaller part, without the number of shares: not called a sale. | "That alone is no sign of a sale: new shares make their part smaller too." | Gland, Vedanta |
| O4 | With the number of shares (S389): more, as many or fewer shares, and the part. | "as many shares as a year ago, but a smaller part" | in the tests |
| O5 | No founders: foreign holders and Indian funds stand first. | "No founder controls it." | ITC, HDFC Bank |
| O6 | A change under one share of 100 of the other holders is "much as". | "much as a year ago" | TCS |
| O7 | The Government, from 5 of 100, is named; it is counted with all others. | "The Government holds … of 100" | Vodafone Idea |
| O8 | Listed for less than a year: the first count, or the oldest one by its month. | "This is the first count we have" | Manipal |
| O9 | "All others" is a hundred less the three; never a figure of the page. | the picture's last part | all |

## 5. Its own older years

| # | Rule | Example |
|---|---|---|
| Y1 | Years before those counted from the quarters come from the company's own yearly table, up to twelve; profit a share is set to today's number of shares by the splits and bonuses the site knows. | Reliance |
| Y2 | A year of another length is left out. A company that lost a part has its years from after that day only. | Siemens; Vedanta |
| Y3 | Profit without other income by the site's one rule (`price_to_profit.without_other_income`). Of whole crores, so a small company's per cent is rough: under ₹20 Cr of profit none is given (S364). | MBAPL |
