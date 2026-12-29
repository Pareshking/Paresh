# Brief: a layout sample of the Portfolio page

Three designers each make a rival sample. The user picks parts from the three; then one finished page is built. So this is a **sample of layout, not a finished page**: real figures and real charts, no behaviour. The rules are those of the Market samples; what is new is below.

**The page.** A reader has seen the Dashboard's list of 20 shares and wants to know: what is this portfolio, how has it really done, and how far can I believe it? One click from the Dashboard. You have not seen an older Portfolio page and must not look for one, at its code or its address.

## What you start from

1. `work/theme/THEME.md` first, then `work/theme/src/` (copy what you need into your folder, write nothing there). The look is settled: you compete on content, order, and which picture answers which question. No colour or font size of your own. Blue is the market, orange the list, **no colour for gain or loss** (a minus sign and the side of the line say it), **dashed = worked out afterwards, never recorded**.
2. The final Dashboard: `stage6/computer/01.png`, `stage6/computer/09.png`, `stage6/phone/14.png`, words in `market_step3/dashboard_text.txt`. Do not tell the same thing again; a figure on both must be the same.
3. The finished Market page, the nearest relative of yours: `work/market_page/shots/`. A reader must feel at home between the three.
4. `pf_ac_step3/approved.json`, entries of the Portfolio page: **the only place your figures and sentences may come from.** Read first what no one may write.
5. `work/pf_fund_manager/one_table.md`: the specialists' questions in their order. Where the statistician differs, he is right.

## What must have a place

- Every row of the one table: open, folded, or left out with the reason.
- **The parts the user has already placed here; none may be left out:** return since 1 January, split into worked out (January to September) and live; months ahead of the market, split the same way; sectors by strength over 6 months and 1 month; is each holding's sector gaining or fading; days to sell the least traded holding.
- **Three kinds of result, never one line:** the years before the record (the site's own engine), January to September 2026 (worked out in October), and the live months since October. A reader who sees only the picture must not mistake one for another.
- The bad year 2025 stands where nobody misses it, not in a fold.
- The switch between the three portfolios (Total Market, Nifty 1000, smaller companies): where it stands, and what the page looks like for a portfolio with two months of record. Draw the first screen for that case as well.

## Rules

- The first screen answers, on the phone too: how has it done, against what, and how much of that was really lived through?
- No forecast, no advice, no "buy" or "sell" as a hint. Plain words. Each warning beside its figure. Fewer than ten cases: the count is in the sentence.
- Every date chart answers to touch later: its reading line has a fixed place, filled with the latest value.
- Phone: one column, tabs at the bottom left, nothing wider than the screen, a long page is fine.
- No price website, data vendor or company logo.

## Deliver, in your own folder

`sample.html` (opens from disk) · `shots/` as for Market: `computer.png`, `phone.png`, both `_open`, and the closed ones cut into screens (1440 x 900, 390 x 844), device scale factor 2 · `notes.md`, at most 4 KB: the idea in three sentences; one table with a row for each question and each of the user's parts, where it stands and what kind of picture; what touching each chart gives; what you are least sure of · a script that compares every printed figure with `approved.json`: none may differ.

Look at your own pictures twice, critically, and mend what you see. About 40 commands, each under a minute, at most two browsers at a time; save early. No git, no other agents. Reply in at most ten lines: the idea, the strongest section, the weakest, what you left out.
