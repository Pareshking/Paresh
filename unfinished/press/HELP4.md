# Every control in every state: rules for the helpers, 2 January 2027 (read first)
The user opened the new pages on a phone and found in two minutes what no check had: a button under the host's marks at the bottom right, and parts that had a picture in one state of a switch and only words in the other. Our checks had read each page at rest. Your job: find every other fault of that kind on your pages. Another account does the same pages blind: **do not read issue 914, nor docs/ or commit messages that name S431, S432 or later, nor anything named "finds" but your own file.**

- S=/tmp/claude-0/s/023438141657/scratchpad. Code of the site: $S/wm0 (static/newlook/pages/<page>/page.{html,js,css}, static/newlook/theme.*, src/newlook/). **Read only: change no file of the repo, mend nothing, push nothing, post nothing, ask no outside host.**
- The site runs at http://127.0.0.1:8629/<page> (new look on; do not restart it). `export no_proxy=127.0.0.1`.
- Tools in $S/press (node, Playwright): `press.js PAGE WIDTH [regex]` presses every control one by one and writes out/<PAGE>_<W>.txt (+ pictures out/<PAGE>_<W>/NNN_a.png before, NNN_b.png after, NNN_c.png an open sheet scrolled to its end). `states.js PAGE WIDTH` compares every pair of switches, part by part, out/states_<PAGE>_<W>.txt. `lib.js` has open(), look(), controls(), faults(), corner(): write your own small scripts with it (in $S/press/<your page>/) for what these two cannot do. A run over all pages at 390 and 1440 is under way: **read its text files as they come (all.sh has the order); start one yourself only for a page that is not done and not running, and never more than one at a time** (4 cores).
- Signs in the lists: `PFTw` = the part shows a picture, a "Figures" button, a table, words; `→` the change; `OVER a | b` text on text; `EDGE` text out of the page; `JUMP n` the pressed control moved by n px on the screen; `NOT BACK` the page is not the same after undoing. The tools open all folds first. They err: a list that opens over the page gives OVER; a jump of a link that leads elsewhere is right. Take each sign as a question, answer it with a picture or a measurement.

## What to look for, for every control (phone 390x844 with touch, and 1440x900)
1. What is there in one state and not in the other: picture, figures, caption, label, heading, row, note?
2. Words, numbers, units, dates, colours or a heading that still belong to the other state. Read the words of each state, and compare two or three figures per state with each other (the picture, its table, its sentence, the head).
3. Does the control, or what one is reading, jump when pressed? Does the thing that changed stand out of sight?
4. Anything to press under the corner (bottom right 140 x 46 px) that cannot be scrolled away: sheets, bars, the page's end, every sheet scrolled to its end.
5. Text on text, text cut, things out of the page; a picture that is empty, squeezed or not redrawn after a fold is opened or the window turns (844x390).
6. After a choice: reload, Back, a shared link, opening the page a second time: is the choice kept, or plainly started anew, and do all parts agree?
7. Order: choose A then B, and B then A; press twice fast; press while the page still loads. Same end?
8. Pairs worth it: list x before/after tax, list x time span, old rule x after tax, dark x light, sort x search x filter, a fold open x a switch.
9. Search boxes and number fields: nothing found, one letter, a long word, a number of 0, a minus, a very large one; then cleared. Selects: first and last choice. Sliders: both ends.
10. Keyboard: does focus stay on the control after the press? Does Escape close, and does focus go back?

A fault counts only when you have seen it in a picture or measured it. Weight: **1** wrong figure or cannot be used; **2** gap, jump, text on text, words of the other state; **3** small. Try to prove each find wrong before you write it down.

## What to write
$S/press/finds/<your name>.md, **after every page, not at the end** (the work can be cut off at any time): per page first "controls: n, states tried: n, widths", then a table: No., page, control, width and state, what is wrong, how seen (picture file or measure), weight, where in the code (file:line) if you know. Also one line for what you checked and found right. End with a report of at most 40 lines: the counts, the finds of weight 1 and 2, what you could not check.
Look at pictures sparingly (they are costly): crop, or put several on one sheet.
