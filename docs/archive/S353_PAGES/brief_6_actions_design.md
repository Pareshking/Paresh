# Actions, step 6: one combined page

You draw the Actions page that goes to the user. Not a sample: it answers to touch, by day and by night, at every width. The user has approved the table of 38 items with its three points and the mix (29 December). Paths are relative to the studio folder `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/actions_page/` (write nowhere else). Start from sample 2's sources (`work/ac_layout_2/src`); take parts of samples 1 and 3 as code (`work/ac_layout_1/src`, `work/ac_layout_3/src`).

## Read first
1. `ac_step6/table.md`: "Recommended", "For the user alone", "Settled by the statistician", "For step 6". **It is decided.** Do not add back what goes, do not leave out what stays.
2. `work/ac_statistician/approved.json` (AC1 to AC30, and `may_not_be_written`): the only place for figures and sentences. AC4, AC4b, AC16 have changed since the samples; AC26 to AC30 are new.
3. `ac_step6/live_28_december.txt`: the live page on the closes of 28 December (one leaves, one comes in). For the view `?day=one` only.
4. `ac_step5/votes/teacher.md` and `ac_step5/votes/fund_manager.md`: what a reader and a professional miss.
5. `work/theme/THEME.md`; as models of look and behaviour the finished Market page (`work/market_page/market.html`, `src/`, `shots/computer_01.png`) and the new Portfolio page (`work/portfolio_page/portfolio.html`, `src/`). The brief of the samples, `ac_step4/BRIEF.md`: its rules hold.

## The page
**First screen:** kicker, headline that answers ("If decided tonight, none of the 20 would leave. Decided on Wednesday."), the calendar (sample 1: today, the check, the trades), the room (sample 2). Under it one line: how often such an early plan held. On the computer within 900 px of height; on the phone the headline, the calendar and **who would leave first**, then the room; the tabs at the bottom left never cover figures.
**The room:** the 20 inside, first in line at the door (**five names, not eight**), the three lines. The two sets of rates leave the picture; one line below it instead (AC4: 29, 14, 4 of 100 by room). "Can fall 4.5% before it reaches the line": this wording everywhere.
**Then, in this order unless you have a reason:** the orders (sample 3) · my own shares beside the plan, both visible, no switch (sample 3): number of shares typed, the buy price in a fold, a broker's holdings file read in a fold, "what was not saved" when it happens · who climbed and who fell out near the top (sample 3) · next in line, one rate for the first five · how the last change turned out with "ahead at 29 of 60 past checks" (sample 3; no other figure for "what swaps added") · why the 58th stays while the 8th waits.
**Folds** (sample 1's form, the answer stands on the fold's line): the 20 in three lines, opened once own shares are typed; "All columns" with every column of today; can it be done; a missed check; one day late; how an amount is worked out; the book after the trades by sector and size (only rows that change); the new selling lines (one dated line until 31 December); company dates (one line, names when there are any, how far each list reaches).
**Money:** no rupees on ordinary evenings. On the check evening and after: one box for a sum on the whole page (Rs 10 lakh to begin), whole shares, what is left over, and the **order file, from the check evening until the trades only**.
**The qualified list** stands folded here until the Screener has it; 210 names pass: draw the fold with the first ten and "all 210 on the Screener".
At most four tabs.

**Words** (user): "leaves", "comes in", "stays"; "shown leaving" for a plan, "did leave" afterwards. Once, on the check evening: "The model sells six and buys six at tomorrow's close." SELL and BUY only inside the broker's file. Beside the reader's own shares only "inside" or "past the 20% line". Never what the reader should do. "You can stop here" goes.

**Views, by address:** ordinary = 24 December, nobody leaves · `?day=one` = 28 December: Cupid would leave, Navin Fluorine would come in, not decided; the figures from the live file, places of that day only where the file has them; the date at the top follows · `?day=check` = the example of 30 November, decided, six and six, with sums and the order file; the heading says "Example, under the old lines" and each of the six names the line it crossed (AC27) · `?day=after` = 1 December, done · `?day=missing` (the file of company dates is missing: says so, never "none announced") · `?day=own` = own shares typed: five real companies out of `work/scr_statistician/table_750.csv` (two of the 20, two inside but not held, one past a line), marked "Example" · `?list=n1000`, `?list=small` (AC28 to AC30; no "how often" for either; Ratnaveer: the model books its exit even when nobody can sell).

## Rules
- Colours: orange the list, blue only the market, no colour for gain or loss, none for a warning: words in an outlined label. Hatched or dashed = worked out afterwards or not decided; full = recorded or done.
- **Touch** (user): every chart gives its date or name and all values by finger, pointer and arrow keys; one reading line, always filled.
- **No jump** (user): nothing may move when touched, when a button is pressed or a list changes, at 320 to 430 px. Check: `node /tmp/claude-0/s/737984279691/scratchpad/jump/jump_page.js /absolute/path/actions.html 320,360,390,430`.
- No forecast, no advice. Fewer than ten cases: the count. One sentence under a heading: 25 words at most. No vendor, no logo.
- Length: no longer than sample 2, folds closed; on an ordinary evening shorter than on the check evening.
- Lists of own shares are kept in this browser only; say so beside the box.

## Order of work
1. Within about 50 minutes: the ordinary evening and `?day=one` at 1440 and 390 px, with touch, saved as `actions.html`; write `READY.txt` with the time. The statistician and the critic start then.
2. Then the check evening and after, own shares, the other views, night, the widths 320, 768, 1024, the checks. All design stops at 21:10 IST (15:40 UTC).
Save early and often: a limit can stop you without warning.

## Before you say done
`theme_check.js` as in `work/portfolio_page/src`: 0 faults · figures against approved.json (none different; spoil test) · jump 0 px · nothing wider than the screen at 320, 360, 390, 430, 768, 1024, 1440 · every link lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice, both widths.

## Deliver
`actions.html` (one file, no network), `src/`, `shots/` (computer_01…, phone_01…, scale 2; the first screen of `?day=one` and `?day=check`, one by night), `notes.md` (at most 5 KB: where each of the 38 items and the user's five parts stands; every chart and what touch gives; what you changed against the table and why; what you are least sure of).
No git, no other agents, no web. `/home/user/Paresh` is read-only. About 90 commands, each under a minute, at most two browsers at a time. Reply in at most twelve lines.
