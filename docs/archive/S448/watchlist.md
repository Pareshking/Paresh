# Watchlist: what is not `match`

`pj` = static/newlook/pages/watchlist/page.js, `fw` = src/newlook/figures/watchlist.py. The dump shows the page with an empty list: most sentences below were read in the page's script.

| # | The page says | The code does | Verdict | Text / code | Write instead |
|---|---|---|---|---|---|
| 1 | Table of ages: "The site's paper lists: Bought at the close of 31 December 2026, prices of 1 January" | The day on which the lists were last changed (`last_bought`). Only 2 of the 20 of the Total Market list were bought then, the others between 2 March and 1 December | DOES NOT MATCH (Dashboard says "Bought or kept on") | pj:287 / fw:162-173 | "As they stand since the close of 31 December 2026, prices of 1 January" |
| 2 | "On the list of ...: it stays if prices hold. It leaves if it closes below ₹X on a check day; that is N% lower." | ₹X is the higher of the two price lines. A share leaves also when it is past the 90th place, or when it has left the companies the list chooses from, whatever its price | half true: one of three ways out is told as if it were the only one | pj:89 / fw:121-159 (`line`), exit_watch.py `assess` (three rules) | "It leaves if on a check day it closes below ₹X, or stands past 90th place." |
| 3 | "With ten shares picked by chance, 58 of 100 weeks of the last two years were quiet; in 2020 only 30." | Counted on today's 750 shares, also for 2020: those that fell out of the index since are not among them, and some of today's did not exist then | half true | pj:283 / fw:90-118, 347 (`quiet(ranked[... tm.ranking["Symbol"]])`) | "With ten of today's 750 shares picked by chance, ..." |
| 4 | "Why 10%? ... A week 10%"; "only after a move of 10%" | The mark is 10% for a week and grows with the square root of the time (the other numbers of the sentence are worked out: 14, 21, 29, 36, right). The 10 is typed in the page, and a second time in the figures module (`mark=.10`), so the two counts can drift apart | typed by hand, twice | pj:283, 287 / fw:90 | one number for both |
| 5 | "For delivery only ...: 5% a day at most" | The day's own limit stands in data/price_limits.json and is 2% for about 30 of these shares; "at most 5%" is true of all with a limit, and typed | typed by hand | pj:155 / data/price_limits.json (BE and BZ: 165 with 5, 29 with 2, 14 without) | the share's own limit: "2% a day at most" |
| 6 | "the rule buys only shares within 20% of their high and above their 50-day average"; "its 200-day average and not above its 50-day one" | 20 and 90 from the code; 50 and 200 typed | typed by hand | pj:84, 165 / track_record.py:59-67, 167 | from the code |

`match` worth knowing: "from 24 December", "from 1 December 2026 and 1 January 2026": the trading day on or before the same date a week, a month and a year back; "8 times in 10, for a week or a month" is counted on each share's own changes of the two years before (fw:66-88); "the market" is the Nifty Total Market; "how many did better in the year" is counted on the members of a year ago.

Counted again from the closes: 57.7 of 100 weeks without a move of 10% among ten shares (page 58), 29.9 in 2020 (page 30).

Read: 38 sentences on the screen and about 95 templates. Not match: 6 rows (about 9 sentences). Not checked: the two sentences about the iPhone, how the page reads a pasted list.
