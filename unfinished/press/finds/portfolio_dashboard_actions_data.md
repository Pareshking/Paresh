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
| D6 | Dashboard | turning the phone | 844x390, every list | The head of the rows breaks inside a word: "1 De / c" over the middle column of places. | pdad/s13.png | 3 | dashboard/page.css, head of #rows |
| D7 | Dashboard, Portfolio, Actions | a link with ?list=small (sent on, or from another page), then the menu | 390 | The page opens on Smaller, but every page then opened from the menu shows Total Market (9 of 9 tries). Chosen with a tap, the same list goes along to all of them. | pdad/carry2.js output | 2 | theme.js:31: listFirst() does not keep the list it read from the address |

Turned to 844x390 and back in all three lists, folds opened while turned: every picture is drawn to the width of its box, on Portfolio and on Dashboard; nothing to press under the corner at the page's end. Back and Forward after a later choice show the list each page was left with.

## 3. Actions (so far)
controls: 76 (38 kinds) at 390, and those that come once shares are put in; states tried so far: 3 lists (every word compared), own shares typed in 11 ways, prices 7 ways, change, forget, undo; 390 and 1440. Today the page is in its plain state ("not decided"): the orders, the sum of money, its ready sums and the order file show only from a check evening to the trades and were not on the page.
| No. | page | control | width, state | what is wrong | how seen | weight | code |
|---|---|---|---|---|---|---|---|
| A1 | Actions | Change your list (own shares put in) | 390 and 1440, Total Market, 8 shares | The box to type in opens ABOVE the screen: its top is 255 px over the upper edge (1440: 168 px), and the button under it is out of sight too. One sees the folds and the plan below and thinks nothing happened. Forget and Undo do bring their answer into sight. | pdad/a2_390_a.png, _b.png (pdad/s14.png, 3rd and 4th) | 2 | actions/page.js, click on #edit: change(...own();stand()) focuses with preventScroll and lacks the seen() that forget() has |
| A2 | Actions | own shares beside the plan | both widths, Total Market, Shyam Metalics held | The same share on the same page is "123rd place" under Yours (reading and Figures) and "place 124" in the plan, the picture and the head. | pdad/a2.js output | 2 | actions/page.js now(): counts the places with one's own shares, the plan with the list's |
| A3 | Actions | number of shares, buy price | both | "Titan 0" is kept as a share without a number, and nothing says so. A price of −5 stays in the field and is kept as 5; 0 and "abc" stay in the field and nothing is kept; no word about it. | pdad/a1.js output | 3 | read(), input handler of data-price |
| A4 | Actions | list | 390, 1440 | A change of list shuts every open fold (and an opened Figures); on Dashboard and Portfolio folds stay open. | pdad/out/actions_390.txt 002, 003 | 3 | show() writes main afresh |
| A5 | Actions | list | Smaller | Climbed into the best 20: Sunrakshakk and Corona have a dot and no ring ("– to 7"). The note explains only a ring without a dot, in the other picture. | pdad/actions_small_390.txt | 3 | climb(), how |
| A6 | Actions | link "Portfolio" at the end | Nifty 1000, Smaller | portfolio?list=small#shares leads to a part that list does not have: one lands on the page's top. | pdad/carry_390.txt "PART NOT SEEN" | 3 | actions/page.js lookPart() |
