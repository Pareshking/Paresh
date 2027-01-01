# Actions, sample 2: one picture of coming and going

**Idea.** One room with a door and two walls carries the page: the 20 inside, first in line outside, and the lines between them. On an ordinary evening the ways end at a shut door; on the check evening they stop at the wall (decided, not done); the evening after they run through. The same picture is the plan, the orders and the report.

The figures did not speak against it, with one limit: how near a share stands is drawn in bands of places and of room, each with its rate from past checks, never as places left. Sigma is seen at once, and nobody can count down.

| Question, or part of the user | Stands | Picture |
|---|---|---|
| Is anything due; does such a plan hold | first screen: 5 of 61 beside "none would leave"; in full in Past, open | dashed lines, 10 to 1 evenings before |
| Who would leave, why each stays or leaves (user) | the room, open; share by share in the first fold and under Figures | bands; table |
| Who would come in, how often (user) | left of the door; Moves, open | names; open bars by spot in the line |
| Why the 58th stays | under the room, open | none |
| Climbed and fell (user) | Moves, open | 32 places joined by lines |
| The last change | Moves, open; also the evening after | twelve bars, index as a diamond |
| Orders for a sum (user) | check and after: first screen; ordinary: Yours, table folded on the phone | the picture itself; whole shares |
| The reader's own shares (user) | Yours, empty and with twenty | ringed dots beside the 750 |
| Three portfolios (user) | header | none |
| Can it be done, price, late, missed | check and after, open | none |
| March and September; a share that comes back | check, folds | none |
| What a place meant; how many usually leave; still 20 to find | Past, open | open bars, columns |
| If the market falls, company dates, new lines, earlier evenings | folds under the room | none |

**See:** `sample.html`, `?day=check`, `?day=after`; `shots/*_first.png` are the three first screens. The sums change with the chips.

**Touch.** The room: place now and on 23 November, room above both price lines; orders: shares, sum or price. Moves: from which place to which. Line: spot, rate. Last change: change since. Own: this group, yours and the 750. Past: that evening, band or check. All keep one reading line, filled at rest.

**Left out.** "Past a line is not out" (AC5): the file allows it only when a share is past one, tonight none is; it belongs under the room. A plan "as saved the evening before": none exists yet. Which line each of the six crossed on 30 November: not in the file, said on the page.

**Not from the Actions file.** The closes of 1 December for the six that came in are from the statistician's Portfolio file (P8), because the brief asks at which prices. For the six that left there is no approved price; the page says so.

**Least sure of.**
- The twenty names are "Share 1" to "Share 20", made up in the mix of the 750 (2, 5, 2, 11): real companies would have needed answers nobody approved.
- Sigma has 4.7% of room here, 4.5% on the Dashboard (above the line, against the fall down to it). One wording should win.
- The check evening counts whole shares at the next day's closes; the page says so, a real evening cannot.
- Gland Pharma has no place for 23 November in the file (the Dashboard shows 23rd): its reading line leaves it out.
- Blue for a waiting share is "in the market"; a reader may first take it for the index.
- On the phone the room begins on the first screen and fills the second.
- The box for typing is not in the theme; its look here is a proposal. Other portfolios: only a note when chosen.
- Not tried: a screen reader, `theme_check.js`.

Check: `node check_figures.js` (three evenings, two widths, every sum). In `src`: `python gen_body.py`, `node build.js`, `shot.js`, `join.py`, `touch.js`.
