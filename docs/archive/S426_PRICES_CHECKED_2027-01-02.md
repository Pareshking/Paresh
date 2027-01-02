# S426: are other shares' prices wrong in the way Genus Power's was?

2 January 2027. The user, 05:40 IST, on a correction that was written and never went live: "there might be other stocks having such issues". Three reads, each
against NSE's own files. What was found in the long price file and waits for the user's word stands in row S426 of `docs/TODO.md`.

## 1. The store the ranks, the record and the Screener use: clean

All 1,671 shares, the 442 smaller ones that the long file does not hold included.

| What was looked at | Result |
|---|---|
| 94 actions on NSE's list since 1 January 2026 | 79 fit NSE's terms within 0.6% (33 splits, 28 bonuses, 18 rights); 9 demergers, all taken out; 4 large payouts, known (S375); 2 bonuses in preference shares (SIYSIL known, TVSHLTD 3.3%, under the 10% rule) |
| Steps between the store and NSE's closes, since September 2016 | 881; 653 are the listed action's own arithmetic, the rest known demergers and payouts, or old closes of a few rupees |
| Days only BSE traded | 7 steps in 2026: six on BSE's own list, the seventh (UPHOT) is the two exchanges' closes lying apart |
| A second price source, 1,644 shares | No split or bonus of the year is missing |

**No share on a list of ours has a new missing or false action since 1 January 2026.** Known and open: four payouts of 10% or more still count as a fall (FMGOETZE 16.0 points over 12 months,
JAGRAN 13.2, EXPLEOSOL 10.9, PTC 10.3): the question of S402.

Four older or foreign faults, none on a figure a reader sees today: HINDWAREAP (its closes to 30 November 2026 are 4.45% too high there; it left every list on 11 December), QUESS (before December 2019),
STAR (before April 2018) and ASIANTILES (before April 2022, on no list).

## 2. The long price file (Backtest, all-time highs): corrections written and never live

| | |
|---|---|
| Genus Power, 6 February 2026 | Live with this row's first merge: factor 0.98; 253.85 on 5 February becomes 248.77, its all-time high 456.48 (was 465.80; the other record says 457.26) |
| 40 entries of `notes.json`, 23 demergers, the days at the limit after them, two rights issues | Written 26 and 27 December on the branch of the single price file (S402). Old and new figures go to the user first |

## 3. What the record called done

Of about 60 findings looked up in the live files, eight were not there. Seven belong to the corrections above. The eighth readers could see: the stock page said NSE lists no split for
GNRL (1:10, 5 November 2026) and BNAGROCHEM (1:10, 16 November), and no rights issue for EVONILE (11 November), because the action list left out 80 listed shares. Mended with the first merge.
**From now on a finding says "live" only after the live file was read** (F108).

## Not checked

Actions before November 2025 to the exact day (the store is mostly weekly then); 76 older steps on days only BSE traded, which rest on BSE's price alone; 1,692 old closes with no price of either
exchange beside them; volumes; why the source raised HINDWAREAP's older prices.
