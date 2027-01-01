# Market, step 6: one combined page

You draw the Market page that goes to the user. Not a sample: it answers to touch, by day and by night, at every width. The user has approved the table of 38 items and the mix (29 December). Your folder: `work/market_page/`. Start from sample 1's sources (order, length, theme frames that already answer to touch).

## Read first
1. `market_step6/table.md`: the last column of the first table, "The words that replace the two verdicts", "Whose version, part by part", "Colours", "To mend". **It is decided.** Do not add back what goes, do not leave out what stays.
2. `market_step4/facts_market.json`: the only place for figures and sentences. New since the samples: M7, M18, M19, M20, M28, M29, M36. The statistician is adding **M33** (the 50-day line) and `clashes` (one figure and one wording for each pair a reader could call a contradiction) in the next 15 minutes: read those two last.
3. `market_step5/votes/teacher.md`, "Pairs a reader could call contradictions", and `votes/statistician.md`, the ten cuts of folds.
4. `work/theme/THEME.md` for the rules. Samples 2 and 3: `work/market_layout_2/src`, `work/market_layout_3/src`, take their parts as code.

## The page
**First screen** (sample 3's): kicker, headline, one short paragraph, three cases with their strip.
- The headline names the index: "The Nifty 500's last record is 27 months old. Only two waits were longer." or your better words. The market in general did set a record in one index, so "the market" alone is wrong.
- Under it, at most three short sentences, those that change every evening first: how many of 500 rose and fell; new one-year highs and lows with the usual day (M20); how many of 100 shares are above their 200-day average, usual 55 (M7). On the phone too, before the three cases.
- Case 1, a share down 25% in a year: not "Ordinary." It must not read as "do not worry". Say what it is: "About one share in five did worse." and that it says nothing about where that share goes next. The same 12 months here, at the 100 bars and everywhere.
- Case 2: no "Stop?". Case 3 as it is.
- Each case lands on an **open** part that answers it.

**Open parts, in this order unless you have a reason:** the wait (3's picture) · price against profit (1) · who bought, who sold (2's table) · how many shares rise with it: index above, share above the 200-day average below, one time axis, since 2009, period buttons (6 months, 12 months, 3 years, since 2009), usual band, a switch 200-day / 50-day (M7, M18, M33); beside it the five gaps with table (1's d) · large companies and what they earned (2, headline of 1) · is it only my share (2's 100 bars) · how far under, how long (1's e) · falls of 15% (1's f) · saving every month (3's i) · small companies: how deep, can I sell (3's j and k as one). "What changed in a month, in a year?" with new rows: shares above the 200-day average, and M28.
**Folds: about 15**, the table says which. Four tabs. A fold's line carries its answer.
Every item of the Dashboard's P18 to P33 keeps a place.

## Rules
- **Colours:** blue only the market. Foreign and Indian money both in ink, two rows, named at the row. Averages, gold, bonds, strong shares: ink or `--ink2`, thin, name at the line's end; never two dark lines in one picture. Profit open or thin. Orange nowhere, unless a figure is the list's.
- **Strong shares:** both comparisons on one group of shares (3's g, since 2010).
- No forecast, no advice. Each warning beside its figure. Fewer than ten cases: give the count. No two figures for one thing: use the name, the start date and the group every time.
- **Touch** (user): every chart over time gives the date and all values by finger, pointer and arrow keys; bars and dots give name and figures. Period buttons as today.
- **No jump** (user): no chart, and nothing under it, may move when touched, when a button is pressed, or when a list changes. 320 to 430 px. Check with `node ../../../jump/jump.js FILE 320,360,390,430` (path from your folder: `/tmp/claude-0/s/737984279691/scratchpad/jump/jump.js`).
- Tabs on the phone take the colour of the part behind them (theme does it).
- Other days, by address: `?day=badweek` (after a fall of 3% in four trading days the falls part stands directly under the first screen, open), `?day=missing` (one reading has no value: the sentence says so, never a blank or an old figure shown as today's), `?day=late` (prices one day old: the date line says so). Made-up days carry "Example".
- Foot: date of the data, how old each figure is, whose shares are counted, short histories.
- No vendor, no logo, no name of a price site.

## Order of work (the user stops all design at 17:30 IST; now it is 15:05)
1. By **about 15:55 IST**: the whole page at 1440 and 390 px, with touch, saved as `market.html`. Send word then: the statistician and the critic start on it.
2. Then night, other widths (320, 768, 1024), the three other days, and the checks below.
Save early and often: a limit can stop you without warning.

## Before you say done
`node theme_check.js market` 0 faults · figures against facts, none different, and the spoil test · jump 0 px · nothing wider than the screen at 320, 360, 390, 430, 768, 1024, 1440 · every link and case lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice, both widths.

## Deliver
`market.html` (one file, no network), `src/`, `shots/` (computer_01…, phone_01…, at scale 2; computer first screen by night), `notes.md` (at most 5 KB: one row per item of the 38 and per P18 to P33 with where it stands; every chart and what touch gives; what you changed against the table and why; what you are least sure of).
Do not touch git, start no other agents, write only in your folder (theme: read only; list what it lacks). About 90 commands. Reply in at most twelve lines.
