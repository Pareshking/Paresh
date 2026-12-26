# NSE Momentum Terminal

A Streamlit site that ranks Indian stocks by momentum, shows a model book with its monthly buys and sells, keeps a
track record that is never rewritten, and backtests the same rules on NSE prices from 2010.

**New here, or a new Claude session? Read [`CLAUDE.md`](CLAUDE.md) first.** It says which document each task needs.
What is open is in [`docs/TODO.md`](docs/TODO.md); who is working on what is in [`docs/HANDOVER.md`](docs/HANDOVER.md).

## The strategy

One set of rules, `TRACK_RECORD_CONFIG` in `src/engine/track_record.py`, for every system:

| Rule | Setting |
|---|---|
| Score | Return over volatility for the last 1, 3, 6, 9 and 12 calendar months, each compared with that day's index members, weighted 10/30/30/20/10. No month is skipped |
| Filters | Above the 50-day EMA, and within 20% of the 52-week high |
| Book | 20 stocks. From the January 2027 book a holding stays while it ranks in the top 90, closes above its 200-day EMA and is within 20% of its 52-week high. Before: the top 40 and the 50-day EMA |
| Sizes | 5% a buy, winners run to 15%, everything back to its target in March and September; at most 40% in a sector |
| Timing | From the January 2027 book: ranked at the month's second-last close, bought at its last. Before: ranked at the last close, bought at the next one |
| Costs | 30 bps a round trip. Figures are before tax unless a page says otherwise |

From January 2027 there are three systems, Nifty 750, Nifty 1000 and Ultra Nano Cap; Combined ends with December 2026
([`docs/THREE_SYSTEMS.md`](docs/THREE_SYSTEMS.md)). The score is not an annualised Sharpe ratio and should not be read as one.

## The pages

Dashboard, Actions, Screener, Portfolio, Market, Indices, Sectors, Watchlist, Backtest, Configuration and Guide
(`_PAGES` in `app.py`). The Guide explains the method to a reader.

- **Portfolio and Actions** read the track record's own replay. They never pick or weigh a stock themselves.
- **The track record** is saved once a month, on the 1st to 5th, and a saved month is never recalculated
  ([`docs/TRACK_RECORD.md`](docs/TRACK_RECORD.md)). Months before October 2026 were worked out afterwards, so they are weaker evidence.
- **The Backtest** is separate and can be set by the reader. By default it runs the record's rules on the Nifty 500 since 2010.

## The data

Screener's prices first, NSE's own closes where Screener has none; no Yahoo. Jobs in `.github/workflows/` collect them each
night, publish to Cloudflare R2 and rank every system before the site reads them.

- How the data is checked: [`docs/DATA_CORRECTNESS.md`](docs/DATA_CORRECTNESS.md), the first read for any work on data.
- How a price is made: [`docs/PRICE_PIPELINE.md`](docs/PRICE_PIPELINE.md). Which file is where: [`docs/DATA_CATALOGUE.md`](docs/DATA_CATALOGUE.md).

## The code

| Folder | What |
|---|---|
| `app.py`, `src/ui/` | The site: pages in `src/ui/views/`, the look in `src/ui/tokens.py` ([`docs/THEME.md`](docs/THEME.md)), page structure in [`docs/UI_ARCHITECTURE.md`](docs/UI_ARCHITECTURE.md) |
| `src/engine/` | Score, backtest, model book, track record |
| `src/loaders/`, `src/storage/` | Reading prices and lists; R2 |
| `scripts/` | The nightly jobs, audits and checks; `scripts/research/` holds the studies behind past decisions |
| `cloudflare/clock/` | The outside clock that starts the evening price run on time |
| `data/` | Lists, records and small files the jobs write. Never edited by hand |
| `docs/` | Working documents. Closed reports are in `docs/archive/`: search it, do not read it |

## Running it

Python 3.14. Every package is pinned in `requirements.txt`, which `uv pip compile` writes from `requirements.in`.

```bash
pip install -r requirements.txt
streamlit run app.py

pip install -r requirements-ci.txt
python scripts/fetch_nse_closes.py
python -m pytest tests -q -n 4 --dist worksteal
ruff check
```

Two rules that are easy to break:

- **Give every keyed widget an explicit value and read `cfg_*` settings through `src/ui/widget_state.py`.** Streamlit forgets a
  widget once its page is left (`tests/test_config_sliders_carry_explicit_values.py`).
- **Do not take pyarrow 25 or later** while Streamlit Cloud forces an older one; the reasons are in `requirements.in`.

## Disclaimer

Not investment advice. This is a personal website, for my own use: a test of a rule-based (quant) strategy. I am not
registered with SEBI as a research analyst or an investment adviser. The ranks, the lists, the model book and every “buy” or
“sell” here are what the test’s rules give, not recommendations: do not use them to buy, sell or hold any share. The returns
of the model book and the backtests are on paper, and past returns do not promise future ones. Prices and figures can be late
or wrong. Shares can lose you money: do your own research, or ask a SEBI-registered adviser, before you invest.
