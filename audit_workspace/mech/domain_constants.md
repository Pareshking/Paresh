# Domain-constant census (non-test code; each line = file:line: text)

## pattern: `\b252\b`
```
research/compare_existing_vs_profile2.py:204:    high_52w = prices.rolling(252, min_periods=126).max()
research/evaluate_recent_horizons.py:333:        f"the 52-week high is `rolling(252, min_periods={HIGH_52W_MIN_OBSERVATIONS})`, "
scripts/build_breadth_history.py:48:HL_WINDOWS = (52, 126, 252)
scripts/research/exit_rules.py:54:    daily_cash = (1 + CASH) ** (1 / 252) - 1
scripts/research/fixed_buys.py:68:            "volatility %": d.std(ddof=0) * np.sqrt(252) * 100,
scripts/research/indicator_screen.py:63:    "beta_252": (-1, "risk", "beta to the Nifty 500, 252 sessions"),
scripts/research/indicator_screen.py:115:    P["clenow"] = (np.exp(slope * 252) - 1) * c ** 2
scripts/research/indicator_screen.py:120:    P["vol_126"] = r.rolling(126, min_periods=100).std(ddof=0) * np.sqrt(252)
scripts/research/indicator_screen.py:121:    P["down_vol_126"] = np.sqrt((r.clip(upper=0) ** 2).rolling(126, min_periods=100).mean() * 252)
scripts/research/indicator_screen.py:122:    beta = r.rolling(252, min_periods=200).cov(rb).div(rb.rolling(252, min_periods=200).var(), axis=0)
scripts/research/indicator_screen.py:124:    P["idio_vol"] = np.sqrt(((P["vol_126"] ** 2) - (beta ** 2).mul((rb.rolling(126).std(ddof=0) * np.sqrt(252)) ** 2, axis=0)).clip(lower=0))
scripts/research/let_winners_run.py:61:           "volatility %": daily.std(ddof=0) * np.sqrt(252) * 100, "worst drawdown %": dd.min() * 100,
scripts/research/momentum_abc_overlays.py:82:            sig = np.std(unscaled[-63:], ddof=0) * np.sqrt(252)
scripts/research/momentum_abc_overlays.py:147:        return 0.0 if zero else ((1 + rf_m.dropna().mean() * 12 - arb_spread) ** (1 / 252) - 1)
scripts/research/qualified_dispersion.py:38:    high = close.rolling(252, min_periods=HIGH_52W_MIN_OBSERVATIONS).max()
scripts/research/rebalance_rules_after_tax.py:220:                "volatility %": eq.pct_change().dropna().std(ddof=0) * np.sqrt(252) * 100,
scripts/research/rs_daily_exit_cash.py:5:cash) earns 6.5% a year, compounded daily over 252 sessions. Bar, as before and fixed first: at least +0.5 pts a
scripts/research/rs_daily_exit_cash.py:24:DAILY = (1 + CASH) ** (1 / 252) - 1
scripts/research_lookback_sweep.py:189:TRADING_DAYS = 252
src/engine/backtester.py:40:    ``legacy=True`` reads the last 252 rows, the rule before, only to replay record months
src/engine/backtester.py:44:    asserts equality, not closeness). Rolling the whole 252-row window to keep
src/engine/backtester.py:719:    by (q - k), which at q = 252 is roughly 252x, while the reported window is
src/engine/backtester.py:722:    -0.058 that arithmetic returned eta = 51.2 against sqrt(252) = 15.9: not a
src/engine/backtester.py:723:    property of the strategy, just estimation noise multiplied by 252. A
src/engine/backtester.py:767:    rf_daily = RISK_FREE_RATE / 252.0
src/engine/backtester.py:769:    vol = float(daily.std(ddof=0) * np.sqrt(252)) if len(daily) > 1 else float("nan")
src/engine/backtester.py:770:    excess = float(daily.mean() * 252) - RISK_FREE_RATE if len(daily) else float("nan")
src/engine/backtester.py:773:    sortino = (float(excess / (np.sqrt(msd) * np.sqrt(252)))
src/engine/backtester.py:821:    strat_vol = float(strat_daily_s.std(ddof=0) * np.sqrt(252))
src/engine/backtester.py:828:    ann_mean_excess = float(strat_daily_s.mean() * 252) - RISK_FREE_RATE
src/engine/backtester.py:844:    _ANNUALISATION = 252.0
src/engine/backtester.py:909:    _rf_daily = RISK_FREE_RATE / 252.0
src/engine/backtester.py:924:        downside_vol = float(np.sqrt(_msd) * np.sqrt(252))
src/engine/book_risk.py:9:  sqrt(252).
src/engine/book_risk.py:142:            vol = float(both["p"].std(ddof=0) * np.sqrt(252))
src/engine/book_risk.py:143:            bench_vol = float(both["b"].std(ddof=0) * np.sqrt(252))
src/engine/breadth.py:14:YEAR_WINDOW = 252   # the picker's "52W" choice: read as the calendar year, not 252 rows
src/engine/breadth.py:104:    window: int = 252,
src/engine/breadth.py:148:    prices_df: pd.DataFrame, window: int = 252, as_of: pd.Timestamp | None = None
src/engine/breadth.py:182:    window: int = 252,
src/engine/breadth.py:217:    span = "52W" if window == 252 else f"{window}D"
src/engine/calendar_momentum.py:55:    (owner, 24 Nov 2026: "Use calendar date everywhere"; it was the last 252 rows in the ranking, the
src/engine/market_questions.py:241:    252 rows: the deep price history holds fewer rows a year in its early
src/engine/market_questions.py:493:    `from_high` reads (owner, 24 Nov 2026: "Use calendar date everywhere"; was 252 sessions, which parted from
src/engine/momentum_crash.py:62:    vol = float(hist.pct_change().iloc[-VOL_SESSIONS:].std(ddof=0) * np.sqrt(252))
src/engine/portfolio.py:253:        vol = self.returns[valid].iloc[-window:].std(ddof=0) * np.sqrt(252)
src/engine/portfolio.py:284:        realised = float(port.std(ddof=0) * np.sqrt(252))
src/engine/track_record.py:265:    cash_d = (1 + cash_yield) ** (1 / 252) - 1
src/ui/views/backtest_view.py:360:                "Rebalance every (trading days)", min_value=1, max_value=252, value=21, step=1,
src/ui/views/market_view.py:48:    the date a year back (owner, 24 Nov 2026: "365-day calendar window everywhere instead of 252")."""
src/ui/views/market_view.py:105:_WINDOW_WORD = {52: "52-day", 126: "126-day", 252: "52W"}   # glossary: "52W high"
src/ui/views/market_view.py:112:def today_sentence(breadth_df: pd.DataFrame, hl_df: pd.DataFrame, window: int = 252, ma_type: str = "EMA") -> str:
src/ui/views/market_view.py:133:def highs_lows_note(hl_df: pd.DataFrame, window: int = 252) -> str:
src/ui/views/market_view.py:143:def events_sentence(ev: pd.DataFrame, window: int = 252) -> str:
src/ui/views/market_view.py:191:                "New high / low means", [52, 126, 252], default=252, required=True,
src/ui/views/market_view.py:192:                format_func=lambda x: {52: "52-day", 126: "126-day", 252: "52-week"}[x],
src/ui/views/market_view.py:194:            ) or 252
```

## pattern: `\b250\b`
```
nse_index_rebuild/cross_check.py:36:check("TM", "NIFTY_TOTAL_MARKET", ["NIFTY_500", "NIFTY_MICROCAP_250"], "2021-11-01", "Total Market vs Nifty 500 + Microcap 250")
nse_index_rebuild/gate_check.py:3:EXP = {"NIFTY_50":50,"NIFTY_NEXT_50":50,"NIFTY_MIDCAP_150":150,"NIFTY_SMALLCAP_250":250,"NIFTY_MICROCAP_250":250,"NIFTY_500":500}
nse_index_rebuild/parse_events.py:3:       "NIFTY_MIDCAP_150": r"nifty\s*midcap\s*150(?:\s+index)?", "NIFTY_SMALLCAP_250": r"nifty\s*smallcap\s*250(?:\s+index)?",
nse_index_rebuild/parse_events.py:4:       "NIFTY_MICROCAP_250": r"nifty\s*microcap\s*250(?:\s+index)?", "NIFTY_TOTAL_MARKET": r"nifty\s*total\s*market(?:\s+index)?", "NIFTY_500": r"(?:s&p\s*)?(?:cnx|
nse_index_rebuild/parse_events.py:82:          "NIFTY_MIDCAP_150": r"nifty\s*midcap\s*150\b(?!\s*(?:quality|momentum))", "NIFTY_SMALLCAP_250": r"nifty\s*smallcap\s*250\b(?!\s*(?:quality|momentum))",
nse_index_rebuild/parse_events.py:83:          "NIFTY_MICROCAP_250": r"nifty\s*microcap\s*250\b", "NIFTY_TOTAL_MARKET": r"nifty\s*total\s*market\b", "NIFTY_500": r"(?:cnx|nifty)\s*500\b(?!\s*(?:multic
nse_index_rebuild/refresh_status.py:9:names = {"NIFTY_50":"Nifty 50","NIFTY_NEXT_50":"Nifty Next 50","NIFTY_MIDCAP_150":"Nifty Midcap 150","NIFTY_SMALLCAP_250":"Nifty Smallcap 250","NIFTY_MICROCAP_250
nse_index_rebuild/reverse2.py:4:TARGET = {"NIFTY_50": 50, "NIFTY_NEXT_50": 50, "NIFTY_MIDCAP_150": 150, "NIFTY_SMALLCAP_250": 250, "NIFTY_MICROCAP_250": 250, "NIFTY_TOTAL_MARKET": 750, "NIFTY_500": 50
scripts/check_nifty500_against_wayback.py:15:used Wayback for the Nifty 50, Next 50, Midcap 150, Smallcap 250 and Microcap 250
scripts/check_symbol_changes.py:170:    Smallcap 250 in 2017, seven years before it became VEEDOL) is right for its
scripts/nse_earnings_review.py:6:from 2024, the Nifty Next 50, Midcap 150 and Smallcap 250, from CMIE Prowess.
scripts/nse_earnings_review.py:38:                    Smallcap 250 aggregates are only ever in prose). The
scripts/nse_earnings_review.py:58:INDICES = ["Nifty 50", "Nifty Next 50", "Nifty Midcap 150", "Nifty Smallcap 250", "Nifty 500"]
scripts/nse_earnings_review.py:102:    ("Q1FY25", "Nifty Smallcap 250", "pat_agg_yoy", 16.8, 24, "value",
scripts/nse_earnings_review.py:103:     "led by 16.8% YoY growth in Nifty Smallcap 250 universe followed by 11.4% YoY growth in Nifty Midcap 150 universe."),
scripts/nse_earnings_review.py:105:     "led by 16.8% YoY growth in Nifty Smallcap 250 universe followed by 11.4% YoY growth in Nifty Midcap 150 universe."),
scripts/nse_earnings_review.py:109:     "the Nifty Midcap 150 and Nifty Smallcap 250 delivered YoY growth of 14% and 10%, contributing 25% and 10%, respectively."),
scripts/nse_earnings_review.py:110:    ("Q3FY26", "Nifty Smallcap 250", "sales_agg_yoy", 10.0, 24, "value",
scripts/nse_earnings_review.py:111:     "the Nifty Midcap 150 and Nifty Smallcap 250 delivered YoY growth of 14% and 10%, contributing 25% and 10%, respectively."),
scripts/nse_earnings_review.py:112:    ("Q1FY27", "Nifty Smallcap 250", "pat_agg_yoy", 33.9, 42, "value",
scripts/nse_earnings_review.py:113:     "Aggregate PAT of Nifty Smallcap 250 companies grew by a strong 33.9% YoY in Q1 FY27."),
scripts/nse_earnings_review.py:114:    ("Q1FY27", "Nifty Smallcap 250", "pat_agg_yoy", 33.9, 29, "check",
scripts/nse_earnings_review.py:247:     "while Nifty Midcap 150 and Nifty Smallcap 250 recorded a slightly higher median growth of 17.2%."),
scripts/nse_earnings_review.py:248:    ("Q1FY27", "Nifty Smallcap 250", "sales_median_yoy", 17.2, 19, "check",
scripts/nse_earnings_review.py:249:     "while Nifty Midcap 150 and Nifty Smallcap 250 recorded a slightly higher median growth of 17.2%."),
scripts/nse_earnings_review.py:250:    ("Q1FY27", "Nifty Smallcap 250", "pat_median_yoy", 18.6, 29, "check",
scripts/nse_earnings_review.py:261:     "median growth for the Nifty Midcap 150 increasing from 10.3% to 11.8%, and for the Nifty Smallcap 250 from 9.8% to 12.5%."),
scripts/nse_earnings_review.py:262:    ("Q3FY26", "Nifty Smallcap 250", "sales_median_yoy", 12.5, 24, "check",
scripts/nse_earnings_review.py:263:     "median growth for the Nifty Midcap 150 increasing from 10.3% to 11.8%, and for the Nifty Smallcap 250 from 9.8% to 12.5%."),
scripts/nse_earnings_review.py:268:    ("Q3FY26", "Nifty Smallcap 250", "pat_median_yoy", 21.8, 38, "check",
scripts/nse_earnings_review.py:272:    ("Q2FY26", "Nifty Smallcap 250", "sales_median_yoy", 9.8, 23, "check",
scripts/nse_earnings_review.py:280:    ("Q2FY26", "Nifty Smallcap 250", "pat_median_yoy", 9.3, 36, "check",
scripts/nse_earnings_review.py:293:     "the Nifty Next 50 and Nifty Smallcap 250 posted more modest median PAT growth rates of 5.9% YoY and 5.3% YoY, respectively"),
scripts/nse_earnings_review.py:294:    ("Q1FY26", "Nifty Smallcap 250", "pat_median_yoy", 5.3, 29, "check",
scripts/nse_earnings_review.py:295:     "the Nifty Next 50 and Nifty Smallcap 250 posted more modest median PAT growth rates of 5.9% YoY and 5.3% YoY, respectively"),
scripts/production_qa.py:1300:        page.on("console", lambda m: console_errors.append(f"[{m.type}] {m.text[:250]}")
scripts/production_qa.py:1302:        page.on("pageerror", lambda e: page_errors.append(str(e)[:250]))
scripts/research/exit_grid.py:5:Fixed BEFORE running: exit EMA 50 / 100 / 150 / 200 / 250 x keep within top 40 / 60 / 90 / 120, on the baseline and on
scripts/research/exit_grid.py:23:EMAS = (50, 100, 150, 200, 250)
scripts/research/exit_universes.py:6:             (Jan 2010), Midcap 150, Smallcap 250 (Apr 2016), Microcap 250 (Oct 2021), Total Market (Nov 2021)
scripts/research/exit_universes.py:111:    long = df[df["universe"].isin(["Nifty 50", "Nifty 100", "Nifty 500", "Nifty Midcap 150", "Nifty Smallcap 250"])]
scripts/research/loose_exit_checks.py:121:    pd.set_option("display.width", 250)
scripts/research/regime_audit.py:50:    med = vol.expanding(250).median()
scripts/research/score_skip_universes.py:11:             the Nifty 100, Midcap 150, Smallcap 250, Microcap 250 or none of them
scripts/research_regime_sweep.py:90:EDGE_EMAS = (200, 250, 300)
scripts/s198_measure.py:32:is a PROXY: the Total Market of that date plus the 250 largest others by the
scripts/s198_measure.py:450:         "250 largest others by the month-end cap; NSE uses six-month average full caps).", "",
scripts/screener_earnings.py:10:Pages are read for every index member on those quarter ends and every stock the site lists (~1,250, NSE's lists only).
scripts/screener_earnings.py:98:                  "Sep 2026 quarter, above Reliance's) is ~31% of the Microcap 250's and alone adds 27-40 pts to its growth",
scripts/screener_earnings_measure.py:14:Midcap 150, Smallcap 250, Microcap 250 and Nifty 500 (the Nifty 500's own timeline). Pages are
scripts/screener_earnings_measure.py:77:    "nifty_smallcap_250": "Nifty Smallcap 250",
scripts/screener_earnings_measure.py:78:    "nifty_microcap_250": "Nifty Microcap 250",
scripts/sectors_mockup_figures.py:179:                       ("Smallcap 250", "nifty_smallcap_250"), ("Microcap 250", "nifty_microcap_250")):
src/core/config.py:151:    "NIFTY SMALLCAP 250": "https://niftyindices.com/IndexConstituent/ind_niftysmallcap250list.csv",
src/core/config.py:152:    "NIFTY MICROCAP 250": "https://niftyindices.com/IndexConstituent/ind_niftymicrocap250_list.csv",
src/core/config.py:160:    "NIFTY SMALLCAP 250": os.path.join(INDICES_DIR, "ind_niftysmallcap250list.csv"),
src/core/config.py:161:    "NIFTY MICROCAP 250": os.path.join(INDICES_DIR, "ind_niftymicrocap250_list.csv"),
src/core/config.py:180:    "NIFTY SMALLCAP 250": "SMALL250", "NIFTY MICROCAP 250": "MICRO250", "NIFTY TOTAL MARKET": "",
src/engine/backtest_page.py:37:    "nifty_smallcap_250": ("nifty_smallcap_250", "Nifty Smallcap 250"),
src/engine/backtest_page.py:38:    "nifty_microcap_250": ("nifty_microcap_250", "Nifty Microcap 250"),
src/engine/book_exposure.py:9:Nano Cap for the Nifty 1000's other 250 and Ultra Nano Cap outside the 1000, from 30 Oct 2026;
src/engine/book_risk.py:11:  in data/indices (Nifty 100 = Nifty 50 + Next 50, Midcap 150, Smallcap 250,
src/engine/book_risk.py:12:  Microcap 250); a holding in none of them is "outside".
src/engine/book_risk.py:45:         ("Smallcap 250", ("ind_niftysmallcap250list.csv",)),
src/engine/book_risk.py:46:         ("Microcap 250", ("ind_niftymicrocap250_list.csv",)),
src/engine/earnings_review.py:18:INDICES = ("Nifty 50", "Nifty Next 50", "Nifty Midcap 150", "Nifty Smallcap 250", "Nifty 500")
src/engine/earnings_review.py:95:OUR_INDICES = INDICES[:4] + ("Nifty Microcap 250", "Nifty 500", "Nifty Total Market")   # the 750: S230
src/engine/index_universe.py:4:500, Midcap 150, Smallcap 250, Microcap 250 or Total Market -- with size set
src/engine/index_universe.py:32:    "nifty_smallcap_250": "Nifty Smallcap 250",
src/engine/index_universe.py:33:    "nifty_microcap_250": "Nifty Microcap 250",
src/engine/market_questions.py:572:    own last close mixed two windows (Microcap 250 read +7.0 pts, +3.7 on
src/engine/nifty1000_backfill.py:7:therefore OUR reconstruction, by the index's own construction (the 750 plus 250
src/engine/nifty1000_backfill.py:11:                        ∪  the 250 that NSE's first list we hold adds to the 750
src/engine/nifty1000_backfill.py:13:The second term assumes NSE's 250 were the same on 1 Nov as on that list. No
src/engine/nifty1000_backfill.py:32:        "Total Market of that day plus the 250 NSE's first recorded list adds to it; that the 250 were "
src/engine/nifty1000_backfill.py:48:                   "Microcap 250, Smallcap 500 and Sugar & Ethanol; the Nifty 1000 is not listed"),
src/engine/nifty1000_backfill.py:50:                 "Microcap 250, Smallcap 500 and Sugar & Ethanol; the Nifty 1000 is not listed"),
src/engine/portfolio_report.py:16:  tracking error     the spread of the daily gaps (book − market), × √250
src/engine/portfolio_report.py:27:YEAR = 250  # sessions in a year, for annualising
src/engine/system_momentum.py:11:- 750: NSE's Nifty Total Market (the 500 and the Microcap 250), recorded from 29 Oct 2021.
src/engine/ultra_nano.py:69:    NSE's own construction is the Nifty Total Market plus the next 250 by
src/loaders/benchmark_indices.py:7:- Nifty Total Market: NSE's index of the Nifty 500 and the Microcap 250, the
src/loaders/benchmark_indices.py:55:    "smallcap250": ("Nifty Smallcap 250", "SMALLCA250", None),
src/loaders/benchmark_indices.py:56:    "microcap250": ("Nifty Microcap 250", "NFMICRO250", None),
src/loaders/extra_universe_loader.py:60:    750's own rows (and their tags) and uses this only for the other 250.
src/loaders/extra_universe_loader.py:134:    """NIFTY NANOCAP 250: the Nifty 1000's members outside the current 750."""
src/ui/record_line.py:16:          min_days: int = 250) -> dict | None:
src/ui/screener_table.py:45:    "SMALL250": "Nifty Smallcap 250", "MICRO250": "Nifty Microcap 250",
src/ui/screener_table.py:46:    "NANO250": "Nano Cap", "NANO": "> ₹2,000 Cr",      # S175: the Nifty 1000's other 250; the ₹2,000 Cr list
src/ui/stock_chart.py:14:each bar to a flat close instead, which drew a column of dojis -- 250 one-pixel
src/ui/stock_chart.py:78:    of NaN -- a None check alone would have called that intraday and drawn 250
src/ui/stock_lines.py:158:    """Stock · SANSERA · Auto · Smallcap 250."""
src/ui/views/actions_page.py:234:                 'Small Cap the Nifty Smallcap 250, Micro Cap the Nifty Microcap 250; Nano Cap the Nifty 1000’s other 250 and Ultra Nano Cap '
src/ui/views/config_view.py:274:                      "250; not an index NSE publishes) · record from Nov 2026, November reconstructed"),
src/ui/views/config_view.py:285:        help="Every page follows this choice. Nifty 1000 is NSE's index, the 750 and 250 more. "
src/ui/views/config_view.py:427:    "12M": "12 months to the latest close (about 250 sessions). The long base; "
src/ui/views/dashboard_home_view.py:54:              "Nifty Midcap 150": ("ind_niftymidcap150list.csv",), "Nifty Smallcap 250": ("ind_niftysmallcap250list.csv",),
src/ui/views/dashboard_home_view.py:55:              "Nifty Microcap 250": ("ind_niftymicrocap250_list.csv",)}
src/ui/views/dashboard_home_view.py:63:SIZE_LABELS = {"nifty100": "Nifty 100", "nifty200": "Nifty 200", "midcap150": "Nifty Midcap 150", "smallcap250": "Nifty Smallcap 250",
src/ui/views/dashboard_home_view.py:64:               "microcap250": "Nifty Microcap 250", "nifty200_mom30": "Nifty200 Momentum 30",
src/ui/views/dashboard_home_view.py:2057:BREADTH_TIER = {"Nifty 100": "Large", "Nifty Midcap 150": "Mid", "Nifty Smallcap 250": "Small", "Nifty Microcap 250": "Micro",
src/ui/views/dashboard_home_view.py:2059:TIER_SIZE = {"Nifty 100": "Large", "Midcap 150": "Mid", "Smallcap 250": "Small", "Microcap 250": "Micro",
src/ui/views/dashboard_home_view.py:2070:    lists always; Nano Cap (the Nifty 1000's other 250) and Ultra Nano Cap (outside the 1000)
src/ui/views/dashboard_home_view.py:2072:    share (S194 L3, 23 Nov 2026: a Nifty 1000 book's 250 were dropped from the bar)."""
src/ui/views/indices_view.py:97:            f"{_dy(n50.since)}; the Nifty Smallcap 250, at {_fmt.fixed(s250.pe_now, 1)}, is {_pct_word(s250, True)}. "
src/ui/views/indices_view.py:178:            f"The Nifty Smallcap 250 is {small}.")
src/ui/views/indices_view.py:182:    """The valuation heading once the first screen gives the Nifty 50 and the Smallcap 250 (S237, owner approved 28 Nov 2026): which of
src/ui/views/indices_view.py:282:            "of the Nifty Microcap 250's, would alone set that index's growth.")
src/ui/views/indices_view.py:611:                f"One scale for all four, from {ip.SIZE_FROM_YEAR} (the Nifty Midcap 150 and Nifty Smallcap 250 start in NSE's file in "
src/ui/views/indices_view.py:612:                "Apr 2016; the Nifty Microcap 250 in May 2021).",
src/ui/views/indices_view.py:763:    pe_pct = float((pe_new < pe_new.iloc[-1]).mean() * 100) if len(pe_new) > 250 else None
src/ui/views/market_questions_view.py:190:    names = {"nifty50": "Nifty 50", "midcap150": "Nifty Midcap 150", "smallcap250": "Nifty Smallcap 250", "microcap250": "Nifty Microcap 250"}
src/ui/views/market_view.py:60:    if len(s) < 250:
src/ui/views/market_view.py:237:                             "NIFTY SMALLCAP 250", "NIFTY MICROCAP 250", NANOCAP_250_SHORT):
src/ui/views/portfolio_page.py:51:YTD_ROWS = (("microcap250", "Nifty Microcap 250"), ("mix", "Mix in the book’s size split"), ("smallcap250", "Nifty Smallcap 250"),
src/ui/views/portfolio_page.py:768:            f"{_fmt.fixed(te / np.sqrt(pr.YEAR), 1)} points (tracking error ÷ √250).")
src/ui/views/portfolio_page.py:840:                       if rk and rk.sessions < 250 else "")   # S193 B: the list's 22.9% rested on 34 sessions
src/ui/views/stock_view.py:40:    "SMALL250": "Nifty Smallcap 250", "MICRO250": "Nifty Microcap 250",
```

## pattern: `\b365(\.25)?\b`
```
scripts/build_benchmarks.py:253:        frame = bs.merge(frame, screener_rows(365))  # daily for the last year
scripts/build_benchmarks.py:284:            recent = settled_only(screener_rows(365))
scripts/check_observed_sessions.py:9:- DAILY RECENT YEAR: the last 365 calendar days hold at least
scripts/check_observed_sessions.py:47:    recent = int((dates > last - timedelta(days=365)).sum())
scripts/research/backtest_mockup_numbers.py:77:    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/research/backtest_mockup_numbers.py:221:        yrs = (e.index[-1] - e.index[0]).days / 365.25
scripts/research/cost_and_index_tax.py:35:    held_long = (b.index[-1] - b.index[0]).days > 365
scripts/research/cost_and_index_tax.py:38:    return v, v - tax, (b.index[-1] - b.index[0]).days / 365.25
scripts/research/cost_and_index_tax.py:59:            yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/research/exit_universes.py:42:    return ((e.iloc[-1] / e.iloc[0]) ** (365.25 / (e.index[-1] - e.index[0]).days) - 1) * 100
scripts/research/fixed_buys.py:63:    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/research/let_winners_run.py:55:    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/research/loose_exit_checks.py:53:    y = (s.index[-1] - s.index[0]).days / 365.25
scripts/research/loose_exit_checks.py:105:    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/research/rebalance_rules_after_tax.py:112:                bucket = "lt" if (date - when).days > 365 else "st"
scripts/research/rebalance_rules_after_tax.py:141:                        gain["lt" if (date - when).days > 365 else "st"] += sh * (p - cost)
scripts/research/rebalance_rules_after_tax.py:212:            yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/research/rs_supertrend.py:116:        y = (s.index[-1] - s.index[0]).days / 365.25
scripts/research/special_dividend_line.py:61:    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
scripts/s198_measure.py:323:    idx = close.index[(close.index <= day) & (close.index > day - pd.Timedelta(days=365))]
src/core/config.py:85:SCREENER_DAYS: Final[int] = 365
src/engine/backtest_page.py:8:- "a year" is compounded over calendar time (365.25-day years), as the engine;
src/engine/backtest_page.py:93:    return (pd.Timestamp(curve.index[-1]) - pd.Timestamp(curve.index[0])).days / 365.25
src/engine/backtester.py:88:    return full | (age_days >= float(min_years) * 365.25)
src/engine/backtester.py:809:    window_years = max(_span_days, 1) / 365.25
src/engine/portfolio_report.py:90:    yrs = (end - start).days / 365.25
src/loaders/screener_loader.py:18:    weekly (248 points at days=365, but only 522 across ten years and 1121
src/ui/views/market_view.py:48:    the date a year back (owner, 24 Nov 2026: "365-day calendar window everywhere instead of 252")."""
src/ui/views/sector_view.py:482:        young = g.live.year >= ld.when.year and (ld.when - g.live).days < 365
```

## pattern: `\b260\b`
```
src/ui/lw_chart.py:12:    {"height": 260,
src/ui/views/market_questions_view.py:327:        step = max(1, len(ser) // 260)
src/ui/views/market_questions_view.py:601:                               "dp": 1, "xn": 6, "height": 260, "band": [q1, q3, ""]},
src/ui/views/market_view.py:100:                       "dp": 1 if is_pct else 0, "xn": 6, "height": 260, "color2": "--down",
src/ui/views/sector_view.py:849:        pick = st.selectbox("Grouping", list(choices), key="sector_tax_choice", width=260, label_visibility="collapsed",
src/ui/views/sector_view.py:878:                             format_func=sh, width=260)
```

## pattern: `\b21\b`
```
research/evaluate_recent_horizons.py:204:    max_lb = max(MOMENTUM_MONTHS) * 21
research/evaluate_recent_horizons.py:208:    sched = _build_rebalance_schedule(prices, start_offset, 21, MONTHS_WINDOW)
research/evaluate_recent_horizons.py:344:        "(T+1); first accrual T+2 | `_build_rebalance_schedule` (`rebal_freq=21`) |"
scripts/audit_baseline.py:152:        rebal_freq=21, weight_method="Equal Weight",
scripts/audit_long_prices.py:18:3. BIG MOVES. Every day our close moved more than 21% either way. Each
scripts/audit_long_prices.py:47:BIG = np.log(1.21)       # the owner's line (2026-10-03): a move beyond 21% either way
scripts/audit_long_prices.py:126:    """Every move beyond 21% in ours, with what each reference did that day."""
scripts/audit_raw_bars.py:23:   payout, not a loss: PFIZER's Rs 360 on 5 Dec 2013 (21% of the price) reads
scripts/build_backtest_reference.py:1:"""The Backtest page's stored tests of its default run (S174; owner, 21 Nov 2026, decision C).
scripts/build_backtest_reference.py:56:        f"reference_{key}_{cost}_{bool(rule)}", frame, top_n=CFG["top_n"], rebal_freq=21,
scripts/build_benchmarks.py:208:    """Both indices from NSE's own daily index file (S168: every index from 21 Feb 2012), as "nse" rows.
scripts/build_benchmarks.py:233:                    help="NSE's own closes from data/nse_indices_history.parquet (from 21 Feb 2012) "
scripts/canonical_parity_check.py:373:            rebal_freq=21, weight_method="Equal Weight",
scripts/check_observed_sessions.py:16:  still present. This is the check that would have caught 2026-09-21, when
scripts/collect_nse_dii.py:12:their total. Found 21 Nov 2026 (owner: "observations required to be cleared with right
scripts/collect_nse_dii.py:20:checked 21 Nov 2026 on October 2026, 20 sessions, net +43,634 both ways.
scripts/collect_nse_indices.py:108:    ap.add_argument("--backfill", action="store_true", help="allow starting with no store (from 21 Feb 2012)")
scripts/collect_nse_indices.py:121:                      "run with --backfill to build it from 21 Feb 2012")
scripts/collect_nse_indices.py:123:            print(f"::warning::no published store ({type(exc).__name__}); backfilling from 21 Feb 2012")
scripts/collect_nse_indices.py:126:        print("::error::no store to extend; pass --backfill to build it from 21 Feb 2012")
scripts/collect_nse_total_market.py:2:"""Nifty Total Market's daily close from NSE's own archive, from its first session (Breadth, 21 Nov 2026).
scripts/collect_nse_total_market.py:8:in late 2021. Breadth measures "ahead of the market over a year" against it (owner, 21 Nov 2026: "Yes" to Total
scripts/collect_nse_total_market.py:17:under 4 Jun, 4 Oct and 4 Nov 2023 (S181, found 21 Nov 2026).
scripts/collect_results_calendar.py:176:    """NSE's date. The job is due 21:53 IST but GitHub's queue often runs it after
scripts/nse_earnings_review.py:87:    "Q2FY22": "No issue on NSE's Market Reports page; aggregates from the Q3FY22 issue's Sep-21 column, "
scripts/nse_earnings_review.py:88:              "Nifty 500 medians from the Q2FY24 issue's interquartile table (Sep-21 row)",
scripts/nse_earnings_review.py:134:    ("Q4FY22", "Nifty 50", "sales_agg_yoy", 21.7, 1, "check",
scripts/nse_earnings_review.py:135:     "Aggregate net sales for Nifty 50/Nifty 500 companies 1 grew by 21.7% YoY in Q4FY22"),
scripts/nse_earnings_review.py:136:    ("Q4FY22", "Nifty 500", "sales_agg_yoy", 21.7, 1, "check",
scripts/nse_earnings_review.py:137:     "Aggregate net sales for Nifty 50/Nifty 500 companies 1 grew by 21.7% YoY in Q4FY22"),
scripts/nse_earnings_review.py:182:    ("Q4FY24", "Nifty 50", "pat_agg_yoy", 21.5, 1, "check",
scripts/nse_earnings_review.py:183:     "Adjusted net profit growth, however improved sequentially to 21.5% for the Nifty50 companies"),
scripts/nse_earnings_review.py:267:     "contributed the remaining 52%, delivering median growth of 19.1% and 21.8%, respectively."),
scripts/nse_earnings_review.py:268:    ("Q3FY26", "Nifty Smallcap 250", "pat_median_yoy", 21.8, 38, "check",
scripts/nse_earnings_review.py:269:     "contributed the remaining 52%, delivering median growth of 19.1% and 21.8%, respectively."),
scripts/r2_screener_history.py:7:Why it exists: on 2026-09-21 the observed-session archive built from this
scripts/research/backtest_mockup_numbers.py:56:        f"mockup_{key}_{cost}_{bool(rule)}", frame, top_n=20, rebal_freq=21, ema_period=50,
scripts/research/exit_diagnostics.py:10:  D4  kept by the buffer: holdings ranked 21-40 against the top 20 the next month
scripts/research/exit_diagnostics.py:92:        for n, k in (("1M", 21), ("3M", 63)):
scripts/research/exit_diagnostics.py:141:    print("\nD4. THE BUFFER: holdings kept at rank 21-40 against those ranked 1-20, the month after")
scripts/research/exit_diagnostics.py:152:    d4["band"] = np.where(d4["rank"] <= 20, "rank 1-20", "rank 21-40")
scripts/research/exit_diagnostics.py:154:    diff = per["rank 21-40"] - per["rank 1-20"]
scripts/research/exit_diagnostics.py:155:    print(f"  months with both: {len(per)}; rank 21-40 minus rank 1-20: mean {diff.mean():+.2f} pts a month, "
scripts/research/exit_diagnostics.py:157:          f"{(d4['band'] == 'rank 21-40').sum()} of {len(d4)} at rank 21-40")
scripts/research/exit_rules.py:3:    median -0.12 pts); holdings at rank 21-40 do as well as rank 1-20 (+0.17, t 0.4)  -> try LOOSER month-end exits;
scripts/research/exit_universes.py:16:  the loose exits "hold" if they beat today's rules in at least two thirds of the 21 universe x size cells, and in
scripts/research/exit_universes.py:102:    print("\nCOUNTS over the 21 universe x holdings cells (beats today's rules in a year / in both halves / worst fall no deeper):")
scripts/research/fixed_buys.py:51:    return fn(f"fb-{key}-{hold_cap}-{buy_size}", frame, top_n=cfg["top_n"], rebal_freq=21,
scripts/research/indicator_screen.py:66:    "vol_ratio": (-1, "risk", "21-session volatility / 126-session volatility"),
scripts/research/indicator_screen.py:96:    P["ema50_slope"] = e50 / e50.shift(21) - 1
scripts/research/indicator_screen.py:118:    P["fip"] = ((up - dn).where(r.notna()).rolling(231, min_periods=180).mean()).shift(21)
scripts/research/indicator_screen.py:126:    P["vol_ratio"] = r.rolling(21).std(ddof=0) / r.rolling(126, min_periods=100).std(ddof=0)
scripts/research/let_winners_run.py:44:    return fn(f"lwr-{index_key}-{hold_cap}", frame, top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"],
scripts/research/loose_exit_checks.py:91:        kw = dict(top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"], high_pct=cfg["high_pct"],
scripts/research/momentum_abc_overlays.py:4:A (residual momentum) x B (skip 0/5/21 sessions) x C (vol-managed exposure, breadth halt), long-only.
scripts/research/momentum_abc_overlays.py:34:BLOCK, NBLK_REG, NBLK_SCORE = 21, 24, 11
scripts/research/momentum_abc_overlays.py:38:    """Residual CAPM score on 21-session blocks ending `skip` sessions before each date:
scripts/research/momentum_abc_overlays.py:137:    for skip in (0, 5, 21):
scripts/research/rebalance_rules_after_tax.py:173:        res = fn(f"rr-{key}-{rule}", frame, top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"],
scripts/research/rrg_vs_stockcharts.py:26:    "2026-08-21": {L: "NIFTY50 REALTY MEDIA", W: "PHARMA MIDCAP100 ENERGY",
scripts/research/rs_supertrend.py:102:    kw = dict(top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"],
scripts/research/score_skip_engine.py:10:    python scripts/research/score_skip_engine.py 0 1 3 5 7 10 21
scripts/research/score_skip_engine.py:53:        f"score_skip_{skip}", frame, top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"],
scripts/research/score_skip_sim.py:1:"""Skip 0-21 sessions on the site score, simplified monthly book (owner, 20 Nov 2026; TODO S160).
scripts/research/score_skip_sim.py:21:for skip in (0,1,2,3,4,5,6,7,8,10,12,15,21):
scripts/research/score_skip_universes.py:1:"""Where does skip 5 come from? Three tests through the app's engine (owner, 21 Nov 2026; TODO S160).
scripts/research_lookback_sweep.py:60:    top_n=20, rebal_freq=21, ema_period=50, high_pct=0.80, weight_method="Equal Weight",
scripts/research_regime_sweep.py:333:                choice = pick(cell) if cell.sum() >= 24 * 21 else static
scripts/s198_measure.py:346:    """Median daily traded value (₹ Cr) of each name over the 21 sessions to `day`; the spread of those medians."""
scripts/s198_measure.py:349:    w = value.reindex(columns=sorted(names)).loc[:day].tail(21)
scripts/screener_backfill.py:8:Why it exists (2026-09-25): the 10-year Screener download of 2026-09-21
scripts/sectors_mockup_figures.py:52:    "Consumer Services": "nifty_consumer_services",          # owner, 21 Nov 2026 (MQ4): moved to Sector
scripts/sectors_mockup_figures.py:56:    "Services": "nifty_commercial_transport_services",       # owner, 21 Nov 2026 (MQ4): moved to Sector
scripts/sync_data.py:32:    re-dated a stale number every night: BIRET stayed at Rs 21,867 Cr, labelled
scripts/sync_nse_reference.py:85:CA_DAYS_AHEAD = 21
scripts/sync_screener.py:150:    807/1167 priced on 21-24 Sep for exactly that reason, and a stock ranked
src/core/market_time.py:65:    max_lookback_days: int = 21,
src/engine/backtest_export.py:170:    monthly = spec.rebal_freq == 21
src/engine/backtest_page.py:1:"""The Backtest page's figures, from one run of `run_backtest` (S174, mock-up v1 approved 21 Nov 2026).
src/engine/backtest_page.py:7:Conventions (docs/BACKTEST_REQUIREMENTS.md, owner's decisions of 21 Nov 2026):
src/engine/backtester.py:29:SESSIONS_PER_MONTH: int = 21
src/engine/backtester.py:419:    if rebal_freq == 21:
src/engine/backtester.py:1053:    rebal_freq: int = 21,
src/engine/calendar_momentum.py:24:    a 6-month window opened on 20 Mar one day and 21 Mar the next -- and the
src/engine/calendar_momentum.py:82:    One date for every page (S154, owner 21 Nov 2026, Screener decision A): the
src/engine/calendar_momentum.py:85:    first session on or after, so the Screener said "a month ago" was 21 Oct
src/engine/dashboard_insights.py:47:    """The series if it has a close for `end`, else empty (S148, 21 Nov 2026).
src/engine/dashboard_insights.py:626:    falls (owner, 21 Nov 2026: what the Dashboard takes from the Indices page). Descriptive: no
src/engine/indices_page.py:3:Approved 21 Nov 2026 (docs/INDICES_REQUIREMENTS.md, mock-up v4). Every figure is a
src/engine/indices_page.py:39:WINDOWS = (1, 3, 6, 9, 12)            # months, the every-index table (owner, 21 Nov 2026)
src/engine/market_questions.py:413:    Staleness audit, 21 Nov 2026: `ten_month_gap` alone made Breadth's trend
src/engine/momentum_health.py:133:    the month-end one (staleness audit, 21 Nov 2026: the row read 30 Oct's 17%
src/engine/nifty1000_backfill.py:3:Owner, 21 Nov 2026: "start date is 01-Nov for us, we will backfill price history."
src/engine/nifty1000_backfill.py:36:        "not carried (not_carried, with the notice). Owner, 21 Nov 2026 (S175); S196.")
src/engine/pipeline.py:305:    reference = float(covered[max(0, n - 21):].max())
src/engine/portfolio_history.py:10:six-monthly reset from 2010 (owner, 21 Nov 2026, decision G), so the two read
src/engine/portfolio_history.py:38:        "portfolio_history", frame, top_n=cfg["top_n"], rebal_freq=21, ema_period=cfg["ema_period"],
src/engine/portfolio_report.py:169:RISK_MIN_SESSIONS = 21
src/engine/portfolio_report.py:184:            if yb.index[-1].year == y and len(yb) > 21:
src/engine/sectors_page.py:1:"""The Sectors page's figures (S174), approved by the owner on 21 Nov 2026 (mock-up v2,
src/engine/swap_evidence.py:1:"""What the record's swaps have added: the stocks bought against the stocks sold (owner, 21 Nov 2026).
src/engine/swap_evidence.py:3:For every rebalance buy, its return over the next 21 and 63 sessions less Nifty Total
src/engine/swap_evidence.py:6:sold. First checked 21 Nov 2026 on the 750 record: 90 buys +3.1 pts in their first month,
src/engine/swap_evidence.py:19:MONTH, QUARTER = 21, 63
src/engine/track_record.py:58:    "rebal_freq": 21,
src/loaders/benchmark_indices.py:22:may run before it). Before 21 Nov 2026 this file was Screener alone, weekly
src/loaders/benchmark_indices.py:23:before 16 Oct 2025 (S167 (b)). Checked 21 Nov 2026 on every shared row, all 11
src/loaders/index_levels.py:4:was read only by the old Dashboard and went with it on 21 Nov 2026; the size
src/loaders/nse_identity.py:20:once the target must be listed today (the 21 in the ledger all among them).
src/loaders/nse_indices.py:3:Owner, 21 Nov 2026: "Shouldn't our GitHub get all NSE indices (including missing
src/loaders/nse_indices.py:11:P/E, P/B and dividend yield. The archive starts on 21 Feb 2012 (30 indices) and had
src/loaders/nse_indices.py:14:Facts the parser relies on (docs/INDICES_RESEARCH_DATA_2026-11-21.md, section 0):
src/loaders/nse_indices.py:35:FIRST_SESSION = pd.Timestamp("2012-02-21")
src/loaders/nse_indices.py:223:    session before and the session after. Checked 21 Nov 2026: exact for the
src/loaders/nse_prices.py:28:The closes are not in git (owner, 21 Nov 2026, TODO S178: each monthly rewrite
src/ui/formats.py:185:PRICES_SOURCE = "NSE"   # the exchange the closes are from; the vendor is not named on a page (owner, 20-21 Nov 2026: "Let's not show source")
src/ui/industry_names.py:1:"""Short industry names: one map for every page (S154, Screener redesign 21 Nov 2026).
src/ui/page_kit.py:46:    name above a title that answers its question (PAGE_DESIGN 2a, 21 Nov 2026)."""
src/ui/record_line.py:34:    """"Below its usual range of 21.0 to 22.9, the middle half of days since 31 Mar 2021. The highest was 33.6, in
src/ui/screener_table.py:247:        ys = ",".join(str(int(round(24 - (v - lo) / span * 21))) for v in pts)
src/ui/screener_table.py:532:/* The book's lines are named on their row, in rank order only (Screener redesign, 21 Nov 2026). */
src/ui/views/backtest_view.py:3:Built from mock-up v1, approved by the owner on 21 Nov 2026 with his seven decisions
src/ui/views/backtest_view.py:360:                "Rebalance every (trading days)", min_value=1, max_value=252, value=21, step=1,
src/ui/views/backtest_view.py:362:                help="21 = monthly: the signal is each calendar month's last close, the purchase the next "
src/ui/views/backtest_view.py:471:            and s["rebal_freq"] == 21 and s["weight_method"] == cfg["weight_method"] and s["rule"] == bp.DEFAULT_RULE
src/ui/views/backtest_view.py:486:    rebal = ("monthly, at the month’s last close" if s["rebal_freq"] == 21 else f"every {s['rebal_freq']} sessions")
src/ui/views/backtest_view.py:663:           + f" (owner, 21 Nov 2026). Nifty Total Market is beside it from {bp.TOTAL_MARKET_FROM} in section 3"
src/ui/views/backtest_view.py:881:        late = late if late.get("as_tested") is not None and sm.first < pd.Timestamp("2012-02-21") else {}
src/ui/views/backtest_view.py:920:                     'before 21 Feb 2012 come from an outside dataset not checked against NSE’s); not run after tax.'
src/ui/views/backtest_view.py:991:    if sm.first < pd.Timestamp("2012-02-21"):
src/ui/views/backtest_view.py:992:        checks.append(("The index before Feb 2012", "Nifty 500 closes before 21 Feb 2012 come from an outside dataset, not yet "
src/ui/views/config_view.py:420:    "1M": "1 calendar month to the latest close, about 21 sessions. "
src/ui/views/config_view.py:589:     "Ahead in 21 of 21, median +2.4 pts a year; max drawdown deeper in 11",
src/ui/views/config_view.py:593:     "Ahead in 11 of 21, median +0.1 pts: the gain is the Nifty 500's and Nifty Total Market's at 20 holdings",
src/ui/views/config_view.py:597:     "Ahead in 21 of 21, median +2.8 pts a year",
src/ui/views/dashboard_home_view.py:115:    right half (owner, 21 Nov 2026: "Why paragraph and title are having blank space?")."""
src/ui/views/dashboard_home_view.py:623:    from today's count (staleness audit, 21 Nov 2026), else None."""
src/ui/views/dashboard_home_view.py:675:    """How long this system's momentum can lag, from its own record (owner, 21 Nov 2026, from the Indices review;
src/ui/views/dashboard_home_view.py:1210:    """The book's weight by industry status, Sectors' measures only (RRG removed, owner 21 Nov 2026)."""
src/ui/views/dashboard_home_view.py:1348:    closes["nifty100"] = _nse_close("nifty_100")      # Large = Nifty 100 (owner, 21 Nov 2026), from NSE's daily files
src/ui/views/dashboard_home_view.py:1607:    trades on NSE (data/nse_dii.csv, scripts/collect_nse_dii.py; S153, 21 Nov 2026). A finished month is NSE's
src/ui/views/dashboard_home_view.py:1910:    row's "Now" is today and not the last month-end (staleness audit, 21 Nov 2026)."""
src/ui/views/dashboard_home_view.py:1951:    sentences count both (staleness audit, 21 Nov 2026)."""
src/ui/views/dashboard_home_view.py:2242:/* What it is and how to read it: in plain sight on a wide screen, folded on a phone (tipsheet benchmark, 21 Nov 2026). */
src/ui/views/guide_view.py:101:    wait = round(min_high / 21)
src/ui/views/indices_view.py:3:Built from the mock-up the owner approved on 21 Nov 2026 (v4, docs/INDICES_REQUIREMENTS.md),
src/ui/views/market_questions_view.py:187:    read before was not reachable everywhere, and the Breadth page then showed only the market index, found 21 Nov 2026)."""
src/ui/views/market_questions_view.py:560:    week by week with its usual range: the site's chart kit (Breadth, 21 Nov 2026)."""
src/ui/views/market_view.py:4:Called Breadth, at /breadth, until 21 Nov 2026; the breadth measures it draws keep
src/ui/views/portfolio_page.py:519:    """How the holdings move together, pair by pair, folded (owner, 13 Oct 2026: collapsed; dropped on 21 Nov without
src/ui/views/portfolio_page.py:604:    """Each frozen month's provenance, folded under the calendar (S239 item 3; dropped 6 Oct and 21 Nov without the
src/ui/views/ranking_view.py:898:    same on every page (S154; Screener decision A, 21 Nov 2026).
src/ui/views/ranking_view.py:1003:    all"), headed by the finding (Screener redesign, 21 Nov 2026)."""
src/ui/views/sector_view.py:5:Built from the mock-up the owner approved on 21 Nov 2026 (v2, docs/SECTORS_REQUIREMENTS.md,
src/ui/watchlist_lines.py:371:    months = max(1, round(int(MIN_OBSERVATIONS) / 21))          # 63 sessions: about three months
```

## pattern: `\b22\b`
```
nse_index_rebuild/crosscheck_inclexcl.py:4:the copy used here is reference/IndexInclExcl.xls, last saved by NSE 2020-09-22). Its sheets cover Nifty 50, Next 50 and Nifty 500,
scripts/build_isin_history.py:9:column from 22 Jun 2011. One row per (symbol, ISIN) pair of the stock series,
scripts/build_nse_long_prices.py:189:    """The last session to read: today (IST) once its close has settled at 22:30 IST, else yesterday (S262).
scripts/build_nse_long_prices.py:192:    23:22 IST, by hand) stopped a session short and Market and Backtest read 30 Nov. One rule with the Screener
scripts/build_weekly_fill_extra.py:118:    Owner, 22 Nov 2026: the Nifty 1000's other members follow the 750's price process
scripts/data_catchup.py:10:     published: daily files with the newest session NSE has settled (22:30 IST, NSE's holiday list),
scripts/data_catchup.py:65:SETTLE = time(22, 30)          # IST; scripts/screener_catchup.target_session
scripts/nse_classification.py:13:Screener's "Broad Sector" is NSE's macro-economic sector, its "Sector" NSE's sector (the 22
scripts/nse_earnings_review.py:89:    "Q3FY23": "No issue on NSE's Market Reports page; Nifty 50 and Nifty 500 aggregates from the Q4FY23 issue's Dec-22 column",
scripts/nse_earnings_review.py:138:    ("Q4FY22", "Nifty 50", "pat_agg_yoy", 22.5, 1, "check",
scripts/nse_earnings_review.py:139:     "Net adjusted PAT rose by 22.5%/24.6 YoY for Nifty 50/Nifty 500 companies"),
scripts/nse_earnings_review.py:141:     "Net adjusted PAT rose by 22.5%/24.6 YoY for Nifty 50/Nifty 500 companies"),
scripts/nse_earnings_review.py:142:    ("Q4FY22", "Nifty 50", "pat_agg_yoy", 22.4, 2, "check",
scripts/nse_earnings_review.py:143:     "a row to 22.4%/24.8% YoY and 7.1%/8.4% QoQ in Q4FY22."),
scripts/nse_earnings_review.py:145:     "a row to 22.4%/24.8% YoY and 7.1%/8.4% QoQ in Q4FY22."),
scripts/nse_sample_check.py:28:retired (owner, 22 Nov 2026, C6); without it the Yahoo columns are empty.
scripts/owner_cleanup.py:74:    {"name": "prices.parquet", "size": 10_876_794, "downloads": 932},             # deleted 22 Nov (run 45002747120)
scripts/production_qa.py:166:    Owner, 22 Nov 2026 (S186: "6 pass"): Streamlit Cloud is often minutes behind
scripts/research/momentum_abc_overlays.py:40:    px = close.ffill(limit=22)
scripts/research/momentum_abc_overlays.py:65:    px = close.ffill(limit=22)
scripts/research/momentum_abc_overlays.py:134:    dma = close.ffill(limit=22).rolling(200, min_periods=150).mean()
scripts/research/momentum_abc_overlays.py:135:    breadth = {d: float((close.ffill(limit=22).loc[d, elig[d]] > dma.loc[d, elig[d]]).mean()) for d in dates}
scripts/research/momentum_abc_overlays.py:148:    overlays = {"none": {}, "C1 vol 22.5%": {"vol_target": 0.225}, "C2 breadth<30% halt": {"breadth_cut": 0.30},
scripts/research/momentum_abc_overlays.py:161:                if cash_label == "zero" and not oname in ("C1 vol 22.5%", "C2 breadth<30% halt", "C1+C2"):
scripts/research/residual_momentum.py:56:    m = close.ffill(limit=22).reindex(ends)
scripts/research/rrg_vs_stockcharts.py:9:  2026-08-22 week-ahead-nifty-awaits-a-trigger-as-key-support-and-resistance-...
scripts/research/verify_exit.py:127:    px = raw.ffill(limit=22)
scripts/s198_measure.py:4:Owner, 22 Nov 2026 (TODO S198): from the January 2027 book the systems are the
scripts/screener_catchup.py:17:The target is the newest weekday past its settle window (22:30 IST) that NSE's
scripts/screener_catchup.py:91:    """When `day`'s session is settled: 22:30 IST that evening (session_is_downloadable's window)."""
scripts/screener_catchup.py:95:    return datetime.combine(day, _time(22, 30), tzinfo=INDIA_TZ)
scripts/sync_nse_prices.py:41:    """The Nifty 1000's members today (empty without the list): owner, 22 Nov 2026, its
scripts/sync_nse_prices.py:359:    a column of a few weeks (237 on 22 Nov 2026, all of them stocks the 750's record needs). The raw pack holds NSE's
scripts/sync_nse_prices.py:361:    the monthly update does. Owner, 22 Nov 2026: "fill the 237 with the parity check".
scripts/sync_screener.py:14:sample at 1.74s each and projects the full universe at ~22 minutes.
scripts/sync_screener.py:49:    """Drop any session whose close is not yet final: today's before 22:30 IST (DOWNLOAD_SETTLES).
scripts/sync_screener.py:52:    the vendor's settle, not the 15:30 bell. It is what lets the job be scheduled before 22:30 IST (S252, 1 Dec
scripts/sync_screener.py:193:    22 Nov 2026: "check how nifty 750 works"): a newcomer gets its history
scripts/track_record_r2_copy.py:1:"""The track-record ledger's nightly R2 copy, and the check that it matches git (owner, 22 Nov 2026, S174 "1 a" D2).
src/core/datasets.py:20:Settle time: one for all, 22:30 IST (`scripts/screener_catchup.target_session`). Every daily source
src/core/market_time.py:190:DOWNLOAD_SETTLES = time(22, 30)
src/engine/backtest_page.py:296:    costs, buys, sells and holdings (S239 item 7; "Rebalance periods" dropped 22 Nov, restored on "Restore the 9",
src/engine/freeze_bundle.py:1:"""The evidence behind each frozen month (S185, owner 22 Nov 2026).
src/engine/momentum.py:266:        hi_22 = self.high.iloc[-22:].max()
src/engine/nifty1000_backfill.py:29:NOTE = ("Reconstructed from 2026-10-30 (the close that signals November) until the first list recorded here (2026-11-22): NSE "
src/engine/nifty1000_backfill.py:40:FIRST_RECORDED = "2026-11-22"
src/engine/sectors_page.py:5:classification calls the sector level (22 groups). Every sector figure is the
src/engine/ultra_nano.py:3:Owner, 22 Nov 2026 (TODO S198): from the January 2027 book the "nano" system
src/loaders/extra_universe_loader.py:105:    22 Nov 2026: "we should match both so in future same issue should be handled automatically". Every label is
src/loaders/mcap_loader.py:161:MCAP_CACHE_MAX_AGE_S: int = 22 * 60 * 60
src/loaders/nse_adjusted.py:9:action: on ADANIPOWER's 1:5 split (ex 22 Sep 2025) it printed a previous close
src/loaders/nse_bundle.py:84:    DIVIDEND - RS 2, SPECIAL DIVIDEND - RS 1"), and the Bc file of 2024-08-22
src/loaders/nse_classification.py:3:NSE's index lists name a sector (the 22 groups) for their own members only, so the
src/loaders/nse_identity.py:10:                                       22 Jun 2011 - 4 Jun 2021, first and last day
src/loaders/price_source.py:18:    gate from 22 names to 50, with 28 names crossing in or out.
src/loaders/ranking_store.py:29:leaves it untouched until the vendor's bar settles at 22:30 IST -- so for the
src/loaders/screener_loader.py:15:    moves the "within 5% of the 52-week high" gate from 22 names to 50.
src/ui/formats.py:17:  22 Nov 2026: "price etc, Moving averages etc should be in round numbers, return
src/ui/formats.py:122:    level: S173, owner 22 Nov 2026). Display only."""
src/ui/formats.py:203:    backup copy (owner, 22 Nov 2026, S174 "1 a")."""
src/ui/formats.py:210:    old (owner, 22 Nov 2026)."""
src/ui/record_line.py:34:    """"Below its usual range of 21.0 to 22.9, the middle half of days since 31 Mar 2021. The highest was 33.6, in
src/ui/record_line.py:35:    April 2021; the lowest 18.9, in June 2022. Down from 22.8 a year ago." Compared as shown, so a figure that
src/ui/stock_lines.py:100:    "Exact ₹29,944 Cr"); ₹1.22 lakh Cr from a lakh crore, glossary 5's form for the largest."""
src/ui/theme.py:281:_WRAP_EM, _WRAP_CHARS = 22, 43
src/ui/theme.py:282:_NOTE_EM, _NOTE_CHARS = 22, 42
src/ui/theme.py:293:        total += max([20] + lines) + 22
src/ui/theme.py:307:    wrap: prose columns whose text wraps at about 22 em instead of widening the table past its box.
src/ui/views/backtest_view.py:385:                help="30 bps: about 22 bps of it is statutory (STT 0.1% each side, stamp duty 0.015% on the "
src/ui/views/backtest_view.py:980:        ("Costs", f"{f['s']['cost_bps']:g} bps a round trip: about 22 statutory, the rest for the spread, which has not been "
src/ui/views/dashboard_home_view.py:195:    """₹ crore in Indian words: ₹1.15 lakh Cr, ₹38,000 Cr. The lakh-crore form stays (owner, 22 Nov 2026: the
src/ui/views/guide_view.py:269:the buy) take about 22 bps of it; what is left pays the spread, which has not been measured. The
src/ui/views/portfolio_page.py:220:    A system joins only after its first full month (owner, 22 Nov 2026: "first full month"): one that
src/ui/views/portfolio_page.py:840:                       if rk and rk.sessions < 250 else "")   # S193 B: the list's 22.9% rested on 34 sessions
src/ui/views/ranking_view.py:902:    row read "Out" and nothing was "Held" (S184, 22 Nov 2026); a place worked out
src/ui/views/stock_view.py:19:this module draws them. No stop loss and no chandelier exit (owner, 22 Nov 2026: "we
src/ui/views/watchlist_view.py:2:The reader's watchlist (S182; mock-up v1 approved by the owner, 22 Nov 2026).
src/ui/watchlist_lines.py:1:"""The Watchlist's answers (S182; mock-up v1 approved by the owner, 22 Nov 2026).
```

## pattern: `\b63\b`
```
scripts/research/exit_diagnostics.py:92:        for n, k in (("1M", 21), ("3M", 63)):
scripts/research/momentum_abc_overlays.py:81:        if vol_target is not None and len(unscaled) >= 63:
scripts/research/momentum_abc_overlays.py:82:            sig = np.std(unscaled[-63:], ddof=0) * np.sqrt(252)
scripts/research/regime_audit.py:8:  vol      Nifty 500's 63-session volatility above / below its own median to date
scripts/research/regime_audit.py:49:    vol = b.pct_change().rolling(63).std(ddof=0)
scripts/research_lookback_sweep.py:211:def paired_bootstrap(r: pd.DataFrame, base: str, rf: float, n: int = 2000, block: int = 63,
scripts/research_lookback_sweep.py:213:    """Each mix's Sharpe minus the base's, resampling whole 63-session blocks of days."""
scripts/research_regime_sweep.py:26:its 200-day average, the header's regime), volatility (63-session volatility
scripts/research_regime_sweep.py:204:    vol63 = bench.pct_change().rolling(63, min_periods=40).std(ddof=0) * math.sqrt(TRADING_DAYS)
src/engine/metrics.py:18:basis -- 63 sessions of log returns for sizing, 126 daily simple returns for
src/engine/momentum.py:120:MIN_OBSERVATIONS: int = 63
src/engine/portfolio.py:249:    def inverse_volatility(self, symbols: Sequence[str], window: int = 63) -> pd.Series:
src/engine/portfolio.py:274:        window: int = 63,
src/engine/swap_evidence.py:3:For every rebalance buy, its return over the next 21 and 63 sessions less Nifty Total
src/engine/swap_evidence.py:19:MONTH, QUARTER = 21, 63
src/loaders/trading_days.py:9:    a day later                  63%                   86%
src/ui/page_kit.py:109:def spark_img(s, w: int = 120, h: int = 28, last: int | None = 63) -> str:
src/ui/rule_settings.py:37:    "cfg_r_skip": (0, 0, 63),
src/ui/views/backtest_view.py:435:                "Leave out the latest sessions (days)", min_value=0, max_value=63, value=r["cfg_r_skip"], step=1,
src/ui/views/config_view.py:422:    "3M": "3 months to the latest close, about 63 sessions. The main swing of a "
src/ui/watchlist_lines.py:371:    months = max(1, round(int(MIN_OBSERVATIONS) / 21))          # 63 sessions: about three months
```

## pattern: `\b126\b`
```
research/compare_existing_vs_profile2.py:204:    high_52w = prices.rolling(252, min_periods=126).max()
scripts/build_breadth_history.py:48:HL_WINDOWS = (52, 126, 252)
scripts/research/indicator_screen.py:58:    "trend_r2": (+1, "smoothness", "R-squared of log price on time, 126 sessions"),
scripts/research/indicator_screen.py:59:    "clenow": (+1, "smoothness", "annualised slope x R-squared (Clenow), 126 sessions"),
scripts/research/indicator_screen.py:61:    "vol_126": (-1, "risk", "daily-return volatility, 126 sessions"),
scripts/research/indicator_screen.py:62:    "down_vol_126": (-1, "risk", "downside deviation, 126 sessions"),
scripts/research/indicator_screen.py:65:    "mdd_126": (+1, "risk", "worst fall from a peak inside 126 sessions (less negative is better)"),
scripts/research/indicator_screen.py:66:    "vol_ratio": (-1, "risk", "21-session volatility / 126-session volatility"),
scripts/research/indicator_screen.py:69:    "amihud": (+1, "volume", "mean |return| / traded value, 126 sessions (illiquidity premium)"),
scripts/research/indicator_screen.py:97:    hi = pf.rolling("365D", min_periods=126).max()
scripts/research/indicator_screen.py:112:    c = lp.rolling(126, min_periods=100).corr(t)
scripts/research/indicator_screen.py:114:    slope = (c * lp.rolling(126, min_periods=100).std(ddof=0)).div(t.rolling(126, min_periods=100).std(ddof=0), axis=0)
scripts/research/indicator_screen.py:120:    P["vol_126"] = r.rolling(126, min_periods=100).std(ddof=0) * np.sqrt(252)
scripts/research/indicator_screen.py:121:    P["down_vol_126"] = np.sqrt((r.clip(upper=0) ** 2).rolling(126, min_periods=100).mean() * 252)
scripts/research/indicator_screen.py:124:    P["idio_vol"] = np.sqrt(((P["vol_126"] ** 2) - (beta ** 2).mul((rb.rolling(126).std(ddof=0) * np.sqrt(252)) ** 2, axis=0)).clip(lower=0))
scripts/research/indicator_screen.py:125:    P["mdd_126"] = (pf / pf.rolling(126, min_periods=100).max()).rolling(126, min_periods=100).min() - 1
scripts/research/indicator_screen.py:126:    P["vol_ratio"] = r.rolling(21).std(ddof=0) / r.rolling(126, min_periods=100).std(ddof=0)
scripts/research/indicator_screen.py:130:    P["amihud"] = (r.abs() / v.replace(0, np.nan)).rolling(126, min_periods=100).mean()
scripts/research/indicator_screen.py:131:    P["log_value"] = np.log(v.rolling(126, min_periods=100).median().replace(0, np.nan))
scripts/research/midbreadth_lowvol.py:2:40-60% of the Nifty 500 above its 200D EMA, the less volatile names in the book's pool did better (126-session
scripts/research/midbreadth_lowvol.py:6:(126-session volatility); other months unchanged. Tested alone, on top of skip 5, and on top of skip 5 + the Bollinger
scripts/research/midbreadth_lowvol.py:34:    vol = pf.pct_change(fill_method=None).rolling(126, min_periods=100).std(ddof=0)
scripts/research/verify_exit.py:34:    hi = px.rolling("365D", min_periods=126).max()
src/core/config.py:231:HIGH_52W_MIN_OBSERVATIONS: Final[int] = 126
src/engine/backtester.py:42:    The reference is ``prices.iloc[start:idx + 1].rolling(len, min_periods=126).max().iloc[-1]``,
src/engine/book_risk.py:7:  the last 126 sessions, against the Nifty 500's daily returns. Standard
src/engine/book_risk.py:37:WINDOW = 126
src/engine/breadth.py:53:    lookback: int = 126,
src/engine/breadth.py:105:    lookback: int = 126,
src/engine/calendar_momentum.py:505:    observation count at 126 sessions. A stock can clear that and still be
src/engine/exit_watch.py:62:HIGH_SESSIONS = 126   # closes the 52W high needs (config.HIGH_52W_MIN_OBSERVATIONS)
src/engine/exit_watch.py:200:    """Symbols with an optional buy price: "HFCL 126.5, QUESS@340, TCS"."""
src/engine/metrics.py:18:basis -- 63 sessions of log returns for sizing, 126 daily simple returns for
src/engine/momentum.py:280:        self, window: int = 126, months: int | None = 6
src/engine/momentum.py:469:        short_hist_s = self._valid_counts.map(lambda v: "Yes" if v < 126 else "No")
src/engine/momentum_crash.py:17:below zero) and the market's variance over the prior 126 sessions.
src/engine/momentum_crash.py:40:VOL_SESSIONS = 126
src/engine/momentum_crash.py:49:    vol: float            # annualised volatility over 126 sessions
src/ui/components.py:662:        <span>Short history (under 126 sessions): <strong style="color: var(--c-ink);">{short_count}</strong></span>
src/ui/stock_lines.py:32:HIGH_SESSIONS = 126
src/ui/views/actions_view.py:94:                      placeholder="Symbols with an optional buy price, e.g. HFCL 126.5, QUESS@340, TCS",
src/ui/views/config_view.py:424:    "6M": "6 months to the latest close, about 126 sessions. An established trend.",
src/ui/views/market_view.py:105:_WINDOW_WORD = {52: "52-day", 126: "126-day", 252: "52W"}   # glossary: "52W high"
src/ui/views/market_view.py:191:                "New high / low means", [52, 126, 252], default=252, required=True,
src/ui/views/market_view.py:192:                format_func=lambda x: {52: "52-day", 126: "126-day", 252: "52-week"}[x],
```

## pattern: `\b189\b`
```
src/ui/views/config_view.py:425:    "9M": "9 months to the latest close, about 189 sessions. Persistence; more "
```

## pattern: `\b1e7\b|\b10_000_000\b|\b10000000\b|1_00_00_000`
```
scripts/build_extra_universe.py:71:        "schema_version": 1, "name": xu.NAME, "floor_cr": xu.FLOOR_RUPEES / 1e7, "months": {}}
scripts/build_extra_universe.py:104:          f"≥ ₹{xu.FLOOR_RUPEES / 1e7:,.0f} Cr outside the 750, in use from "
scripts/build_nse_long_prices.py:65:CRORE = 1e7
scripts/research/rebalance_rules_after_tax.py:37:CAPITAL = 1e7
src/core/config.py:214:MODEL_BOOK_CAPITAL: Final[float] = 10_000_000.0
src/engine/book_risk.py:41:CRORE = 1e7
src/engine/extra_universe.py:56:FLOOR_RUPEES = 2_000 * 10_000_000        # ₹2,000 Cr
src/engine/extra_universe.py:99:        "MarketCapCr": (m["mcap"] / 10_000_000).round(0).values,
src/engine/liquidity.py:21:CRORE = 1e7
src/engine/momentum.py:465:            {s: (_mc_d[s] / 1e7) if pd.notna(_mc_d.get(s)) else np.nan
src/engine/ultra_nano.py:30:CRORE = 10_000_000
src/loaders/extra_universe_loader.py:204:    caps = listed.set_index("Symbol")["MarketCapCr"] * 1e7
src/ui/views/actions_page.py:113:    return f"₹{fixed(v / 1e5, 1)} lakh" if v < 1e7 else f"₹{fixed(v / 1e7, 2)} Cr"
src/ui/views/dashboard_home_view.py:1440:            share = di.fpi_share_of_value(flows, float(caps.sum()) / 1e7)
```

## pattern: `\b1e5\b|\b100_000\b|\b1_00_000\b`
```
scripts/audit_raw_bars.py:17:   outside [low, high] by more than 1%. 2010-2018 rows carry value x 1e5 on
scripts/audit_raw_bars.py:66:    value = p["value"] / np.where(scale > 1e3, 1e5, 1.0)
scripts/build_nse_long_prices.py:159:    value.loc[rescaled] = value.loc[rescaled] / 1e5
scripts/research/loose_exit_checks.py:112:           "tax paid, Rs lakh": post["tax_paid"] / 1e5}
scripts/research/rebalance_rules_after_tax.py:218:                "tax paid, Rs lakh": post["tax_paid"] / 1e5,
src/loaders/nse_backfill.py:94:    TURNOVER_LACS is in lakhs (value / 1e5, two decimals); fields NSE's Pd
src/loaders/nse_backfill.py:110:        raw["TURNOVER_LACS"] = (_num(raw["TOTTRDVAL"]) / 1e5).astype(str)
src/loaders/nse_backfill.py:116:    lakh = 1e5
src/loaders/nse_backfill.py:118:        r = (turnover * 1e5 / traded).replace([np.inf, -np.inf], np.nan).dropna()
src/ui/stock_lines.py:105:    return cr(v).removeprefix("+") if abs(v) >= 1e5 else f"{inr(v)} Cr"
src/ui/views/actions_page.py:113:    return f"₹{fixed(v / 1e5, 1)} lakh" if v < 1e7 else f"₹{fixed(v / 1e7, 2)} Cr"
src/ui/views/actions_page.py:637:                                        step=100_000, value=av.kite_capital(), key=av.KITE_CAPITAL_KEY,
src/ui/views/dashboard_home_view.py:946:    rnd = lambda s: [None if pd.isna(v) else round(float(v) / 1e5, 2) for v in s]  # noqa: E731  ₹ lakh Cr
```

## pattern: `\b2000\b|\b2_000\b`
```
scripts/audit_baseline.py:251:    print(json.dumps(result, indent=1, default=str)[:2000])
scripts/collect_nse_dii.py:72:    return pd.Period(year=2000 + int(m.group(2)), month=hit[0], freq="M")
scripts/nse_earnings_review.py:446:                end_year = 2000 + int(issue[4:]) - (0 if issue[1] == "4" else 1)
scripts/production_qa.py:410:                    timeout=2_000).strip():
scripts/production_qa.py:629:        page.wait_for_timeout(2_000)
scripts/production_qa.py:754:                page.wait_for_timeout(2_000)
scripts/production_qa.py:930:                    ).first.inner_text(timeout=2_000).strip()
scripts/production_qa.py:936:                    raw = thumb.inner_text(timeout=2_000).strip()
scripts/production_qa.py:939:                             node.inner_text(timeout=2_000).splitlines() if ln.strip()]
scripts/production_qa.py:1186:                                                  timeout=2_000)
scripts/research_lookback_sweep.py:211:def paired_bootstrap(r: pd.DataFrame, base: str, rf: float, n: int = 2000, block: int = 63,
src/engine/corporate_actions.py:51:    0.2000: "1:5 split",
src/engine/earnings_review.py:76:    n, fy = int(q[1]), 2000 + int(q[4:])
src/engine/extra_universe.py:56:FLOOR_RUPEES = 2_000 * 10_000_000        # ₹2,000 Cr
src/engine/ultra_nano.py:186:    edges = [(0, 500), (500, 800), (800, 1_000), (1_000, 2_000), (2_000, 5_000), (5_000, 10_000),
src/loaders/nse_bundle.py:155:            {"year": d.dt.year.where(ok, 2000), "month": d.dt.day.where(ok, 1),
src/loaders/nse_bundle.py:177:        {"year": d.dt.year.where(ok, 2000), "month": d.dt.day.where(ok, 1),
src/ui/page_kit.py:133:    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
src/ui/record_line.py:108:    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{rect}'
src/ui/views/backtest_view.py:603:    ticks = [t for t in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000) if t <= top * 1.2]
src/ui/views/dashboard_home_view.py:489:    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
src/ui/views/stock_view.py:289:    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="220" height="170" viewBox="0 0 220 170">'
```

## pattern: `\b750\b`
```
app.py:319:    Measured against the published snapshot on 2026-09-15, eight of the 750
app.py:749:    """The stocks a system ranks: the 750, Nano Cap, or both as one list."""
app.py:760:    one list. The 750's Yahoo cache only ever holds the 750: extra stocks come
app.py:761:    from their own file, so they cannot move the 750's coverage judgements.
app.py:986:                       "Nifty 750.")
app.py:1195:    without NSE's list on disk ranks the 750 (THREE_SYSTEMS.md), and says so."""
app.py:1197:        return SYSTEM_NAMES[SYSTEM_750], "The Nifty 1000's list is not available, so the Nifty 750 is ranked."
nse_index_rebuild/reverse2.py:4:TARGET = {"NIFTY_50": 50, "NIFTY_NEXT_50": 50, "NIFTY_MIDCAP_150": 150, "NIFTY_SMALLCAP_250": 250, "NIFTY_MICROCAP_250": 250, "NIFTY_TOTAL_MARKET": 750, "NIFTY_500": 50
scripts/audit_baseline.py:15:  screener_prices.parquet   the release store the 750 is ranked from
scripts/build_breadth_history.py:9:                               universe "total_market": the 750 ranked here, members of the day,
scripts/build_breadth_history.py:15:                               the same "Stocks that qualify" as the 750's (S193 A6).
scripts/build_extra_universe.py:104:          f"≥ ₹{xu.FLOOR_RUPEES / 1e7:,.0f} Cr outside the 750, in use from "
scripts/build_momentum_health.py:119:    """data/momentum_health_{750,1000,nano}.csv from each system's own members; {system: months}."""
scripts/build_weekly_fill_extra.py:101:    less today's 750: the 750's frame is not this file's to change (S57 was asked
scripts/build_weekly_fill_extra.py:116:    """nano_symbols plus the Nifty 1000's members outside the 750: the stocks the file fills.
scripts/build_weekly_fill_extra.py:118:    Owner, 22 Nov 2026: the Nifty 1000's other members follow the 750's price process
scripts/build_weekly_fill_extra.py:299:                    help="--nano: kept so older calls still work; the Nifty 1000's members outside the 750 "
scripts/canonical_parity_check.py:289:    stored_books = freeze_bundle.load_books().get("750", {})
scripts/headless_smoke.py:26:MIN_TABLE_ROWS = 500  # the table shows the full 750-name universe
scripts/headless_smoke.py:158:MIN_1000_ROWS = 900  # the Nifty 1000, less members still being priced (S175): more than the 750's
scripts/headless_smoke.py:162:    """The Screener with ?sys=1000 ranks the Nifty 1000, not the 750 (S194 L5: no check opened it)."""
scripts/nse_classification.py:17:Who is asked: the Nifty Total Market (750), the Nifty 1000, the > ₹2,000 Cr list
scripts/nse_classification.py:60:    "750": os.path.join(ROOT, "data", "indices", "ind_niftytotalmarket_list.csv"),
scripts/nse_classification.py:250:    lists = lists or {k: v for k, v in LISTS.items() if k in ("750", "1000")}
scripts/precompute_systems.py:1:"""Precompute the Nano Cap and Combined rankings, as sync_data does for the 750.
scripts/precompute_systems.py:4:by the same function as the 750's (sync_data._precompute_rankings), from the
scripts/precompute_systems.py:10:  universe  extra_universe_loader.system_universe over the 750's index list
scripts/precompute_systems.py:13:            750 and the Nano Cap list), NSE for what it lacks; no Yahoo
scripts/precompute_systems.py:14:  caps      the 750's cached market caps, the Nano Cap list's for the rest
scripts/replay_frozen_month.py:4:    python scripts/replay_frozen_month.py --system 750 --month 2026-11
scripts/replay_frozen_month.py:23:`--system` takes the ledger's key: 750, nano, combined, 1000, shadow, shadow_high90...
scripts/replay_frozen_month.py:43:    return ROOT / "data" / ("track_record.json" if system == "750" else f"track_record_{system}.json")
scripts/replay_frozen_month.py:118:    ap.add_argument("--system", help="ledger key: 750, nano, combined, 1000, shadow_<book>")
scripts/research/cost_and_index_tax.py:28:           ("750 2026", "nifty_total_market", "2026-01-01"))
scripts/research/fixed_buys.py:11:Runs: Nifty 500 as it stood, Jan 2010 to date; the live 750, Jan 2026 to date.
scripts/research/let_winners_run.py:13:  record    Nifty Total Market (the live 750), Jan 2026 to date: the live
scripts/research/rebalance_rules_after_tax.py:207:                              ("record 2026 (750)", "nifty_total_market", "2026-01-01")):
scripts/s198_measure.py:5:Nifty 750, the Nifty 1000 and Ultra Nano Cap (₹1,000 Cr or more outside the
scripts/s198_measure.py:14:     buys and sells against today's "> ₹2,000 Cr outside the 750", and the
scripts/s198_measure.py:71:NEW = ("750", "1000", "ultra_nano")
scripts/s198_measure.py:72:TODAY = ("750", "1000", "nano_today", "combined_today")
scripts/s198_measure.py:74:    "750": {"name": "Nifty 750", "sector_key": "750", "costs": (30.0,)},
scripts/s198_measure.py:78:    "nano_today": {"name": "> ₹2,000 Cr outside the 750 (today)", "sector_key": "nano",
scripts/s198_measure.py:186:            rows.append({"date": day.isoformat(), "skipped": "before the 750's recorded history"})
scripts/s198_measure.py:253:    the committed list excluded the 750 file of its build day, this one the
scripts/s198_measure.py:254:    750 recorded on the date.
scripts/s198_measure.py:446:         "system for comparison: ₹2,000 Cr or more outside the 750 on the same date.", "",
scripts/s198_measure.py:449:         f"{out['caps']['nifty_1000_recorded_from'] or '–'}; before it a **proxy** (the 750 plus the "
scripts/s198_measure.py:617:        timelines["750"] = h750
scripts/s226_measure.py:21:first, then data/reference/nse_classification.csv, in the 750's spelling); a symbol neither
scripts/s226_measure.py:26:    python scripts/s226_measure.py --system 750 --prices /path/nse_long_close.parquet --months 12
scripts/screener_earnings.py:457:    """The stocks the site ranks and shows, from NSE's own index files (the 750, the Nifty 1000) and the Nano list
scripts/sync_data.py:69:    2026-10-14: the 750's precompute raised, the job printed "skipped" and
scripts/sync_data.py:198:    750 and the Nifty 1000 were kept, so the list's own pages divided by the 192 of its 411
scripts/sync_data.py:423:        record_precompute_failure("750", exc)
scripts/sync_former_member_prices.py:47:    needs a price for its sale just as a former 750 member does (ENNATURE and
scripts/sync_nse_prices.py:42:    members follow the 750's price process, this file included. They join it only by
scripts/sync_nse_prices.py:359:    a column of a few weeks (237 on 22 Nov 2026, all of them stocks the 750's record needs). The raw pack holds NSE's
scripts/sync_screener.py:10:2026-09-17 it reached 378 of 750 symbols and stayed there for over two days,
scripts/sync_screener.py:78:    history. This is the publication gate that prevents a 749/750 store from
scripts/sync_screener.py:190:    """The 750, then the Nifty 1000's other members: the symbols the night is gated on.
scripts/sync_screener.py:192:    The Nifty 1000 members outside the 750 are held to the 750's rules (owner,
scripts/sync_screener.py:193:    22 Nov 2026: "check how nifty 750 works"): a newcomer gets its history
scripts/sync_screener.py:198:    30 Oct close, S194). The 750 stay first, so a run the site stops partway
scripts/sync_screener.py:199:    loses the 1000's extras before any of the 750. Without the list, the 750.
scripts/sync_screener.py:210:    """The stocks of the extra lists not already in the 750 (empty without a list).
scripts/sync_screener.py:213:    Collected after the 750 and best effort: none of them is part of the
scripts/sync_screener.py:215:    750 depend on (src/engine/extra_universe.py).
scripts/sync_screener.py:243:          f"{len(core)} of the 750, {len(symbols) - len(core)} more of the Nifty 1000")
scripts/sync_screener.py:249:    print(f"Extra universe (best effort, after the 750): {len(extras)} symbols")
scripts/sync_screener.py:334:        print("Extra universe skipped: the site asked us to stop during the 750.")
scripts/update_track_record.py:14:--system picks the record: 750 (default, data/track_record.json), nano or
scripts/update_track_record.py:18:--shadow freezes the Recommendation's shadow record instead: the 750 under
scripts/update_track_record.py:74:    The shadow record is the 750's universe and membership under its own pinned
scripts/update_track_record.py:79:            raise SystemExit("--shadow is the Nifty 750's; it takes no --system")
scripts/update_track_record.py:132:    """The 750 book's industry and size at each rebalance the file lacks (src/engine/book_exposure.py)."""
scripts/update_track_record.py:219:                         f"(750, from Nov 2026); or one of: {', '.join(SHADOWS)}")
scripts/update_track_record.py:274:    print(f"  {len(symbols)} symbols ({len(core)} in the 750, {len(extra)} "
src/core/datasets.py:157:    Dataset("data/momentum_health_750.csv", "Momentum’s record, Nifty 750", "month", MONTHLY,
src/core/datasets.py:160:            why="as Momentum’s record, for the Nifty 750; written on the 2nd to 6th"),
src/core/tickers.py:11:3,750 belonged -- each series split in half with NaNs on both sides.
src/engine/backtester.py:1023:    already tens of MB at 750 symbols (see the note where it is built).
src/engine/calendar_momentum.py:396:    Verified against the loop on the real 750-symbol universe: identical cells
src/engine/corporate_actions.py:12:sessions across 750 symbols.
src/engine/corporate_actions.py:404:    did NOT change for a single one of them: 17 of 750 lit green before and
src/engine/dashboard_insights.py:7:- The market is Nifty Total Market, the 750 stocks this site ranks
src/engine/dashboard_insights.py:543:    """The 750 three ways against the market, percent: equal-weighted,
src/engine/earnings_review.py:95:OUR_INDICES = INDICES[:4] + ("Nifty Microcap 250", "Nifty 500", "Nifty Total Market")   # the 750: S230
src/engine/extra_universe.py:1:"""The extra universe: every listed stock of ₹2,000 Cr or more outside the 750.
src/engine/extra_universe.py:5:Configuration; the default stays the 750, and the model portfolio, Actions and
src/engine/extra_universe.py:28:SYSTEM_750 = "750"
src/engine/extra_universe.py:37:SYSTEM_NAMES = {SYSTEM_750: "Nifty 750", SYSTEM_1000: "Nifty 1000",
src/engine/extra_universe.py:45:UNIVERSE_SHORT = {SYSTEM_750: "750", SYSTEM_1000: "1000",
src/engine/extra_universe.py:76:    exclude is the 750. Industry is TradingView's sector where the
src/engine/freeze_bundle.py:52:    """'750' for data/track_record.json, else the ledger's suffix ('nano', 'shadow_high90')."""
src/engine/freeze_bundle.py:55:    return rest or "750"
src/engine/market_questions.py:494:    Market's reading on 9 of 750 sessions, S154). A session with fewer than `min_sessions` in its year is left out."""
src/engine/membership.py:16:entirely repetition. A baseline of ~750 symbols and a handful of small diffs
src/engine/nifty1000_backfill.py:7:therefore OUR reconstruction, by the index's own construction (the 750 plus 250
src/engine/nifty1000_backfill.py:11:                        ∪  the 250 that NSE's first list we hold adds to the 750
src/engine/nifty1000_backfill.py:68:    `total_market` is the 750's entry (baseline + changes) already updated for
src/engine/nifty1000_backfill.py:70:    recorded on every date the 750 changed in between, and on `observed` if the
src/engine/parity_audit.py:24:def load_accepted_drift(path: Path = ACCEPTED_DRIFT_PATH, system: str = "750") -> dict[str, Any]:
src/engine/parity_audit.py:27:    The Nifty 750's are under "months" (the original layout); every other
src/engine/parity_audit.py:30:    October accepted like the 750's).
src/engine/parity_audit.py:36:    if system == "750":
src/engine/pipeline.py:11:52-week high, ATH, drawdown, persistence), about 30 seconds over 750 symbols on
src/engine/sectors_page.py:7:read against the same construction over all ranked stocks, "the 750". NSE's sector
src/engine/sectors_page.py:79:    lead6_3m: float | None      # the six-month lead over the 750, read 3 months ago
src/engine/sectors_page.py:100:    gap: dict[str, float | None]          # the 750 less Nifty Total Market, pts: "1", "3", "6", "12", "6_1m", "6_3m"
src/engine/sectors_page.py:110:    """Each group's lead over the 750, both equal-weighted (the construction of
src/engine/sectors_page.py:148:    """Each group's `months` lead over the 750, read at each week's last session and at `ld.when` (S237 G3: the lead's
src/engine/swap_evidence.py:6:sold. First checked 21 Nov 2026 on the 750 record: 90 buys +3.1 pts in their first month,
src/engine/system_momentum.py:5:chose (23 Nov 2026) "The 750's own stocks from 2021" and "B2": each system's top fifth against the
src/engine/system_momentum.py:11:- 750: NSE's Nifty Total Market (the 500 and the Microcap 250), recorded from 29 Oct 2021.
src/engine/systems.py:3:Owner, 2026-09-27: three systems in one app -- Nifty 750, Nano Cap and
src/engine/systems.py:10:  Nifty 750  NSE's constituents, from data/membership_history.json
src/engine/track_record.py:273:    """The first month this ledger may hold: its own, else the 750's INCEPTION.
src/engine/ultra_nano.py:17:(`src/engine/extra_universe.py` keeps today's ₹2,000 Cr outside the 750).
src/engine/ultra_nano.py:34:TODAY_FLOOR_CR = xu.FLOOR_RUPEES / CRORE   # today's "> ₹2,000 Cr" list, outside the 750
src/engine/ultra_nano.py:67:    """The Nifty 1000 on a date before NSE published it: the 750 plus the largest others to `size`.
src/engine/ultra_nano.py:179:    """Today's system on the same date: ₹2,000 Cr or more outside the 750."""
src/loaders/benchmark_indices.py:8:  same 750 stocks this site ranks; the live benchmark from Jan 2026 (owner,
src/loaders/benchmark_indices.py:15:  Quality 50, which picks from the same 750 stocks.
src/loaders/extra_universe_loader.py:3:Kept apart from the 750's loaders on purpose: the index loader fetches NSE's
src/loaders/extra_universe_loader.py:5:reader, and nothing here touches the 750's.
src/loaders/extra_universe_loader.py:60:    750's own rows (and their tags) and uses this only for the other 250.
src/loaders/extra_universe_loader.py:87:    """{key: label} for every industry the 750's own file (Nifty Total Market) uses."""
src/loaders/extra_universe_loader.py:101:    """NSE's industry in the 750's own spelling, matched automatically.
src/loaders/extra_universe_loader.py:103:    The Nifty 1000 file wrote "Oil, Gas & Consumable Fuels" and "Media, Entertainment & Publication" where the 750's
src/loaders/extra_universe_loader.py:106:    matched to the 750's label with the same key (case, punctuation, spacing, "&"/"and" ignored); a label the 750
src/loaders/extra_universe_loader.py:117:            "Nifty 1000 industry %r matches none of the 750's; kept as NSE writes it.", text)
src/loaders/extra_universe_loader.py:127:    """The list a system adds to the 750: none, the ₹2,000 Cr list, or the Nifty 1000."""
src/loaders/extra_universe_loader.py:134:    """NIFTY NANOCAP 250: the Nifty 1000's members outside the current 750."""
src/loaders/extra_universe_loader.py:142:    """Return Nano Cap candidates after giving the current 750 priority.
src/loaders/extra_universe_loader.py:145:    can move a candidate into the 750 before the next Nano rebuild, so the
src/loaders/extra_universe_loader.py:146:    effective live Nano universe must always subtract the current 750.
src/loaders/extra_universe_loader.py:155:    """Hard invariant: effective Nano and the current 750 may never overlap."""
src/loaders/extra_universe_loader.py:166:    """The stocks a system ranks: 750, effective Nano Cap, their union, or the Nifty 1000.
src/loaders/extra_universe_loader.py:171:    list is only a candidate list; the current 750 always has priority.
src/loaders/extra_universe_loader.py:185:    """(core, extra): the part the 750's price files serve, and the rest."""
src/loaders/extra_universe_loader.py:199:    holds only the 750, and the fallback is one Yahoo request per stock.
src/loaders/extra_universe_loader.py:234:    """The 750's price frame beside the extra universe's, one copy per stock.
src/loaders/extra_universe_loader.py:236:    The 750's Yahoo files keep every stock they ever held, so a stock that
src/loaders/extra_universe_loader.py:237:    left the 750 for Nano Cap (HEG, 2026-09) is in both: two copies of the
src/loaders/extra_universe_loader.py:239:    the current one for its members, so the 750's copy is dropped.
src/loaders/former_members.py:6:flatters the result. In 2026, 54 to 98 of the 750 members at each month end had
src/loaders/former_members.py:117:    accuracy 82% on the 750). A name nothing can place falls to "Other", which the
src/loaders/former_members.py:148:    """{symbol: NSE industry} from the Nifty 1000 list, in the 750's spelling; {} without it."""
src/loaders/indices_loader.py:134:    mark the 750's sync as failed, nor its count enter the universe size.
src/loaders/nse_classification.py:5:where the 750 shows "Healthcare" (S189 item 6 (a)). data/reference/nse_classification.csv
src/loaders/nse_classification.py:7:lists. This module gives the Screener's table NSE's sector in the 750's spelling:
src/loaders/nse_classification.py:69:    """{symbol: NSE sector, in the 750's spelling}: NSE's lists first, then the classification file."""
src/loaders/nse_classification.py:96:    """A copy of `frame` whose Industry is NSE's sector where one is known; the 750 unchanged.
src/loaders/nse_classification.py:171:    (always on the 750, on the others when the sector passed the coverage guard). The input frame
src/loaders/nse_prices.py:720:    """The record's price frame: NSE as published, for the 750 and the names it dropped.
src/loaders/price_loader.py:66:    The screener then ranked 0 of 750 stocks. The giveaway in the logs was
src/loaders/price_loader.py:157:    750-symbol × 5-field frame (3 750 columns) that is roughly 45 000 string
src/loaders/price_source.py:9:half and sometimes stalls outright: 2026-09-17 reached 378 of 750 symbols and
src/loaders/price_source.py:10:had not moved 44 hours later, while screener had all 750 the next morning.
src/loaders/price_source.py:22:    at 0.47x the real ATR across 750 symbols -- so a 2xATR stop would sit 53%
src/loaders/ranking_store.py:5:750 symbols, on one shared Streamlit Cloud core, while a reader watched a
src/loaders/ranking_store.py:197:def asset_name(system: str = "750") -> str:
src/loaders/ranking_store.py:199:    return RANKINGS_SNAPSHOT_ASSET if system == "750" else f"rankings_{system}.parquet"
src/loaders/ranking_store.py:202:def dataset_name(system: str = "750") -> str:
src/loaders/ranking_store.py:204:    return app_source.RANKINGS if system == "750" else f"{app_source.RANKINGS}_{system}"
src/loaders/ranking_store.py:208:    return "rankings" if system == "750" else f"rankings_{system}"
src/loaders/ranking_store.py:211:def _snapshot_from_r2(system: str = "750") -> tuple[pd.DataFrame | None, dict[str, Any] | None]:
src/loaders/ranking_store.py:233:                   system: str = "750") -> tuple[pd.DataFrame | None, dict[str, Any] | None]:
src/loaders/ranking_store.py:243:    target = url or (RANKINGS_SNAPSHOT_URL if system == "750" else (
src/loaders/screener_loader.py:4:sometimes never finishes: 2026-09-17 sat at 378 of 750 symbols for more than
src/ui/formats.py:230:    """The ranked pages' footer, one sentence for every page (S203 cm.foot.1): "Data to 20 Nov 2026 · NSE. 750 stocks
src/ui/rule_settings.py:28:    "cfg_r_keep": (int(_CFG["buffer_n"]), 1, 750),
src/ui/screener_table.py:236:    (audit F62): the 750 inline polylines were 563 KB of a 2.4 MB frame.
src/ui/screener_table.py:624:// (20 Nov 2026, TODO S141): the Screener sends all 750 rows so a header sort
src/ui/stock_chart.py:77:    with all 750 volumes and not one price, so `High` existed as a full column
src/ui/stock_lines.py:29:MARKET = "Nifty Total Market"   # S165: the market the 750 is measured against, named in full (S173 rule 6)
src/ui/stock_lines.py:65:    the systems' lists" on the 750 while the > ₹2,000 Cr list ranked it 1st as SHUKRAPHAR)."""
src/ui/stock_lines.py:110:    """How the page names the ranked list: "Rank of 750", "12th of 750"."""
src/ui/stock_lines.py:111:    short: str          # UNIVERSE_SHORT: "750", "1000", "> ₹2,000 Cr list", "combined universe"
src/ui/stock_lines.py:128:        """'the 750', 'the > ₹2,000 Cr list' (the typical stock is the median of ...)."""
src/ui/stock_lines.py:171:    """'Sansera Engineering is 12th of 750, passes both filters and is in the model book.'"""
src/ui/views/actions_page.py:598:def render(rank_df: pd.DataFrame, adj_close: pd.DataFrame, benchmark_close, system: str = "750",
src/ui/views/actions_view.py:137:                        system: str = "750") -> None:
src/ui/views/backtest_view.py:354:                "Keep a holding while its rank is within the top", min_value=1, max_value=750,
src/ui/views/backtest_view.py:1349:    """Say so when a system other than the 750 is chosen: these runs pick their own index (S193 C)."""
src/ui/views/config_view.py:273:        SYSTEM_1000: (f"NSE's Nifty 1000: the 750 plus {NANOCAP_250_NAME} (our name for NSE's other "
src/ui/views/config_view.py:275:        SYSTEM_NANO: f"₹2,000 Cr or more outside the 750 · {count}record from Oct 2026",
src/ui/views/config_view.py:276:        SYSTEM_COMBINED: "The 750 and > ₹2,000 Cr, ranked together · record from Oct 2026",
src/ui/views/config_view.py:285:        help="Every page follows this choice. Nifty 1000 is NSE's index, the 750 and 250 more. "
src/ui/views/config_view.py:286:             "> ₹2,000 Cr is every stock of ₹2,000 Cr or more outside the 750, fixed at each "
src/ui/views/config_view.py:288:             + ", ranked among themselves; Combined ranks the 750 and > ₹2,000 Cr as one list.",
src/ui/views/dashboard_home_view.py:385:    rows = [{"name": "Nifty Total Market", "sub": "NSE, about 750 stocks"}, {"name": "The book", "sub": "After costs", "bold": True}]
src/ui/views/dashboard_home_view.py:418:        how("Each row is a return for the month: Nifty Total Market (about 750 stocks), the model book, "
src/ui/views/dashboard_home_view.py:423:        f'<p class="dh-note">{e(late + " ") if late else ""}{e(dash_line)}{_fmt.PTS_NOTE} The yardstick is Nifty Total Market, about 750 stocks. '
src/ui/views/dashboard_home_view.py:674:def _lag_note(lag, against: str = "the 750", since: str = "2021", short: str | None = None, long=None) -> str:
src/ui/views/dashboard_home_view.py:806:                     lag: di.MomentumLag | None = None, uni: str = "750", since: str = "2021", long=None,
src/ui/views/dashboard_home_view.py:846:    record = (f"The Nifty 750’s record, which Combined reads, starts in {e(since)}." if since and borrowed else
src/ui/views/dashboard_home_view.py:971:                  universe: str = "750", as_of: pd.Timestamp | None = None) -> list:
src/ui/views/dashboard_home_view.py:1053:def _typical_html(typical, universe: str = "750") -> str:
src/ui/views/dashboard_home_view.py:1108:def _shared_parts(by_size, typical, book_sizes, universe: str = "750", month: str = "the month") -> list:
src/ui/views/dashboard_home_view.py:1161:def section_size(rows, book_sizes: dict[str, float], by_size=None, typical=None, universe: str = "750",
src/ui/views/dashboard_home_view.py:1257:                   universe: str = "750", pit: bool = True) -> list:
src/ui/views/dashboard_home_view.py:1313:                     system: str = "750", volume: pd.DataFrame | None = None) -> None:
src/ui/views/dashboard_home_view.py:1420:        lead[0] = (label, value, (note + "; " if note else "") + "the Nifty 750's record (Combined keeps none)")
src/ui/views/dashboard_home_view.py:1498:    breadth = _breadth_spec(mkt_line, hist.get("above_200"), idx_end, UNIVERSE_SHORT.get(system, "750"))
src/ui/views/dashboard_home_view.py:1502:    uni = UNIVERSE_SHORT.get(system, "750")
src/ui/views/dashboard_home_view.py:1524:    parts += section_size(sizes, book_sizes, by_size, typical, UNIVERSE_SHORT.get(system, "750"), f"{as_of:%B}",
src/ui/views/dashboard_home_view.py:1528:                            UNIVERSE_SHORT.get(system, "750"), system == SYSTEM_750)
src/ui/views/dashboard_home_view.py:1583:    """Momentum's lead each completed month over the system's whole record (the 750's from December 2021):
src/ui/views/dashboard_home_view.py:1723:                  universe: str = "750") -> dict | None:
src/ui/views/dashboard_home_view.py:1823:           month: str = "the month", universe: str = "750", fill: pd.Timestamp | None = None,
src/ui/views/guide_view.py:48:    the record the 750 is scored on); None when the record cannot be read (S203 gd.step.1)."""
src/ui/views/market_questions_view.py:518:def highs_today_html(hl: pd.DataFrame, universe: str = "750") -> str:
src/ui/views/market_questions_view.py:557:                    nnh: pd.Series | None = None, pit: bool = True, universe: str = "750",
src/ui/views/market_questions_view.py:746:                                  size: dict[str, pd.Series], pit: bool = True, universe: str = "750",
src/ui/views/market_questions_view.py:822:            'back in time: a members-of-the-day history is kept for the Nifty 750 only, so the past may read a few '
src/ui/views/market_view.py:179:                             market, size_closes(), pit_ok, UNIVERSE_SHORT.get(system, "750"), name)
src/ui/views/portfolio_page.py:5:industry and size (now, against the 750, and at every rebalance), returns by
src/ui/views/portfolio_page.py:133:    system: str = "750"
src/ui/views/portfolio_page.py:421:    sub = (f"₹1 Cr was put in on {_fmt.date(begun)}. The book follows the {SYSTEM_NAMES.get(p.system, 'Nifty 750')} rules "
src/ui/views/portfolio_page.py:550:    uni = e(UNIVERSE_SHORT.get(p.system, "750"))
src/ui/views/portfolio_page.py:593:    return _sec([_head("pf-exp", "Sector & size", f"now, against the {UNIVERSE_SHORT.get(p.system, '750')}, and at every rebalance {since}"),
src/ui/views/portfolio_page.py:704:    ("Small Cap and Micro Cap" on the 750; "Nano Cap and Ultra Nano Cap" on the > ₹2,000 Cr list; S193 C); [] when
src/ui/views/portfolio_page.py:753:    """The first day of the system's record (the 750: 1 Jan 2026)."""
src/ui/views/portfolio_page.py:1093:    """"the 750", "the 750 and the 1000", "the 750, the 1000 and the list"; "" for none (it read "all of them")."""
src/ui/views/ranking_view.py:193:    -- whether or not anyone ever pressed the button. Measured at ~40ms for 750
src/ui/views/ranking_view.py:726:    """The Screener's footnote for the systems beyond the 750: what is ranked, and the stocks not ranked yet
src/ui/views/ranking_view.py:811:def screener_lede(rank_df: pd.DataFrame, adj_close: pd.DataFrame | None, universe: str = "750") -> str:
src/ui/views/ranking_view.py:825:    """{uni} for the chosen system: "750", "1000", "> ₹2,000 Cr list". The Nifty 1000 without NSE's list on disk
src/ui/views/ranking_view.py:826:    ranks the 750 (app.py `_ranked_list`), and the lede then names the 750."""
src/ui/views/ranking_view.py:837:    return UNIVERSE_SHORT.get(system, "750")
src/ui/views/sector_view.py:2:Sectors (S174): which sectors lead the 750, whether a lead is broad, and NSE's own sector
src/ui/views/sector_view.py:8:equal-weighted index of its ranked stocks against the same over all of them, "the 750"
src/ui/views/sector_view.py:252:def head_question(noun: str, uni: str = "750") -> str:
src/ui/views/sector_view.py:257:def head_title(ld: sp.Leads, sh, noun: str, uni: str = "750") -> str:
src/ui/views/sector_view.py:275:def head_lede(ld: sp.Leads, noun: str, nse: dict | None, uni: str = "750") -> str:
src/ui/views/sector_view.py:296:def head(ld: sp.Leads, sh, noun: str, nse: dict | None, uni: str = "750") -> list:
src/ui/views/sector_view.py:335:def lead_example(ld: sp.Leads, sh, uni: str = "750") -> str:
src/ui/views/sector_view.py:369:def section_lead(ld: sp.Leads, sh, noun: str, nse_sectors: bool = True, uni: str = "750",
src/ui/views/sector_view.py:448:def broad_headline(ld: sp.Leads, gaps: list[sp.Gap], sh, uni: str = "750") -> str:
src/ui/views/sector_view.py:468:def section_broad(ld: sp.Leads, nse: dict, sh, uni: str = "750") -> list:
src/ui/views/sector_view.py:517:def section_indices(ld: sp.Leads, nse: dict, sh, uni: str = "750") -> list:
src/ui/views/sector_view.py:588:def months_headline(months: pd.DataFrame, sh, noun: str, uni: str = "750") -> tuple[str, str]:
src/ui/views/sector_view.py:623:def section_months(months: pd.DataFrame, sh, noun: str, uni: str = "750") -> list:
src/ui/views/sector_view.py:676:def map_text(uni: str = "750") -> dict:
src/ui/views/sector_view.py:681:def map_headline(rows: list[dict], sh, noun: str, uni: str = "750") -> str:
src/ui/views/sector_view.py:693:def section_map(views: dict, sh, noun: str, uni: str = "750") -> list:
src/ui/views/sector_view.py:717:def inside_headline(allr: sp.Share, rest: list[sp.Share], sh, uni: str = "750") -> str:
src/ui/views/sector_view.py:734:                   uni: str = "750") -> list:
src/ui/views/sector_view.py:812:def page_parts(model: dict, rank_df: pd.DataFrame, col: str, nse_sectors: bool = True, uni: str = "750",
src/ui/views/sector_view.py:845:    universe = UNIVERSE_SHORT.get(system, "750")
src/ui/views/stock_view.py:519:    """' See it in the Nifty 750 → · See it in the Nifty 1000 →' for each other system ranking it."""
src/ui/views/track_record_view.py:23:    is valid for Nifty 750, but it cannot be reused for Nano Cap because Nano
src/ui/views/track_record_view.py:24:    is deliberately disjoint from the 750; Combined may contain both. The
src/ui/views/watchlist_view.py:125:                          benchmark_close: pd.Series | None = None, system: str = "750",
src/ui/views/watchlist_view.py:126:                          system_name: str = "Nifty 750", ranked_name: str | None = None,
src/ui/views/watchlist_view.py:131:    it differs (the Nifty 1000 without its list ranks the 750), with `ranked_note`
src/ui/watchlist_lines.py:69:    """A system's name in a sentence: "the Nifty 750", "> ₹2,000 Cr", "Combined"."""
src/ui/watchlist_lines.py:328:    """'TMPV ranks 697th of the 750 and fails both filters.'"""
src/ui/watchlist_lines.py:355:    """'12th of 750 in the Nifty 750 and 17th of 1,000 in the Nifty 1000'."""
src/ui/watchlist_lines.py:434:            why = (" It leaves out the Nifty 750’s stocks." if str(universe).startswith(">")
src/ui/watchlist_lines.py:435:                   and any(str(h[0]) == "Nifty 750" for h in hits) else "")
src/ui/watchlist_lines.py:451:    """'2 of your symbols are not in the Nifty 750: 1 was renamed, 1 is in > ₹2,000 Cr.' (a count is a figure, rule 11)"""
```

## pattern: `\b0\.06\b|\b0\.065\b|\b0\.07\b|\b6\.5\b|rf_rate|risk_free`
```
research/evaluate_recent_horizons.py:564:        f"{float(stats0['risk_free_rate']):.2%} risk-free rate; the Sortino "
scripts/research/ema_cross.py:10:     below slow) and the money earns 6.5% a year until the next rebalance; 30 bps on the sale. Same replay as
scripts/research/ema_cross.py:66:    print(f"\nB. daily exit on the bearish cross (replay without exits: {rbase['a year %']:.2f}% a year, cash at 6.5%):")
scripts/research/exit_rules.py:12:  Daily stops (replay of the baseline's books, cash at 6.5%): -15% from the fill; -15% from the high since the fill.
scripts/research/exit_rules.py:31:CASH = 0.065
scripts/research/exit_rules.py:110:    print("\nDAILY STOPS (replay of the baseline's books, sold stock's money in cash at 6.5% to the month's end)")
scripts/research/rs_daily_exit_cash.py:1:"""The daily exit on a relative-strength flip, with cash earning 6.5% a year (S243 left this unchecked: the first
scripts/research/rs_daily_exit_cash.py:5:cash) earns 6.5% a year, compounded daily over 252 sessions. Bar, as before and fixed first: at least +0.5 pts a
scripts/research/rs_daily_exit_cash.py:23:CASH = 0.065
scripts/research/rs_daily_exit_cash.py:66:    print(f"replay without exits: {ps['a year %']:.2f}% a year, max drawdown {ps['worst fall %']:.1f}% (cash at 6.5%)")
scripts/research/score_skip_engine.py:12:Writes one JSON line per skip to stdout: CAGR, max drawdown, Sharpe (6.5% cash),
scripts/research/score_skip_engine.py:35:RF = 0.065
scripts/research_lookback_sweep.py:320:    rf = float(st["risk_free_rate"].iloc[0])
scripts/research_lookback_sweep.py:373:        "meta": meta, "risk_free": rf, "days": len(r), "mixes": len(r.columns),
scripts/research_lookback_sweep.py:405:        rf = float(st["risk_free_rate"].iloc[0])
scripts/research_regime_sweep.py:241:                          ("sharpe", "ann_return", "max_drawdown", "avg_turnover", "risk_free_rate")}})
scripts/research_regime_sweep.py:253:    rf = float(combos["stat_risk_free_rate"].iloc[0])
scripts/research_regime_sweep.py:264:                     "risk_free": rf, "months_by_condition": {}}
scripts/research_regime_sweep.py:374:        rf = float(combos["stat_risk_free_rate"].iloc[0])
scripts/sectors_mockup_figures.py:161:        assert abs(row["lead6"] - round(check.at[name, "rel_6m"], 1)) < 0.06, name
scripts/sectors_mockup_figures.py:162:        assert abs(row["lead1"] - round(check.at[name, "rel_1m"], 1)) < 0.06, name
src/core/config.py:222:RISK_FREE_RATE: Final[float] = 0.065
src/engine/backtester.py:961:        "risk_free_rate": RISK_FREE_RATE,
src/engine/source_check.py:26:RETURN_TOL = 0.07   # owner, 2026-09-27: a gap above 7% is flagged
src/engine/track_record.py:154:SHADOW_CASH_YIELD = 0.065
src/ui/lw_chart.py:341:    rightPriceScale:{borderVisible:false,ticksVisible:false,scaleMargins:{top:(p.top!==null&&p.top!==undefined)?p.top:0.08,bottom:p.series.some(x=>x.volume)?0.24:0.06}},
src/ui/views/config_view.py:620:     "with cash earning 6.5%, though max drawdown is 3 to 12 pts shallower",
```

## pattern: `sqrt\(`
```
scripts/research/exit_diagnostics.py:156:          f"median {diff.median():+.2f}, t {diff.mean() / (diff.std(ddof=0) / np.sqrt(len(diff))):+.2f}; holdings "
scripts/research/fixed_buys.py:68:            "volatility %": d.std(ddof=0) * np.sqrt(252) * 100,
scripts/research/indicator_screen.py:120:    P["vol_126"] = r.rolling(126, min_periods=100).std(ddof=0) * np.sqrt(252)
scripts/research/indicator_screen.py:121:    P["down_vol_126"] = np.sqrt((r.clip(upper=0) ** 2).rolling(126, min_periods=100).mean() * 252)
scripts/research/indicator_screen.py:124:    P["idio_vol"] = np.sqrt(((P["vol_126"] ** 2) - (beta ** 2).mul((rb.rolling(126).std(ddof=0) * np.sqrt(252)) ** 2, axis=0)).clip(lower=0))
scripts/research/indicator_screen.py:212:        tt = lambda x: x.mean() / (x.std(ddof=0) / np.sqrt(len(x))) if len(x) > 3 else np.nan  # noqa: E731
scripts/research/let_winners_run.py:61:           "volatility %": daily.std(ddof=0) * np.sqrt(252) * 100, "worst drawdown %": dd.min() * 100,
scripts/research/momentum_abc_overlays.py:82:            sig = np.std(unscaled[-63:], ddof=0) * np.sqrt(252)
scripts/research/momentum_abc_overlays.py:116:    return {"cagr": q.iloc[-1] ** (12 / len(r)) - 1, "vol": r.std(ddof=0) * np.sqrt(12),
scripts/research/momentum_abc_overlays.py:117:            "sharpe": (r - rf).mean() / r.std(ddof=0) * np.sqrt(12), "maxdd": max_drawdown(q),
scripts/research/rebalance_rules_after_tax.py:220:                "volatility %": eq.pct_change().dropna().std(ddof=0) * np.sqrt(252) * 100,
scripts/research/regime_audit.py:42:    return x.mean() / (x.std(ddof=0) / np.sqrt(len(x))) if len(x) > 3 and x.std(ddof=0) > 0 else np.nan
scripts/research/residual_momentum.py:108:    return {"cagr": eq.iloc[-1] ** (1 / yrs) - 1, "vol": r.std(ddof=0) * np.sqrt(12),
scripts/research/residual_momentum.py:109:            "sharpe": ex.mean() / r.std(ddof=0) * np.sqrt(12),
scripts/research/rs_daily_exit.py:132:        sd_y = d.std(ddof=0) * np.sqrt(12) * 100
scripts/research/score_skip_engine.py:42:            "sharpe": float((r.mean() - RF / 12) / r.std(ddof=0) * np.sqrt(12)),
scripts/research_lookback_sweep.py:208:    return (r.mean(axis=0) * TRADING_DAYS - rf) / (r.std(axis=0, ddof=1) * math.sqrt(TRADING_DAYS))
scripts/research_lookback_sweep.py:252:            return (mean * TRADING_DAYS - rf) / np.sqrt(var * TRADING_DAYS)
scripts/research_lookback_sweep.py:272:    sr0 = math.sqrt(srs.var(ddof=1)) * ((1 - gamma) * nd.inv_cdf(1 - 1 / n)
scripts/research_lookback_sweep.py:278:    z = (sr - sr0) * math.sqrt(len(y) - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
scripts/research_regime_sweep.py:204:    vol63 = bench.pct_change().rolling(63, min_periods=40).std(ddof=0) * math.sqrt(TRADING_DAYS)
src/engine/backtester.py:722:    -0.058 that arithmetic returned eta = 51.2 against sqrt(252) = 15.9: not a
src/engine/backtester.py:769:    vol = float(daily.std(ddof=0) * np.sqrt(252)) if len(daily) > 1 else float("nan")
src/engine/backtester.py:773:    sortino = (float(excess / (np.sqrt(msd) * np.sqrt(252)))
src/engine/backtester.py:821:    strat_vol = float(strat_daily_s.std(ddof=0) * np.sqrt(252))
src/engine/backtester.py:846:        _s_period = strat_sharpe / np.sqrt(_ANNUALISATION)
src/engine/backtester.py:848:            np.sqrt(_ANNUALISATION) * np.sqrt((1.0 + 0.5 * _s_period**2) / n_days)
src/engine/backtester.py:924:        downside_vol = float(np.sqrt(_msd) * np.sqrt(252))
src/engine/book_risk.py:9:  sqrt(252).
src/engine/book_risk.py:142:            vol = float(both["p"].std(ddof=0) * np.sqrt(252))
src/engine/book_risk.py:143:            bench_vol = float(both["b"].std(ddof=0) * np.sqrt(252))
src/engine/calendar_momentum.py:164:        daily_sd = np.sqrt(np.maximum(population_var, 0.0))
src/engine/calendar_momentum.py:165:        period_vol = daily_sd * np.sqrt(rn)
src/engine/calendar_momentum.py:318:    period_vol = daily_sd * np.sqrt(n.astype(float))
src/engine/momentum_crash.py:62:    vol = float(hist.pct_change().iloc[-VOL_SESSIONS:].std(ddof=0) * np.sqrt(252))
src/engine/portfolio.py:253:        vol = self.returns[valid].iloc[-window:].std(ddof=0) * np.sqrt(252)
src/engine/portfolio.py:284:        realised = float(port.std(ddof=0) * np.sqrt(252))
src/engine/portfolio_report.py:164:    return Risk(label, len(x), float(x.b.std(ddof=0) * np.sqrt(YEAR) * 100), float(x.m.std(ddof=0) * np.sqrt(YEAR) * 100),
src/engine/portfolio_report.py:165:                beta, float((x.b - x.m).std(ddof=0) * np.sqrt(YEAR) * 100))
src/ui/views/portfolio_page.py:768:            f"{_fmt.fixed(te / np.sqrt(pr.YEAR), 1)} points (tracking error ÷ √250).")
src/ui/views/portfolio_page.py:801:                       f"About {_fmt.fixed(rk.tracking / np.sqrt(pr.YEAR), 1)} points on a typical day"),
```

## pattern: `\bpct_change\(`
```
scripts/research/backtest_mockup_numbers.py:114:    s = pd.concat([first, me]).pct_change().dropna()
scripts/research/backtest_mockup_numbers.py:115:    b = pd.concat([firstb, mb]).pct_change().dropna()
scripts/research/backtest_mockup_numbers.py:251:    out["tm_years"] = {str(d.year): float(v) for d, v in tm_y.pct_change().dropna().items()}
scripts/research/exit_diagnostics.py:71:    m = eq.resample("ME").last().pct_change().dropna() * 100
scripts/research/exit_diagnostics.py:72:    bm = b.resample("ME").last().pct_change().reindex(m.index) * 100
scripts/research/exit_grid.py:65:        ya = a.resample("YE").last().pct_change()
scripts/research/exit_grid.py:67:        yc = c.resample("YE").last().pct_change()
scripts/research/fixed_buys.py:64:    d = eq.pct_change().dropna()
scripts/research/fixed_buys.py:65:    m = eq.resample("ME").last().pct_change().dropna()
scripts/research/indicator_screen.py:87:    r = pf.pct_change(fill_method=None)
scripts/research/indicator_screen.py:88:    rb = bench.pct_change(fill_method=None)
scripts/research/let_winners_run.py:56:    daily = eq.pct_change().dropna()
scripts/research/let_winners_run.py:58:    m = eq.resample("ME").last().pct_change().dropna()
scripts/research/midbreadth_lowvol.py:34:    vol = pf.pct_change(fill_method=None).rolling(126, min_periods=100).std(ddof=0)
scripts/research/momentum_abc_overlays.py:111:    r = m.pct_change().dropna()
scripts/research/rebalance_rules_after_tax.py:220:                "volatility %": eq.pct_change().dropna().std(ddof=0) * np.sqrt(252) * 100,
scripts/research/regime_audit.py:49:    vol = b.pct_change().rolling(63).std(ddof=0)
scripts/research/regime_audit.py:51:    nxt = b.resample("ME").last().pct_change().shift(-1)
scripts/research/regime_audit.py:118:    bmy = bench.resample("YE").last().pct_change()
scripts/research/regime_audit.py:183:        monthly[name] = eq.resample("ME").last().pct_change()
scripts/research/residual_momentum.py:57:    return m.pct_change(fill_method=None)
scripts/research/residual_momentum.py:65:    bm = b.reindex(b.index.union(ends)).ffill().reindex(ends).pct_change()
scripts/research/rs_daily_exit.py:126:    bm = base_eq.resample("ME").last().pct_change().dropna()
scripts/research/rs_daily_exit.py:130:        m = eq.resample("ME").last().pct_change().dropna()
scripts/research/score_skip_engine.py:68:    r = me.pct_change().dropna()
scripts/research/score_skip_engine.py:75:    yr = pd.concat([pd.Series([eq.iloc[0]], index=[eq.index[0]]), ye]).pct_change().dropna()
scripts/research/score_skip_sim.py:28:    y = pd.concat([pd.Series([1.0]), y.reset_index(drop=True)]).pct_change().dropna()
scripts/research/score_skip_universes.py:66:    r = pd.concat([pd.Series([eq.iloc[0]], index=[eq.index[0]]), me]).pct_change().dropna()
scripts/research_lookback_sweep.py:146:    daily = eq.pct_change().iloc[1:].rename("net")
scripts/research_lookback_sweep.py:151:        bench = res["benchmark"].reindex(eq.index).ffill().pct_change().iloc[1:]
scripts/research_regime_sweep.py:149:    eq.pct_change().iloc[1:].rename("net").to_frame().to_parquet(runs / f"{key(c)}.parquet")
scripts/research_regime_sweep.py:204:    vol63 = bench.pct_change().rolling(63, min_periods=40).std(ddof=0) * math.sqrt(TRADING_DAYS)
src/engine/backtest_page.py:118:    s = pd.concat([curve.iloc[:1], me]).pct_change().dropna()
src/engine/backtest_page.py:119:    t = pd.concat([b.iloc[:1], mb]).pct_change().dropna()
src/engine/backtester.py:768:    daily = pd.Series(level).astype(float).pct_change().dropna()
src/engine/backtester.py:1231:        benchmark_ret = benchmark_series.pct_change(fill_method=None)
src/engine/book_risk.py:117:    rets = px.pct_change(fill_method=None).iloc[-WINDOW:]
src/engine/book_risk.py:132:        br = b.pct_change().reindex(port.index)
src/engine/dashboard_insights.py:109:    return me.pct_change().dropna() * 100
src/engine/dashboard_insights.py:387:    b_m = b[["nifty500", "nifty50"]].groupby(b.index.to_period("M")).last().pct_change() * 100
src/engine/momentum_crash.py:62:    vol = float(hist.pct_change().iloc[-VOL_SESSIONS:].std(ddof=0) * np.sqrt(252))
src/engine/peer_index.py:37:    daily = px.pct_change(fill_method=None).mean(axis=1, skipna=True)
src/engine/portfolio_history.py:57:    out = pd.DataFrame({"portfolio": me.pct_change() * 100, "nifty500": bm.pct_change() * 100}).dropna()
src/engine/portfolio_report.py:123:    r = v.pct_change().dropna()
src/engine/portfolio_report.py:158:    x = pd.concat([b.pct_change(), m.pct_change()], axis=1, join="inner").dropna()
src/engine/portfolio_report.py:191:    x = pd.concat([_clean(book).pct_change(), _clean(market).pct_change()], axis=1, join="inner").dropna().tail(n)
src/engine/portfolio_report.py:206:    x = pd.concat([_clean(book).pct_change(), _clean(market).pct_change()], axis=1, join="inner").dropna() * 100
src/engine/reconcile.py:249:    return closes.reindex(calendar).pct_change(fill_method=None)
src/engine/reconcile.py:328:        jump = ratio.pct_change().abs().reindex(near.index).fillna(0)
src/engine/track_record.py:264:    daily = path.pct_change().dropna()
src/ui/views/qualified_view.py:43:    corr = adj_close[syms].iloc[-90:].pct_change(fill_method=None).corr()
```

## pattern: `\bcummax\(|\.expanding\(\)\.max`
```
scripts/research/exit_diagnostics.py:29:    peak = eq.cummax()
src/engine/backtester.py:749:    peak = equity.cummax()
src/engine/metrics.py:5:same expression, `curve / curve.cummax() - 1`. One helper, so a reader can see
src/engine/metrics.py:35:    return curve / curve.cummax() - 1.0
src/engine/momentum.py:103:    listed = cleaned.notna().cummax()
src/engine/momentum.py:132:    rows_since_first = adj_close.notna().cummax().sum()
src/engine/momentum.py:439:            roll_max = period_close.cummax()
src/engine/reconcile.py:405:    started = ss_adj.reindex(index).notna().cummax().shift(1, fill_value=False)
```

## pattern: `np\.log\(|log1p|\.log\(`
```
research/compare_existing_vs_profile2.py:215:        prices, np.log(prices / prices.shift(1).replace(0, np.nan)), signal_idx,
scripts/audit_against_screener.py:41:GAP = np.log(1.02)     # interval returns differing by more than 2%
scripts/audit_against_screener.py:42:STEP = np.log(1.05)    # a lasting step in the level
scripts/audit_against_screener.py:54:    a = np.log(ours.loc[days, common])
scripts/audit_against_screener.py:55:    b = np.log(screener.loc[days, common])
scripts/audit_against_screener.py:86:        a, b = np.log(a[m]), np.log(b[m])
scripts/audit_against_screener.py:109:        moved_ours = (np.log(out["ours_move"]).abs() > np.log(out["screener_move"]).abs())
scripts/audit_long_prices.py:47:BIG = np.log(1.21)       # the owner's line (2026-10-03): a move beyond 21% either way
scripts/audit_long_prices.py:48:STEP = np.log(1.05)      # a break in the level against a reference
scripts/audit_long_prices.py:49:SAME = np.log(1.05)      # a reference "moved the same way" within 5%
scripts/audit_long_prices.py:50:FLAT = np.log(1.10)      # a reference that moved less than 10% did not see the move
scripts/audit_long_prices.py:76:    lr = np.log(a / b)
scripts/audit_long_prices.py:82:        if not np.isfinite(m) or abs(m) <= np.log(1.02) or n[c] == 0:
scripts/audit_long_prices.py:85:        if label and ((lr[c] - m).abs() <= np.log(1.02)).sum() / n[c] >= 0.99:
scripts/audit_long_prices.py:91:        "within_2pct": (lr.abs() <= np.log(1.02)).sum() / n.replace(0, np.nan),
scripts/audit_long_prices.py:92:        "within_5pct": (lr.abs() <= np.log(1.05)).sum() / n.replace(0, np.nan),
scripts/audit_long_prices.py:107:        lr = np.log(both["o"] / both["r"]).to_numpy()
scripts/audit_long_prices.py:119:                         "who": ("ours" if abs(np.log(mo)) > abs(np.log(mr)) else name)})
scripts/audit_long_prices.py:129:    hit = (np.log(move).abs() > BIG) & ours.notna()
scripts/audit_long_prices.py:151:            if (np.isfinite(o1) and abs(np.log(r1 / o1)) <= SAME) or (
scripts/audit_long_prices.py:152:                    np.isfinite(o2) and abs(np.log(r2 / o2)) <= SAME and abs(np.log(r2)) > BIG / 2):
scripts/audit_long_prices.py:157:            elif abs(np.log(r1)) < FLAT and abs(np.log(r2)) < FLAT:
scripts/check_long_against_screener.py:31:BAND = np.log(1.5)          # a one-day move this large (either way) is a corporate action's size
scripts/check_long_against_screener.py:43:    ml = np.log(lo.ffill() / lo.ffill().shift(1))
scripts/check_long_against_screener.py:44:    ms = np.log(sc.ffill() / sc.ffill().shift(1))
scripts/research/indicator_screen.py:110:    lp = np.log(pf)
scripts/research/indicator_screen.py:131:    P["log_value"] = np.log(v.rolling(126, min_periods=100).median().replace(0, np.nan))
scripts/research/indicator_screen.py:158:    log_ret = np.log(prices / prices.shift(1).replace(0, np.nan))
scripts/research_lookback_sweep.py:258:        lambdas.append(math.log(w / (1 - w)))
src/engine/backtester.py:1210:    log_ret = np.log(prices / prices.shift(1).replace(0, np.nan))
src/engine/calendar_momentum.py:168:        log_return[valid_price] = np.log(np.maximum(p1[valid_price] / p0[valid_price], 0.001))
src/engine/calendar_momentum.py:310:    log_return = np.log(ratio)
src/engine/momentum.py:225:        self.log_ret: pd.DataFrame = np.log(self.prices / self.prices.shift(1).replace(0, np.nan))
src/engine/rank_history.py:42:    log_ret = np.log(prices / prices.shift(1).replace(0, np.nan))
src/engine/reconcile.py:102:    return float(np.log(on.iloc[0] / before.iloc[-1]))
src/engine/reconcile.py:116:    if abs(gap + np.log(factor)) <= max(tolerance, 0.15 * abs(np.log(factor))):
src/engine/reconcile.py:131:    best = min(STANDARD_FACE_VALUES, key=lambda fv: abs(np.log(rights_factor(
src/engine/reconcile.py:132:        terms["new"], terms["held"], terms["price"] + fv, cum)) - np.log(observed)))
src/engine/reconcile.py:134:    return best if abs(np.log(f) - np.log(observed)) <= tolerance else None
src/loaders/nse_adjusted.py:74:CONFIRM_BAND = np.log(1.5)    # the session's move must be within 1.5x of the action's factor
src/loaders/nse_adjusted.py:75:JUMP = np.log(1.8)            # an unexplained move beyond this either way is listed
src/loaders/nse_adjusted.py:159:    off = abs(np.log(move / factor))
src/loaders/nse_adjusted.py:160:    return off < CONFIRM_BAND and off < abs(np.log(move))
src/loaders/nse_adjusted.py:407:    big = (np.log(move.where(move > 0)).abs() > JUMP) & (factors.reindex_like(close) == 1.0)
src/loaders/screener_restatement.py:105:        cost = float(np.max(np.abs(np.diff(np.log(path)))))
```

## pattern: `tz_localize|tz_convert|ZoneInfo|Asia/Kolkata|timedelta\(hours=5`
```
scripts/app_pack.py:30:    return (datetime.now(UTC) + timedelta(hours=5, minutes=30)).date().isoformat()
scripts/collect_results_calendar.py:38:from zoneinfo import ZoneInfo
scripts/collect_results_calendar.py:178:    return datetime.now(ZoneInfo("Asia/Kolkata")).date()
scripts/schedule_delays.py:25:IST = timezone(timedelta(hours=5, minutes=30))
scripts/schedule_delays.py:125:            ist = (datetime(2026, 1, 1, int(h.split(",")[0]), int(m)) + timedelta(hours=5, minutes=30)).strftime(
scripts/sync_nse_holidays.py:136:    today = (datetime.now(UTC) + timedelta(hours=5, minutes=30)).date()   # IST
scripts/track_record_r2_copy.py:47:    return (datetime.now(UTC) + timedelta(hours=5, minutes=30)).date().isoformat()
scripts/update_membership_history.py:5:from zoneinfo import ZoneInfo
scripts/update_membership_history.py:15:INDIA = ZoneInfo("Asia/Kolkata")
src/core/market_time.py:4:it has to be answered in Asia/Kolkata rather than in the server's timezone.
src/core/market_time.py:14:from zoneinfo import ZoneInfo
src/core/market_time.py:16:INDIA_TZ = ZoneInfo("Asia/Kolkata")
src/core/membership_history.py:13:from zoneinfo import ZoneInfo
src/core/membership_history.py:23:INDIA = ZoneInfo("Asia/Kolkata")
src/engine/track_record.py:302:    return pd.Timestamp.now(tz="UTC").tz_localize(None).to_period("M")
```

## pattern: `IST|UTC\+5`
```
app.py:444:        f"Rank (-{months}M)" for months in pipeline.RANK_HISTORY_MONTHS
nse_index_rebuild/freeze_history.py:17:HISTORY = os.path.join(HERE, "..", "data", "membership_history.json")
nse_index_rebuild/freeze_history.py:94:    history = json.load(open(HISTORY))
scripts/audit_limits.py:16:`nse_history_audit.py --fail-on-limits` checks HISTORY_LIMITS against its own
scripts/audit_limits.py:52:HISTORY_MISSING_WEEKDAYS = 35       # weekdays neither held nor a known closed day (2008 holidays)
scripts/audit_limits.py:53:HISTORY_GAP_DAYS = 73               # sessions whose previous close says one is missing before them
scripts/audit_limits.py:57:HISTORY_ACTIONS_NO_MOVE = 84        # actions the price does not confirm
scripts/audit_limits.py:58:HISTORY_UNEXPLAINED_JUMPS = 922     # one-day moves beyond 1.8x no action explains
scripts/audit_limits.py:59:HISTORY_RENAMES_REFUSED = 56        # automatic renames the continuity check refused
scripts/audit_limits.py:62:HISTORY_COPIED_SESSIONS = 73
scripts/audit_limits.py:64:HISTORY_LIMITS = (
scripts/audit_limits.py:67:    Limit("summary.json", ("missing_weekdays_settled",), HISTORY_MISSING_WEEKDAYS),
scripts/audit_limits.py:68:    Limit("summary.json", ("gap_days",), HISTORY_GAP_DAYS),
scripts/audit_limits.py:69:    Limit("summary.json", ("actions", "no move"), HISTORY_ACTIONS_NO_MOVE),
scripts/audit_limits.py:70:    Limit("summary.json", ("unexplained_jumps",), HISTORY_UNEXPLAINED_JUMPS),
scripts/audit_limits.py:71:    Limit("summary.json", ("renames_refused",), HISTORY_RENAMES_REFUSED),
scripts/audit_limits.py:72:    Limit("summary.json", ("copied_sessions",), HISTORY_COPIED_SESSIONS),
scripts/audit_limits.py:236:    limits = LONG_LIMITS if args.which == "long" else HISTORY_LIMITS
scripts/build_benchmark_indices.py:42:    live or pre-open quote as a row dated today: on 20 Nov 2026 at 08:20 IST it
scripts/build_benchmarks.py:178:    hand at 11:25 IST (run 46586553605) stored Nifty 50 25,898.60 as 1 Dec's close. The catch-up (S248) and the
scripts/build_benchmarks.py:203:NSE_HISTORY = bs.FILE.parent / "nse_indices_history.parquet"
scripts/build_benchmarks.py:204:NSE_HISTORY_KEYS = {"nifty500": "nifty_500", "nifty50": "nifty_50"}
scripts/build_benchmarks.py:207:def nse_history_rows(path=NSE_HISTORY) -> pd.DataFrame:
scripts/build_benchmarks.py:213:    h = h[h["key"].isin(NSE_HISTORY_KEYS.values()) & ~h["derived"].astype(bool)]
scripts/build_benchmarks.py:215:    wide = wide.rename(columns={v: k for k, v in NSE_HISTORY_KEYS.items()})
scripts/build_benchmarks.py:216:    wide = wide.reindex(columns=list(NSE_HISTORY_KEYS)).dropna()
scripts/build_extra_universe.py:31:LIST_PATH = ROOT / "data" / "indices" / "ind_nanocap_list.csv"
scripts/build_extra_universe.py:32:HISTORY_PATH = ROOT / "data" / "nanocap_membership.json"
scripts/build_extra_universe.py:35:EQUITY_LIST = ROOT / "data" / "reference" / "nse" / "equity_l.csv"   # scripts/sync_nse_reference.py
scripts/build_extra_universe.py:70:    history = json.loads(HISTORY_PATH.read_text()) if HISTORY_PATH.exists() else {
scripts/build_extra_universe.py:73:    if day.isoformat() in months and LIST_PATH.exists() and not args.force:
scripts/build_extra_universe.py:81:    listed = xu.with_isins(listed, pd.read_csv(EQUITY_LIST) if EQUITY_LIST.exists() else None)
scripts/build_extra_universe.py:87:    LIST_PATH.parent.mkdir(parents=True, exist_ok=True)
scripts/build_extra_universe.py:88:    listed.to_csv(LIST_PATH, index=False)
scripts/build_extra_universe.py:100:    HISTORY_PATH.write_text(json.dumps(history, indent=1) + "\n", encoding="utf-8")
scripts/build_isin_history.py:27:from src.loaders.nse_identity import ISIN_HISTORY  # noqa: E402
scripts/build_isin_history.py:65:    ap.add_argument("--out", type=Path, default=ISIN_HISTORY)
scripts/build_isin_history.py:73:    print(f"ISIN_HISTORY pairs={len(table)} symbols={table['symbol'].nunique()} "
scripts/build_nse_long_prices.py:189:    """The last session to read: today (IST) once its close has settled at 22:30 IST, else yesterday (S262).
scripts/build_nse_long_prices.py:191:    It was the runner's UTC date less a day, so a build started after the settle on an IST evening (1 Dec 2026,
scripts/build_nse_long_prices.py:192:    23:22 IST, by hand) stopped a session short and Market and Backtest read 30 Nov. One rule with the Screener
scripts/build_weekly_fill_extra.py:135:    """The `symbols` NSE listed after `day` (its equity list's DATE OF LISTING).
scripts/build_weekly_fill_extra.py:148:    listed = pd.to_datetime(eq["DATE OF LISTING"].str.strip(), format="%d-%b-%Y", errors="coerce")
scripts/build_weekly_fill_extra.py:182:        frames = [reader.read_parquet(reader.resolve_current(nh.R2_ACTIONS_HISTORY, as_of=d.isoformat()))
scripts/build_weekly_fill_extra.py:183:                  for d in sorted(nh.r2_days(archive, nh.R2_ACTIONS_HISTORY))]
scripts/check_index_anchor.py:27:HISTORY = ROOT / "data" / "membership_history.json"
scripts/check_index_anchor.py:88:    history = json.loads(HISTORY.read_text(encoding="utf-8"))
scripts/classify_missing.py:49:from src.loaders.extra_universe_loader import LIST_PATH  # noqa: E402
scripts/classify_missing.py:161:    if not os.path.exists(LIST_PATH):
scripts/classify_missing.py:163:    nano = pd.read_csv(LIST_PATH)
scripts/classify_missing.py:170:        nano.to_csv(LIST_PATH, index=False)
scripts/classify_missing.py:195:    nano = pd.read_csv(LIST_PATH) if os.path.exists(LIST_PATH) else pd.DataFrame(columns=["Symbol", "Industry"])
scripts/classify_missing.py:218:        nano.to_csv(LIST_PATH, index=False)
scripts/classify_missing.py:219:    print(f"Wrote {TV_CLASSIFICATION_FILE} and {LIST_PATH}")
scripts/collect_fii_dii.py:11:the date is in the future. A day whose session has not settled (16:00 IST) is not
scripts/collect_fii_dii.py:86:        print(f"{', '.join(early)}: the session has not settled (16:00 IST); not written, the next run takes it.")
scripts/collect_nse_total_market.py:40:HISTORY = ROOT / "data" / "nse_indices_history.parquet"
scripts/collect_nse_total_market.py:43:def sessions_to_try(first: date, last: date, history: Path = HISTORY) -> list[pd.Timestamp]:
scripts/collect_results_calendar.py:176:    """NSE's date. The job is due 21:53 IST but GitHub's queue often runs it after
scripts/collect_results_calendar.py:177:    midnight IST, when the runner's UTC date is still the day before."""
scripts/data_catchup.py:10:     published: daily files with the newest session NSE has settled (22:30 IST, NSE's holiday list),
scripts/data_catchup.py:32:     slot, and for one it dispatches from the 02:07 IST slot (or a run by hand); never while a run that may bring
scripts/data_catchup.py:34:     run (about 06:30-08:30 IST on November's delays, S252) each file is within its rule, on its way in a run that
scripts/data_catchup.py:37:     02:07 IST slot opens one issue until `nse_reference_sync.yml` has loaded it (the handover session, 1 Dec).
scripts/data_catchup.py:65:SETTLE = time(22, 30)          # IST; scripts/screener_catchup.target_session
scripts/data_catchup.py:263:    starts the Screener chain hours late: on 26 and 27 Nov it was still running at 07:07 IST), never for a
scripts/data_catchup.py:265:    published", "alert only") is named in any slot; a writer dispatched now only from the 02:07 IST slot or a
scripts/data_catchup.py:291:FOOT = ("\n\nChecked at 23:07 and 02:07 IST (nominal) by `screener_catchup.yml` (`scripts/data_catchup.py`, S248). "
scripts/data_catchup.py:309:                    help="true: open or comment issues for files still behind (the 02:07 IST slot, a run by hand)")
scripts/data_dictionary.py:45:HISTORY_SINCE = "60 days ago"
scripts/data_dictionary.py:54:            log = subprocess.run(["git", "log", f"--since={HISTORY_SINCE}", "--format=%an|%s", "--", path],
scripts/extend_membership_from_notices.py:40:HISTORY = ROOT / "data" / "membership_history.json"
scripts/extend_membership_from_notices.py:113:                             "NSE approval ref NSE/LIST/362 (2025-10-10) as relayed by the owner."),
scripts/extend_membership_from_notices.py:285:    p_a.add_argument("--history", type=Path, default=HISTORY)
scripts/extend_membership_from_notices.py:290:    p_c.add_argument("--history", type=Path, default=HISTORY)
scripts/import_nse_history.py:34:from src.loaders.nse_history import R2_ACTIONS_HISTORY, R2_PRICES, r2_days  # noqa: E402
scripts/import_nse_history.py:64:        publish(path, R2_ACTIONS_HISTORY, "nse_corporate_action_list")
scripts/index_symbol_map.py:31:HISTORY = Path(__file__).resolve().parents[1] / "data" / "membership_history.json"
scripts/index_symbol_map.py:65:                        "last_old_date": (first - timedelta(days=1)).isoformat(), "status": "NSE_SYMBOLCHANGE_LIST"})
scripts/index_symbol_map.py:69:def load(path: Path = HISTORY, renames: bool = True) -> dict:
scripts/index_symbol_map.py:162:    ap.add_argument("--history", type=Path, default=HISTORY)
scripts/nifty1000_notices.py:40:HISTORY = ROOT / "data" / "membership_history.json"
scripts/nifty1000_notices.py:41:LISTING = "https://www.niftyindices.com/press-release"
scripts/nifty1000_notices.py:106:    for item in listing(_get(LISTING, session).decode("utf-8", errors="replace")):
scripts/nifty1000_notices.py:151:              {"index": NAME, "source": LISTING, "since": LAUNCH.isoformat(), "notices": []})
scripts/nifty1000_notices.py:162:    warnings = check(ledger, json.loads(HISTORY.read_text(encoding="utf-8")))
scripts/nse_classification.py:59:LISTS = {
scripts/nse_classification.py:97:def universe(lists: dict[str, str] = LISTS, tv_file: str = TV_FILE) -> dict[str, str]:
scripts/nse_classification.py:250:    lists = lists or {k: v for k, v in LISTS.items() if k in ("750", "1000")}
scripts/nse_collect.py:57:HISTORY_START = date(2023, 10, 1)
scripts/nse_collect.py:131:                   start: date = HISTORY_START) -> list[date]:
scripts/nse_collect.py:289:    ap.add_argument("--since", default=HISTORY_START.isoformat(),
scripts/nse_history_audit.py:25:baseline (scripts/audit_limits.py, HISTORY_LIMITS; S47), after the report is
scripts/nse_history_audit.py:160:    for d in sorted(nh.r2_days(archive, nh.R2_ACTIONS_HISTORY)):
scripts/nse_history_audit.py:161:        frames.append(reader.read_parquet(reader.resolve_current(nh.R2_ACTIONS_HISTORY,
scripts/nse_history_audit.py:297:    """1 when summary.json breaks a HISTORY_LIMITS limit (each line an ::error:: annotation)."""
scripts/nse_history_audit.py:299:    return audit_limits.report(audit_limits.check(docs, audit_limits.HISTORY_LIMITS), "NSE history", log)
scripts/owner_cleanup.py:51:BRANCH_LIST = ROOT / ".github" / "cleanup" / "branches.tsv"
scripts/owner_cleanup.py:52:ARCHIVE_LIST = ROOT / ".github" / "cleanup" / "archive_tags.tsv"
scripts/owner_cleanup.py:98:def read_list(path: Path = BRANCH_LIST) -> list[tuple[str, str]]:
scripts/owner_cleanup.py:266:    listed_archive = dict(read_list(ARCHIVE_LIST))
scripts/owner_cleanup.py:267:    steps = plan_archive(read_list(ARCHIVE_LIST), tips, heads, remote_tags())
scripts/r2_screener_history.py:86:            print(f"SCREENER_HISTORY {r['dataset']} as_of={r['as_of']} rev={r['revision']} ERROR {r['error']}")
scripts/r2_screener_history.py:89:            f"SCREENER_HISTORY {r['dataset']} as_of={r['as_of']} rev={r['revision']} "
scripts/s198_measure.py:92:FULL_HISTORY_SESSIONS = 0.95      # a close on 95% of the sessions of the year before
scripts/s198_measure.py:336:        elif share[s] >= FULL_HISTORY_SESSIONS:
scripts/schedule_delays.py:9:percentile, worst) and the IST times the runs started. A cron more frequent than its delay (every 4 h, say) cannot
scripts/schedule_delays.py:25:IST = timezone(timedelta(hours=5, minutes=30))
scripts/schedule_delays.py:100:    print(f"{'workflow':32} {'cron (UTC)':18} {'IST':>5} {'slots':>5} {'never':>5} {'p10':>5} {'med':>5} {'p90':>5} "
scripts/schedule_delays.py:101:          f"{'worst':>5}  started (IST)")
scripts/schedule_delays.py:123:            starts = sorted((r.astimezone(IST)).strftime("%H:%M") for t, r in mine if r is not None)
scripts/screener_bootstrap_10y.py:23:from src.core.config import SCREENER_DEEP_HISTORY_DAYS, SCREENER_DELAY_S
scripts/screener_bootstrap_10y.py:53:        days=SCREENER_DEEP_HISTORY_DAYS,
scripts/screener_catchup.py:17:The target is the newest weekday past its settle window (22:30 IST) that NSE's
scripts/screener_catchup.py:91:    """When `day`'s session is settled: 22:30 IST that evening (session_is_downloadable's window)."""
scripts/screener_earnings.py:461:    from scripts.nse_classification import LISTS
scripts/screener_earnings.py:463:    for path in LISTS.values():
scripts/screener_earnings_measure.py:91:LIST_FILES = [os.path.join(ROOT, "data", "indices", f) for f in sorted(os.listdir(os.path.join(ROOT, "data", "indices")))]
scripts/screener_earnings_measure.py:122:    for path in LIST_FILES:
scripts/sync_data.py:3:Executed locally or via GitHub Actions at 9:00 PM IST.
scripts/sync_data.py:203:    from src.loaders.extra_universe_loader import LIST_PATH
scripts/sync_data.py:206:        listed = pd.read_csv(LIST_PATH, usecols=["Symbol"])
scripts/sync_nse_holidays.py:136:    today = (datetime.now(UTC) + timedelta(hours=5, minutes=30)).date()   # IST
scripts/sync_nse_prices.py:36:from src.loaders.nse_identity import EQUITY_L as EQUITY_LIST  # noqa: E402
scripts/sync_nse_prices.py:68:def face_values(path: Path = EQUITY_LIST) -> dict[str, float]:
scripts/sync_screener.py:40:    SCREENER_DEEP_HISTORY_DAYS,
scripts/sync_screener.py:49:    """Drop any session whose close is not yet final: today's before 22:30 IST (DOWNLOAD_SETTLES).
scripts/sync_screener.py:52:    the vendor's settle, not the 15:30 bell. It is what lets the job be scheduled before 22:30 IST (S252, 1 Dec
scripts/sync_screener.py:53:    2026): GitHub starts it hours late, and when it starts early it leaves today's bar to the catch-up's 23:07 IST
scripts/sync_screener.py:155:        symbols, days=SCREENER_DEEP_HISTORY_DAYS, ids=ids, delay_s=SCREENER_DELAY_S)
scripts/sync_screener.py:183:EXTRA_LIST = os.path.join(os.path.dirname(__file__), "..", "data", "indices", "ind_nanocap_list.csv")
scripts/sync_screener.py:186:RECORDED_LIST = os.path.join(os.path.dirname(__file__), "..", "data", "indices", "ind_nifty1000_list.csv")
scripts/sync_screener.py:201:    target = path or RECORDED_LIST
scripts/sync_screener.py:218:    for p in ([path] if path else [EXTRA_LIST, RECORDED_LIST]):
scripts/sync_screener.py:299:    days = SCREENER_DEEP_HISTORY_DAYS if deep else SCREENER_DAYS
src/core/code_reload.py:37:PERSISTENT: dict[str, dict] = {}
src/core/config.py:91:SCREENER_DEEP_HISTORY_DAYS: Final[int] = 3650
src/core/config.py:239:PRICE_HISTORY_PERIOD: Final[str] = "2y"
src/core/config.py:308:ATH_HISTORY_PERIOD: Final[str] = "20y"
src/core/datasets.py:12:  - `scripts/data_catchup.py`, run by `screener_catchup.yml` at 23:07 and 02:07 IST (nominal; GitHub starts them hours late, S252), against the
src/core/datasets.py:20:Settle time: one for all, 22:30 IST (`scripts/screener_catchup.target_session`). Every daily source
src/core/datasets.py:21:here posts its session before it (NSE's index closes about 19:40 IST, its FII/DII report about 20:00,
src/core/datasets.py:128:            why="NSE’s file of every index, collected at 19:40 IST each evening; the night catch-up runs it when missed"),
src/core/market_time.py:5:Streamlit Cloud runs in UTC, 5h30m behind IST: between 18:30 and 24:00 UTC the
src/core/market_time.py:7:with the IST-aware paths for five and a half hours of every day, and the two
src/core/market_time.py:70:    Includes ``as_of`` itself, because a caller asking at 09:00 IST should
src/core/membership_history.py:17:HISTORY_FILE = os.path.join(
src/core/membership_history.py:39:    if not os.path.exists(HISTORY_FILE):
src/core/membership_history.py:41:    with open(HISTORY_FILE, encoding="utf-8") as fh:
src/core/membership_history.py:64:    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
src/core/membership_history.py:65:    tmp = HISTORY_FILE + ".tmp"
src/core/membership_history.py:69:    os.replace(tmp, HISTORY_FILE)
src/engine/backtest_export.py:95:    generated: str = ""          # IST time stamp, supplied by the caller
src/engine/backtest_export.py:188:    add("Run", "Generated (IST)", spec.generated)
src/engine/backtest_page.py:44:HISTORICAL_INDUSTRIES = Path(__file__).resolve().parents[2] / "data" / "reference" / "historical_industries.csv"
src/engine/backtest_page.py:72:        past_frame = pd.read_csv(HISTORICAL_INDUSTRIES)
src/engine/dashboard_insights.py:72:    """The stock page's longer trail: 6, 3, 2 and 1 months back and now, the ranking's own `RANK_HISTORY_MONTHS`
src/engine/exit_watch.py:72:    MILKYMIST, listed 70 sessions before, was told it was "more than 20% below its 52-week high")."""
src/engine/extra_universe.py:58:LIST_COLUMNS = ["Company Name", "Industry", "Symbol", "Series", "ISIN Code"]
src/engine/membership.py:40:HISTORY_PATH = Path(__file__).resolve().parents[2] / "data" / "membership_history.json"
src/engine/membership.py:74:def load_history(path: Path | str = HISTORY_PATH) -> dict[str, Any]:
src/engine/membership.py:91:def save_history(history: dict[str, Any], path: Path | str = HISTORY_PATH) -> None:
src/engine/membership.py:206:def load_history_or_none(path: Path | str = HISTORY_PATH) -> dict[str, Any] | None:
src/engine/momentum.py:623:            for months in pipeline.RANK_HISTORY_MONTHS:
src/engine/momentum.py:637:            for months in pipeline.RANK_HISTORY_MONTHS:
src/engine/pipeline.py:49:RANK_HISTORY_MONTHS: tuple[int, ...] = (6, 3, 2, 1)
src/engine/pipeline.py:83:        list(RANK_HISTORY_MONTHS),
src/engine/systems.py:44:NANO_HISTORY_PATH = DATA / "nanocap_membership.json"
src/engine/systems.py:64:def nano_history(path: Path | str = NANO_HISTORY_PATH) -> dict[str, Any] | None:
src/loaders/app_pack.py:85:_STATE: dict = code_reload.__dict__.setdefault("PERSISTENT", {}).setdefault(
src/loaders/app_source.py:52:_PERSISTENT = code_reload.__dict__.setdefault("PERSISTENT", {})
src/loaders/app_source.py:53:SOURCES: dict[str, str] = _PERSISTENT.setdefault("app_source.SOURCES", {})
src/loaders/extra_universe_loader.py:25:LIST_PATH = os.path.join(REPO_DATA_DIR, "indices", "ind_nanocap_list.csv")
src/loaders/extra_universe_loader.py:30:def members(path: str = LIST_PATH) -> pd.DataFrame:
src/loaders/extra_universe_loader.py:195:def list_market_caps(symbols: list[str], path: str = LIST_PATH) -> pd.Series:
src/loaders/extra_universe_loader.py:208:def system_market_caps(symbols, nse_path: str | None = None, list_path: str = LIST_PATH) -> pd.Series:
src/loaders/extra_universe_loader.py:253:HISTORY_PATH = os.path.join(REPO_DATA_DIR, "nanocap_membership.json")
src/loaders/extra_universe_loader.py:256:def membership_summary(path: str = HISTORY_PATH) -> dict:
src/loaders/nse_bundle.py:265:    ("dividend", re.compile(r"DIVIDEND|(?:\b|INT|FIN|SPL|SP)DIV(?![A-Z])|DISTRIBUTION")),
src/loaders/nse_classification.py:38:HISTORICAL_PATH = os.path.join(REPO_DATA_DIR, "reference", "historical_industries.csv")
src/loaders/nse_classification.py:39:_HISTORICAL_LEVELS = {"Macro": "MACRO_SECTOR", "Sector": "SECTOR", "Industry": "INDUSTRY",
src/loaders/nse_classification.py:43:def _historical(level: str, path: str = HISTORICAL_PATH) -> dict[str, str]:
src/loaders/nse_classification.py:47:        col = _HISTORICAL_LEVELS[level]
src/loaders/nse_history.py:134:R2_ACTIONS_HISTORY = "nse/corporate_actions_history"
src/loaders/nse_history.py:178:    for d in sorted(r2_days(archive, R2_ACTIONS_HISTORY)):
src/loaders/nse_history.py:182:            h = reader.read_parquet(reader.resolve_current(R2_ACTIONS_HISTORY, as_of=d.isoformat()))
src/loaders/nse_identity.py:37:ISIN_HISTORY = REFERENCE / "isin_history.csv"
src/loaders/nse_identity.py:79:    if "DATE OF LISTING" not in raw.columns:
src/loaders/nse_identity.py:81:    d = pd.to_datetime(raw["DATE OF LISTING"].str.strip(), format="%d-%b-%Y", errors="coerce")
src/loaders/nse_identity.py:86:def isin_history(path: Path = ISIN_HISTORY) -> pd.DataFrame:
src/loaders/nse_indices.py:46:COMPACT_HISTORY = Path(__file__).resolve().parents[2] / "data" / "nse_indices_history.parquet"
src/loaders/nse_indices.py:337:    h_path, r_path = history or COMPACT_HISTORY, recent or COMPACT_RECENT
src/loaders/nse_indices.py:351:    h_path, r_path = history or COMPACT_HISTORY, recent or COMPACT_RECENT
src/loaders/price_source.py:359:NEW_LISTING_FILL_FROM = pd.Timestamp("2026-10-12")
src/loaders/price_source.py:362:NEW_LISTING_MAX_SESSIONS = 5
src/loaders/price_source.py:365:NEW_LISTING_CHECK_SESSIONS = 10
src/loaders/price_source.py:372:    Only a stock whose first NSE close is on or after NEW_LISTING_FILL_FROM and
src/loaders/price_source.py:373:    whose first Screener close follows it within NEW_LISTING_MAX_SESSIONS NSE
src/loaders/price_source.py:386:        if listed < NEW_LISTING_FILL_FROM or listed >= first or first not in nse.index:
src/loaders/price_source.py:389:        if len(lead) > NEW_LISTING_MAX_SESSIONS:
src/loaders/price_source.py:391:        common = scr.index.intersection(nse.index)[:NEW_LISTING_CHECK_SESSIONS]
src/loaders/ranking_store.py:29:leaves it untouched until the vendor's bar settles at 22:30 IST -- so for the
src/loaders/screener_loader.py:3:WHY THIS EXISTS. Yahoo publishes an Indian session over a day and a half and
src/ui/components.py:500:            f"{(due + timedelta(days=1)).strftime('%-d %b')}, 09:00 IST. "
src/ui/indices_data.py:17:    files = [Path(_pack(p)) for p in (ni.COMPACT_HISTORY, ni.COMPACT_RECENT)]
src/ui/screener_table.py:393:                               f'{_signed(-abs(dd), plus=False)}%{SINCE_LISTING_MARK}'
src/ui/screener_table.py:485:SINCE_LISTING_MARK = "\u2020"   # the dagger beside a Max DD measured over a history shorter than its window
src/ui/stock_lines.py:238:TRAIL_MONTHS = (6, 3, 2, 1)   # the ranking's RANK_HISTORY_MONTHS; 6M and 2M restored S239 (owner, 28 Nov 2026)
src/ui/theme.py:229:    "ATR %", "PERSISTENCE", "FFILL %",
src/ui/theme.py:611:                        "PERSISTENCE",
src/ui/views/backtest_view.py:52:HISTORICAL_INDUSTRIES = bp.HISTORICAL_INDUSTRIES
src/ui/views/backtest_view.py:1231:HISTORY_FILL = {"label": "Every trade and every rebalance line",
src/ui/views/backtest_view.py:1242:            "history": [Chart("history", spec, dict(HISTORY_FILL))] + periods_parts(f),
src/ui/views/dashboard_home_view.py:53:SIZE_LISTS = {"Nifty 100": ("ind_nifty50list.csv", "ind_niftynext50list.csv"),
src/ui/views/dashboard_home_view.py:1444:    for name, files in SIZE_LISTS.items():
src/ui/views/portfolio_page.py:1061:HISTORY_NOTE = ("A trade is one stock from the day it was bought to the day it was sold. A rebalance line is one stock’s action in one "
src/ui/views/portfolio_page.py:1266:        emit([Chart("history", history_spec(trades, tb, s.get("rebal") or []), {"label": "Every trade and every rebalance line", "note": HISTORY_NOTE})])
src/ui/views/ranking_view.py:634:    from src.ui.screener_table import SINCE_LISTING_MARK, has_since_listing
src/ui/views/ranking_view.py:636:        st.caption(f"{SINCE_LISTING_MARK} Max DD since listing: the stock has fewer months of prices than the window.")
src/ui/watchlist_lines.py:313:RENAMED, ELSEWHERE, TOO_NEW, LISTED, UNKNOWN = "renamed", "elsewhere", "too new", "listed", "unknown"
src/ui/watchlist_lines.py:444:            out.append(Unranked(sym, LISTED, "Listed on NSE, but in none of the systems' lists.", MISSING))
src/ui/watchlist_lines.py:454:    for kind, say in ((RENAMED, "renamed"), (TOO_NEW, "too new to rank"), (LISTED, "in no system's list"),
```
