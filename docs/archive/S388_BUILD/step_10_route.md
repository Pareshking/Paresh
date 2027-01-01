# S391, the route: a new page whose figures stand ready opens without the site's prices (31 December 2026, 22:55 IST)

Merged into the working branch on 31 December 2026, 22:58 IST; off behind the switch.

## Weak points first
1. **The stock page's first reader after a start waits about 3 s longer** when another page was opened before: 15.6 s before, 18.8 s now (once each). Until now any visit also loaded the prices for the next reader; now none does until a page needs them. Its ground lives in memory only, so each restart asks for it again. The mend belongs to the stock page (build6): keep the ground on disk, or load it in the background after the first page.
2. **The page is not on the screen sooner after a restart.** It already came before the prices. Market, three starts each, in turn: 3.4 to 3.7 s before, 3.5 to 3.7 s now. What is won is the server: the run ends sooner, uses less and holds less.
3. **Memory when much is made at once:** two readers' pages made for the first time and an own test together, right after a start: **2,059 MB** (the bench's guard is 1,800 and looks only after a test). Not caused by the route; seen while testing it.
4. **Measured without R2.** Here the store must be downloaded to know its revision; on the live site only its pointer is read (new `screener_cache.revision()`, tested with a stand-in). The live gain should be larger, but nobody has seen it.
5. **Not tried in a browser:** the switch in "owner", with a key. Tests hold it (the route lies behind that gate; the owner's part of Data now comes at once).
6. **The cold-start probe** (`scripts/cold_start_probe.py`) will find fewer stages when it opens a page that stands ready: nothing was loaded.

## What was built
- `src/newlook/route.py` (new), one line in `src/newlook/frame.py` after `look.early()`. **`app.py` is not changed by a byte.**
- **Figures of tonight's data:** router, tab's name, address, Back bridge, start's timings, then the run ends. **Of an earlier evening, none, or a fault on the short way:** as before, the first visitor's run makes them.
- **"Tonight's data"** is stamps only: the store's revision, the files' size and time, the code (`lib/version.py`). A traced full run with kept figures asks no other source, so nothing older is shown than before; the pointer is still read again each hour.
- **A page can say it needs no prices:** `"prices": false` in `page.json`. It then never waits, even when its figures fail.
- Data gives the owner his part at once (`figures/data.py`), else his page would have ended without it.

## Proof
**Switch off:** a trace of every line `app.py` runs and every call it makes, four visits (first, again, `?stock=`, `?look=today`): 14,129 / 14,033 / 28,130 / 14,035 steps, **the same lines in the same order as before**. What differs are 1 to 3 callbacks of the garbage collector, which also differed between two runs without my change. `headless_smoke` passes (off and on).

**Switch on, one reader, each page after its own restart, figures kept on disk** (whole page / run over, seconds; MB). One pass each, so half a second is noise:

| Page | First visit before | now | Second before | now |
|---|---|---|---|---|
| Dashboard | 3.7 / 6.5; 361 | 4.2 / 4.2; 260 | 1.2 / 1.2 | 1.5 / 1.6 |
| Actions | 3.1 / 5.8; 361 | 3.9 / 3.9; 260 | 1.0 / 1.0 | 1.3 / 1.3 |
| Screener | 3.4 / 6.1; 363 | 4.1 / 4.1; 263 | 1.3 / 1.4 | 1.4 / 1.5 |
| Portfolio | 3.3 / 5.8; 361 | 4.0 / 4.0; 259 | 1.3 / 1.3 | 1.4 / 1.4 |
| Market | 3.2 / 5.6; 362 | 3.8 / 3.8; 261 | 1.3 / 1.3 | 1.4 / 1.4 |
| Indices | 3.1 / 5.8; 361 | 3.8 / 3.8; 261 | 1.2 / 1.2 | 1.2 / 1.2 |
| Sectors | 3.1 / 5.6; 361 | 3.4 / 3.5; 262 | 1.2 / 1.2 | 1.2 / 1.3 |
| Watchlist | 3.3 / 6.2; 360 | 3.6 / 3.6; 262 | 1.3 / 1.3 | 1.2 / 1.2 |
| Data | 4.5 / 8.3; 363 | 3.6 / 3.6; 259 | 1.7 / 1.7 | 1.4 / 1.4 |
| Guide | 4.2 / 8.0; 360 | 3.7 / 3.7; 262 | 1.6 / 1.6 | 1.3 / 1.3 |
| Stock page (ground not kept on disk) | 26.9 / 26.9; 590 | 23.7 / 23.7; 598 | 1.9 / 1.9 | 1.4 / 1.4 |

The first rows look slower now; the check in turns (weak point 2) says they are not: 3.5 s before, 3.6 s now, on average.

**Beside two readers who turn a page every 3 s** (Dashboard, Actions, Screener, Guide, four visits each):

| | before | now |
|---|---|---|
| Whole page | 1.1 to 1.8 s | 1.0 to 1.5 s |
| Processor for each page | 455 ms | **255 ms** |
| The server busy | 55% | **33%** |
| Highest memory | 399 MB | **275 MB** |

**Backtest, on a rehearsed merge with `"prices": false`:** the first answer to a reader's own test, right after a start: **0.15 s alone, 0.19 and 0.24 s beside two readers** whose pages were still being made. In the last round the first answer beside two readers took 23 s from the press (27 s from opening the page), or did not come within 90 s. The results themselves then took 44 and 66 s there (8 and 7 s alone): the making of the other pages takes the processor.

**Ways of going about, before and now, 20 of them** (`/home`, `/breadth`, `/track-record`, `?list=`, `?sys=`, `?stock=`, a share that does not exist, `?look=today`, Configuration, an unknown address, menu, Back, reload): the same page and address each time. One thing is better: the page's own name in the browser's tab is no longer written over when the long run ends.

**Tests:** `tests/test_s391_route.py`, 13: each branch, a new evening while a page is open, two readers at once, the owner's part, the store's revision without the store, `app.py`'s own list of pages against the route's, and the whole of `app.py` opening a ready page without its loader. **Whole suite:** 7,018 passed; two failures are the stock page's and were there before (`stock_words.py: nth`, `figures/stock.py:482`), and the six of `test_nse_prices` need a file that is not here.

## For the merge with Backtest
1. `static/newlook/pages/backtest/page.json`: add `"prices": false`. Nothing else; `frame.py` merges without a conflict and the own test's way opens in the short run.
2. Conflicts in the rehearsal, none of them mine: `docs/archive/TODO_NOTES_2026-12.md`, `scripts/check_symbol_changes.py`, `scripts/headless_smoke.py`.
