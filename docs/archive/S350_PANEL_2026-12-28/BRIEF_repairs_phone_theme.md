# Stage 6: D is chosen. Repairs, then its own phone layout (owner, 29 December)

The owner: "D is my choice." "Once everything is fix, start mobile design and share." "These jumps must not be there in mobile layout." Earlier: "two different view of same design but mobile friendly separate, desktop friendly separate", "using full real estate for mobile devices", "Long scroll is not issue, bottom three tabs - keep them towards LH side".

Source: `work/designer_d/src`. One page, one file, one source: the same figures and words, two layouts. The marks of the twelve: `stage5/votes/*.md` (read section 9, 10 and "Phone" of each; fresh_designer.md has the fullest phone list). All twelve chose this page; it lost to A only on the phone (6.0 against 7.4). That is what this round must win.

I changed three files before you start (kept): `base.js` (every chart keeps room for its longest reading; name or day on line 1, figures on line 2 at fixed places), `style.css` (`.rd`), `deep.js` (50 strongest first, the rule second), `list.js` (`ends`, one pile height for both questions). Test: `node /tmp/claude-0/s/737984279691/scratchpad/jump/jump.js <file>` must say "that move 0". It still prints that the 20 dots change height when the question changes: fix that too.

## Part 1. Repairs (both layouts)
1. **"Weaker than usual, not rare"** goes (ten judges, and it was my wording). Heading: "Many shares are weak. The fear index is calm." Two groups under it: weaker than usual (middle share below its high, shares above their 200-day average, new one-year lows) and calmer (fear index). Mark which side is weak. New lows: the site's own count from `stage6/facts_e.json`, 47 of 750, about one day in ten.
2. **Price against profit once.** Its strip leaves the five and joins "What a year's profit costs". Both of its facts stay.
3. **One start date.** Sizes and the three ways of counting start where the list's record starts (facts_e.json; the statistician is writing it now). Until it is there, leave the numbers and go on.
4. **Micro companies are said beside small ones**: the list's own small companies +10.3%, its micro companies −3.4% (index −5.0%), about a third of its money, 1.6 points taken away. Both or neither. Bring back A's twin bars for the list's sizes (`work/designer_a/v2_1/src`).
5. **"17 of 20 earned more than a year ago"**: say "last quarter" in the heading. Say that Ather is the 17th (a loss of ₹154 Cr became a small profit) and is not drawn, and that Greaves as a whole lost money that quarter. Say "The rule looks at none of this." Replace "Only the fastest growers cost more…" with: "Fast growth does not explain it: the fastest-growing fifth of the 750 cost 39 times profit, the list's middle share 87."
6. **"This month" in the table**: six shares were bought on 1 December and count from that day. Say "since 1 Dec" in their rows and explain it at the table, as A does.
7. **"Is now a good time to put money in?"** opens the market part, straight before "Many shares are weak". It is the question asked most. The other four common questions stay where they are, folded on the phone; the owner decides later whether they leave.
8. "The other 17 roughly cancel out: the rest added under half a point" says one thing twice: "The other 17, sales and costs together added 0.5 points" (check the figure). "They do not make up for it with more large gains": use A's sentence. "filled: the 16 that fell" → "in half of those months at least this many fell".
9. **Labels.** Tabs and links are "Today", "The list", "The market"; no minutes. "How to read it" only where a reader would go wrong without it. "How sure?" stays open for the live record, the deep fall and price against profit; elsewhere its words become the last sentence of the text. No warning is lost: list each one you moved.
10. Put the least-room table straight under "If it were decided today, no share would leave"; the dots come after it.
11. One caution on the first screen, phone too: "Three months is too short to judge. On past prices this rule once lost more than a third." with the link to the deep fall. The three-week December figures smaller than the full record.
12. One line with the day's own change (list and Nifty 500, last close against the one before), from the live series. If a view has no such figure, no line.
13. The empty space under the calendar and under "How far it has fallen" on the computer. The key for "The 50 strongest" must look like its line. The rupee strip must show the ₹26 lakh put in.
14. Two states to draw: no portfolio yet, and a month without a figure (inventory D51 and D4a). Add them to `?day=`.
15. The statistician is reading the other five days in full; faults arrive in `work/statistician2/other_days.md`. Take them in.

## Part 2. The phone, its own layout (320 to 430 px)
Not the computer page stacked. Same words and figures, arranged for a hand.
1. **Tabs in the left 250 px of 390**, nothing to the right: the site's host covers the right 137 px, 46 px high (measured on the live site). Scale it for 320 to 430: right edge at width − 140. Name in bold, 64 px high or less.
2. **Every part in this order: heading, one sentence of up to 25 words, the picture, then the rest under one tap.** The tap line says what is inside.
3. **Pictures use the full width of the screen**, edge to edge. The deep fall gets a screen of its own, with "Expect deep falls." above it, and the hanging dots run into it as now: that passage is the best thing on the page.
4. **Nothing moves under a finger.** No picture, and nothing below it, when a chart is touched, a question changed or a list switched, except what the reader opens. A finger slides along a chart to read each point; scrolling up and down over it still works.
5. **Five shares, then "Show all 20".** The five with least room, plus every share marked to sell or to watch, and any the reader ticked. A closed row is two lines, about 76 px: name and change, then room bar and its words. A tap opens places, weight, sector and rupees traded. Dates of the places are repeated in the open row.
6. **The choice of list stays within reach**: a slim bar with the list's name when the reader scrolls up.
7. **Looked-up things fold to one line that carries its answer**: "How old each figure is", "How each kind of result is drawn", foreign money, price against profit ("22.1 times profit; usual 23.8"), the common questions, "When have strong shares led?".
8. **Small marks redrawn for 390 px**: a name stands at its own dot (Madhya Bharat, Shyam Metalics), name the three whose profit fell (Greaves, Shreeji, Anand Rathi) and all six above 100 times, name every stuck share, "₹10 Cr" with its unit, falling steps in a paler tone and not an outline, "4%" and "−5.0%" apart, the index's own mark in the dots.
9. No text under 14 px, no target under 44 px, nothing cut or sideways, light and dark.
10. Scroll length does not matter. Order, calm and pictures do.

## Refused (do not do)
- Moving "Expect deep falls" up: the page darkens on its way there and all judges praised the passage. The caution on the first screen links to it.
- Taking out anything: removals are the owner's.

## Last, once the phone is done: the theme file
The whole site will change together from one theme file (owner). Split `style.css` in two without changing one pixel: `theme.css` (colours light and dark, type sizes, spacing, line and bar styles, and the parts any page can use: heading, sentence, reading line, button, tab bar, table, fold, chart frame, tag) and `page.css` (only this page). At the top of `theme.css` a table of what each colour means; one colour, one meaning. Prove it: the same screenshots before and after.

## Checks
All your earlier ones (check.js, spoil.js, full.js, interact.js, gap.js), jump.js = 0, new checks for the five rows, the two new states and the tab bar's right edge; three lists, eight days, light and dark, 320, 360, 390, 412, 430, 768, 1440. Look at every phone screen yourself at 2×.

## Deliver
- `work/designer_d/dashboard.html` and `notes.md` (at most 70 lines: done, moved warnings, refused, not checked).
- **First stop:** when Part 1 and the phone's "Today" and "The list" parts work, save phone screens at 390 × 844, 2×, one PNG a screen, to `stage6/first/` and report. The owner wants to see it early. Then go on.
- **Second stop:** whole page, `stage6/phone/` (every screen) and `stage6/computer/` (1440, in slices).
- **Third stop:** the theme split.
