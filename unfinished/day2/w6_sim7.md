# Market and Sectors (w6_sim), round of ORDERS7
Base fa7de81f. Commits: 55a2bc6e (S5), b9f0ef63 (M9 M19 M27 M28), dc7f6032 (Market, the rest), a35aec83 (Sectors), c8ca3e5d (Sectors, S19 put right).
READY first state dc7f6032

## Market
- M1, M2, M3, M8, M10, M11, M14, M16, M17, M18, M20, M23, M24, M29, M31: mended, dc7f6032.
- M4: mended, f9298aed ("27 months so far" on a phone too: it stands a line higher, and the drawing below gives the 16 px back).
- M5: partly, dc7f6032 (the row says "the average of its last ten month ends"). The gold row stands: open, taking it away or into the gold fold is for the owner.
- M6: mended, dc7f6032 (the fold is called "Notes to this table").
- M7: answer line mended, dc7f6032. Open: the whole market's 22.2 has no "usual" beside it on this page.
- M9, M19, M27, M28: mended, b9f0ef63.
- M12, M15, M21, M25, M26: the reader found them right, nothing done.
- M13: mended, dc7f6032 (middle share explained in the fold itself).
- M22: open ("0%" to "no further").
- M30: mended, dc7f6032 (the frame is named in the list of marks).
- M32: left, a "less" at the end of a fold belongs to frame.js/theme.js, not mine.
- figures.md 8: mended, dc7f6032.
- pictures.md: unit at the flow picture, range buttons above the breadth picture, 2027 not drawn as a year, scale figures: mended, dc7f6032. Money table in one unit: b9f0ef63.
- pictures.md, open: figures on the upright lines in the middle one of the three small drawings; four equal dashes in the key of "Which sizes led"; signs tables shorter; "Figures" missing under some pictures.
- pictures.md, back button: decided by account A, nothing to change.

## Sectors
- S5: mended, 55a2bc6e.
- S2, S3, S6, S7, S9, S11, S13, S15, S17, S20, S21, figures.md 14: mended, a35aec83.
- S19: mended, a35aec83 and c8ca3e5d. The first of the two left January's squares standing under names for twelve months, so a finger read another month and the table had a value too many; take both commits or neither.
- S1: open (the sentence on the coin toss still stands before the bold one).
- S4, S8, S22, S23: the reader found them right or fit to stay, nothing done.
- S10: open (names at their squares on the map).
- S12: open (key above the drawing of "one company?").
- S14, S16, S18: open ("one eighth of the difference between shares"; one line under the profit picture; full boxes in place of striped ones).
- S13, start day: the page counts from 30 September, Market's 3M from 1 October; Market's reading names its day. Not made one.
- pictures.md, open: words at the map's scale, "-9 points behind", the text between map and list, the young index's line in the opened sector, the chosen share's name as a link.
- pictures.md, "month by month" as a table in place of the squares: left, no picture goes (ORDERS7).

## For all pages (account A)
- Exchange's names for sizes: Market dc7f6032 (src/newlook/figures/market.py gives them out), Sectors had none of the old ones. "as filed" / "without other income" at each price to profit: dc7f6032, a35aec83. One test on each page finds the old names.

## To know
- "Smaller shares did better in N of 17 years": 8 and 9 on my site (before my commits too), 7 and 10 on the site at 8664. The year 2012 is +0.2 points with the newest files and -0.2 with the older ones. Not from these commits; why the files differ was not looked into.
- Older tests that pinned the former words were changed with them: s388 (two), s401, s409_b, s415, s436, s437 (two), s447, s448 (two).
- Checks at c8ca3e5d: every s3/s4 test naming either page 2092 passed, ruff clean. Height at 390 px, closed/open: Market 17672/37806 to 17669/37742, Sectors 10308/55030 to 10301/52078.
- Looked at in pictures: the opened sector and the months at 390 and 1440, the row of choices also at 360. Sideways at c8ca3e5d, every fold open: nothing slides at 360 or 1440 on either page.

## Rows that came after c8ca3e5d, all in f9298aed
- 29: mended. In the opened sector: "+20% for its middle company; of 73 in the 750 a year ago 52 earned more, one cannot be compared". 67 is the count of today. "The middle one of the 70" stands nowhere now.
- 30: the sentence in the opened sector was gone already (a35aec83: "about 53 times (could be 47 to 66)"); what was left of it in the notes at the foot is said anew ("how far that middle one could move by chance, nine times in ten; the fewer companies, the further").
- 31: mended. "The Nifty Pharma, medicine makers only, is up 38% ...". "Medicines" on Sectors stays: there it is one of the parts of Healthcare, beside hospitals.
- 34: mended. Every wait has the year it began: 2000, 2008, 2015, 2018, 2021, 2024. The four since 2012 worked out again from the two index files: same years, 17, 16, 13 and 27 months. 2000 and 2008 stood there before.
- (a) mended. "put in 13.35", as in the table; the months added up give 1,334,919 crore, and 388,549 sold by foreigners.
- (b) mended. A joiner holds the sign to the rupee sign. Every sign outside the drawings looked at on both pages at 360, 390 and 1440, all folds open: none parted. The same look at the page before finds the one that was named, and no other.
- s437_market: one older test now takes the joiner out before it compares; its words and figures are as before.
- Checks: 2095 of 2096 passed in the wide run, the one that failed was that older test; mended and run again with both eye tests (37 passed), no page or figure file changed in between. ruff clean. Height at 390 px, closed/open: Market 17669/37766, Sectors 10301/52347, both under the base.

READY f9298aed
