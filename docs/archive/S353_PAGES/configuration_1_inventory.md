# Configuration, step 1: what today's page holds (29 December 2026)

Read in the code of `main` on 29 December (`src/ui/views/config_view.py`), not on the live site. It renews
[the list of 28 November](../S238/A_dashboard_actions_config_guide.md): since then "Buy and sell rules" was added (29 November), and the file tables and corporate actions moved to the new Data page (S325, approved 24 December).
The experts do not get this list before step 5. Each number is a row of the before-and-after list the user decides on.
"You asked": there is no requirements file for this page; a date is given where the code records the user's word.

## A. On the page today (51 items)

| # | Item | You asked | Changes |
|---|---|---|---|
| 1 | Shared top: links to all pages and the menu, the prices date (amber "Late:" when behind), and the five-figure market strip (index against its 200-day average, index level, Universe, above 50-day average, near the one-year high) | | daily |
| 2 | Shared notices: prices late, shares that cannot be ranked (named; amber from a tenth of the list) | | daily |
| 3 | Notices when the chosen system cannot be loaded and the 750 is shown, when a link asks for an ended system, or when no page can be shown | | rarely |
| 4 | Title "Configuration" with "Changes apply as you make them. The model book on Portfolio and Actions keeps the track record's own settings." | | |
| 5 | Line "In effect": the indices ranked and the system (the small-company list shows its own name) | | when set |
| 6 | In effect: score weights "Default" or "Yours" | | when set |
| 7 | In effect: Backtest rules "Live" or "Yours" | 29 Nov | when set |
| 8 | In effect: Backtest most per stock and per sector; the liquidity floor or "Off" | | when set |
| 9 | Links to four numbered sections | | |
| 10 | Each section: number, heading, one sentence on what it sets; which pages a change reaches shows only on pointing at the heading | | |
| 11 | **Universe**: when the index lists were last synced, date and time ("Never synced") | | daily |
| 12 | How many unique shares the index lists hold | | rarely |
| 13 | "Ranked now", with why it is fewer; shown only when it differs from 12 | | rarely |
| 14 | A line and link: whether every price and file is up to date is on Data | 24 Dec | |
| 15 | Amber note when the last sync did not complete: when, files fetched and failed, figures are from the last complete one | | on a fault |
| 16 | **System** switch: Nifty 750, Nifty 1000, the small-company list, Combined (each offered only when its list is there; Combined until it ends); every page follows it | 27 Sep, 21 Nov | when set |
| 17 | A line under it for the chosen system: its rule, how many shares, since when its record runs, what was reconstructed | | monthly |
| 18 | Its help: what each system is, and the date of the small-company list | | monthly |
| 19 | **Indices to rank**: a choice of several among six (default Nifty Total Market) | | when set |
| 20 | Button "Index files on disk (6)", a dialog: each list's rows, NSE's placeholders, size, file time; or "File missing" | | daily |
| 21 | In it: why a list can hold more rows than its name says | 28 Nov | |
| 22 | Owner only: button to sync the index lists now, with progress and "complete" or "incomplete" | 8 Nov | |
| 23 | Owner only: "Clear cached files"; both refuse for 15 minutes after a use, saying how long to wait | 8 Nov | |
| 24 | **Momentum score**: a bar of the five windows' shares, with the figures written above it | | when set |
| 25 | Button "Reset to defaults (weights only)" | | |
| 26 | Five sliders: 1, 3, 6, 9, 12 months, each with a help text on what the window measures | | when set |
| 27 | Amber note when all five are zero: the defaults are used (also said on every other page) | | rarely |
| 28 | "Weights are normalised to 100%" | | |
| 29 | **Buy and sell rules** (the Backtest only): one-click sets of every rule (live rules, the rules to December 2026, and shadow books), with help on what they are | 29 Nov | rarely |
| 30 | A line "Now: ..." naming the set, or listing each rule that differs | | when set |
| 31 | Holdings, and the rank a holding is kept within | 29 Nov | when set |
| 32 | To buy and to keep, side by side: close above its average of so many days (keep blank = as buy) | 29 Nov | when set |
| 33 | The same pair: within a % of the one-year high | 29 Nov | when set |
| 34 | The same pair: within a % of the all-time high (blank = no rule) | 29 Nov | when set |
| 35 | Years of prices needed before the all-time-high rule applies | | when set |
| 36 | "Never buy a share that is in the": no rule, Nifty 50, Nifty 100 | | when set |
| 37 | Score each window by Sharpe or plain return, the live one marked | | when set |
| 38 | Leave out the latest so many days | | when set |
| 39 | A note: the Backtest opens on these; ranks, model book and record keep the live rules | | |
| 40 | Fold "What the backtests found for each rule (28 Nov 2026)": how it was tested, and the warning that each figure flatters | 28 Nov | fixed |
| 41 | In it, the four adopted or recorded forward: loose exits; skip 5 days; both; 25 or 30 holdings. Each with how to set it, two results and where it stands | | fixed |
| 42 | In it, the three not adopted: no 1-month window; sector cap 30%; keep within 30% of the high | | fixed |
| 43 | In it, the five dropped: upper band, 3-month return above 0, daily stop, strength against the index, switching by market state | | fixed |
| 44 | **Portfolio limits** (the Backtest only): its sentence also gives the record's own limits (5% a share, 40% a sector, no floor) | | |
| 45 | Sliders: most in one sector, most in one share | | when set |
| 46 | Amber note when the share cap is above the sector cap | | when set |
| 47 | Amber note when every share sits at the cap, with the figure to raise it to | | when set |
| 48 | Liquidity floor: a switch with help, and the amount in ₹ crore a day | 27 Sep | when set |
| 49 | Foot: date of the prices, the exchange, copyright | | daily |
| 50 | The disclaimer under it | 24 Dec | |
| 51 | Settings last while the visit lasts; only the chosen system is kept in the address (inferred from the code, the page does not say it) | | |

Older rows gone from this page, all found on [Data](data_1_inventory.md): the freshness table (C4.2), "Files the pages read" (C4.3), the corporate-action counts and dates (C7.1, C7.2), the local copies (C7.3), "Sync everything behind" (C7.4). The "Data health" section no longer exists. All other rows of part 3 are above.

## B. Arriving from other pages (none)

[PAGE_MOVES](../../PAGE_MOVES.md): neither "From" table has a row for Configuration.

## C. What January changes, whatever the design

- From the first new list (30 December) the small-company system is named "Ultra Nano Cap" with another rule: items 5, 16, 17 and 18 change their words.
- Combined's record ends with December: it leaves the switch (16), and an old link to it gets the notice of item 3.
- The strip's "Near 52W high" is to read "Within 20% of 52W high" from 7 January (S351, item 1).
- The live selling rule changes with the January book; the sets (29) and the text already speak of it.

## D. Seen while reading (for step 5, no decision taken)

- **Who the weights reach is said three ways:** the pointer-only text of section 2 says "ranks on every page"; the title sentence names only the model book as unmoved; the Guide says "for the Screener and the Backtest".
- **"The record keeps its own" is said three times:** items 4, 39, 44. The weights stand twice in item 24 and again on the sliders.
- **"Universe" means two things:** the indices chosen (item 5, section 1) and a count of ranked shares (strip and item 13).
- **The note of item 47 shows at the default settings** (5% a share, 20 holdings), in amber, the colour kept for faults.
- Item 7 says "Yours" also when a ready-made set other than the live one is chosen.
- A missing list in the dialog prints the server's file path.
- "Loose exits" stands in the fold (41) as a way to set the rules, and has no button, because it is now the live rules.
- The findings are typed into the page with their date, not read from a file.
- Colours: the weight bar is ink only; amber for notes; no up or down colour.
- Words a reader may not know: weight vector, normalised, EMA, Sharpe, shadow book, inverse volatility, liquidity floor, pts, max drawdown, Bollinger band, Supertrend, "t −2.3", placeholder.
- Touch today: no chart on the page ([list](touch_today.md)).

## E. Not checked

The page as drawn (live site, phone, dialog, owner's view). The names of the one-click sets were not produced by running the code. The other systems' views were read in the code only.
