# S422: the speed of a first opening with nothing prepared (2 January 2027)

What this is about: a page's figures are made at night and read by the morning's visitors. After a change of the code, or for a page the
night has not made, the first visitor waits while they are made. Measured on a test machine in a process with nothing kept, before and after.
The live site is the deciding measure (S393), with the switch on "owner".

| Page | First thing to read | Whole page |
|---|---|---|
| Screener | 18.4 s → 6.8 s | 58.9 s → 18.3 s |
| Guide | 11.7 s → 5.0 s | 40.1 s → 13.3 s |
| A share's page | 43 s → 12 s | 43 s → 16.5 s |

- **How:** what was read once in the making of a page is given to the next who asks (`src/core/once.py`); places of past days come from plain
  arrays; a share's page shows its first part before its three sentences on all shares' past.
- **No figure changed.** All twelve pages came out byte for byte the same, twice: on the helper's tree and again after joining (92bccaa6
  against 078fdf13), with 280 shares' pages the first time and seven the second. Memory: the same within 60 MB.
- **A reader's own test with a look at the list every day** held the five spans of every evening since 1999 at once. They are now read 500
  evenings at a time. Table: the most the process held, and the seconds, in one run of each on the test machine.

| Test | Most held before | After |
|---|---|---|
| A look every day, five more rules | 1,677 MB | 1,245 MB |
| A look every day, four rules on size, trading and sectors | 1,661 MB | 1,381 MB |
| A look every second day, the calmest first | 1,104 MB | 886 MB |
| Sold the day a rule breaks, the money at once in the next share | 1,212 MB | 1,184 MB |
| A stop, its money at once in the next share | 1,061 MB | 1,056 MB |

The live rules alone: 926 MB before, 923 after. On the test server 1,700 MB here had stood for 2.3 GB in the site's process, beside what its pages
keep. All six tests gave the same result to the last figure.

**Every choice of the own test run once** (2 January, 03:25 IST, from December 2019 on, the real engine): 145 listed ones and 35 of a reader's own
numbers run. One cannot, "The next day's open": no file of opening prices reaches the site. The page says so at the choice and before the
run; the file is S425. Choices that changed nothing were followed up: after-tax rates (only the after-tax line moves), costs before 2010, "more in the calm
ones" (said on the page: at 20 shares of 5% each there is no room), and "no gain after six months" (six holdings since 2019, each sold at that review for
another rule; 46 reviews since 1999, and there the line differs).

- Left, none built: a first part of a share's page with the Total Market's places alone (it would say for some seconds that the other two lists
  are not here yet); making the other pages' shared figures after a restart before anyone asks.
