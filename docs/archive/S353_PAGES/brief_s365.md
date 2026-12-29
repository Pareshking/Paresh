# S365: bring a finished page back to the Dashboard's look (30 December 2026)

The page is final in content; the user approved these mends on 30 December, after a measurement: the pages kept the Dashboard's frame and lost its colour and its large scenes. **No figure, no sentence of content, no part is added or removed.** Work only in your folder `/tmp/claude-0/s/737984279691/scratchpad/studio/work/s365_<page>/` (a copy of the finished page with its `src/`).

Look first at `/home/user/Paresh/docs/archive/S350_PANEL_2026-12-28/design_d/dashboard.html`, whole, at 1440 and 390 px: how much blue it carries, and its big scenes (the wall of shares that runs into the dark landscape). Then at the try-out: `/tmp/claude-0/s/737984279691/scratchpad/show_drift/<page>_try.png`.

**1. Blue is the market and its parts, everywhere.** `theme.css` has a new colour, `--mktp`. Rule:
- The Nifty 500, or the whole market, is strong blue (`--mkt`).
- A sector, a size, an index, a company of the market is blue too: `--mkt` where the Nifty 500 itself has no mark in that picture (as on the Dashboard); `--mktp` where it has. A second series beside it (last month, a year ago, profit beside price) in a weaker strength of the same blue, or hollow.
- Ink stays for: axes, the reader's own share or slider, thin marks for "the middle", words, what is hatched or dashed because it was worked out afterwards may take blue strokes.
- No blue for buttons, links or "up". Nothing may be told by colour alone: names and figures stand beside.
- The foot's "What the marks mean" and every "How to read it" that names a colour ("grey bar", "without colour") say what is now true.

**2. One large scene over the whole width.**
- *Sectors:* the map of all sectors. Its heading and words above it in two columns, the picker beside the heading, the map over the full width of the page (about 1260 px), 520 to 600 px high, names larger, the squares' sizes true to scale, the trails visible. It may stand on its own tinted ground. On the phone the list stays first; the map keeps its place in the page and uses the full screen width.
- *Indices:* the 104 indices and when each last set a record: four groups of piles, over the whole width, 420 to 560 px high, each square large enough to be touched and named, the Nifty 500's line strong. The six sizes stand above or below it, not squeezed beside it.

**3. Fewer words on the phone:** at most 115 a screen on average outside folds (now Indices 136, Sectors 125). Move second and third explaining sentences into the folds that are there, or show them from 768 px up only. Whatever a reader needs so as not to be misled stays: "it describes, it does not say who leads next", "prices only". List in the notes each sentence you moved.

**4. First real picture on the phone** within the first screen and a half (about 1,250 px): a picture, not only a table with bars.

Everything else as it is: order of parts, headings, figures, folds, links, tabs.

**Checks, all to 0:** the page's own scripts (`check_figures.js`, `check_touch.js`, `press`/`check_press`, `theme_check.js`; adjust a check only where it asks for the old colour, and say so) · `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280` · `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html` · nothing wider than the screen at 320, 390, 768, 1024, 1280, 1440 · labels neither cut nor on another, by day and by night. Then `node /tmp/claude-0/s/737984279691/scratchpad/drift/one.js /absolute/page.html`: colour at least 1.0% on the computer, one picture over the whole width, words as above.

Deliver the page, `src/`, `shots/` (computer and phone, whole, in parts; one by night), and `s365_notes.md` (at most 2 KB: what changed, sentences moved, figures of one.js, what you are least sure of). At most one browser at a time, about 60 commands, each under a minute. No git, no other agents, no web. Reply in at most eight lines.
