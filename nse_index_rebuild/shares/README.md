# Share counts and market caps since 1998 (S335)

A market cap on a day is that day's **actual** close times the shares in issue that day. The adjusted
price history is not used and not changed: it is divided by later splits.

| File | What it is |
|---|---|
| `counts.csv` | One row per change: ticker (today's), `from`, `shares`, `not_before` (the last day the old count was still seen), `source` |
| `dated_changes.csv` | The day a count changed, where only the year was known: company announcements to BSE, annual reports. `drop` takes out the year-end row it replaces, or a wrong figure |
| `company_documents.csv` | Counts read by eye from SEBI offer documents and annual reports, each with its link where there is one |
| `old_tickers.csv` | 68 old tickers `src/loaders/nse_identity.py` does not link to today's, read by `readings.py`: look a company up under `today` |
| `promoters.csv` | The promoters' share of each company, by filing at NSE, from December 2015: a row when it changed |
| `market_cap.py` | `shares_on` and `market_caps`: the count on a day, empty where it is not known |
| `fetch.py`, `readings.py`, `build.py` | Download, read, build. `build.py` states each source and rule |

`counts.csv` says where each count was read (`source`; the names are in `build.SOURCES`). NSE's own files and
company filings come first, then SEBI documents, then two yearly tables, then annual reports.

## Checks (26 December 2026)

**Against NSE's stated total.** NSE's yearly reviews give the value of the whole market at each month end. The
sum of ours is below it in all 63 months compared (April 2001 to March 2004, April 2006 to June 2008), as it must
be while companies outside the index are missing: about 83% of it in 2001 and 2002, 97% to 98%
in 2003 and 2004, 89% to 94% in 2006 and 2007 and 96% in 2008 (highest month: 99.9%, March 2004).

**One source against another, the second left out of the count.**

| Yearly table against | Companies | Within 1% | This count or the next within 1% |
|---|---|---|---|
| Company filings, June 2015 | 1,040 | 95.4% | 97.5% |
| Company filings, December 2011 | 459 | 89.8% | 98.0% |
| NSE's index file, 5 January 2010 | 398 | 82.7% | 93.7% |
| NSE's yearly reviews, 1998 to 2004 | 108 readings | 75.0% | 90.7% |

**SEBI's yearly tables of open offers** (`sebi.gov.in/statistics/open-offers/apr1997.html` to `apr2009.html`) give the
shares offered and their share of the capital, so the whole count. Of 112 offers for companies we already held, 74% were
within 1% of our count; the rest were mostly an old count of ours, or an offer stated on capital still to be issued. We took
the count for companies with none, and where a second offer or a later count agreed or no shares were being issued. Two were
checked outside: Torrent Power AEC (our last price times the count is Rs 1,642 crore, another site shows Rs 1,643 crore)
and Rhone-Poulenc India (a press report calls 1.8 million shares 40%).

**The yearly table of companies since gone** (220 of them, read on 26 December from its archived pages) agrees within
1% with 81% of 716 counts held from other sources; most of the rest changed during the year. It misprints a year at
times and at times shows a part of the capital, so `readings.whole` leaves those years out: Vijaya Bank's ten-fold 2004
had put our total above NSE's.

So before 2010 the count is right and its date is the weak part: a yearly table says in which year a count
changed, not on which day. `market_cap.py` leaves a gap empty when the two counts differ by over a fifth.

**Splits and bonuses.** Share counts confirm every one since 2010 that has two later counts, but four, each explained: DVL (a
bonus of DTIL's, F89), GUJNRECOKE and GATECH (bonus in a second class of share) and BEPL (its table already
carried the new count).

## How much is covered

Members of the Nifty 500 (always 500), how many traded on NSE on the month's last session, and how many of those have a
count (and one not blanked by an undated change of over a fifth):

| Month end | Members | Traded | Count | Sure |
|---|---|---|---|---|
| Dec 1998 | 500 | 487 | 487 | 479 |
| Dec 2000 | 500 | 482 | 482 | 475 |
| Dec 2002 | 500 | 500 | 500 | 498 |
| Dec 2004 | 500 | 500 | 500 | 500 |
| Dec 2006 | 500 | 500 | 500 | 500 |
| Dec 2008 | 500 | 500 | 500 | 500 |

August 1998 to December 2009, measured on 27 December with BSE's days in: of 67,683 company-months with a price, 8 have no proven count and in 116 (0.2%)
a change of over a fifth is not dated (56 and 2,018 before F96; 21 and 1,707 before BSE's listing notices were read; 8 and 383 before
the annual reports were read page by page). Without: Good Value and Amrut 3 each,
20th Century Finance 2; what was tried is in F96. In 9,773 (14%) some change, mostly under 5%, has no day.

From 2010 to December 2026 every member of the Nifty 500 and the Total Market has a count in every month it has a
price (117,825 company-months). In about 1,085 of them (0.9%) the date of a large change is not known and `market_cap.py`
leaves the cap empty; most are state banks that sold shares to the government more than once in a year.

**BSE's old listing notices** (`bseindia.com/markets/MarketInfo/DispNewNoticesCirculars.aspx?page=YYYYMMDD-N`, June 2003 on) give
each new lot of shares: how many, often the allotment day, and the shares' distinctive numbers, whose last one is the running total.
All of June 2003 to 8 January 2010 was read. How a row is made: where the notice gives no allotment day, `from` is the day of the
notice and `not_before` the previous count, so the change stays unsure; numbers of forfeited or bought-back shares stay used and are
taken off; a notice after a split counts in new shares even for a lot allotted before it. A yearly figure is not raised by lots
listed after it: the lot that starts at the yearly figure plus one came later. Some companies close their year in June, September or
December and the yearly table still says March (HCL Technologies, Castex, Ballarpur, Escorts, Jindal Saw). Partly paid shares count
from their last call.

**A count worked out on a split is not a count seen** (27 December). `build.py` had dated the change after a split from the split; the
shares could have come before it (Gammon India: issued November and December 2004, split March 2005), and the split had then been
worked out on the old count. `not_before` is now the last count really read. It made about 770 company-months before 2010 unsure
again, since mostly dated from the notices, and two companies after 2010 (Godrej Properties, SREI Infrastructure; 11 months).
Those are members of the Nifty 500. Over every company held, 138 month-ends after 2010 became unsure, in some 30 companies (Kritika 52).

**A split must not multiply an old count** (27 December). Reliance Power stood at 80,000 shares after its bonus of 2008 (2,396,800,000), JSW
Steel at 56 million after its scheme of 2005 (129 million), GVK Power at 236 million (1,406 million): the split had been worked out on the
last yearly figure, with the issues in between left out. Every split before 2010 whose next count differs by over a fifth was read: 81, of which 19 started
wrong and are fixed. A notice's last distinctive number is a total only after cancelled, forfeited, reserved and part-paid shares are taken off. About 30 days
are worked out from a weighted average, an EPS or a pro-rata dividend; their note says so.

**BSE keeps the annual reports of companies that are gone**, many from 1997 on. `AnnualReport_New/w?scripcode=` at
`api.bseindia.com/BseIndiaAPI/api/` lists each one's files, and `ListofScripData/w?status=Delisted` the codes. BSE answers only
a request with its own page's Origin, Referer and `Sec-Fetch-Site` headers and a current browser version (`scripts/bse_api.py`; the owner's NSE-BSE-Insider-Tracker collector showed
this; "BSE refuses us" was an incomplete header set). They closed most of the last 40 companies without a count, read by eye on
27 December. They also caught two of our own errors: 32,051,460 shares held for Bosch Chassis were its parent's (Bosch Ltd), and
37,311,048 for Lupin Laboratories were the shares paid out in its merger, not its own 31,092,540. Two counts worked out from merger
terms before the reports were found were 14 shares and 1 share off (Burroughs Wellcome, Parke-Davis).

## Not checked, not held

- Shares with differential voting rights and partly paid shares are not added to the ordinary count.
- The yearly tables of companies outside the Nifty 500 before 2010 were checked by the totals only.
- Three annual capitals of the yearly table include shares not yet issued or not fully paid (Deccan Chronicle 2006, Sirpur Paper 2006, Jaiprakash 2006; F96). Others may.
- The changes over a fifth still without a day: 55, nearly all before June 2003, the first month of BSE's notices; the longest GTN Industries 1998-2001, AgrEvo India 2000-01, Whirlpool 1999, IFCI 1999-2000 and Moser Baer 1999-2000.
- Free float is held only as the promoters' share (from December 2015); locked-in shares are not taken out.
