# Backtest, step 6: one combined page (30 December 2026, started 18:30 IST)

You draw the page that goes to the user. Not a sample: it answers to touch, by day and by night, at every width. Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/backtest_page/` (write nowhere else). **Stop work at 20:20 IST at the latest** (`TZ=Asia/Kolkata date`), with a page that stands on its own and notes that say what is missing.

**What it is for:** a reader asks: has this rule ever worked, does it still, how bad does it get, is it the rule or luck? Then: what if I change it? First screen: what it made, against what, and that nobody held it.

## Read first, in this order
1. `/home/user/Paresh/docs/archive/S353_PAGES/backtest_4_mix.md`: which part comes from which sample. **Approved by the user.**
2. `/home/user/Paresh/docs/archive/S353_PAGES/backtest_5_table.md`: every row's "Recommended", "What the five would fold or take out", "Mended on the way", "New, small". **Approved by the user; it is decided**, the three pairs at the top too.
3. `/home/user/Paresh/docs/archive/S353_PAGES/backtest_approved_content.md` (settings, eight sets, results 1 to 8: none may be missing) and `bt_step6/new_figures.json` (what was counted in step 5).
4. `work/bt_statistician/approved.json` (`read_me` first) and `verdicts.md`; the data files beside it. The B9 sentence about costs there: "about 2 points a year less since 2010".
5. Code to take over: `work/bt_layout_1/src` (the frame: `node build.js`), `_2/src` (sentence, strip, verdicts, the two lists of rules, dots of luck), `_3/src` (pairs of bars, the day that stays held, purchases two ways). Their `notes.md`.
6. Look: `/home/user/Paresh/docs/archive/S354_THEME/src/theme.css` and `theme.js` (copy; theirs may be older), `work/theme/THEME.md`; look at the Dashboard `/home/user/Paresh/docs/archive/S350_PANEL_2026-12-28/design_d/dashboard.html` and at `work/fin_indices/` and `work/fin_portfolio/` pages, whole, at 1440 and 390 px, before you start.

## The page
1. **Headline and three pairs of the same size:** since July 1999 27.1 / 13.2 · since January 2000 24.1 / 11.8 · the last three years 12.0 / 10.7 (the rule / Nifty 500, % a year). The last sentence of today's line 15 stays word for word: "picked on this same history, which flatters the result" (read it in `bt_step5/today/backtest_words.txt`). Nobody held it. Then the long line over the whole width with the last three years inside it; on it "the rules were put together on these years" over 2010 to 2026 and "opened only in December 2026: 25.3%, the index 13.6%" over 2000 to 2009.
2. **The rule as a sentence with all three ways of selling** (below its 200-day average when also below its 50-day; more than 20% below its one-year high; past place 90 of those that pass), the strip "bought, kept, sold", the switch January 2027 / until December 2026.
3. The chapters in the order of sample 1, each one question, one picture, one reading line; what the table folds is folded, what it opens is open. **Length: at most 12 screens on the computer and 18 on the phone, folds closed.**
4. **The tool:** a button in the bar, always in sight, phone too, opens the sentence at once. After a change always: what was changed and one touch back; the verdict in words before any figure ("Worse.", "Cannot tell.", "Better, on paper.", a changed cost: "Less is left. The same shares on the same days, only trading costs more. That is arithmetic, not luck: since 2010 21.4% a year instead of 23.4%"); before 2010 and since, each with its odds; the ruler of buying days 25.7 to 28.3; deepest fall and orders a year; which try this is. A changed rule has no growth line until January: said in its place. The caution on choosing afterwards stands beside the answer.
5. **Can it be trusted:** three lines open (sector labels are today's; the gap between buying and selling price is not measured; nobody outside has worked it out again), all ten with "checked, soft spot, not checked" folded, their words from today's page.
6. **What you could buy instead,** two lines open: NSE's own Momentum 30 since August 2020 16.9 against 16.5; the last three years 7.2 against 10.7.
7. The rule's own eleven deepest falls beside the index's nine, folded. "Most wrong" and "most right": two buttons over the table of purchases. Downloads and what has no figure yet keep their places (mix, "To mend", 4).
8. One open sentence for the first months: 23.5% here, 24.6% on the page before, same rules and start (end of 2009), because a locked share now waits.

## Names
About 170 names of companies that are gone were written from their codes or from memory. Check each against the exchange's own files (paths in `bt_step6/names_where.txt`). A name that stands in none of them: the code stands. Write `src/check_names.py` and the count into the notes. "Tata Motors (cars)" is TMPV and the old TATAMOTORS; "Tata Motors (trucks)" is TMCV.

## Rules
- Blue = the market (here the Nifty 500, the only index held since 1999: one line says why); **orange = the rule whose result stands there**; ink = words, axes, the reader's own choice; dashed = worked out afterwards; yellow = due. No colour for gain or loss, nothing told by colour alone.
- Every figure names its period or date. "The test buys, the test sells", never advice. No "beats", "works", "best" (the name "Best mix" stays, "practice, on paper", without a result). No "you" who earned the paper money. "Stuck" = one price all day at the limit. Index names as the exchange writes them.
- One sentence under a heading: 25 words at most. Phone: at most 110 words a screen outside tables and folds. Plain words; a word that needs explaining is explained where it stands.
- Growth on a scale where equal steps are equal percentages, said once.
- **Nothing jumps** when a chart is touched, a fold or a choice opens; the held day stays held in every picture below. Charts give date and every value by touch, click and arrow keys. Reading lines are filled from the start.
- Phone: tabs at the bottom left ending 140 px before the right edge; no sideways drag; a picture in the first screen; targets 44 px.
- Every sentence with a figure is filled by code from the data and has a branch for the opposite case (rule behind the index, no month in cash, no result). Write the branches: the page is run again in January on new figures.

## Order of work
1. Frame, first screen, long line, sentence and tool, first three chapters at 1440 and 390 px, saved as `backtest.html` by about 19:15. 2. The other chapters. 3. Folds, names, night, 320, 768, 1024, the checks. **Save early and often: a limit can stop you.**

## Before you say done
`theme_check.js` 0 faults · every printed figure against `approved.json` or `new_figures.json` (`src/check_figures.py`, with a spoil test: ten changed values, all ten found) · `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280` 0 · `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html` 0 · `node /tmp/claude-0/s/737984279691/scratchpad/drift/one.js /absolute/page.html` beside the Dashboard's · nothing wider than the screen, no word cut off, no label on another · your own pictures looked at critically, twice.

## Deliver
`backtest.html` (one file, no network), `src/`, `shots/` (computer_01…, phone_01…, the tool open, one by night), `notes.md` (at most 6 KB: **every row of the table and where it stands now, open or folded; what you left out or changed, with the reason**; what is not finished). No git, no web, no other agents, one browser at a time, commands under a minute, stop only processes you started. `/home/user/Paresh` is read-only. Reply in at most twelve lines, weak points first.
