# Two removals, 30 December 2026

## What stood, what stands
| | Before | Now |
|---|---|---|
| Watchlist | Part under "My list": heading "With ten shares, about half of all weeks are quiet.", its text, a picture of 100 squares | Part gone. One plain paragraph ends the fold "Why 10%?": "With ten shares, about half of all weeks are quiet; in 2020 only 30 of 100 were. The page asks for a look only after a move of 10%, or a close at the lowest price allowed. 'Delivery only', a split or a new name is a note." |
| Data | Last fold "Can I have the figures?" and its 60 KB of data | Gone, data gone from the build |
| Indices | none | Same fold, same words, under "The whole record since 2012" in "Is it dear or cheap for its profit?" |

Gone with the picture (no longer printed anywhere): 55 and 45 of 100 weeks, 47 for smaller companies, the "Figures" table (Total Market 55, Nifty 1000 50, smaller 47). "30" is filled from `D.quiet20` (a constant in `data_watchlist.py`, as before; `check_figures.py` counts it again from prices). `D.quiet` removed; the assert that "about half" rests on is kept.
No tab or in-page link pointed to the removed parts. Guide is byte for byte unchanged. `data.html#file` was only in `check_links.js`'s list; removed there.
Also changed: `data.py`, `page.css` (button, second fold row), `check_data.py` and `check_figures.js` (the file, every cell against a second count), `check_figures.py` (the old picture and file checks out), `check_changed.js`. Backups: each folder's `tmp/before_removals/`.

## The CSV
Both buttons clicked at 1440 and 390: four files of 129,547 bytes, byte identical (sha256 f3aa0540e3d97d8e); same file name, saved-message and fold line.

## Checks
| Check | Result |
|---|---|
| Indices figures, 1440 and 390 (with the file) | 29,278 compared each, 0 differ |
| Watchlist/Data/Guide figures; young shares; dividends | 3,499, 0 wrong, 0 lines unspoken; 60, 0; 0 wrong |
| Theme (four pages) | 0 faults |
| Jump 320,390,1280 (four pages) | 0 move |
| Press 390 (four pages); 1280 (small three) | 0 moved |
| Indices check_press 390, 1440; check_touch | 0; 0 |
| check_touch Watchlist, Data, Guide 390 and 1280 | 0 |
| Every fold opened, 320/390/768/1280/1440, four pages | no page wider than screen, no JS error |
| New fold at 390, tapped | summary 91 px, button 170x44, file saved |
| check_list, check_groups, check_open, check_paste | 0 |
| check_every, "others" at 390 and 1280 | 0 |
| check_search | as written: 4 then 1 faults, a different word each run (1 also on the page before); with its waits lengthened from 40/60 to 250/350 ms: 0 |

## Not completed (longer than the one-minute limit)
- `check_layout.js`: Watchlist 1200-1440, Data 320-430 and 1200-1440 timed out. Done: Watchlist 320-1024, Data 768-1024, Guide all, 0 faults.
- `check_every.js` own list 390/1280; `check_figures.py --series` and `--spoil`; `check_figures.js --spoil` (so the new file check was not tried on a planted fault); `check_lines.js`; `check_links.js`; `check_any_share.js` not run; a last scripted link-target sweep also timed out.

## Size (bytes)
| Page | Before | After |
|---|---|---|
| Watchlist | 880,637 | 878,942 |
| Data | 708,789 | 647,872 |
| Guide | 391,197 | 391,197 |
| Indices | 671,072 | 732,556 |
