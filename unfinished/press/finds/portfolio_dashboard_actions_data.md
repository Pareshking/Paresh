# Portfolio, Dashboard, Actions, Data
(Own scripts and pictures in press/pdad/. Written page by page; "so far" = not finished yet.)

## 1. Portfolio (so far)
controls: 204 with all folds open on Total Market at 390 (54 kinds); states tried: 3 lists, 18 + 1 + 1 pictures with every point of their scrubber (390), reload, shared links, fast presses, arrow keys; widths 390 and 1440.
There is no switch for before/after tax, months, a sum of money or a time span on this page: the only switch is the list.

| No. | page | control | width, state | what is wrong | how seen | weight | code |
|---|---|---|---|---|---|---|---|
| P1 | Portfolio | list | 390, 1440; Nifty 1000, Smaller | The shares held are a picture with Figures on Total Market (c-hold), and a table with no picture, no sorting, no purchase date or price and no CSV files on the other two lists. The page explains only the missing worked-out months, not this. May be meant. | pdad/sheet1.png against pdad/s3.png | 3 | portfolio/page.js, twenty() and the younger lists' part |
| P2 | Portfolio | list | 390, 1440; Nifty 1000, Smaller | At rest the line above the picture of months reads the OLDEST month (November / October). Every picture over time on Total Market rests on the newest. | pdad/sweep_portfolio_390.txt | 3 | portfolio/page.js:130 (home:0, from('c-'+L,0)) |
| P3 | Portfolio | scrubber of c-luck | 390, Total Market | For 2022 to 2025 and Jan to Sep to check: the 2022 and 2025 readings give the middle list and the range but not the rule's own figure; the last one does ("+3.9% the list"). | pdad/sweep_portfolio_390.txt | 3 | portfolio/page.js, c-luck |
| P4 | Portfolio | scrubbers of c-sell, c-below | 390, Total Market | "List of 1 January" (2026) and "1 January, live" (2027) carry no year; c-sell's readings do not say "worked out" where c-size's do. | pdad/sweep_portfolio_390.txt | 3 | portfolio/page.js |
| P5 | Portfolio | reload / link with ?list= | 390, 1440; Nifty 1000, Smaller | The tab's title is now "Portfolio: Nifty 1000", now "Portfolio · Paresh Patel" for the same address: a race. | pdad/p2.js output: 5 of 10 openings with another list lost it | 3 | portfolio/page.js:127 pick() sets it once |
| P6 | Portfolio | list, there and back | 390, 1440; Smaller | An opened "Figures" is shut after going to another list and back; open folds stay open. | pdad/p2.js output | 3 | younger()/render() draw afresh |

Checked and right so far: the sums of the three lists (months multiplied = the head's figure; ahead/behind; risen/fallen counted from the tables); no reading at any point moves the picture or holds NaN; list kept after a reload at the same height; four fast presses end on the last one; arrow keys move and keep the focus; nothing to press under the corner at the page's end on the two short lists; "More columns" hints come back after a list change (the tool's NOT BACK was only too early).

(Portfolio, later: every Figures button opens and shuts without moving at both widths, focus stays; the 215 px jump of the tool at 1440 was the page still gliding from the link before. The tool's whole run at 390 and 1440 shows no other change.)

## 2. Dashboard (so far)
controls: 63 (48 kinds) at 390; states tried so far: 3 lists with every word of the page compared.
| No. | page | control | width, state | what is wrong | how seen | weight | code |
|---|---|---|---|---|---|---|---|
| D1 | Dashboard (menu of every page) | menu: Find a share | 390; Nifty 1000, Smaller | The chosen list goes along to every page of the menu, but "Find a share" (screener#find) opens the Screener on Total Market. | pdad/carry_390.txt | 2 | theme.js:31 listFirst(): an address with a # never asks for the kept list |
| D2 | Dashboard | list | 390 and 360; Nifty 1000 | January so far, in 20 shares (c-steps): "Steel Strips +0.43" and "Welspun Living −0.11" run into one another: 0.7 px apart at 390, at 360 they lie 24 x 15 px over each other. | pdad/s8.png, pdad/gap_dashboard.txt | 2 | dashboard/page.js, c-steps (labels of the falling side keep clear of the steps, not of the left labels) |
| D3 | Dashboard | list | 390; Smaller (touching it: Nifty 1000) | Same picture: the words "the month" are written across the grey bar of the costs. | pdad/s8.png lower left | 2 | same |
| D4 | Dashboard against Portfolio | list | both widths; Nifty 1000 | Dashboard, How did they do?: "11 of the 20 are up this month". Portfolio, same list, same day: "12 have risen and 8 have fallen". Gland Pharma (+0.04%, printed 0.0%) is counted on one page and not on the other. | pdad/s9.png, pdad/sheet1.png | 2 | dashboard/page.js beads; portfolio/page.js twenty() |
| D5 | Dashboard | How did they do?, order of the rows, Show all 20 | both; any list | After a reload, and by a link sent on, the list is kept but these three start anew (Easy to sell?, least room, five rows); none of them is in the address. Plain enough, but not said. | pdad/d1.js output | 3 | dashboard/page.js:872-875 |

Checked and right: 20 shares' readings of all pictures in all 3 lists (pdad/sweep_dashboard_390.txt): names, sums, dates and index names change with the list; ticks (I hold it) ring the share in 3 or 4 pictures of each list that holds it, and are kept through lists, pages and reload; with the 20 rows open a change of list keeps the order and the 20; shut again, the order goes back to least room; the sentence over the dots follows list and question in all 6 pairs.
