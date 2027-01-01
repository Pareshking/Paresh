# Stock page, step 6: one combined page (30 December 2026)

You draw the page that goes to the user. Not a sample: it answers to touch, by day and by night, at every width. Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/stock_page/` (write nowhere else). Take parts of the three samples as code: `work/stock_layout_1/src`, `_2/src`, `_3/src`.

**The user:** "current stock page is having very less information, i would love to see it made very beautifully like other pages". It may be the richest page of the site, and must still be read in five minutes on a phone.

## Read first
1. `stock_step6/table.md`: every row's "Recommended", then "Folded in the new page", "New", "Settled by the statistician". **It is decided.** `stock_step6/mix.md`: which part comes from which sample, and what is settled with it.
2. `stock_step5/settled.json` and `settled.md`: **where it differs from anything older, it is right.** Then `work/stock_stat3b/approved.json` (`read_me`, S0 to S12) and, where it names them, T1 to T14 of `work/scr_statistician/approved.json`. Series: `stock_step5/series/`, `work/stock_stat3b/series/`. What you count yourself: one script `src/data.py`, named in `notes.md`.
3. `work/theme/THEME.md`; theme to copy: `work/indices_page/src/theme.css`, `theme.js`, `page.css`, `common.js`. Models of look and behaviour: `work/indices_page/`, `work/sectors_page/`, `work/actions_page/` (pages, `shots/`). `ix_sec_step4/BRIEF.md` and `pf_step4/BRIEF.md`: their rules hold.

## The page
**First screen.** Name, code, sector, index; price, its date, the day in one sentence ("+1.5%, an ordinary day for it"); what the whole company costs; **the rule line** (three forms: held, not held, held and past a line); then five questions, each with its answer in a few words, one figure and a small picture. A stuck share: a yellow band above the name.
**1 How is it doing?** The price, large, dark: one, three, five years, all; high, all-time high, the level back to the day it first cost this, the 200-day line drawn, results days, numbered notes with day and factor. One touch away in the same picture: the 50-day line, the share against the market, money traded each day. Its own doing or everyone's: share, sector, Nifty 500 over four periods; its deepest fall beside the middle share's. Its place over a year among those that pass, lines at 20 and 90; "3rd of 67 in its sector, 43 of them pass"; how long a place lasts. Fold: "The test's rules for it" (three that sell, two that buy, each with its price and its distance). Fold: "How its place is made" (five periods with change, lead, place by change, Sharpe; the score; how it is counted).
**2 What does it earn?** "Where ₹100 of its sales go" (without other income; 71 + 9 + 5 + 15), not for lenders and insurers. The last result in steps, with operating profit. Quarters in pairs, by quarter or year, four measures, other income striped. "Figures": eight quarters as a table, whole per cents.
**3 What is paid for it?** Earned more x higher price, without other income, with the line of the times paid; "127 with other income, as on the Screener" small. The rule when it is not shown, and what stands there. The dividend where it is above 2%.
**4 Is the money there?** In and out, three years as one bar each; year by year in a fold; lenders' part of ₹100 as a sentence, its columns in a fold.
**5 Who else holds it, can I sell?** Owners as columns that grow with new shares, on a light ground; money traded, thirteen months, the usual day one figure everywhere.
At each part's end: back to the five answers, next question. Last line of the page: what we do not hold.

**One page, three companies**, by a switch above the page: Sai Life (default), ITC (not held, no place, one-off gain, two years), Ratnaveer (stuck, held and past its line, new shares, no per cents). And two states drawn from made-up marks, `?state=bank` (Kotak Mahindra: no margin, no steps; figures from `data/`) and `?state=young` (listed two months ago): no hole, no jump.

## Rules
- The company in ink, **orange only for "on our list"**, blue only the market, no colour for gain or loss. Hatched or dashed = worked out afterwards or other income; full = recorded.
- Every figure names its period; no two different figures of the same size side by side without it. One market: the Nifty 500.
- Never: a score as a verdict, stars, a traffic light, "cheap", "dear", "strong", a target, "similar shares", advice. The test is the subject: "the test sells", never "sell".
- Touch: every chart gives its date or name and all values by finger, pointer and arrow keys; one reading line, fixed height, always filled; "Figures" under every picture. No jump when touched, pressed or the company changes.
- One sentence under a heading: 25 words at most. Four tabs at most, at the bottom left of the phone, ending 140 px before the right edge.
- The page prints one line about company figures before March 2026 not yet checked against annual reports.
- Every row of the table you leave out or change goes into `notes.md` with its reason.

## Stay close to the Dashboard (measured on 30 December, the user asked for it)
The style file is the same on every finished page, yet they drifted: the coloured part of a page fell from 2.5% on the Dashboard to 1.2 (Market), 1.1 (Portfolio), 0.5 (Actions), 0.2 (Indices) and 0.0 (Sectors); two pages have no picture over the whole width where the Dashboard has four; on the phone they carry 13 to 31% more words a screen. The last pages look like good tables, not like the Dashboard. So here:
- Open `work/theme/dashboard.html` first, whole, at 1440 and 390 px. Its big scenes are the model: a picture over the whole width that carries the reader from the light into the dark part.
- **At least three scenes over the whole width:** the price (a landscape, filled, light into dark), what the company earns, who owns it. Small multiples and rows only below them.
- **Colour by the Dashboard's own language.** A share on the list is orange there: so Sai Life's and Ratnaveer's price and place are drawn in orange, their fill a pale orange; ITC, on no list, in ink with a grey fill. The Nifty 500 always blue, also filled where it is a range. In the business parts (sales, profit, money, owners) the company stays in ink, whoever holds it.
- Headline at the theme's `--f-h1`, not a step smaller. Phone: at most 110 words a screen on average outside folds; the first real picture within the first screen and a half.
- `node /tmp/claude-0/s/737984279691/scratchpad/drift/one.js /absolute/page.html` prints these figures for your page beside the Dashboard's. Put them into `notes.md`.

## Order of work
1. The open parts at 1440 and 390 px for Sai Life, with touch, saved as `stock.html`. 2. ITC and Ratnaveer. 3. Folds, the two states, night, 320, 768, 1024, the checks. Save early and often: a limit can stop you.

## Before you say done
`theme_check.js` 0 faults · every printed figure against its source, with a spoil test · jump `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280` 0 · presses `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html` 0 · nothing wider than the screen at 320 to 1440 · every link lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice.

## Deliver
The page (one file, no network), `src/`, `shots/` (computer_01…, phone_01… for Sai Life; first screens and the changed parts of ITC, Ratnaveer, bank, young; one by night), `notes.md` (at most 5 KB). No git, no other agents, no web. `/home/user/Paresh` is read-only. About 110 commands, each under a minute, at most two browsers at a time. Reply in at most twelve lines.
