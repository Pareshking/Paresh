# Indices and Sectors, sample 2: one map carries each page

**Idea.** Both pages open with one map read the same way: to the right is ahead of the market, higher up is better against itself. On Sectors a square is a sector (points against the middle of all 750; how many of its companies stand above their own average; a wedge from where it stood on 23 November). On Indices a square is one of 104 indices (change since the market's record of September 2024; how new its own record is), the five sizes in blue, the Nifty 500 a line. Below, every section keeps the map's rows in the map's order.

The figures speak against the idea in one place: 104 indices cannot be the rows of anything. There the five sizes and the Nifty 500 are the fixed rows, and the map answers only "is there a better one?".

## Indices
| Question (U: the user's part) | Stands | Picture |
|---|---|---|
| U the five on the day (I1) | first screen | six bars |
| Records since 2024 (I8) | first screen, the map | squares in four bands |
| Find my index (I7, I8, I14) | fold under the map | list, sortable |
| U own past, now and 23 Nov (I2) | Today, open | three rulers a row |
| U dear or cheap (I7) | Price, open | place 0 to 100, three dates |
| U style (I3) | Price, open | three small bars a row |
| Measure against which (I5) | Better, open | bars; columns by year |
| Clever indices (I4), last year's best (I6) | Better, open | bars; columns with diamonds |
| U ten-month average (I10) | Past, open | two lines, the rule dashed |
| How long behind (I11) | Past, open, 6 of 27 | bars, open end = still waiting |
| Name kept (I12), rupees (I13), same thing twice (I14), funds (I9), dividends (I15) | Past, folds | boxes, bars, squares; words |

## Sectors
| Question | Stands | Picture |
|---|---|---|
| Strong or weak; most of its companies (S1, S2) | first screen, the map; list in a fold | squares |
| One company (S3) | Map, open, the 7 sectors where it matters | bar and open square |
| My share or its sector (S4) | Share, open | 750 dots, a line for your share |
| Strong share, weak sector (S13) | Share, fold | table |
| Profits (S9) with back above the record (S12) | Record, open | twin bars |
| Who did the lifting (S6) | Record, open | bars |
| How deep, how long (S7); down 40% (S11) | Past, open; words | two bars a row |
| Does a lead last (S5) | Past, open | 11 boxes a span |
| Held up in falls (S8), pairs (S10), size (S14) | Past, folds | boxes, bars, table |

**Touch.** Each picture has one reading line above it, filled at rest: a square gives name, both axes, companies, largest company; a row gives its figures and dates; the share chips move the line and recount.

**The sixth row.** The Nifty 500 is drawn as the sixth row everywhere, set apart. To put it in place of the Total Market, take one name out of the list `SIX`.

**Left out.** The with-dividends switch (I15 gives yields, not the changed figures). The funds' yearly gap, "35 different things", value bands since 2010: not tested. Media and three other tiny groups are named under the list, not on the map. For indices whose companies changed on 30 September or 2 November the list gives no place and says why.

**Least sure of.**
- The Indices map starts on the market's best day, so most squares stand left of 0; said only by the date.
- On the phone the wedges and 18 names are close; Oil and gas and Household goods are the hardest to match.
- S4: "12 of 100" in the sentence counts a share at exactly -15.0%; the list and this page give 11 (8 of 73). The page avoids the sentence's figure.
- Household goods is this page's name for Consumer Durables, Property for Realty, Cement for Construction Materials: one naming for the site is needed.
- The Nifty 500 reads -0.8% (one year) and -0.9% (since 1 January) in one section; both are right and labelled.
- Not tried: a screen reader, `theme_check.js`.

Check: `node check_figures.js` (both pages, two widths, every fold, table, reading and chip). In `src`: `node build.js`, `node shot.js <page> <width> [open]`, `python join.py`.
