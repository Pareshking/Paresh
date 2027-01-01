# Data (teacher)

A person comes here with one doubt: "Can I believe these numbers?" Answer it in the first line, then let him test it himself.

**First five seconds:** "Prices: close of Thursday 24 December 2026. 747 of 747 shares match the exchange's own list. One company split is not settled." One date, one count, one open point.
**Does not belong:** names of programs, file names, row counts, a wall of green ticks. A page where all is green teaches people to stop looking.
**When something is missing, late or wrong:** say what, since when, and what the reader sees meanwhile. "Monday 28 and Tuesday 29 December have not come. All pages still show the 24th." (True of our files tonight.) Never move a date forward without new prices.

## 1. "Are the prices fresh?"
**Today:** last close 24 December. The 25th was a holiday. The 28th and 29th are trading days in the calendar, so these files are **two sessions behind**.
**Normal:** new prices once an evening. On a weekend or a holiday, "Friday's prices" is not late.
**Misleads:** "Updated today 21:10" can sit above old prices. Print the date of the *close*, not the time of the run.
**Show:** a row of the last ten days, a filled square for each close we have, empty for missing, grey for closed. Touch: "Closed: Christmas".
**Sure 95.** Price files, `holidays.csv`.

## 2. "Are they right? Let me test one."
**Three tests of one minute, no training needed:**
1. **One price.** Open your own broker's app, choose NSE. Sai Life Sciences, 24 December: **Rs 2,250.60**.
2. **One return.** Its close on 23 November was 1,809.10. 2,250.60 / 1,809.10 = 1.244: **+24.4%**, as we print.
3. **One split.** Bosch, item 3.

**What we tested:** 747 of the 750 closes equal the exchange's list of the day; the other three are property trusts, listed apart, and match too. All 750 places worked out again from the closes: 746 within five places.
**Misleads:** this shows we copied well. Both files come from the same exchange, so it is not a second witness. The other exchange's close may differ by a few paise; this is not a fault.
**Show:** the three tests as cards; "pick any share" fills in the figures.
**Sure 97.**

## 3. "My app says the share crashed 94%. You say it rose. Who is right?"
**Today:** both. On 23 December each Bosch share became 20. Printed price: 54,735 to 3,270, "-94%". Before the split a twentieth was worth 2,736.75, so the owner **gained 19.5%**. Over a year: printed 36,195 to 2,900 (-92%); really **+60%**.
**Normal:** in a year, 35 of the 750 had such a change (16 bonuses, 12 splits, 4 split-offs, 4 rights issues): about three a month. Your list of ten meets one every two years.
**Misleads:** nobody lost or won by the split itself. "Adjusted" sounds like "changed to look good". Say: "We divide the old prices, so that old and new can be compared."
**Show:** one chart, two lines: the printed price falling off a cliff, the true line going on. Best picture of the page. Touch: the terms of the split.
**Sure 98.** Raw and adjusted closes, `corporate_actions_log.json`.

## 4. "What have you done to the prices lately? What is not settled?"
**Today:** since 13 November, 12 changes were looked at: 10 settled, 1 waiting (code HINDWAREAP, split-off of 11 December; not in the 750), 1 coming (Stylam, 8 January 2027).
**Must be admitted:** three shares differ between two of our own files. PTC paid Rs 23 a share in August. One file takes this out of the old prices, the ranking does not: its year reads **-5.7% or -16.5%**. Vedanta (+5.7% / +2.6%) and HEG (+57% / +60%) differ too: the two files value their split-offs 3% and 2% apart. None is in the 20.
**Show:** a short list: date, share, what happened, "before / after". Touch: the arithmetic in one line.
**Sure 92.** Both price files, day by day around each date; which one is right I cannot say.

## 5. "How old is each thing?"

| What | Newest | Comes |
|---|---|---|
| Prices, places, index levels | 24 Dec | each evening |
| Foreign investors' daily figures | 28 Dec in the file; this is the trading of a day before | each evening |
| Market value of companies | 24 Dec (oldest 7 Dec) | mostly daily |
| Quarterly results | September quarter; most read on 25 Nov | four times a year |
| Promoters' holding | filed up to 26 Dec | each quarter |
| Months of the record | November 2026 | monthly |

**Misleads:** old is not wrong. September results in December are the newest there are. Say "next: mid-January". **But:** profit per share read on 25 November does not know later splits, so Bosch's price / profit is wrong by 20 times until it is mended.
**Show:** three groups: "daily", "monthly", "quarterly"; only a late one gets a colour. On the phone, two columns.
**Sure 88.**

## 6. "How far back does it go, and who is missing?"
**Today:** adjusted closes from 1 August 1997. The Nifty 500 index from 7 June 1999. The list of the 750 members on each date only from 29 October 2021. Of today's 750, 366 have prices in 2010; 170 came after 2021; 18 in the last year.
**Good to say:** companies that died or merged are kept: 180 of the 1,536 columns end before December 2026. Without them the past would look better than it was.
**Not in it:** dividends (ITC: -27.1% by price, about -23.5% with its Rs 14.50); taxes; shares listed only on the other exchange; about 1,500 listed names in none of our lists; true all-time highs before 2017 in one file (DLF: 948 listed, 1,207.50 in 2008).
**Show:** one time line, 1997 to today, with four marks. Touch a mark: what became possible then.
**Sure 92.**

## 7. "Which mistakes have you made?"
**Today, from our files:**
- October 2026 is recorded as -4.25%. Worked again: -4.02%. Some closes were of the other exchange. The first figure was kept, not improved.
- 73 holidays between May 2021 and September 2026 carry a false copy of the day before in one raw file. The files behind the returns do not have them.
- Money traded was 1,00,000 times too large in the raw file for 2010 to 2019. The clean file is right.

**Misleads:** a list of mended mistakes can read as "all mended". End it with "What we do not know yet: item 4."
**Show:** a plain diary, newest first: what was wrong, who was touched, what we did. Add "Tell us of a mistake".
**Sure 93** (the 73 counted again by me; the other two from the given facts).

**We cannot answer:** whether the exchange itself printed a wrong price; prices within the day; if a result was corrected later by the company.
**Tried and failed:** a "quality score" out of 100: no reader can check it, and it hides PTC.
**Not checked:** any price against the second exchange (not in the room); which value of the two split-offs is right; whether the evening run came on the 28th and 29th on the real site.
