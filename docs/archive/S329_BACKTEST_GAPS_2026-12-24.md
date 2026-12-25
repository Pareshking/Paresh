# What the Backtest page lacks for deciding rules (24 Dec 2026)

User: "Check few Backtest on web, may be we are missing many inputs or /and outputs required for in depth back test to fix strategy". An agent read our page,
the engine's arguments and the public pages of ten tools; its web quotes came through a summarising reader. Nothing is built yet.

**A fault found on the way** (read in the code, `backtester._exit_reason`): a sold stock carries only the first rule it broke, and the average is looked at before the
52-week high. A stock that broke both reads "Trend Breakdown", so S243's "52-week-high sales, 20 of 1,581" is too low. S327 section 11 counts all rules broken: on
today's rules 113 sales broke the high alone and 996 broke both, of 7,738 on five review days.

| Order | To add | Who has it | Ours today | Why it decides a rule |
|---|---|---|---|---|
| 1 | Was each sale right: every rule broken, the stock's next 1 and 3 months against its replacement | TradingView shows the signal; nobody the after-sale | First rule only | Tells which exit rule earns its cost |
| 2 | Two rule sets side by side: years, halves, rolling, falls, turnover, after tax | Portfolio Visualizer (three) | Research scripts | Every recent decision was rule against rule |
| 3 | Five review days: average, lowest, highest, days ahead | Portfolio123 (many start dates); Quantpedia found 348 bps between days | Research scripts | Skip 5 looked 4.3 points better on one day, not on the others |
| 4 | Rolling 1, 3 and 5 years: median, worst, share ahead | Portfolio Visualizer | Research scripts | Long 20 failed only here |
| 5 | Holdings as a share of the list, a floor in that year's money, skip the most traded | None seen | Fixed numbers | Fixed numbers gave two wrong readings (S317, S327) |
| 6 | Neighbouring settings, how many rule sets were tried, the odds of luck | QuantConnect, AmiBroker; Bailey and Lopez de Prado | Research scripts | A plateau or a fluke |
| 7 | Selling on trigger, with interest on idle cash and money invested over time | Portfolio Visualizer | Weekly and fortnightly only | S327 section 11's lead |
| Later | Cost by traded value; best and worst point during a trade; profit from the few best trades; delisted holdings marked down; results by rank group | Portfolio123, TradingView, pyfolio | None | Partly |
| Skip | Shuffled-trade Monte Carlo, VaR, Ulcer, K-ratio, rolling beta | Most | None | Look good, decide nothing; AmiBroker warns the shuffle understates falls when trades overlap |

After tax for any rule is part of 2 and needs the owner to reopen his "no after-tax figure for custom runs". The page takes 11-12 seconds now, so 3 and 6 would be
worked out weekly and stored, as `build_backtest_reference.py` does.

Ours and not seen on most: dated index lists with leavers (Trendlyne tests on today's constituents), after-tax on the default run, an error range on the Sharpe, and a list of what was not checked.

Sources: portfoliovisualizer.com/backtest-portfolio and /tactical-asset-allocation-model; quantconnect.com/docs/v2/cloud-platform/backtesting/report and /optimization/results;
portfolio123.customerly.help (13770, 13612, 65080, 13753); amibroker.com/guide (h_report, h_walkforward, h_optimization, h_montecarlo); tradingview.com/support/solutions/43000764138;
github.com/ranaroussi/quantstats; github.com/quantopian/pyfolio; quantpedia.com/the-tranching-dilemma; capitalmind.in/insights/momentum-investing-basics-india;
help.trendlyne.com (84000395898); davidhbailey.com (deflated-sharpe.pdf, backtest-prob.pdf); people.duke.edu/~charvey (P120, P138). Not readable: Streak's help, Trendlyne's result pages, StockEdge.
