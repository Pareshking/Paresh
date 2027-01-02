# The eye on the Nifty 500 (x_eye, 9f1e9e4f; site 8667, files of 1 January, pages counted ahead at 14:21 UTC)
Weight: 1 wrong figure or unusable, 2 gap/jump/wrong words, 3 small. Written page by page; "seen" = text of the page with every fold open, a picture or a measure.

## First reading: the text of every page at 390 px, folds open, all four lists (raw text in n500/eye_b/clean/)
| No. | Page | Width, state | What is wrong | How seen | Weight | Cause |
|---|---|---|---|---|---|---|
| 1 | Dashboard, "Could you sit through that?" | all, Nifty 500 | "It is the Total Market portfolio's rule; **the one you chose was never tested.**" The 66% above it IS the test with the Nifty 500's shares, and the top of the same page says "On past prices today's rule, with shares of the Nifty 500, fell 66% at worst since 1999" | text | 2 | dashboard/page.js:826 (`tm?'':...` has no case for nifty_500) |
| 2 | Dashboard, "Expect deep falls", fold "How it got back" | all, Nifty 500 | "It is not the portfolio you chose; **we hold no such picture for that one.**" Backtest has exactly that picture (every fall since 1999 with the Nifty 500's shares), and the sentence before names it | text | 2 | dashboard/page.js:818 |
| 3 | Portfolio, "How old each figure is" | all, Nifty 500 | "Before that: **No figures of this portfolio**", while the page shows nine months before October (card "Jan to Sep 2026", 12 rows of months) | text | 2 | portfolio/page.js:342 (`agesOf`, last row for every list but tm) |
| 4 | Portfolio, under the months | all, Nifty 1000 and Smaller | "Nothing before that: **only the Total Market portfolio has earlier months.**" The Nifty 500 has them too since today | text | 2 | portfolio/page.js (search the sentence) |
| 5 | Dashboard, "Large companies did the lifting" | all, Nifty 500 | "**Since the portfolio's first trades, 30 September**": its first trades were on 1 January 2026 (Portfolio shows the months); 30 September is only the day it is counted from, as for the Total Market ("Since the close of 30 September 2026") | text | 2 | dashboard/page.js:629 (`fromClose` only for total_market) |
| 6 | Dashboard, under "Behind its index in October and November" | all, Nifty 500 | "The average share it can choose from fell 0.5%; **the index, of larger companies,** rose 7.0%." The index holds the very same 500 companies; the words are those of the Smaller list (its index has larger companies). Right words stand in the other branch: "in which the largest companies weigh most" | text, picture s5 | 2 | dashboard/page.js:239 (`L.ix.own&&L.ix.n!=='Nifty 1000'`) |
| 7 | Stock, BOSCHLTD (a share of the 750 that the Nifty 500 portfolio alone holds; new since today) | 390 | Two places under one name: "**61st of the 219 shares the rule counts** ... The selling limit at 90th is a place among these", and a little further "Past 90th of those the rule counts: **49th**, 41 places away" and "it is 49th now". The picture, its caption and "the 217 that pass, and two more that the portfolio holds" speak of the Total Market portfolio, the rest of the page of the Nifty 500's. Likewise "163 of the 500 pass" beside "217 that pass" | text | 2 | src/newlook/figures/stock.py / stock_words.py, the place part (not traced) |
| 8 | Watchlist, "How old each figure is" | all | "**The three paper portfolios**": they are four | text | 2 | watchlist/page.html:32 |
| 9 | Screener at 360 px | 360, all four lists (375: none) | The last column breaks inside the number: "+56." and "1" below it, 19 of the first 20 rows | measured (2 lines), picture s2 | 2 | screener/page.css, td.k-c6: 55.7 px wide, 18.4 of it padding, overflow-wrap:break-word |
| 10 | Portfolio, "The years before 2026" | all, Nifty 500 | "**the same rule** with shares of the Nifty 500, year by year, on Backtest". Its months of 2026 were made with the selling limits in force until December (archive S446: the 750's recorded code), Backtest counts with today's. So for 2026 itself the two pages give two answers: Portfolio +17.0% and +6.5% (+25% in all), Backtest **+29.6%** (index -1.0%); no word says why | text of both pages | 2 | portfolio/page.js:124 |
| 11 | Dashboard against Actions | Nifty 500 | Healthcare "31% of its money" (30.501 of the shares' money) and "30.4%" (of all money, cash in) | data of both pages | 3 | dashboard.py, sector |
| 12 | Screener, "Size makes little difference" | Nifty 500 | "49 of the strongest 100 are in the Smallcap 250 **or the Microcap 250**; of all 500, 50 in 100": none of the 500 can be in the Microcap 250 | text | 3 | screener/page.js |
| 13 | Dashboard, "What each size added" | Nifty 500 | "62% of the money is in the Smallcap 250 **and the Microcap 250**, which are 14% of the market" though none of the 20 is, or can be, in the Microcap 250 | text | 3 | dashboard/page.js |
| 14 | Portfolio, the picture of months | Nifty 500 | The rows read "January 2026 ... April 2026, May, June ... December": the year stands with four of the twelve | picture s4 | 3 | portfolio/page.js (month names) |
| 15 | Portfolio of the Total Market, "And the other paper portfolios?" | all | "Each counts from the close of its first purchase": the Nifty 500's row counts from 2 November like the others, its first purchase was on 1 January 2026 | text | 3 | portfolio/page.js |
| 16 | Guide, "What are the four portfolios?" | all | "**With the Nifty 500's the first has 14 in common.**" hard to read; and "the Nifty 1000 these and 250 more" beside "251 of the Nifty 1000 stand in no other group" and the Screener's "749 of them and 251 smaller ones" | text | 3 | guide/page.js:167 |
| 17 | Screener, line over the heading | 1280 (hidden on phones), all lists | "Every share of **three groups** of companies, by your own choice." | picture s7, text | 2 | screener/page.html:33 |
| 18 | Screener, three answers of the search and of an old address | not pressed, read in the code | "in one of our **three groups** of companies, but we have no price of it yet"; "now in none of our **three groups**"; on /configuration "what each of the **three portfolios** is" | code | 2 | screener/page.js:460, 826, 641 |
| 19 | Stock, a share in no group | read in the code; Hindware Home, tried, says "four groups" everywhere, so the line may never show | "It is in none of our **three groups** of companies, so it has no score and no rank." (stock_words says "four groups" in the sentence above it) | code | 2 | stock/page.js:484 |
| 20 | Watchlist with shares in it | 390 | "An orange dot is a share the rule holds too: 20 in each of its **three portfolios**" | text | 2 | watchlist/page.js:145 |
| 21 | Watchlist, Shyam Metalics opened | 390 | "In the paper portfolios of the Total Market and the Nifty 500: it leaves. **124th of the shares the rule counts** (the last kept is the 90th); **92nd of the shares the rule counts** (the last kept is the 90th)." Two places for the same thing, no word which portfolio each belongs to | text | 2 | watchlist/page.js:86-88 (`why`, `new Set(go.flatMap(why))`) |
| 22 | Watchlist, Bosch and Lenskart opened (held by the Nifty 500 portfolio alone) | 390 | "In the paper portfolio of the Nifty 500: ... leaves if ... past 90th place", and under it "Among those the rule counts: **61st**" (Bosch), "**70th**" (Lenskart). In that portfolio they stand 49th and 56th (Dashboard, Actions). Same fault as no. 7 | text | 2 | watchlist, "among" (a[20]) |
| 23 | Portfolio, Figures of the months | 390, Nifty 500 | The table has the columns "The index" and "Nifty 500" with the same twelve figures twice: here the index is the Nifty 500 | text | 3 | portfolio/page.js, table of c-n500 |
| 24 | Dashboard, link "Portfolio: bought and sold" | 390, Nifty 500 (Nifty 1000 and Smaller the same) | Leads to the top of Portfolio, as "Portfolio: the record" beside it does: that page has no list of purchases and sales for this portfolio | pressed | 3 | dashboard/page.js, `#trades` |
| 25 | Actions, Figures of "The shares inside" | 390, Nifty 500, Nifty 1000, Smaller | The column "1 Dec" of the Total Market's table is missing, though the same page has those places under "All columns" | text | 3 | actions/page.js, c-room |
| 26 | "See this page in its earlier form", foot of Dashboard, Portfolio, Actions, Screener | 1280, with the Nifty 500 chosen | The link carries `list=nifty500`, the earlier form has no such list and shows the **Total Market** without a word: Dashboard "The book is down 0.5%, 0.4 points behind Nifty Total Market ... +47.6% since 1 Jan 2026", where the new page said +6.5% and "level with its index". Its own line says only "where the two differ, the new page is right" | opened, 9f1e9e4f | 2 | theme.js / frame.js (the link); nothing in the earlier form knows the list |

## Second look, after the mending (fb14488a, site started anew 14:40 UTC)
All at 390 px unless said; every page drawn again (18 readings: no script error, nothing outside the page, no undefined/NaN/null).

| No. | What I see now | Good? |
|---|---|---|
| 1, 2 | The false sentences are gone: "It is arithmetic, not a suggestion." and "the falls of that one's rule since 1999 are on Backtest" | yes |
| 3 | "January 2026 to December 2026: Calculated, not written down month by month", "Before that: Year by year, on Backtest" | yes |
| 4 | Nifty 1000 and Smaller: "only the portfolios of the Total Market and the Nifty 500 have earlier months" | yes |
| 5 | "Since the close of 30 September 2026" (picture) | yes |
| 6 | "the index, in which the largest companies weigh most, rose 7.0%" | yes |
| 7 | Bosch: "61st of the 219 shares the rule counts in the Nifty Total Market ... The Nifty 500 portfolio holds it: there it is 49th of 164"; Lenskart 70th / 56th of 164 the same way. 164 = 163 that pass and Shyam, which it holds: right | yes |
| 8 | "The four paper portfolios" | yes |
| 9 | 360 px: no number on two lines in any row (55.7 px cell), 320 px: none (62.2 px); picture clean | yes |
| 10 | "today's rule ... Its figure of 2026 is another one: it sells by today's limits in every month, while the months here were counted with the limits of their own time" | yes |
| 12, 13 | "49 of the strongest 100 are in the Smallcap 250"; "62% of the portfolio's money is in the Smallcap 250, which is 10% of the market" (picture: 62.4% and 10.5%) | yes |
| 14 | January 2026, February ... December, January 2027 to the 1st (picture) | yes |
| 16 | "nearly all of these and about 250 more"; "Those of the Total Market and the Nifty 500 have 14 shares in common" | yes |
| 20 | "20 in each of its four portfolios" | yes |
| 21 | Shyam Metalics opened: "In that of the Total Market: 124th ...; in that of the Nifty 500: 92nd ..." and "124th in the Total Market, 92nd in the Nifty 500" (picture) | yes |
| 22 | Bosch "61st in the Total Market, 49th in the Nifty 500", Lenskart "70th ..., 56th ..." | yes |
| 23 | The table has Month, The portfolio, The index (picture); Nifty 1000 and Smaller keep "Nifty 500" beside their own index, rightly | yes |
| 24 | The link is gone for the Nifty 500; the other ten links I pressed keep the list or say where they lead, and Back returns to the same spot | yes |
| 25 | "1 Dec" stands in the table for all four lists (Allied Blenders 52nd / 5th in the Nifty 500, 65th / 7th in the Total Market) | yes |

## New ground: 1440 px in the dark look, and 320 px (fb14488a)
Seen whole, folds open, as text and as a picture: Dashboard, Portfolio, Actions, Screener with the Nifty 500; Stock BOSCHLTD; Guide, Data; Watchlist with six shares. Backtest whole at 1440, at 320 as text, measure and two pictures. SHYAMMETL at both widths as text and measure only.
Right at both: no undefined/NaN/null, nothing outside the page; the switch is one row (320 px: 19 to 301); +6.5/+7.0 and +17.0/-7.7 on Dashboard and Portfolio; 1+3+4+12 shares in the five sizes make 20; "calculated from past prices" once on each page; the four buttons, reload and Back: 48 of 48 states right at 320, 33 of 33 at 1440 (stopped in the middle of Actions; the Screener was not pressed there).

| No. | Page | Width, state | What is wrong | How seen | Weight | Cause |
|---|---|---|---|---|---|---|
| 27 | Stock, BOSCHLTD, "What is paid for it?" | 320, 360, 390 (1440: not) | The price "**₹2,880**" in the picture is struck through by the upper edge of the box of a year ago: it looks like a price crossed out. Shyam, Force Motors, ITC: not | measured (edge at 13 of 27 px), picture v3/zs.png | 2 | stock/page.js:365: `Y(t0)-Y(t1)>=42` lets "Now" and its price stand in a strip of 42 px, but the price needs about 60 |
| 28 | Dashboard, "18 of 20 earned more", picture | 390 and 320, Nifty 500 | The line from Indian Hotels to its dot runs through the name "**Bosch**" (390), through "**Middle of the 500**" and another through "**Anand Rathi 139**" (320) | picture v3/pr.png | 3 | dashboard/page.js, draw of #c-back: names avoid names, not the lines already drawn |
| 29 | Screener, Dhoot Transmission (31st) | 320 only | "too young" twice side by side with 2 px between: reads "too young too young" as one | measured, picture v3/dh.png | 3 | screener/page.css, the new `nowrap` of the last column |
| 30 | Backtest | 320 only | "Jan 09" and "Jul 09" run together under "2008 and 2009"; "-89.5%" runs into "held" under the purchases | measured (4 and 5 px), picture v3/bt.png | 3 | older than the Nifty 500 |
| 31 | Backtest, first screen | all | "On the 750 shares **the paper portfolio** picks from ..." and "**The paper portfolio's** trades since October 2026: Portfolio": there are four, and the one with this page's own shares picks from the 500 | text | 3 | backtest/page.js:50 |
| 32 | Stock, line under the head | 320 only | "More" stands alone on a second row with a gap of 50 px | measured, picture v3/zs.png | 3 | older than the Nifty 500 |

## Third look, on 19fa656a (the branch had moved on; site started anew 15:15 UTC)
- All pages with the Nifty 500, four stocks, Guide, Backtest, Data read again at 390: nothing worse. Actions now says Healthcare 30.5%, Automobiles 21.6% (before 30.4 and 21.5).
- Find 26 is mended: all four pages in their earlier form say "It has no portfolio of the Nifty 500: what stands here is the Total Market's."
- Find 17 at 1280: "Every share of four groups of companies". Finds 18, 19: no "three groups/portfolios/lists" is left in the words of the pages; the one in Backtest ("the other three groups") is right.
- Pressed at 320: Dashboard 56, Portfolio 8, Actions 25 controls, Screener 41 (its filter sheet opened, 97 = 11+7+30+49 by size; no Microcap 250). Screener at 1440: 50. Nothing broke; what moves on a press scrolls to the table or part it names.

## Not reached
- Screener: the presses were cut off by time at 320 (41) and 1440 (50), so the last switches of its sheet were not pressed there; Dashboard, Portfolio, Actions not pressed at 360, 1280, 1440.
- The four buttons and Back at 360 and 1280; at 1440 not on the Screener.
- Stock: ITC, FORCEMOT, LENSKART not seen at 320 and 1440. The other three lists not seen at 320 and 1440 beyond the buttons.
- 1440 in the light look, 320 in the dark look.
- Commits after 19fa656a (a34ea086: the record of the Nifty 500 begins with January 2027): not seen.

READY

Of finds 1 to 26 nothing is still wrong (11 and 15 left on purpose).

still wrong, all new and none a wrong figure:
- 27 (weight 2): Bosch's page at 320 to 390 px: the price "₹2,880" looks crossed out in the picture "What is paid for it?" (stock/page.js:365)
- 28 (3): Dashboard of the Nifty 500 at 390 and 320 px: a line runs through the name "Bosch" in the profit picture
- 29 (3): Screener at 320 px: "too young too young" run together in the row of Dhoot Transmission (from the mending of find 9)
- 31 (3): Backtest's first screen says "the paper portfolio" though there are four
- 30, 32 (3): at 320 px only and older than the Nifty 500: two overlaps of 4 and 5 px on Backtest; "More" alone on a second row on Stock
