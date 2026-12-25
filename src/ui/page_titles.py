"""The app's page titles, in menu order: one tuple for the menu and both QA probes (S264 C11-002).

Nothing is imported here, because the probes run where only requests and playwright are installed
(v1-production-qa, v1-cold-start-probe). app.py's st.Page list declares exactly these, in this order
(tests/test_qa_tab_list_matches_the_app.py); the probes click them by name.
"""

PAGE_TITLES = ("Dashboard", "Actions", "Screener", "Portfolio", "Market", "Indices", "Sectors",
               "Watchlist", "Backtest", "Configuration", "Data", "Guide")
