# The handover's state of 25 December 2026

Moved out of [`HANDOVER.md`](../HANDOVER.md) on 2 January 2027, unchanged; what is true now stands there under "Start here".

## State (25 Dec 2026)

- **Main:** the January batch (#888, `65d76b88`), the later selling rule (#890, `dd638fe8`) and a live-site fix (#892, `0560d65d`), all on 25 Dec, Production
  QA 51722169007 green; then the clean-up of the same day (S295's DHOOTTRANS case; the Backtest opens on the live rule).
  **The site was down for about 25 minutes that morning** (09:14 to 09:39 IST) after #890: Streamlit kept the old `app.py` in memory because a tab was open.
  `code_reload.main_script_is_old` now restarts such a run. A rehearsal that starts the app afresh cannot see this kind of fault.
- **Launch, 1 Jan 2027 (S278):** rehearsals 0, 1 (twelve faults fixed, #849) and 2 passed; 2 ran on 24 Dec on 3b56d96, 111dc6a and 8cb81c3, with the
  same books and bundles (D1 moves only the Backtest's figures). On 8cb81c3 its 2 Jan glossary check failed on S243's breadth note ("200-day
  average"; "200D SMA" from the PR after #879). The full set passed in both Total Market cases on 47ae4439 (r7, 24 Dec), and on dd638fe and 0560d65 (r8, 25 Dec) but for a harness fault and five tests that fail on main from 30 Dec IST: #893 fixed both, and the full set passed on its merge commit 7f435b1 in both cases (r9, 25 Dec), on #899's 4055b95 (r11, 26 Dec), on #903's 1a2dfd7 (r12) and on #904's f696b79 (r13, 27 Dec; cases B, A and P); #907 (7abb68f) after it is short path. On 29 Dec only what the newer data can change is re-run. The January book
  is ranked at the 30 Dec close and bought at the 31 Dec close (S245), so its buy list must be live before 15:30 IST on 31 Dec. No earlier start
  than 22:30 IST: a session settles then, and the sync keeps no bar before it.
- **Prices on time (S252, S307):** GitHub starts scheduled runs many hours late (a median of 14 h in mid-December). The outside
  clock worked on its first night: called 22:37 IST on 24 Dec, prices live 23:45.
- **NSE's 2027 holiday list (S137):** in the file since 24 Dec, from NSE's circular NSE/CMTR/78111; NSE's API still returns 2026 alone.
- **Page loads (S304):** seven pages read over budget two minutes after #892, while this session had three more tabs loading. Read alone the same day: Guide 0.4 s
  of server time, Watchlist 0.9, Actions 1.8, Dashboard 2.2; the same speed as 24 Dec's code side by side. Read the page times of a run nothing else was loading.

**If the site still lacks a night's prices at 07:00 IST:** tell the owner, who may press Configuration's "Sync everything behind".
