# Watchlist, Data, Guide, step 6: three combined pages (30 December 2026)

You draw the pages that go to the user. Not samples: they answer to touch, by day and by night, at every width. Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/small_pages/` with `watchlist/`, `data/`, `guide/` (write nowhere else). Take parts of the samples as code: `work/four_layout_1/src`, `_2/src`, `_3/src`.

**Configuration is no page any more** (the user, 30 December): its one question, "count the months otherwise", and the three lists' settings are a fold on the Screener, which another designer draws; its rules and limits go to the Backtest. The menu on every page: Dashboard, Actions, Screener, Portfolio, Market, Indices, Sectors, Watchlist, Backtest, Data, Guide.

## Read first
1. `four_step6/table.md`: the four decisions, every row's "Recommended", "New", "Settled for step 6". **It is decided.** `four_step6/mix.md`: which part comes from which sample, and the four things to mend.
2. Figures and words: `four_step4/four_pages_3_statistician_approved.json` and `_verdicts.md` (what may be said, and how), the four `*_one_table.md` beside them, `four_step4/BRIEF.md`. Prices: `data/prices/`. What you count yourself: one script `src/data.py` per page, named in `notes.md`.
3. `work/theme/THEME.md`; theme to copy: `/home/user/Paresh/docs/archive/S354_THEME/src/theme.css` (it has the new `--mktp`), `theme.js`; models: `work/actions_page/`, `work/indices_page/` (`common.js`, `page.css`). Look at `work/theme/dashboard.html`, whole, at 1440 and 390 px, before you start.

## Watchlist: "What have my shares done, and is it unusual?"
All seven example shares on one phone screen against the Nifty 500 (sample 3), largest move first; three spans: since your last visit (never less than a week), a month, a year. The grey band says what a usual move is for that share. Beside it, on the computer, the opened share; the stuck one day by day (sample 1). Keep, Copy, "Paste a list" (adds, never replaces) right under the picture. **One list for the whole site,** with a tick "I hold it": "Actions, the Dashboard and a share's page read this list too." An empty list says "No list here", never "nothing happened".
**The opened row:** price and date, place of 750 (or of 405) now, a week and a month ago, from the high, both averages, the year as a small picture, results and board meetings, and one line about the test: "On its list; stays if prices hold" or "Past one of its three lines: 42% below the high (limit 20%)". For a share on no list only the measures. Once under the list: "This is about our paper list, not about your share."
**New, approved:** "₹100 became ₹58; to be back it must rise 74%" for a fall beyond 10%. "3 of your 7 did better than the Nifty 500", under Year, the stuck share left out. "Is anything due?" with meetings, splits and ex-dates, and how far the calendar reaches.
**States:** `?state=empty`, `?state=typed` (first save: "Copy my list" is offered), `?state=missing` (the test's plan or the calendar could not be read), `?state=old` (an iPhone emptied it).

## Data: "Can I trust the prices today?"
Headline: the prices are in, and the known faults, by number (four). "Check one share" with the sum line by line, the search with the magnifier. How old is each thing (only a late one is marked). Splits and bonuses: 10 in our prices, 1 not checked, 1 coming, **with the names;** "Stylam, 8 January: your app will show about −80%"; the newest ten of the last 45 days as printed and as ours. Folds: steps our own rule took out; 750 of 751; which lists, when last synced. One line for the files: "26 files checked, none later than allowed", or the late one with the page it touches. **For the owner only,** behind a switch that a reader does not see (`?owner`): the 26 files, the copies on the server. Settled words in the table's foot (Suzlon "under our mark of 10%", dividends, Hindware).
**States:** `?state=late`, `?state=unchecked`.

## Guide: "What does this word mean, how does it work?"
The word is searched first; ten questions with small pictures on one phone screen, each opens in place; a "?" of any page lands on the open answer. **Among the ten:** "Are the returns after tax? No." · "Why is the 14th not on the list?" · when a holding is sold: past 90th, more than 20% below its one-year high, or below both its averages, of 200 and 50 days, and why the rule changed. Folds: "The rules in full", "The sum, for those who check it", averages and the high, "Why is my new share not there?", costs, other momentum indices, the chart library's notice.

## Rules
- Blue = the market and its parts; **orange only for "on a list of the site"**, its meaning on the first screen; the reader's own shares in ink; no colour for gain or loss; yellow = something due or stuck; hatched or dashed = worked out afterwards. Nothing told by colour alone.
- Every figure names its period or date. "The test sells", never "sell". No advice, no "strong", "cheap", "healthy". A usual week changes six of the best 20, this week three: both wherever one stands.
- Touch: every picture gives name and all values by finger, pointer and arrow keys; one reading line of fixed height, always filled; "Figures" under every picture. No jump when touched, pressed or a row opens.
- One sentence under a heading: 25 words at most. Phone tabs at the bottom left, ending 140 px before the right edge, four at most. The three pages are one family: same frame, same row, same fold.

## Stay close to the Dashboard
Measured on 30 December: the finished pages kept the frame and lost the Dashboard's colour and its large scenes. So: headline at `--f-h1`; **one scene over the whole width on each page** (Watchlist: the seven shares against the market; Data: a price before and after a split, as it was printed and as we count it, large, light into dark; Guide: how a place is made, from 750 shares to 20). Phone: at most 110 words a screen on average outside folds, the first real picture within the first screen and a half. `node /tmp/claude-0/s/737984279691/scratchpad/drift/one.js /absolute/page.html` prints your figures beside the Dashboard's: coloured part at least 1.0%; put them into `notes.md`.

## Order of work
1. Watchlist at 1440 and 390 px. 2. Data. 3. Guide. 4. States, night, 320, 768, 1024, the checks. Save early and often: a limit can stop you.

## Before you say done
For each page: `theme_check.js` 0 faults · every printed figure against its source, with a spoil test · jump `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280` 0 · presses `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html` 0 · nothing wider than the screen at 320 to 1440 · every link lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice.

## Deliver
Three pages (one file each, no network), `src/`, `shots/` (computer and phone, whole, in parts; the opened row; each state; one by night), one `notes.md` (at most 5 KB: rows of the table you changed or left out, with the reason). No git, no other agents, no web. `/home/user/Paresh` is read-only. About 110 commands, each under a minute, at most two browsers at a time. Reply in at most twelve lines.
