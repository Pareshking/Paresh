# S349: no trade in a share locked at its price limit. The plan, fixed before any result (28 Dec 2026)

User, 28 Dec: "a real investor might find no buyer ... this one is important ... check for such either side circuit stocks, we should use
real life simulation also in Backtest and are add it somewhere correct place on site so people who do Backtest understand it better".

**A test of realism, not of a better rule.** A lower return is not a reason to reject it. It changes no live record, book or published rank.

## Words
- **Locked at the close (strict):** the close is the day's low and stands at the lower limit (or the high, at the upper), within a tick.
- **Locked all day (mild):** high, low and close are one price, at the limit. The truth for a real person lies between the two.
- A share at its lower limit cannot be sold; at its upper limit it cannot be bought. The other way round trades as usual.

## How a limit is found
NSE's bands: 2, 5, 10, 20%. The move is measured from the previous close after any split or bonus. Before 2008 other widths may have
applied: the widths are read from where locked closes pile up in each year, not assumed. NSE publishes the band of each share each day
(`sec_list_<date>.csv`; 1 Jan 2020 is there, 2 Jan 2019 is not): it judges the method.
**Mark 1:** on at least 30 days since 2020, at least 95% of the locks found are at that share's band in NSE's file, and at least 95% of
closes at NSE's band are found. If not met, the method is mended before any return is read. Shares with futures have no fixed band.

## What happens to a trade
- **Sale:** waits for the first session, with a trade, that is not locked at the lower limit; takes that close. Its money is not free until then:
  the last-ranked purchases wait for it. At the next review it is judged afresh.
- **Purchase A:** waits, its money idle, for the first session not locked at the upper limit; dropped at the next review.
- **Purchase B:** the next share in rank is bought instead.
- Trims and top-ups at a locked price are skipped. Costs and tax as in S344.

**Purchase A or B:** the one closer to what the site tells a person to do is A (the list of buys is fixed the evening before). B is taken only if
it is ahead in both halves on both long lists with 90% of redrawn histories; otherwise A.

## What is run
Live January rule, December's rule, Best mix. Nifty 500 (Jul 1999 to Nov 2026, halves at the end of 2009), Nifty 750 (Nov 2021 on), and Nifty 1000
and Ultra Nano (month-end lists rebuilt as in S198, Mar 2024 on: under three years, **too short for a verdict**). Five review days each. Strict and
mild, A and B, before and after tax.

## What is reported
Return, worst fall, purchases and sales affected (number and share), days waited, the average and the worst cost of waiting (first possible
price against the close the test had assumed), real examples. A cost of waiting is worked for gains as well as losses.

## Marks for the page
- **Mark 2, on by default:** Mark 1 is met and the accounts add up (cash never below zero, every rupee traced). The size of the effect does not
  decide it: if it lowers the return, that is the reason to show it. The user decides.
- **Mark 3, does it change a decision taken?** Live rule against December's, and against Best mix: said plainly if either lead changes sign in a
  half on either long list.

## Known limits, before starting
A close is the average of the last half hour, so a share locked for part of it does not count as locked. A buyer may be found in a locked share, and a
queue may not be filled when it opens: neither can be seen in daily prices. Orders are assumed to be small against the day's trade.
