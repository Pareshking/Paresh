# 4B, the new Backtest page (31 December 2026, 20:46 IST): the page and the reader's own test stand

Worktree `scratchpad/build3`, branch `s388-backtest`, `s388-book` merged in, all committed, pushed nowhere. My server (8670) and browser are stopped.

## Weak points first
1. **Memory with a test:** the site's process reached 1,100 to 1,460 MB here, with Backtest the only page open (guard 1,800). With a full day's use beside it the guard can be passed; then the bench lets its prices go after the test. Not tried on the live machine, nor with two tests and other pages at once.
2. **The first test after a start or ten idle minutes takes 15 to 20 s** (prices are read first; others worked beside me); the next ones 1.3 to 12.4 s. A list that starts later than 1999 takes 8 to 11 s, because the live rules are begun anew beside it.
3. **One run is one buying day.** For the 165 changes and eight sets the page adds our own odds; for any other mix it says that nobody can tell how much is luck. The drawing had no words for this result: "Higher / Lower / About the same, on paper. ... This mix was run once, on one past and one buying day" are mine, the user has not seen them.
4. **The lawful tax is built, but off** (point 5): I wrote the tax rates from memory, no source was opened.
5. **January needs `own_test_tables.parquet` on the server** (job of `build_4a.md`); without it orders do not wait at a limit. I ran with the engine builder's local copies.
6. At 320 the sheet's foot line "2 changes, shown in Result" is cut by a few pixels. Contrast, a slowed phone, today's page beside it: not measured. The whole test suite was not run.

## Done since 20:20
- **Four columns back:** signal day, bought at, sold at, the price a month after the sale: in the figures script, "Every purchase, with a search" and the file. Prices are brought to today's number of shares, and the page says so.
- **A fault found on the way and mended:** the figures file gave the move **three** months after a sale under "a month later" (two columns, 1,300 sales). Now one month: 1,302 of 1,304 and 1,289 of 1,300 equal the drawing. No other key of the file changed.
- **The branch holds the figures to 30 December 2026.**
- **The reader's own test:** `src/newlook/own_test.py` (the bench), a small part of `frame.js` and `frame.py` (the way there and back), the drawn sheet in `page.js`. The browser sends the address of the rules; `settings.read` checks it; the answer runs as a fragment, so the app itself does not run again. One test at a time, at most six readers in line; the page asks once a second, and a place is free when Stop is pressed or 12 s after the page has closed. A result is kept, so the same test is not run twice.
- Best mix shows its past result with "Chosen after seeing these same years, so its past result flatters it", in the own test only; on the page it is held back. `?mix=hide` and `?state=` are gone.

## Proof
Eleven tests chosen before, pressed through the page, against the engine called by hand: a year, after tax, deepest fall, shares sold, the index: **all the same.**

| Test | a year / after tax / fall | seconds |
|---|---|---|
| stop 15% | 27.2 / 23.3 / -68.7 | 15.3 (first) |
| 30 shares, stop 15% | 27.1 / 23.3 / -62.7 | 2.3 |
| 12 months, last 21 days out, place 60 | 25.8 / 22.2 / -64.1 | 5.3 |
| Smallcap 250 (from April 2016) | 32.7 / 27.3 / -35.3 | 8.3 |
| Nifty 100 from 2010 | 13.2 / 11.0 / -33.9 | 11.3 |
| live rules, last five years | 18.4 / 15.6 / -29.2 | 3.3 |
| from 2010, locked shares traded anyway | 24.5 / 20.8 / -33.0 | 1.3 |
| from 1999, locked shares traded anyway | 28.6 / 24.4 / -64.4 | 7.3 |
| from 2010, ₹50,000 in whole shares | 22.4 / 19.3 / -32.7 | 2.4 |
| Best mix | 29.7 / 25.4 / -60.2 | 6.3 |
| RSI 60 up, no high rule, trail 25%, every rule daily | 25.2 / 21.3 / -52.2 | 12.4 |

- The live rules run by hand give 27.2 and 23.2% a year, the page's own figures. Over the whole time the column "Live rules" is read from the page's file, not run again; over other months it is run.
- Two readers at once: the second reads "One test runs at a time. Yours is next. One reader is ahead, about 12 seconds" and gets his result after. A third pressed Stop: free at once. One closed his page: the next was not held up.
- Saved on the computer, "Copy all my tests", opened on a phone with an empty browser: there, and it runs. After a reload the address opens the test, not run yet.
- What cannot run, an old link with a rule that is gone: a sentence each. Prices missing, a test that breaks off, too many readers: tested in Python only, not seen in a browser.
- The one price file switched off: the page stands, a test runs on the two old files.

## Tax, three ways (point 5), to 30 December
| a year after tax | gain before all costs (today's page) | all costs but the securities tax (the law, as I know it) | after all costs (shown now) |
|---|---|---|---|
| live rules since 1999 | 22.8 | **23.1** | 23.2 |
| live rules since 2010 | 19.9 | **20.0** | 20.1 |
| rules until December since 1999 | 19.1 | **19.6** | 19.7 |

The securities tax is 0.2 of the site's 0.3% for a sale and its purchase, two thirds. Switch: `net="law"` in `account.run`. **Before it goes on:** a second reader checks the four rates and days in `SECURITIES_TAX` (`src/engine/owntest/account.py`) against the law; then the figures file is made again (2 minutes).

## Checks
`newlook_check.mjs` no fault (before a last change of three words); `headless_smoke.py` PASS; 47 to 50 controls pressed on the page, nothing moves; the sheet at 320, 390 and 1280, day and night: nothing sideways. Tests: `test_s388_own_test.py` (new), `test_s388_backtest_page.py`, the frame's, the engine's and the figures': pass. `ruff` clean.

## Still true from 20:20
- Sentences are right on any day (2025 stays beside 2026; 2026 is a whole year only once 31 December is in).
- "Not here yet": the rule with dividends, an index fund after its fee, the older rule on our 750, luck over the 2,003 sets (`NOT_HELD` in `src/newlook/figures/backtest.py`: file, size, writer).
- `section_diff.mjs` against today's Backtest: headings, columns, folds and buttons answered; chart texts only skimmed.

## Next
1. Tax after the second reader. 2. Point 6: Configuration's items 7, 8, 29 to 48 one by one against the sheet's 65 settings; until then it stays. 3. Point 7: contrast, slowed phone, memory beside the other pages; the whole suite. 4. The words of weak point 3 to the user.
Tools in `b3data/bt`: `up.sh on`, `down.sh`, `own.js`, `ten.js` with `hand.py`, `save.js`, `sheet.js`, `press.js`.

## Pictures, prices to 30 December
In `/tmp/claude-0/s/737984279691/scratchpad/b3data/bt/`: `bt_dec_1280.png`, `bt_dec_390.png` (the page, before the four columns); `wait_1280.png`, `res_1280.png`, `phone_run.png`, `phone_res.png`, `phone_my.png` (the own test).
