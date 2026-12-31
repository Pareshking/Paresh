# Build, step 1: the frame for the new pages (S388, S354), 31 December 2026

Branch `s388-build`, last commit `e022c4bd`, not pushed. The switch is off and no new page is registered: "on" still shows today's site everywhere.

## Weak points first

1. **Market is slow to draw, by its own script**: 1.4 to 1.6 s here, 7 to 8 s on a slowed phone (processor a quarter, 4 Mbit). The frame cannot help; the page should draw what is on the screen first, or fewer pictures.
2. **All figures were the drawings' own.** The time Python needs to make a page's figures from the site's data is in no number below.
3. **Not tried**: the real cloud (its page round ours was imitated from what `host_history.py` says), Safari, a real phone. The owner's cookie and the address bar need a look there first.
4. **Checks that read today's pages** (`headless_smoke.py`, Production QA, the page audits) do not know the new ones: teach them before release day.
5. Three messages of today's app (no weights, retired system, another system used) are not shown on a new page. They need words there.
6. At night a white flash comes before the frame (Streamlit's own page). On a wide screen its empty box shifts the layout by 0.06 to 0.07; nothing of ours moves.
7. Market at 320: 24 words of one chart stood 1 to 2 px off in some loads; cause not found.
8. Additions made in the new look are not written back to today's list: switching off hides them (kept, not lost).

## Adding a page: ten lines

1. `python scripts/newlook_from_drawing.py --theme <theme/src> page <name> <drawing.html>` cuts it into `static/newlook/pages/<name>/`. (`theme <src>` once, when the theme changed.)
2. `page.json`: title, what it is, its words when figures are missing (`sorry`), what of the address it needs (`asks`, as `stock`).
3. Take out the preview bar and stand-in words. A sentence that holds a figure is written by the script, or comes in `_main`.
4. `src/newlook/figures/<name>.py`: `figures(site) -> dict`, from the site's own functions. A missing figure is None (NaN is refused). `as_of` is the prices' day. No time of day in it, or each run draws again.
5. The script reads them as `FIGURES.<name>`. Compare with the drawing's `figures.json`; never commit that file (a test refuses it).
6. Links as `market#stuck`, `stock?stock=ITC`. The frame does the rest: Back, place, folds, faults, loading picture.
7. The foot keeps the site's legal words (tested).
8. `node scripts/newlook_check.mjs <site> <name> --shapes static/newlook/pages/<name>`: eight views, tabs, second run, Back; writes the grey places.
9. `pytest tests/test_s388_newlook_frame.py`. Tools against the drawing: `docs/archive/S388_BUILD/README.md`.
10. No line in `app.py`. Look with `NEW_LOOK=owner` and your key. A folder in place is live once the switch is on.

## How it stands

- **Switch** `NEW_LOOK` (secret, then environment): off, owner, on; anything odd is off. Off imports nothing of `src/newlook` (tested from `sys.modules` and by reading imports). The owner's browser keeps a mark made from the key, never the key; it opens the new pages and nothing else. The key was 0 times in the log.
- **Page to page: the same session**, chosen by measurement. Medians, warm server:

| | same session | plain link |
|---|---|---|
| first picture | 50 to 60 ms | 315 to 355 ms |
| Dashboard to Market, drawn | 1.8 s | 2.1 s |
| Market to Watchlist, drawn | 0.3 s | 0.5 s |
| slowed phone, first picture | 0.3 to 0.5 s | 1.5 to 1.6 s |
| slowed phone, Dashboard to Market | 9.0 s | 10.7 s |

  A plain link also loses the session's settings and the figures already seen. Both land on the part named.
- **First and second visit**, 390 px, warm server (today's page in brackets, with its Python time, so the two are not like for like): Dashboard 1.3 / 0.8 s (6.9 / 1.9), Market 3.0 / 2.3 (6.0 / 1.9: **slower than today on a second visit**), Watchlist 1.2 / 0.6 (4.2 / 1.0). Header at 1.0 / 0.4 s.
- **Over the wire**: own files 189 to 220 KB first, about 0 second; figures 42, 88, 404 KB. Streamlit itself about 3.5 MB unpacked, as today.

## Tried

- **Against the drawings**, 320 to 1280, day and night: 0 elements moved on the Dashboard; Market as in 7; Watchlist's 22 lines 15 px apart are the drawing's (it moves to our place after a resize). Repeated after the last edit at 320, 390, 1280 by day, and Dashboard and Market at 390 and 1280 by night; 768 and 1024 ran before it. The times above are from before the last edits too, which touch no loading.
- 390 (after the last edit) and 1280 (before it): menu, Back, Forward, reload, copied address, chosen list, shares kept, new figures under a reader (0 px), seven kinds of fault (a sentence each, no traceback), keys. 86 charts read point by point at 320 and 390: 0 move.
- Found late and mended: with a part in the address, Back went to the part, not to where the reader was; `main` in a page's script meant Streamlit's own.
- `headless_smoke.py` off, on, owner: pass (no new page is there yet, so this proves today's site only). `ruff`: pass.
- The site's tests: 6,755 pass. One fails that this work did not touch: `tests/test_page_moves.py`, on the branch from before, is missing from the Markdown-only step of `v1-full-validation.yml`; **CI will be red until it is added.** One of mine failed only in the full run (another test leaves the log quiet); mended and run after that test, the full run not repeated. `test_nse_prices.py` needs a downloaded file and could not run here.

## Open

- `list=` had two spellings in the drawings; settled 31 December: `total`, `nifty1000`, `small`, older words understood. The Dashboard carries its own copy of the theme's script (`own_theme`).
- The stock page's grey places differ by share. "About 30 seconds" is not said while loading until the live site is measured.
- Letters (66 KB) are fetched again on some later visits: the app's files carry no cache rule.
