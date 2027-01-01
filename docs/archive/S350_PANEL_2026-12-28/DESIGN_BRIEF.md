# Design brief: the dashboard

Read `BRIEF.md` first; its rules bind you too (a fresh pair of eyes: no older site, no guessing what it had).

**What to make.** The first page of a new site for people who invest their own money in Indian shares. It must be clean, up to date in its look, smooth to use and good to look at, on a computer and on a phone. Three designers each make a complete, rival page. You do not see the others' work. The best one will be built.

**What it is made from.** Four specialists read the data and a statistician tested what they found.
- `work/statistician/approved_facts.json`: **the only place your figures and sentences may come from** (42 facts, most with a series ready to plot). Read its `read_me`, `kinds` and `not_to_print`.
- `work/statistician/verdicts.md`: what matters most, how sure we are, and what was struck. Nothing struck may appear.
- `work/strategist/questions.md`, `work/quant_manager/needs.md`: what an investor asks on opening the page and what a fund manager needs. Use them for order and purpose, not for figures: some of theirs were corrected.

You choose what goes on the page, what stays off it, and the order. Forty-two facts on one page is a failure; so is a page that leaves an investor without an answer. Say why in your notes.

**It must**
- answer in the first screen, on a phone too: what happened, how my list stands, do I need to do anything;
- work on any day, not only today: think what each part shows on a dull day, on the day a new list comes out, when a figure is missing. Put this in the notes;
- keep results that happened live visibly apart from results worked out afterwards or replayed, and show each warning beside its figure;
- say how old each figure is, in one place where possible;
- use plain words; explain a term the first time; no jargon in a heading; no hype;
- never tell people by colour alone; readable contrast (WCAG 2.2 AA), keyboard focus visible, reduced motion respected, tap targets 44 px on the phone, no sideways scrolling of the page at 360 px;
- let the reader see any chart's exact values (hover, tap and keyboard).

**Deliver in your own folder in `work/`**
- `dashboard.html`: one self-contained file that opens from disk with no network: styles, script, data and any font inside it (open-licence fonts only; Inter is installed on this machine, others come from npm's `@fontsource` packages). Real figures only. Under 2 MB. Light theme must be finished; a dark one is a bonus. No company logos or marks of anyone. Do not name companies that sell market data.
- `shots/`: `desktop.png` (1440 wide, full page), `desktop_top.png` (1440 x 900), `phone.png` (390 wide, full page), `phone_top.png` (390 x 844), at device scale factor 2.
- `notes.md`, at most 7 KB: the idea in three sentences; each section with the question it answers and the facts used (ids); what you left off and why; how it behaves on other days; type, colour and spacing scale; what you are least sure of.

**Before you hand over:** look at your own screenshots at both sizes, critically, and fix what you see; twice at least. Check every printed figure against `approved_facts.json` with a script. Check in the browser: no console errors, no sideways scroll at 360, 390, 768, 1440. Playwright and Chromium are installed (`require('playwright')` works from any folder; do not install them).

Keep each command under a minute. Do not start other agents. Publish nothing.
