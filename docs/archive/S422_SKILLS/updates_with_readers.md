# Load and update trial of the site, local copy (2 January 2027)

A local copy of the site, 2 January 2027.
Times are UTC. "Whole" = the page put its mark `newlook-whole`. Machine: 4 CPUs, 16 GB, others at work on it.

## Part A. Slow visits after an update, code 939432c4 (before account B's mend)

### What is wrong

1. **Readers hang for ever, although the figures are there.** A reader opens /market in the moment an update comes in. His run is started
   again (app.py `_import_window`, or `rerun_if_main_script_is_old`) with `st.rerun()`. Streamlit's `st.rerun()` hands on the hash of the page
   and not its name, and before `st.navigation` has run that hash is the main page's. So the new run is the Dashboard's: the server sends the
   Dashboard's figures, the browser waits for Market's under Market's header. Seen in the browser in every one of these visits: asked `market`, held
   only `dashboard`, server finished ("notRunning"), line "Still loading. The first visit after a quiet spell can take a minute or two. Load again".
   They were watched for 150 s more and never came. Dashboard is never hit (it is what is given), and the stock page only seldom (its
   address names it with ?stock=).
   Account B found the same cause on his own; his mend is `code_reload.start_again()`.
2. **A late import meets the emptying of src/.** Two faults in 14 updates: `KeyError: 'src.loaders.nse_calendar'` (app.py, "Uncaught app
   execution") and `KeyError: 'src.loaders.app_pack'` (the studies of the stock page). One run loads a module as it goes while another
   run drops all modules. No reader of the trial saw an error page from it. B's mend: `code_reload.drop()` waits for half-loaded modules.
3. **The rest of the slow ones were figures being made, and they came.** The stock page took up to 46 s: what all shares have in common is
   read anew for new code, and waits at the gate for one computation at a time.

### Figures

| Trial | Updates | Visits | Whole in 70 s | Median | 95 % | Slowest that came | Never came |
|---|---|---|---|---|---|---|---|
| Warm, no update | 0 | 229 | 229 | 2.4 s | 4.5 s | 52.1 s | 0 |
| Updates, figures ready under both (app.py and frame.js differ) | 15 | 346 | 346 | 2.1 s | 5.0 s | 8.2 s | 0 |
| Updates that change src/ (figures made anew each time) | 14 | 74 | 70 | 3.8 s | - | 46.4 s | 4 |
| 12 readers inside the gap between new app.py and new src/, 4 rounds | 4 | 48 | 21 | - | - | - | 27 |

The four of the third row: market 02:12:31, data 02:13:42, portfolio 02:13:43, actions 02:14:40. In the last row the limit was 60 s and they
were watched 10 s more; one round of the four missed the gap and lost nobody, the three that met it lost 27 of 36.
The gap was 1.2 s in the third row, 2.5 s (two rounds) and 4 s (two rounds) in the last one: made longer than a real pull, to hit it on purpose.

My own mend of point 1 (mend1_page_kept.patch) does what B's does and is not needed. It was NOT shown to work:
in its one finished round 4 of 12 were not whole, three of them again with the Dashboard's figures. Probably because that round was the
update that first brought the mend (the loaded module did not know it yet); the next rounds were stopped for the new code.
