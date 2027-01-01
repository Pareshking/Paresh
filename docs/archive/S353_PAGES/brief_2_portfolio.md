# Brief: the Portfolio page, first round

Read `studio/BRIEF.md` (the rules of the room) first: they all hold, "you must not look at the older site" above all. Then `studio/data/README.md`, `studio/data/portfolios/facts.md`, and `studio/portfolio_step2/traps.md` (known traps in the files). Nothing else.

The site ranks Indian shares by strength every evening and keeps **model portfolios** of 20 shares each by fixed rules: paper money, monthly check, a record in the open. The page is called **Portfolio**. A reader opens it to see one such portfolio whole: what it holds, how it has done, what it risks, and whether its record deserves trust. They may be thinking of following it with their own money, or they follow it already.
You have not seen any page of the site, old or new. Do not look for one.

**Your task:** from your own field, what would this reader ask here, and what does our data answer? At most **15 items**, best first. The portfolio picked from the Total Market is the main case; say where another one (Nifty 1000, smaller companies, all combined) answers differently.

Besides the README's files you get, within about ten minutes, `studio/data/portfolios/detail/`: `trades.csv` (every trade: entry, exit, prices, the rule that sold it, return), `rebalance_lines.csv` (bought, sold, kept, each month), `daily_value.csv` (value after costs day by day, Nifty Total Market and Nifty500 Momentum 50 beside it), `holdings_now.csv`. Start with the other files.

For each item:

1. **The question**, in the reader's words.
2. **The answer today**, with figures and dates you computed yourself.
3. **What is normal**: against what must it be read (the market, a momentum index, companies of the same size, its own past, chance)?
4. **What it does not tell** (one line).
5. **How to show it** (one line: sentence, line, bars, table), and how often it changes.
6. **How sure** you are, 0 to 100, and the file(s) used.

Know before you start:
- Nine of the eleven finished months (January to September 2026) were **worked out afterwards** from the rules; October and November were recorded as they happened. A figure that mixes both must say so. Eleven months are one short stretch: say plainly what that can and cannot show.
- From the list of 30 December the selling rule changes (facts.md). Trades closed until then fell under the old one.
- In January a second practice portfolio starts, and the record passes one year. An item that needs either is welcome: say what it will show and from when.

End with three short lists: what a reader would ask and our data cannot answer; ideas you tried that failed; what you did not check.

## How to work

- **Write each item to your file as soon as it is checked**, not at the end: `studio/work/pf_<your role>/list.md`. Someone may have to go on from your file alone.
- Be frugal: about 30 commands, short output, no web. Reuse what one script computed (save it in your folder).
- Anything about "after" or "ahead" needs the number of separate periods, not of overlapping days. Twenty shares in one year are few: test against luck where you can (random lists of 20 from the same ranking, the same months, costs taken).
- Name no price website or data vendor; say "the exchange", "our price file". No forecast, no advice to buy or sell.
- Do not read the other specialists' folders. Do not touch git. Do not start other agents.
- Finish with a reply of at most ten lines: the three strongest items, the weakest, what is unchecked.
