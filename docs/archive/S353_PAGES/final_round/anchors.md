# Names of the parts, for links from page to page (S371, step 7)

Addresses: the drawings' real files (`theme.js`, `toShare`), as `../fin_market/market.html#profit`, `../backtest_page/backtest_whole.html#trust`.

## The chosen list in an address: one spelling (S388, 31 December)
**`?list=total`, `?list=nifty1000`, `?list=small`** – the same three words on every page, written by every page. `total` is what a page shows when nothing is said, so it may be left out.
- Older words are still understood (a kept bookmark opens the same list): `tm`, `total_market`; `n1000`, `nifty_1000`; `smaller_companies`. Anything else: Total Market.
- In the theme, version 3 (`theme_ready.md`): `listWord(k)` gives the word to write for `tm`, `n1000`, `small`; `listAsked()` reads the address and gives `tm`, `n1000`, `small` or `null`.
- Done: Actions, Portfolio, Screener, Stock. The small pages: by their builder. **Dashboard: not yet.** It writes and understands only `nifty_1000`, `smaller_companies`; the other pages understand these. Its builder: `P0.get('list')` through `listAsked()` (its own names for the three: `total_market`, `nifty_1000`, `smaller_companies`), and `LQ` with the new words. Until then Stock's links to the Dashboard keep the old words (`DASHQ` in `fin_stock/src/stock.js`; one line to change after that).

## Group C
| Page, file | Parts one can lead to (a folded one opens by itself) |
|---|---|
| Market `fin_market/market.html` | `today` `wait` `profit` `changed` `money` `shares` `breadth` `mine` `back` `gap` `highs` `bysize` `usual` `large` `strong` `small` `stuck` `years` `kept` `start` `falls` `year` `saver` `gold` `signs` `ages` |
| Indices `fin_indices/indices.html` | `today` `left` `records` `styles` `behind` `list` `all` `past` `price` `dear` `one` `counted` `whole` `file` `profit` `quarters` `better` `clever` `best` `years` `measure` `falls` `ten` `ages` |
| Sectors `fin_sectors/sectors.html` | `list` `map` `listbox` `giant` `lift` `share` `profit` `past` `last` `months` `falls` `how` `ages` |
| Backtest `backtest.html` (`backtest_page/backtest_whole.html`) | `top` `expect` `rule` `falls` `years` `still` `start` `luck` `self` `tax` `buys` `before` `trust` and every fold (opens by itself): `f-expect` `f-rest` `f-nine` `f-cash` `f-months` `f-near` `f-halves` `f-cal` `f-meas` `f-roll` `f-stair` `f-lock` `f-yard` `f-all` `f-groups` `f-sell` `f-list` `f-chg` `f-tries` `f-found` `f-weights` `f-ten` `f-blind` |

## Group B
| Page, file | Parts one can lead to (a folded one opens by itself) |
|---|---|
| Screener `screener_page/screener.html` | `list` `map` `more` and the folds `f-lists` (the three lists) `f-moved` (what came and went in a month) `f-order` (own weights) `f-worth` (what a place is worth); choices in the address: `?sector=Healthcare`, `?list=nifty1000`, `?list=small`, `?held=1` (the list), `?mine=1` (the reader's), `?open=SAILIFE` (one row open) |
| Stock `fin_stock/stock.html?s=CODE` | `answers` `own` `life` `hundred` `profit` `pairs` `paid` `money` `owners` `traded` and the folds `rulefold` (the rules for it) `madefold` `backfold` `rdfold`; `&list=nifty1000` or `small` says from which list one comes; add `&from=watchlist` (actions, portfolio, …) and its way back names that page |
| Watchlist `small_pages/watchlist/watchlist.html` | `first` `due` `mine` (the list itself) `tools` (copy, paste) and the folds `mark` `split` `name` `cannot` |
| Data `small_pages/data/data.html` | `first` `split` (one share checked) `lately` `known` `age` and the folds `all` `half` `steps` `dividends` `still` `lists` `failed` `begin` `mistakes` `name` `nothere` |
| Guide `small_pages/guide/guide.html` | the ten questions `advice` `place` `rise` `goon` `in` `leave` `when` `record` `deep` `tax`; `made` (750 to 20) `sum` (one share's place) `more` `words`; the folds `rules` `formula` `averages` `new` `places2` `cash` `three` `others` `price` `low` `costs` `sell` `sizes` `profit` `loss` `before2021` `who` `charts`; the words `stuck` `pass` `onlist` `live` `workedout` `delivery` `splitoff` `deepest` …; add `?from=../watchlist/watchlist.html` before the `#` for "Back to where you were" |

## Group A
| Page, file | Parts one can lead to |
|---|---|
| Dashboard `fin_dashboard/dashboard.html` | `score` `days` `four` `p-res` `p-steps` `p-beads` (the shares one by one) `p-back` `p-lead` `market` `p-good` `p-usual` `p-lift` `depth` `p-strong` `p-rec` `p-jumpy`; choices: `?list=nifty_1000`, `?list=smaller_companies`. Its folds do not open by an address |
| Portfolio `fin_portfolio/portfolio.html` | `result` `who` `shares` `hold` `record` `lines` `falls` `doubts` `years` `luck` `sell` and the folds (open by themselves) `months` `made` `few` `turn` `others` `days` `four` `all` `trades` `sectors` `notheld` `mix` `together` `october` `below` `bumpy` `later` `check` `most` `alone` `tax`; `?list=nifty1000`, `?list=small` |
| Actions `fin_actions/actions.html` | `tonight` `yours` `mine` (the reader's own shares) `moves` `climbers` `since` `why58` `lookup` and the folds `dates` `twenty` `line` `all` `early` `done` `missed` `late` `acting` `amount` `new` (the rules from January 2027) `qualified`; `?day=check` with `orders`, `file`; `?day=after`, `?day=one`; `?list=nifty1000`, `?list=small` |
