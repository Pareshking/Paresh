# Page N on its other five days: check of 29 December 2026

Read: `stage5/other_days/page.html`, all 15 views, at phone and desktop width with every fold open.
Count: **12 faults** (4 that mislead, 4 that are wrong in part, 4 small). The sums inside the examples are all right.
Days: *badweek* = a made-up 7.2% fall; *evening* = 30 Dec, list out; *buying* = 31 Dec morning; *late* = 30 Dec, prices of 24 Dec; *missing* = index close absent.

## Faults, worst first

| No. | Day, list | Words on the page | Why it is wrong | Write instead |
|---|---|---|---|---|
| 1 | badweek, all three | "Since 2000, a year after a fall of 3% or more in four trading days the Nifty 500 was higher about 3 times in 4. So it was after any other day." | Right for 3%, comforting and untrue for the 7.2% on show. After falls of 7% or more it was higher in 27 of 47 cases (57%), against 76% after any day. After 5% or more: 82 of 120 (68%). | Choose by the size of the fall. **7% or more:** "Since 2000, a year after a fall of 7% or more in four trading days the Nifty 500 was higher in 27 of 47 cases, a little over half; after any day it was about 3 in 4. All 6 since 2010 were higher. The falls came in clusters, so this is no guide." **5 to 7%:** "... of 5% or more ... in 82 of 120 cases, about 2 in 3; after any day about 3 in 4." **Under 5%:** as now. |
| 2 | badweek, Nifty 1000 and Smaller | "Two shares meet a selling rule: Filatex and Raymond. Wednesday's close decides." / "With Spectrum and Raymond it meets a selling rule." | Real facts of 24 December, undated, under "Close of Tue 29 Dec" and after a made-up 10% fall of the list. After such a fall more shares would meet a rule. | "On 24 Dec's real prices two shares met a selling rule: Filatex and Raymond. Wednesday's close decides." / "On 24 Dec's real prices it met a selling rule, as did Spectrum and Raymond." |
| 3 | badweek, Total Market | "The list fell 10.0%: rare for it, about once a year." | Once a year is for falls of 8% or more (6 in five replay years). A fall of 10% or more came 3 times in five years. And it is a replay, not the list's own record. | "The list fell 10.0%. In a replay of five years, falls of 10% or more over four days came 3 times." (8 to 10%: "falls of 8% or more came about once a year".) |
| 4 | evening and buying, Smaller | "Ratnaveer may be impossible to sell ..." above "Tonight's list: four leave, four join" | A real share that meets a selling rule on 24 Dec's prices stands beside four made-up leavers that do not include it. The reader cannot tell whether it leaves. | Add to the box: "On 24 Dec's real prices it met a selling rule. The four names in the example are made up." |
| 5 | late, all three | "9.2 points behind on 25 November, level now." / "4.4 ... level now." / "20.0 ... 15.7 behind now." / chart: "last four days" | The prices are three trading days old. We do not know what is true now. | "level on 24 December" / "15.7 behind on 24 December" / "four days to 24 Dec" |
| 6 | late, all three | "Five figures of today beside a usual day." / "today 21%" / "Blue mark: today." / "This describes today ..." | Same: these are of 24 December and nothing in the market part says so. | "Five figures of 24 December beside a usual day." / "24 Dec 21%" / "Blue mark: 24 December." / "This describes 24 December and says nothing about what follows." |
| 7 | missing, all three | Heading: "Most shares are far below their highs." | 257 of 494 is 52%, and the text adds that nearly half are on a usual day. The heading makes a normal state sound alarming. | "Just over half the shares are 20% or more below their highs." |
| 8 | missing, all three | "between ₹170 and ₹279 lakh" (and ₹221 lakh in the chart) | They are counted to the index close of 24 December, which this view says it does not have. | Count to 23 December: ₹172, ₹223 and ₹281 lakh, and add "counted to 23 Dec". |
| 9 | missing, all three | "Each of the four figures we have comes at least one day in nine." | With the site's count of new lows (47) the rarest comes on 9.5% of days. | "Even the rarest of the four figures we have comes about one day in ten." |
| 10 | missing, all three | "The Nifty 500's close of 24 Dec is missing. But 257 of the 494 ..." | "But" answers a sentence that has been taken out. | "The Nifty 500's close of 24 Dec is missing. Of its shares, 257 of the 494 we can measure are 20% or more below their own one-year high. On a usual day nearly half are." |
| 11 | missing, all three | Heading: "The index is not the usual share", with "–" on every index line | The heading claims a comparison the table cannot make. | "What the usual share did" |
| 12 | badweek, evening, buying; browser tab | "...: close of 29 Dec 2026" (30 Dec on the other two) | The only place where a made-up day carries no mark. | "...: example, close of 29 Dec 2026" |

The new figures in `stage6/facts_e.json` (starts of the size part and of the three ways, the new-lows row) change the same lines on every day, not only on 24 December.

## Recomputed and right

**Sums in the examples** (own arithmetic from the live record and the index file, list / Nifty 500, per cent):

| | Since the start | December | Last four days | Gap |
|---|---|---|---|---|
| evening, buying: Total Market | +7.9 / +7.9 | +3.9 / −2.4 | +0.6 / −0.3 | level |
| evening, buying: Nifty 1000 | +7.9 / +7.0 | −0.3 / −2.4 | +0.8 / −0.3 | 0.9, "level" by the rule |
| evening, buying: Smaller | −6.7 / +8.9 | +0.9 / −2.4 | +0.3 / −0.3 | 15.6 behind |
| badweek: Total Market | −4.6 / 0.0 | −8.1 / −9.5 | −10.0 / −7.2 | 4.6 behind |
| badweek: Nifty 1000 | −4.3 / −0.7 | −11.5 / −9.5 | −10.0 / −7.2 | 3.6 behind |
| badweek: Smaller | −16.5 / +1.0 | −9.7 / −9.5 | −10.0 / −7.2 | 17.5 behind |

- The last day of the bad week, −6.0% for the index, fits its four-day figure. The widest gaps stay 9.2 and 4.4 (25 November) and 20.0 (26 November) on every day.
- The headlines ("behind", "far behind", nothing said when level) follow the rule of 1 and 10 points on all 15 views.
- **How rare:** four-day falls of 7% or more came 6 times since 2010, in 2010, 2013, 2015 and 2020: 4 of 17 years. The labels (3, 5, 7%) are used rightly. On Nifty 1000 and Smaller "we have not counted how often" is true.
- **Dates:** every weekday from 24 December to 7 January is right. 25 December is a holiday; 1 January is a trading day; "three trading days late" is right (28, 29, 30 December); the lists after this one are ranked on Thu 28 January and bought on Fri 29 January.
- **Missing close:** no gap, December comparison, four-day fall or price in times of profit is worked out from the absent close. The 22.5 is of 18 December and dated. The company-size part uses other indices, which did arrive.
- **Example mark:** the two lines "From here down, every figure is the real one of 24 Dec 2026" and "The market below is the real one" stand on all nine example views; "If it were decided today" becomes "On 24 December's prices" there and on late.
- **Joined-up sentences:** no doubled word, empty value, "undefined" or wrong singular in the 15 views; "four leave, four join", "two shares would leave", "no share would leave" agree with the rows below them.
- Withdrawn: a small "d" in "december cannot be compared yet" that I had noted for the phone. Both widths print "December".

## Not checked

- The drawings as pictures on these days: I read the words and the text versions of the charts, not the pixels. The touch-to-read values of the charts were not read either.
- Days no example covers: a fall of 5 to 7%, a rise after a big fall, two lists of figures missing at once, a holiday in the middle of the week, a list month with no change. Fault 1 and 3 need a test at 5 to 7%.
- The Actions page, to which the buying day sends the reader.
- How often the Nifty 1000 and Smaller lists fall 10% in four days: no replay of theirs exists.
- Whether a stale price of a single share (not of the whole market) would be noticed: no example shows it.
