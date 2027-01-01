# One-year high or all-time high? Plan written before any run (1 Jan 2027, 15:33 IST)
Owner: "remove 52 w high and replace it with all time high and same 20% distance to check which one is better".
Earlier tests (docs/BACKTEST_RECORD.md section 6): distance from the ONE-YEAR high, 10 to 50%: flat. The all-time high was never tried. This history has been searched a lot, so a small lead is luck.

Rule: the live one from January 2027 (src/engine/backtest_page.DEFAULT_CONFIG): 20 shares, above the 50-day average, kept to place 90, sold below the 200-day average.
- A "year": within 20% of the one-year high, to buy and to keep (as it is)
- B "ever": within 20% of the highest close on file up to that evening, to buy and to keep; no one-year high. ath_min_years 0, so that every share has a distance rule
- C "none": no distance rule at all (shows whether the distance matters)
A share still needs 126 closes in all three.
Lists: Nifty 500 from July 1999 (closes since 1998) and from 2010; Midcap 150 and Smallcap 250 from April 2016; Microcap 250 from October 2021; 750 from November 2021; Nifty 100 from 2000. Costs as on the Backtest page, before tax. To 30 November 2026.

Better means ALL of: (1) Nifty 500 ahead by 1 point a year or more in each of 1999-2009, 2010-2017, 2018-2026; (2) ahead on at least four of the six other runs; (3) deepest fall not more than 3 points deeper; (4) monthly lead t above 2 on the Nifty 500 since 1999.
Otherwise: cannot tell, keep the rule. Worse is judged the same way the other way round.
