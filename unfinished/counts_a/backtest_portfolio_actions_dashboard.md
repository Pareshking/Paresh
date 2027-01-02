# Six pages, every control pressed: what was found
(weights: 1 wrong figure or unusable, 2 gap between states / jump / text on text, 3 small)

## Backtest, the page itself (own test: below, in work)
| W | Where, control | State A / state B | Size | What is wrong | Line | Smallest mend |
|---|---|---|---|---|---|---|
| 2 | "Mark a day" (March 2000, October 2008, March 2020) after the tax switch, no day marked yet | before tax, then After tax, then press a day | 390 and 768 px | the pressed button moves 23 px down (back to Before tax: 23 px up): the room under the words is kept for the text without ", before tax" | backtest/page.js 255 (`if(HELD)hold(HELD)`) | in that handler, when nothing is held, also refill the hidden line: `else $('#holdsay').innerHTML=heldWords('2001-09-21')`; the same in `#totax` (257) and in whose() |
| 2 | words of the sentence (20 shares, place 90, every month, 0.3%) | word high on the screen / word in the lower third | 390 x 844, word at y 754; 1440 x 900, last two words | the box of choices opens under the word without the page moving: on the phone only its heading and half of the first choice are in sight, a word lower still shows nothing at all | backtest/page.js, choose() | after `b.hidden=false`: `b.scrollIntoView({block:'nearest'})` (with scroll-margin for the lower bar) |
| 3 | "Figures" of any picture, then Rules / Before-After tax | table open / after the switch | all | every opened table of figures is shut by the switch (9 on the phone), 190 to 304 px vanish each | theme.js under() / frame() | keep `host._open` and open the new table when it was open |
| 3 | "In cash" strip under the fall, rules until December 2026 | January: bars / December: "not counted yet for these rules" over an empty strip of 50 px, reading "– in cash" | all | said to the reader, but an empty box beside a full one; the picture could end above it | backtest/page.js theFall() | leave strip and reading out when OLD, years under the fall |
| 3 | fold "Does it leave the market when it falls?" | - | 390 px | the label "51" lies partly on the black column beside it (70) | backtest/page.js 302 | draw it only where the column to the left is not taller, or `T(cx+4,…,'start')` |
| 3 | "Can it be trusted?", rules until December 2026 | - | all | "Of the 597 shares it held … 38" is a count of January's rules, and does not say so under the other set | put('sec-other') | name the rules when OLD, as the other parts do |

### Backtest, "Your own test" (phone and desktop; 268 choices, 64 number fields, 20 runs, save, rename, delete, compare, link, Stop, Back, reload)
| W | Where, control | State A / state B | What is wrong | Line | Smallest mend |
|---|---|---|---|---|---|
| 2 | foot button "Save it" after a run in which only the months are changed (First month = January 2022) | other change: "Save it" goes to the name field / only the months: **nothing happens at all** | there is no name field in this result (kind "live"), so the button is dead | backtest/page.js 1201 (tosave), 1054 (foot), ownResult(): `D0&&R.kind!=='live'` | show the save box also when `D0` and the months are not the full ones (`R.kind!=='live'\|\|!R.full`), or keep the button at "Apply", off |
| 2 | the same result | table: two columns, no "Yours" / picture: "yours ₹2.3 lakh, today's rule ₹2.3 lakh", the black line covers the orange one wholly | table and picture tell two different things | ownResult(): `grow(…,R.you?.me?R.you:null)` | pass `you` of the table (null when kind is "live") |
| 2 | any run over all months in which the shares stay the same (tax within a year 0%, RSI over 20 days without an RSI setting) | "Yours" ₹7.4 Cr, 743.4 lakh / "Today's rule" ₹7.5 Cr, 754.9 lakh, both "27.2%", with the same rule | the two columns come from two programs; the reader sees ₹10 lakh of difference made by nothing | own_test.py 228 (`"live": None` when all months are run), page solve(): R.live = held | let the server send its own run of today's rule for all months too, or show the held column for both when nothing that touches the shares is changed |
| 3 | tax settings (20.8%, 13%, ₹1.25 lakh free), settings that do nothing | cost: "That is arithmetic, not luck … not counted as a try" / tax: "nobody can say how much of the gap is luck", "change number 14 you have tried", and a setting that "does nothing here" counts as a try too | wrong word for the state | solve(): `one=/^(cost\|locked\|day)=…/` | take taxs, taxl, exempt as kind "cost"; idle settings out of keyOf() |
| 3 | ready sets against own changes | "15 shares": rows for the average of five buying days / "Rules until December 2026", "Best mix": none, though the page itself prints it (23.6%) | rowsOf(), solve() col(s) | hand over `y5` of the set |
| 3 | First month, Last month: "A month of your own" | a tap on the round mark springs back to the first choice at once, nothing seems to happen | change handler 1178 with `*0` | put the cursor in the month field |
| 3 | growth picture of a short run (last five years) | "each line across is ten times as much as the one below it": there is one line across only | grow() | say it only when two lines are drawn, else draw ₹2, 3, 5 lakh |
| 3 | comparison of two saved tests, 390 px | both columns carry the same black mark, and a long name takes ten lines in the head | table() | no mark without a picture; names to three lines |
Meant, and said to the reader: 2 April 2016 start of other lists, "Not tested", "cannot run", fewer rows for own mixes, no odds for own mixes.

## Actions (phone and desktop; 3 lists, all folds open, 4 Figures, 6 pictures, own shares: type, wrong lines, edit, forget, undo, prices, broker file, reload, other list)
| W | Where, control | State A / state B | Size | What is wrong | Line | Smallest mend |
|---|---|---|---|---|---|---|
| 2 | "Change your list" (own shares) | pressed with the button in the middle of the screen: field for the shares | phone: button at y 398, after the press the field is at y -250 to -95; desktop: button at 462, field at -164 | the field that opens, and holds the keys, lies above the window: the reader sees the list's plan and thinks the button did nothing. "Forget" has the cure already | actions/page.js 378 | add `seen('#mytext')` in the change, as in forget() and undo |
| 3 | fold "All columns" | table of Actions / the same kind of table on Portfolio | all widths | names and "Share" touch the frame (1 px): padding 0 on the first cell | actions/page.css 110 (`padding-inline-start:0`) and theme.css 480ff | `#t-all tr>:first-child{padding-inline-start:.45rem}` |
| 3 | a file that is not a holdings file (bad.csv) | - | all | "Not saved: “bad.csv” (no column Instrument or Symbol; your list is unchanged). Write the exchange's symbol, then the count: TITAN 5." The second sentence is for typed lines, not for a file | actions/page.js 279 | leave it out when the trouble is the file's |
Meant, and said to the reader: Nifty 1000 and Smaller companies have no own shares ("Your own shares are read on the Total Market list"), no past checks (`missing()`, line 105).

## Portfolio (phone and desktop; 3 lists, all folds, 11 Figures, 18 pictures read, 20 columns sorted both ways, 3 files, links, Back, reload)
| W | Where, control | State A / state B | Size | What is wrong | Line | Smallest mend |
|---|---|---|---|---|---|---|
| 3 | list switch: month picture of Nifty 1000 and Smaller companies | Total Market rests on the newest month / these two on their first (October, November) | all | the reading line and its words start at the oldest month | portfolio/page.js, pictures c-n1000 and c-small (`start` of frame()) | start at the last month |
| 3 | list switch: card "Live" | Total Market: last day, month so far, below its high, list of trades / the two younger lists: none of these, no word about it | all | a reader who switches looks for them in vain | portfolio/page.js 94 | the three rows from the daily file, or one line: "Its days and trades are not listed yet" |
| 3 | sort by "Shares" in the wide table | - | 1440 px | the heading row moves up 18 px once (the two-line heading becomes one line with the arrow) | portfolio/page.css 103-107 | keep the arrow's width in every heading (`.sort::after` has .75rem; the heading wraps with the heavier letters) |

## Dashboard (phone only so far; 3 lists with all folds open, pictures looked at; 10 Figures, 9 pictures read; order, ask, show all 20, 20 openers, ticks on each list) - NOT FINISHED
| W | Where, control | State A / state B | Size | What is wrong | Line | Smallest mend |
|---|---|---|---|---|---|---|
| 2 | list switch: picture of the steps ("January so far, in 20 shares") | Total Market, Smaller: names apart / Nifty 1000: "Steel Strips +0.43" and "Welspun Living -0.11" run into one word (3 px over each other, same line) | 390 px | text on text | dashboard/page.js, steps picture, names (about 286 to 304) | test the left names against the right ones; move one a line down, or leave out the smallest |
| 3 | the same picture, end of the steps | Total Market: words beside the grey step / Nifty 1000 and, plainly, Smaller: "the month" lies on the grey step of the costs | 390 px | words on the column; "costs" stands under the month's figure and not at its own step | dashboard/page.js 303, 304 | start "the month" right of the grey step (x(n-1) + width), or put it under the figure |
| 3 | rows of the 20: "Least room first / Change this month" with rows opened | rows open / after the change of order: all shut | 390 px | 20 opened rows were shut (3,127 px vanish); the pressed switch itself stays in place | dashboard/page.js rows(), 397 | keep the set of opened rows and give it back after the redraw |
| 3 | "Easy to sell? / How did they do?" with "Figures" open | table open / after the switch shut (-318 px) | 390 px | same cause as on Backtest: theme.js under()/frame() | theme.js | one mend for all pages |
Meant, and said to the reader: Smaller companies has no list side in "Large companies did the lifting" (fold "Why the list is not drawn here"); no test of their own for the two younger lists; 9 of 20 results known; "It is nearly the Total Market list" only on Nifty 1000.
Not a fault: for a few seconds after a cold start the folds say "Being counted" and "Not here yet"; all came by themselves.
Open, to be looked at: reading picture "Expect deep falls" and "Is buying strong shares working": my script says the reading mark lies outside the picture at the first and the last point (0, 267; 201). Not yet seen by eye.

## Backtest, one more
| 3 | pictures inside the answer slot ("Since 2010", left and last five years) | - | 390 px | set in by 16 px against the other pictures; seen, not measured further | backtest `#c-left`, `#c-five` | same left edge as the others |

Done: Backtest with own test, Portfolio, Actions (light; phone and desktop), Dashboard on the phone (light).
Not yet: Dashboard on desktop, in the dark, Back and reload, links; Screener and Stock not begun (lists of their controls are ready: 510 and 111); dark look of Portfolio and Actions; desktop look of Backtest's folds and of the own-test result; the host's corner on the real address for all six pages.
