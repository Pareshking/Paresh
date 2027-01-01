# The 750's list follows NSE's notices (S330, 1 January 2027)

**The fault.** NSE changes its Nifty Total Market file between the afternoon before a change takes effect and about 04:00 IST on the day. Our run on a
signal night (about 22:35 IST) falls inside that. If the file changed after it, Actions named the trades of the old list and the record made those of the new one.

## How it works

- **The ledger.** `scripts/total_market_notices.py` reads each NSE Indices notice into `data/reference/nse/total_market_notices.json`: who leaves, who joins,
  the effective day, the PDF's address and SHA-256. It runs each morning (08:15 IST, `nse_reference_sync.yml`) and each evening before the lists are used (`daily_sync.yml`).
- **The list of a night** is NSE's file with every due notice applied. A notice the file already carries changes nothing, so the hour NSE changes it does not matter.
- **Due** means: takes effect by the next session. From a month's signal to its end: by the session after the next 1st, because the book is ranked on our list of the 1st.
  The Nifty 1000 had the same gap and has the same rule now.
- **The Total Market is the Nifty 500 plus the Microcap 250.** A notice's table for it must equal the net of its tables for those two; where only the parts
  have tables, the change is taken from them; a stock that only moves between them has not moved. The parts' own files are recorded as NSE serves them. The sum
  rule compares all of them with the due notices applied.

| When | What happens |
|---|---|
| A notice is missing | NSE's file decides, as before. A change no notice names is listed each morning for 14 days |
| A notice cannot be read, has no day, or its tables disagree | Not used ("hold"); a warning each morning; NSE's file decides |
| The file contradicts a notice | The notice stands. From its eighth day a warning each night. Once NSE's two sites have carried the notice, the file rules again after seven days |
| A later notice moves the same name before the first takes effect | The later one counts |
| The company has another code | Looked up in NSE's list of ticker changes, both ways; a code nobody knows is a warning |
| A demerger's placeholder (DUMMY...) | No stock. When NSE lists the company, its file decides; with no history it is not ranked |
| A list breaks the sum rule all the same | Held back, as before (S295) |

## The signal night of 28 January 2027

1. **08:15.** The notices are read. Anything not used is a warning, with the day to read it.
2. **About 22:30.** They are read again, then NSE's lists are downloaded.
3. The due notices are applied: those effective by **2 February** (fill 29 January, the book's list of 1 February).
4. The lists are checked against NSE's sizes and sums, recorded, and the 750 is ranked. Actions shows the trades of that list.
5. **29 January and 1 February.** NSE changes its file, or has done so. Our list stays the same. If a change comes that no notice had named by the 28th, the
   night warns: "recorded on ..., after the signal of 28 Jan 2027". What to do then: [`MEMBERSHIP_FROM_NOTICES.md`](../MEMBERSHIP_FROM_NOTICES.md), "After a signal".

## What was checked

| Check | Result |
|---|---|
| 134 notices, 1 Sep 2025 to 31 Dec 2026 | 24 change the Total Market; none held back |
| The record from 1 Oct 2026 (NSE's files as we saw them) | agrees with all 6 notices in it |
| Rehearsal (`rehearse_january.py late-list`), made-up notice: DIVISLAB out, RAYMOND in, from 29 Jan | File changed before or after our run: 3 sells, 3 buys, the same in plan and record. Without the notice, file changed after our run: one sell and one buy missing from the plan |
| The same from 2 Feb | With the notice the same 3 and 3 both ways. Without it they differ when NSE changes the file by the evening of the 1st |
| The reviews of 30 Mar and 30 Sep 2026, any of the six part files old or new (64 mixes each) | none held; without the notices 62 and 63 |
| Today, with the ledger in place, on the base branch and on this one | every committed file under `data/`, the four rankings, the January books of the 750, 1000 and Ultra Nano: the same |
| NSE's two sites, 1 Jan 2027 | carry all 6 notices; the 750 agrees |

## What was not checked, and what stays open

- **A notice issued after the signal night's run** with effect by 2 February cannot be known that night. It is only warned of. In the 16 months to December
  2026, 6 had a change in those days; the notice was out at least a day before the signal each time. To close it, the record would have to rank on the signal
  night's own list instead of the 1st's. That changes a rule of the record: the user's decision.
- The record before 1 October 2026 was itself built from these notices, so it is no second source for them.
- The two workflows have not run with the new steps. The app's pages were not opened; the rehearsal calls the same functions.
- If the 750's list is held back on a signal night, the book is ranked on the last good list, as before.
- A new way for NSE to write a notice is caught only if it names the Total Market in words.

## The data file

`data/reference/nse/total_market_notices.json` is written by `nse_reference_sync.yml` and `daily_sync.yml` from their first run after the merge. Its first version is
[`S330_total_market_notices.json`](S330_total_market_notices.json) (63 notices, 6 of them for the 750). Nobody has to put it in place; until the first run the 750 follows
NSE's file, as today.
