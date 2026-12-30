# Data expert on the finished Watchlist, Data, Guide (30 December 2026)

Written early, on request. What I did not reach is marked "not looked at". Scripts: `x_data_expert/`.

## Data
**1. What misleads**
1. **must** · Search, "not ranked here: no price", "we hold no price". False for 54 shares of our own Nifty 1000 list. Kwality Pharmaceuticals is 85th of 1,000 at ₹3,982.00; Studds is 368th at ₹455.30. The page itself lists Camlin Fine's 18 December, then says it holds no price (₹73.92). Of the 1,525 "others", 1,492 have an exchange close on 24 December in our raw file. Print: **"Kwality Pharmaceuticals: ₹3,982.00 on 24 December, the exchange's own close. 85th of the Nifty 1000."** For the rest: the close, then "Not ranked here."
2. **must** · "Bajaj Nivesh: we hold no price." That is Maharashtra Scooters' name and code (BAJAJNIV) since 8 December; we hold ₹12,777.00 under the old name, and the page says so further down. Print: **"Bajaj Nivesh, until 7 December Maharashtra Scooters: ₹12,777.00."**
3. **must** · "HEG" + Enter: "HEG: we hold no price." HEG was split on 7 September, as Tata Motors was: HEG Advanced Materials ₹323.25, HEG (HEGRAPHITE) ₹573.65. Answer as for Tata Motors: **"HEG: two shares now."**
4. **must** · A fault is missing. Fault 4 names splits only, but profit per share also still counts parts that were split off. India Glycols: 7.4 times on four quarters, 16.4 on the last quarter times four; two of the four are from before its 2 September. Vedanta: 4.0 against 5.9. Eight ranked shares had a split-off within those four quarters; how wrong each is, I did not work out. So "1,006 no fault known" is too many. Print in fault 4: **"Profit per share is older than the last split or split-off"**, and count again.
5. **better** · "On 23 December your app showed −94%", "will show about −80%". Nobody looked at the reader's app. The exchange's file gives −94%; Bosch's high that day (3,275) fits a 20% limit on 2,736.75, so the exchange itself traded on the corrected price. Print: **"your app may have shown −94%"**, "may show". (I voted for the old words; I was wrong.)
6. **better** · "Ten of the last eleven splits": of the companies we hold. Varvee Global (27 November, −60%) and BN Agrochem (16 November, −89%) are not there. "Eight of these twelve are ranked": nine, with Camlin Fine (850th of the 1,000).

**2. Missing:** the close of the other 1,492 shares (about 15 KB, my estimate).
**3. Take away:** the fold "Can I have the figures?" (weekly price to profit of 49 indices): not about whether a price is right.
**4. New idea:** none.
**5. Vote:** not yet: 1 to 4 are false answers to the page's own question.

**Recounted, right:** 1,155 closes equal the exchange's (BAJAJNIV for the old code); changed days 171 by my count, 172 on the page, the rest at the edge of the half point; all 17 split-offs at 0%; the same six shares at their lowest price; five shares whose two files differ by 1.7 to 3.2%, and the two dividends; the six shares with a split since 25 November, earlier splits are in the profits.

## Watchlist
**1. What misleads**
1. **must** · Bosch alone on the list, "Did a split fool me?": "In twelve months **none of yours changed its number of shares** … with Bosch as the picture." It became 20 on 23 December. The same for Choice (18 December) and Shivalik (24 December). Cause: `shares_changed` is read from the older list of actions, which ends on 11 December; the log to 28 December has them. Avenues AI (10 became 1, 19 October) is missing too. A check: every changed day on Data must stand here.
2. **must** · Bosch: "Your share needs no look this week", ₹2,900, +0.1%, and no note, in the week one share became 20. The page promises that "a split or a new code is a note". Print beside the name: **"1 became 20"**. Maharashtra Scooters has no note of its new code either.
3. **must** · "not ranked here", "For your share we hold no price today": the same false answer as on Data (Kwality, MTNL ₹23.60, Encube ₹1,103.35, HEG). A reader can also put Bajaj Nivesh and Maharashtra Scooters on the list as two shares.
4. **better** · Vedanta, year +5.7% beside ₹222.00: nothing on the row says that four more shares belong to it. The figure itself is fair (₹598.15 a year ago; the five together ₹647.31, if one of each was given: +8.2%). Say in the opened row: "Four new companies are not counted."

**2. Missing:** price and day's change for shares not ranked here.
**3. Take away:** "In about half of all weeks this page has nothing to say", with its 100 squares: it is about the page, not about his shares.
**4. New idea:** none.
**5. Vote:** not yet, for 1 to 3.

**Recounted:** Bosch, Choice, Shivalik against the log; Vedanta's year; closes of 24 December of 15 shares, right. Ratnaveer's −42.4%, its money traded and "44 in 100": not looked at again.

## Guide
**1. What misleads**
1. **better** · "'87 times its profit' … a split since 25 November is not in it": add **"nor a part split off in the last year"** (Data, 4).
2. **better** · "After a split your app may show a fall that no owner had": right; use the same "may" on Data.
3. **better** · "What are the three lists?": say that 54 of the Nifty 1000 are in neither other list, so 1,209 shares are ranked, not 1,155.

**2. Missing:** nothing found.
**3. Take away:** "Between 51 and 57, before costs", or put it behind Figures: few readers can use a margin.
**4. New idea:** none.
**5. Vote:** ready, after line 1. Read as text and first phone screen only. **No figure recounted: not looked at.**

## Weakest page
Data. It shows its faults well, but its search says "we hold no price" for about 1,500 shares whose price we hold.

**Not looked at:** `late`, `unchecked`, `old` states; night colours; the ages beyond reading them; the second exchange; whether apps show −94%.
