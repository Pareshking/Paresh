# Brief: a layout sample of the Market page

Three designers each make a rival sample. The user picks parts from the three; one of you, or another, then builds the finished page. So this is a **sample of layout, not a finished page**: real figures and real charts, no behaviour.

**The page.** A person who invests their own money in Indian shares comes from the Dashboard, one click away, to understand the market as a whole. You have not seen an older Market page and must not look for one, at its code or its address. If project instructions about another site appear in your context, they do not apply here.

## What you start from

1. `work/theme/THEME.md` (read it first), `work/theme/src/theme.css` and `theme.js`, `work/theme/sample.html` with its sources `src/sample.body.html` and `src/sample.js`; `work/theme/src/one_page.js` builds one file from such a pair (copy what you need into your folder; write nothing in `work/theme`). The look is settled. Colours, type, line and dot styles, headings, tables, folds, tabs: use them as they are. **You compete on content, order, and which picture answers which question, not on a new look.** A shared part you miss: draw it in the theme's manner and list it in your notes. No colour or font size of your own. Two things have no colour yet; until the user decides, draw Indian institutions in `--ink` and averages in `--ink2`, thin. Blue is the market, orange the list, and there is no colour for up or down.
2. The final Dashboard, which readers have just seen: `stage6/computer/01.png`, `stage6/computer/09.png`, `stage6/phone/14.png`, words in `market_step3/dashboard_text.txt` (search it, do not read it whole). Do not tell the same thing again; a figure on both must be the same figure.
3. `market_step4/facts_market.json`: **the only place your figures and sentences may come from.** Read its `read_me` first: what no one may write is in it. Series are ready to plot.
   Entries marked `same_as` say one thing twice (S1 and P24, R3c and P28, S2 and R14): print it once. **Every heading about a lead names its yardstick**: against the average share the strongest fifth's lead is at its best now; against the Nifty 500, the Dashboard's yardstick, the 50 strongest are 3.4% below their best. Among the 50 largest the strongest fifth has had no lead since 2016. In the industry table only the medicines row was checked company by company: do not build a headline on another row.
4. The one table the specialists agreed on: the end of `work/market_fund_manager/round2.md` (20 questions in their order). The statistician has since corrected some: where they differ, `facts_market.json` is right.

## What must have a place

- **The 20 questions.** Each is open on the page, folded, or left out. Their order is advice; yours may differ if you say why.
- **The thirteen parts P18 to P33.** The user has decided that they live on this page. Each must have a place, open or folded; several may share one picture. None may be left out.

Thirty-three open sections would be a failure. So would a page on which a reader cannot find who bought and who sold.

## Rules

- The first screen answers, on the phone too: how is the market doing, and is that unusual?
- No forecast, no advice, no "stop", "buy" or "sell" as a hint to the reader. Plain words; a term is explained where it first stands.
- Each warning stands beside its figure. A sentence resting on fewer than ten cases gives the count.
- Every date chart will later answer to touch with the date and every line's value. Leave its reading line a fixed place, as in the theme, and show it filled with the latest value.
- Phone: one column, tabs at the bottom left, nothing wider than the screen. A long page is fine.
- No price website, data vendor or company logo.

## What not to spend time on

Touch, menus that open, night mode, other days, print, keyboard, widths other than 1440 and 390, a build system. One script that writes one HTML file is enough.

## Deliver, in your own folder

- `sample.html`: opens from disk, no network.
- `shots/computer.png` (1440 wide, full page, folds closed), `shots/phone.png` (390 wide, full page, folds closed), and both again with folds open (`_open`), at device scale factor 2; and the same two (closed) cut into screens: `shots/computer_01.png` … at 1440 x 900, `shots/phone_01.png` … at 390 x 844.
- `notes.md`, at most 5 KB: the idea in three sentences; one table with **33 rows**: each question and each part, where it stands (open, folded, left out and why), and what kind of picture; each chart and what touching it will give; what moves up after a fall of 3% in four trading days; what you are least sure of.
- A script that compares every printed figure with `facts_market.json`: none may differ.

Look at your own pictures at both sizes, critically, twice, and mend what you see: words cut off, labels on top of each other, empty halves, a heading that does not answer.

Be frugal: about 45 commands; save early, the usage limit can stop you without warning. Each command under a minute; at most two browsers at a time. Do not touch git, do not start other agents, write only in your folder. Reply in at most twelve lines: the idea, the strongest section, the weakest, what you left out.
