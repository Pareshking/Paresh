# Designer B: the pictures carry the page

**The idea.** One colour, rani pink, means *your list*; ink means *the market*; ochre appears once, for profit. The words themselves are underlined in those colours, so the headline is the page's legend. Seven charts, each a different form because each answers a different question, and the reader goes down: answers first, then a dark band where everything is measured by how far it hangs below its own high.

## Sections, question, facts

| # | Section | Question | Picture | Facts |
|---|---|---|---|---|
| 1 | Headline, three answers, live chart | What happened? How does my list stand? Must I act? | Two lines, gap tinted by who is ahead, widest gap named, next list marked on the time axis | list_live_vs_index, other_two_portfolios, must_i_act, selling_check, data_main_index, bad_weeks_are_normal |
| 2 | Your 20 shares | Is one near a sale? Which moved? | Room left before the selling line, beside the move since 1 December | selling_check, december_holdings, since_1_december, hard_to_trade; stuck_shares (smaller list only) |
| 3 | A week this bad | Was that normal? | Every week since 2010 as a histogram | bad_weeks_are_normal |
| 4 | Dates | What is next? | Plain list | must_i_act, data_calendar |
| 5 | Big and small | Why is my list different? | Thickness is money, length is the move; market and list side by side | giants_carried_the_rise, list_is_small_companies |
| 6 | How deep | Is the market really near its record? Is a fallen share a bargain? | 494 dots hung by depth, your 20 opposite | index_hides_the_middle_share, beaten_down_shares |
| 7 | Expect deep falls | What could I have to sit through? | Dashed, hatched replay on the same depth scale as 6 | expect_a_deep_fall |
| 8 | Prices and profits | Were two flat years wasted? | Two lines, gap filled | profits_caught_up, data_valuations |
| 9 | What this page cannot tell you | Buy now? Does it work? | Text | bad_weeks_are_normal, three_months_say_little |
| 10 | How old each figure is | How fresh is this? | One table; the header date links to it | all |

The list menu in the bar redraws 1, 2, 5 and 6 for each of the three lists, always with that list's own start date.

**Live and replay.** Live is a solid line tagged "Live record". The replay is dashed and hatched, tagged "Replay, not a real record", in another section, and marks where the live record starts. January to September 2026 is not drawn; the footer says why.

## Left off, and why

- Rebuilt 2026 result (+44%): the figure most likely to mislead. Leadership and sectors: interesting, no action follows. Flows: say nothing about next month. Top of the ranking: invites trading between lists.
- Halved shares, single-share odds, how many shares, how long to hold, usual year, next month's range: good reading for another page.
- Patience table and strongest-shares history: hindsight, too persuasive here.
- Two lists nearly the same, price of the list (87 times), highs and lows: true, but one more number each.

## Other days

Headline and answers are assembled from states: level (under 1 point), ahead or behind, well ahead or behind (5 or more). The menu already shows three real states: level, level with two shares to sell, far behind with a stuck share. The states below are specified, not built.

- **Dull day:** section 3 becomes "An ordinary week", the marker sits in the tall bars. Nothing else changes.
- **List evening:** headline "New list: buy at Thursday's close"; section 2 moves up and becomes out, in, reason; the chart's pink mark becomes a line at the change.
- **Bad week (3% or more):** same histogram, marker far left; section 7 is linked from the first answer.
- **Figure missing:** the word "not available", never a zero. Example live now: choose Smaller companies, section 5 says no index is held for them.
- **Old prices:** the header date must turn into a warning when a session is missed. Not built: the page is baked, so it uses dates, never "today" or "tomorrow".

## System

- **Type:** Anek Latin (Ek Type, Mumbai; SIL Open Font Licence), one variable file. Headings 78% width, weight 700: 37 to 67 px, 30 to 46, 25 to 31. Text 17, answers 19 (17 on the phone), notes 15, chart labels 13 to 13.5. Level figures in columns.
- **Colour, light:** paper #F6F8F7, ink #10262D, market #17323B, list #C4176B, profit #A86400, marks #788B91. Dark band #0B2A33 to #071C23, list #FF6BA9. Dark theme included.
- **Colour checks:** list and profit pass the dataviz validator (colour-blind distance 11.8, 8 needed). The market ink is a deliberate neutral, so it fails that script's chroma test; its distance from the pink passes. Text 5.0:1 or better.
- **Space:** 4, 8, 12, 16, 24, 32, 48, 72, 96 px. Content width 1280.
- **Phone:** charts are redrawn: smaller dots in taller columns, size panels stacked, shorter labels moved into free space, holdings become two-line rows with the closest six first.
- **Exact values:** hover, tap, or arrow keys on every chart, plus "Show the numbers".

## Checks (scripts in `src/`)

- `check_figures.cjs`: 1,544 of 1,544. Every sentence with a figure is matched to its fact, every table row recomputed, for all three lists; no number on the page is missing from the facts. Three things are derived from approved series: the list's own four-day fall, the widest gap and its day, size weights of the other two lists.
- `check_browser.cjs`: no console errors and no sideways scroll at 320, 360, 390, 768, 1024, 1440 and 1920; tap targets 44 px; keys and tap work.
- axe-core: no violations, light and dark, wide and narrow. No screen reader was used.

## Least sure of

1. **"Nothing to do until 30 December."** `must_i_act` still calls two holdings under their 50-day average unclear; the later `facts.md` settles it (that alone sells nothing) and `selling_check` agrees. I followed those.
2. **The replay's low.** The text says 36% (a single day); the weekly series I plot reaches 34%. The chart says it has one point a week.
3. **The ringed middle share.** Only bands are held, so the ring marks the row it is in, and the label says so.
4. **Length on the phone:** about eleven screens. The first one is enough on most days.
5. Nobody outside this room has read the thick-and-long chart. If it confuses, plain bars plus one sentence would do.

## Sources read

Datawrapper, "What to consider when using text in data visualizations", 28 September 2022: direct labels, main message in the title, annotations moved or dropped on phones. Modern Web Guidance (October 2026): select, scrollspy, dark mode, form factor, motion.
