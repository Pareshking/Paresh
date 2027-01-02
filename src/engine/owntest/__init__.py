"""A reader's own test on the Backtest page (S385, S388): 67 settings, one account, what is left after costs and tax.

    settings.py   what a reader can choose, and the plain numbers it stands for
    files.py      the files a list's panel is made of: panel(list), level(index)
    panel.py      one list's prices and what a review reads from them, kept between runs
    account.py    one account run through the years: orders, waiting at a price limit, lots and tax
    results.py    the figures the page shows of one run
    measures.py   what a run was worth for its swings, its spans, its falls, and how sure its lead is

Nothing here is read by the ranking, the live record or a practice book: they run backtester.run_backtest, which this package leaves
as it is and is checked against (tests/test_own_test_engine.py).
"""
