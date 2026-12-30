# The finished pages: known faults mended before their round of checks (30 December 2026)

The user approved these pages in content and look. **You change only what stands here.** No new part, nothing taken away, no other wording "while you are there": write what else you see into your notes. Paths from `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your pages: `work/fin_<page>/` (copies of the last build with their sources; never touch the originals `work/s365_*`, `work/s369_actions`, `work/stock_page`). Read `work/fin_<page>/notes.md` first: how it is built and checked. If a script names its old folder by path, point it to yours.

## 1. The index (S372; the user, 20 to 28 November and 30 December: "total market showing nifty 500 is wrong")
| Figure | Index beside it |
|---|---|
| "The market" on every page, and a single share against it | **Nifty Total Market** |
| A result of the list from the 750 (Total Market) | Nifty Total Market |
| A result of the list of a thousand | the Nifty Total Market until NSE's own Nifty 1000 has a history (from January 2027), and it says so in few words |
| A result of the smaller companies | Nifty Microcap 250, "the nearest there is: these companies are smaller still" |
| Anything before 14 October 2021, and one picture that needs those years | Nifty 500, named, with the reason once: "the Nifty Total Market began in October 2021" |
| The recorded months of 2026 | the list's own index first; the figure as recorded against the Nifty 500 stays, in the table |
| A row or picture that is about the Nifty 500 itself (a list of indices, "large, mid, small") | stays |

Data: `data/indices/total_market_daily.csv` (from 14 October 2021), `all_nse_indices_history.parquet`. **Every sentence whose figure depends on the index is counted again**, not only renamed: months ahead, lead, falls, "since", usual ranges, "how many beat the market". Where the finding turns round or grows weak, the sentence says what is now true, and you name it in your notes with old and new. A range that needs at least five years and has only five: say "since October 2021". The breadth of the 750 already is the Nifty Total Market's. Approved facts: `work/{market,pf,ac,ix,stock}*statistician*/approved.json` and the theme; the limits printed there ("never" lines) stay.

## 2. Words with two meanings (S377)
- "The 50 largest", "the 100 largest" for an index: say "Nifty 50", "Nifty 100" (12 of the 50 are not among the 50 largest by value). Where it is really counted by value: "the 50 largest by value".
- **"Stuck"** means: one price all day at the lower limit; who wants to sell finds no buyer. If the share only closed at its limit: "closed at its limit". Our count since April 2016 on the 1,155 shares: after a day at one price 32 of 100 were free the next day; if it still moved during the day, 68.

## 3. Names (S374; the user: "TMPV is Car")
"Tata Motors (cars)" is TMPV and carries the old code's history; "Tata Motors (trucks)" is TMCV. In every table, list, search and reading line.

## 4. One 200-day average (S373)
The record's own (`src/engine/exit_watch.py`, `with_exit_average`, in `/home/user/Paresh`, read only): an average that starts with a share's first price before the file's first day is not the same average. **Counting shares above it: from 160 closes on, four fifths of the span (`src/engine/breadth.py`, `ma_warmup`, S259); corrected 14:40 IST, this brief first said 200.** Test: ITC, Ather, Sai Life read the same on every page (Ather 50.3% above it by the record, not 52.3).

## 5. The date
All pages stand on the closes of 24 December 2026, as before. Do not bring in newer days.

## Checks before you hand back, for each page
The page's own checks on the final build (figures, spoilt figures, touch, folds, days); jump 0: `cd ../jump && node jump_page.js /ABS/page.html 320,390,1280`; press 0: `node ../anchor/press.js 390 /ABS/page.html`; drift against the theme: `node ../drift/one.js FILE`. Look with your own eyes at every place you changed, computer 1280 and phone 390, in all lists and days: no line longer than before, nothing cut. Pictures of the changed places in `shots/`. `grep` that no "Nifty 500" is left except where the table above allows it: list each one left with its reason.

Write `s371/final/<page>_mended.md`, at most 5 KB: a table (where, before, after, how counted), what turned round, what stays with the Nifty 500 and why, what you saw and left alone. One browser at a time, commands under a minute each. No git, no web, nothing under `/home/user/Paresh` is changed. No price website or data vendor by name. **Finish by 16:45 IST (11:15 UTC)**; if you cannot, hand back the pages that are whole and say which are not. Reply in at most ten lines.
