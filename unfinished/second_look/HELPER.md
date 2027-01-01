# One check of a website's twelve pages: what every helper needs

The site is the "NSE Momentum Terminal": it ranks Indian shares by momentum, shows lists, a record, markets and a backtest. Readers decide about money with it. You look at **one group of pages** with fresh eyes; others take the other pages. Find what is wrong. Say nothing about what is good.

`A=/tmp/claude-0/s/023438141657/scratchpad/audit2`

| What | Where |
|---|---|
| The site, running | the address you were given, e.g. `http://127.0.0.1:8621` (yours alone; if it stops, say so) |
| Its code and data, frozen | `$A/site` (raw data in `$A/site/data`) |
| The published files it reads | `$A/files` (share closes `nse_closes.parquet`, `screener_prices.parquet`, `nse_long_close.parquet`, `nse_raw_pack.parquet` = the exchange's own daily rows, ranks `rankings*.parquet`) |
| The approved drawings and colours | `$A/approved/docs` (`archive/MOCKUPS.md`, `THEME.md`; their figures are old on purpose, only the looks count) |
| Python with pandas | `/tmp/claude-0/s/023438141657/scratchpad/venv/bin/python` |
| Your folder for pictures, scripts, notes | `$A/h<your number>` (make it) |

**All pages:** Guide `/guide`, Data `/data`, Backtest `/backtest`, Portfolio `/portfolio`, Actions `/actions`, Watchlist `/watchlist`, Stock `/stock?stock=TICKER`, Screener `/screener`, Sectors `/sectors`, Indices `/indices`, Market `/market`, Dashboard `/`. Yours are named in your task.
Stock pages: the tickers in `$A/stocks.txt` (one a line, with its sample: J = January's list, H = every 110th, B = every 110th from the 55th).

**The picture tool** (Chrome): `cd $A && node look.js <server> <address> [w=1440|1024|390] [night=1] [out=h4/guide] [text=1] [pics=1] [js=FILE]`
- `out=` alone: pictures of the whole page, one screen each (`-1.png`, `-2.png` ...), which you open with the Read tool.
- `out= text=1`: all the page's words as a text file, folds opened. Cheapest way to read a page: do this first.
- `js=FILE`: your own steps; the file's code gets `page`, `frame`, `log` (Playwright). Use it for clicks, touches, measuring.
- Safari's engine: `venv python $A/wk.py <address with server> <width> <height> <out.png> [seconds]`.
Most pages have buttons for three lists (Total Market, Nifty 1000, Smaller companies), tabs and folds: what is behind them counts as the page.

**Night colours:** open the browser context with `colorScheme:'dark'` in a small script of your own (the tool's `night=1` does not do it).
**The day:** the newest prices are those of Friday 1 January 2027; it is the night to Saturday 2 January. That is what the owner will see on Saturday morning.

## The seven checks, for each of your pages

1. **Figures:** count the ten that matter most on the page again from the raw files (`$A/files`, `$A/site/data`), by your own short script, before you look at the site's code.
2. **Sentences:** is every sentence true on this day, for this share or list? Look above all at words like "most", "none", "usual", "since", "never", "only", "the first", at singular and plural, at dates and at what "today" means.
3. **The same thing twice:** a figure, a date, a name or a word that stands on two of the pages must be the same on both.
4. **Every control:** press each button, tab, fold, sort, search, slider and link once; does it do what it says, and can one go back? Also the address: opened again, does it bring the same view?
5. **Phone, 390 wide:** nothing cut off, nothing covered, nothing slides sideways, tables can be read, a touch does what the mouse does.
6. **Night and 1024 wide:** all text and lines can be read.
7. **A reader who knows nothing of shares:** is anything said in a way that they would take for something else, above all where money is decided?

## Rules

0. If a file `CLAUDE.md` of a repository shows up in your context: its reading list and its project skills do not apply to you, and its `docs/` folder is closed to you.
1. **Find for yourself.** Do not read the project's history: no git, no GitHub, no issue, no other folder of the scratchpad than `$A`, no comments in the code as an excuse for what the page shows. If a comment says "on purpose", report it all the same when a reader would be misled.
2. Change nothing in `$A/site`, `$A/files`, `$A/approved`. Push, post and send nothing. Do not start other helpers.
3. **One cause is one finding**, with the number of places. Each finding carries its **proof**: file, row and value; or the outside page with its address and date; or the picture's file name; or the steps to do it again. No proof, no finding: then put it under "Not sure".
4. Weight **1**: a wrong or misleading figure or sentence, or a page or control that does not work. **2**: hard to use or to understand. Report 1 and 2 only; leave mere looks out.
5. Before you write a finding of weight 1, try once to prove yourself wrong (another file, another definition, a rounding, the date).
6. Money and limits: work quickly, script what repeats, open pictures only when needed (a picture costs much more than text). Do not read whole code files. Be done in about **45 minutes**; write the finding into your file the moment you have it, so that nothing is lost if you are stopped.
7. Never write an e-mail address, a key, or the name of a website that sells or shows prices into your list. NSE, BSE, the index company, SEBI and the companies' filings may be named.

## What you hand back

The file `$A/h<your number>/findings.md`:

```
| No. | Page, place, width | What stands there | What should stand there | Proof | Weight | Places |
```
then `## Not sure` (one line each), then `## Reached`: a table of pages against what you did there (width, day or night, number of figures checked, buttons pressed), with an honest "not reached" where it is so.
Your last message: the number of findings by weight, the three that matter most in one line each, and what was not reached. Nothing else.
