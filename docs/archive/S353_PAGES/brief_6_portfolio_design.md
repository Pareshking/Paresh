# Portfolio, step 6: one combined page

You draw the Portfolio page that goes to the user. Not a sample: it answers to touch, by day and by night, at every width. The user has approved the table of 46 items and the mix (29 December). Paths are relative to the studio folder `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/portfolio_page/` (write nowhere else). Start from sample 2's sources (`work/pf_layout_2/src`); take parts of samples 1 and 3 as code (`work/pf_layout_1/src`, `work/pf_layout_3/src`).

## Read first
1. `pf_step6/table.md`: the column "Recommended", "Corrected by the statistician", "For step 6". **It is decided.** Do not add back what goes, do not leave out what stays.
2. `work/pf_statistician/approved.json`: the only place for figures and sentences. **P6, P6b, P11 and P13 have changed since the samples**; the picture "skill or luck" is drawn from `pf_step5/luck_2026_split.json`. The statistician is adding the facts for the items that come back (P18 and on: today, the full columns, the market's weights, the months grid, the trades, the live periods) in the next 25 minutes: draw first what is there, read the new ones after that.
3. `pf_step5/votes/teacher.md`, List B (what still joins the two kinds; pairs to mend), and `pf_step5/votes/statistician.md`, Rulings 1 to 3.
4. `work/theme/THEME.md`, and the finished Market page as the model of behaviour: `work/market_page/` (`market.html`, `src/`, `notes.md`, `shots/computer_01.png`).
5. The brief of the samples, `pf_step4/BRIEF.md`: its rules hold.

## The page
**The rule above all:** full or solid = recorded live since 30 September; hatched or dashed = worked out for January to September; open with a dashed rim = the years before. Never one figure, one line or one bar across two kinds. One set of signs: drop the third ground if fill and dash are enough.

**First screen** (sample 2's strip): kicker, headline, the three results, the strip. Each result has one plain sentence as in sample 1. On the computer all of it stands within 900 px of height; on the phone the headline, the three results and the new line do, and **the tabs at the bottom left never cover the strip's figures**.
**New, one line under Live:** the list and the Nifty 500 on the latest day; December so far; how far below its high of 18 December. And "no share is past a selling line" or "one share is" with a link to the row.

**Open parts, in this order unless you have a reason:**
1. Who did the work: 39 named shares, held and sold (sample 3), with the sentence that this is built in; the sectors' two figures in one sentence.
2. What it holds: purchase bars (sample 2): share, sector, bought on, price paid, price now, change, part of the money, **today**. A share past a selling line stands on top with the words in an outlined label ("past the 20% line since 28 Dec"). Under it: the selling rules in one line and the next check; the sentence that 85% is now in the smaller companies. Fold "All columns": sortable.
3. Sectors (sample 3): the shares named, the list's weight and the market's, six months and one month, two words. Large sectors it does not hold: one line.
4. January to September and live, two lines each from zero with a gap; Momentum 50 by touch; under it the falls, two rows and the 41.0%.
5. 2022 to 2025 (sample 2), then skill or luck: six strips with their length on the label.
6. How fast everyone could sell (sample 1).
**Folds:** each fold's line carries its answer; the table says which. The download link stands open beside "Can I check this?".
At most four tabs.

**Views, by address:** `?list=small`, `?list=n1000` (first screen and what can be said; nothing that needs years) · `?day=past` (one share past a line; marked "Example") · `?day=january` (the first days of January: December finished, three finished live months, the first list under the new selling rule; empty places say what they wait for; "Example") · `?day=missing` (one reading has no value: the sentence says so) · `?day=late` (prices one day old: the date line says so).

## Rules
- Colours: orange the list, blue only the market (the average share and the 50 strongest: grey), no colour for gain or loss, none for a warning: words in an outlined label. A loss: a minus sign and the other side of a drawn zero line.
- **Touch** (user): every chart over time gives the date and all values by finger, pointer and arrow keys; bars and dots give name and figures. One reading line, always filled.
- **No jump** (user): no chart, and nothing under it, may move when touched, when a button is pressed or a list changes, at 320 to 430 px. Check: `node /tmp/claude-0/s/737984279691/scratchpad/jump/jump_page.js /absolute/path/portfolio.html 320,360,390,430`.
- Any pair a reader could call a contradiction names its start: +7.0% (since 30 September), +3.0% (December), 12.6% (October), 41.0% (2024 to 2026), the Dashboard's "more than a third" (the new rule). Say once why the years before stand against the Nifty Total Market and the live months against the Nifty 500.
- No forecast, no advice. Fewer than ten cases: the count. One sentence under a heading: 25 words at most. No vendor, no logo.
- Length: no longer than sample 2 (9,000 px on the computer, 12,000 on the phone), folds closed.

## Order of work
1. Within about 50 minutes: the whole page at 1440 and 390 px, with touch, saved as `portfolio.html`. The statistician and the critic start then: write `READY.txt` with the time and reply only when all is done.
2. Then night, the widths 320, 768, 1024, the other views, the checks. Finish within 100 minutes; it is 17:35 IST now, all design stops at 21:15 IST.
Save early and often: a limit can stop you without warning.

## Before you say done
`node theme_check.js` on the page: 0 faults · figures against approved.json (none different; spoil test) · jump 0 px · nothing wider than the screen at 320, 360, 390, 430, 768, 1024, 1440 · every link lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice, both widths.

## Deliver
`portfolio.html` (one file, no network), `src/`, `shots/` (computer_01…, phone_01…, scale 2; the first screen by night, for `?list=small` and `?day=past`), `notes.md` (at most 5 KB: where each of the 46 items and the user's five parts stands; every chart and what touch gives; what you changed against the table and why; what you are least sure of).
No git, no other agents. `/home/user/Paresh` is read-only. About 90 commands, each under a minute. Reply in at most twelve lines.
