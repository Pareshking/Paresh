# sim: Sectors, Indices, Market

## Sectors
S437, S438, S439 (commit 6666e45e, tests/test_s437_sectors.py, 14 tests)
- S437, 9 places: the list under its four questions (page.js ASK: strong, most, one, fell), heads inside an open row (1M 3M 6M 1Y; "Lead, 6M"; "1M"; "From 1Y high"; "Deepest fall, 3M").
  Left: "A month ago and now" in an open row holds "a to b" under a head that names both days: they are two days of one thing, not two spans.
- S438, 9 pictures with a reading (c-one, c-prof, c-last, c-lift, c-mon, c-deep, c-forty, c-held, c-share) and the reading of the map.
  c-share as the order words it. Who is counted: read in src/newlook/figures/sectors.py (`moved(px, members of ago[12], ...)`) and counted again from the membership file:
  750 on 1 Jan 2026, 749 with a price, 99 of them left since; healthcare 73, of them 13 left since. 8 below -15% by the exchange's own file too.
- S439, 11 places: "Technology" bold in c-share, c-prof, c-mon, c-one, c-lift; "State-owned banks" first in c-deep and c-held; "Nifty 500" bold in c-deep; two legends by "the colour of the text";
  the frame missing at the start in all nine. Left: c-deep starts at the deepest fall, which the line above it names.
- finds S1, S2, S3, S4 mended with it.
- older tests changed because the order asks for the new sentence: test_s415_second_look_h2 (the year of a sector), test_s422_markets ("a year later" is now "a year after that day").
