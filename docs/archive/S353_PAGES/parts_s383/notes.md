**Approved by the user, 31 December, 07:03 IST:** "yes, approve both drawings, keep that table open to everyone". So "The lists on disk" stays a closed row that every reader can open.

**For the build:** (1) the confirm step, the time of the next press and a result that stays are new code; (2) the stock page needs fixed heights for its top blocks, or a shape kept per share, so that nothing jumps; (3) "last good figures" is new: today a failed read is an error and no page; (4) "about 30 seconds" is measured on the live site before it is printed; (5) "longer than usual" keeps to the rule for "usual", or says "a while".

# S383: parts done (folder work/parts_s383/)
Open: data/data.html?owner ; load/{dashboard,stock,backtest}.html?load=1..4 (&last=none, ?load=play, live).

## A. Weak first
- No public-app backing yet, needs code: confirm step, "again at 14:35" greyed (today a toast, "in N min"), and a result that stays (today st.rerun wipes "Synced N"/"incomplete" at once; Clear says nothing).
- Sync everything shows no progress (the app cannot follow the jobs); "See what it started" has no address in the mock. Its wait is 10 min, lists/clear share 15.
- Press times, list file times are examples; nothing run against the real app.
- "Lists on disk" is open to every reader today (Configuration), so it is also a closed row under More about the data. Owner to confirm.

Was there: owner block with 26 files and copies on the server only.
| Owner thing | Before (new page) | After |
|---|---|---|
| 26 files | table; names only visible at 390 | same; stacked at 390 |
| Copies on server | table | same |
| Lists on disk (6) | missing | rows, size, time, placeholder, why, file missing, never synced |
| Sync the lists now | missing | ready, sure?, running, done, part, none, wait |
| Sync everything behind | missing | needs key, ready, asking, started, refused, unreachable, again |
| Clear cached files | missing | ready, sure?, running, done, wait |
| Failed last sync note | missing | owner block and lists row |
Reader without ?owner: no owner block, no tools.
Checks: press 390 moved 0; jump_page 390,1280 0; lowest owner contrast 7.28; no sideways scroll.

## B. Weak first
- 0 px is for a page's OWN shape. With another company's figures the stock page's blocks move 300-405 px. The built app needs fixed heights for the top blocks (headline lines, test box) or a shape saved per page AND share. Not designed.
- The mock hides an already drawn page (load.js); the app has no figures then, so it needs a saved shape. load.js shape() measures one.
- "Last good figures" does not exist in code: today it is an error and no page.
- Not ours: the host's waking-up screen, the blank before the app's script runs, its own running mark. Per-part waits (model book, plan, record, backtest re-run) not drawn.

Piece: load.css + load.js (Load.start/ready/failed). Title, tabs stand; blocks in the page's boxes; reading line at 4 s, long + Load again at 15 s; reduce motion stops the pulse; says "Loading X" once, "Ready" once; failure is an alert.
Measured (?load=1 then ready), 390 and 1280: Dashboard, Stock, Backtest all 0.00 px, layout shift 0.
press.js on load/dashboard: 1 move, "Show all 20 shares", the same on fin_dashboard itself (was there).
Not checked: screen reader by ear, real slow network, jump_page on load copies, not every picture at 1280 and night.
