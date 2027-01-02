# Backtest

controls: 89 on the phone (68 kinds), 198 presses on the computer, and the four sheets; states tried: (filled at the end); widths 390x844 touch, 1440x900, 844x390

| No. | page | control | width and state | what is wrong | how seen | weight | where |
|---|---|---|---|---|---|---|---|
| 1 | Backtest | "Rule until Dec 2026" + fold "How we worked it out" | both, old rule | The fold says "the lead before tax was 8.7 points a year since 2022 and only 1.5 points a year since July 2024". That is January's rule. The old rule's own months give +3.7 and 2.4 behind. No words say it is the other rule. | words_390.json (same words in both states), worked out from the months of the data file | 1 | page.js:138 |
| 2 | Backtest, own test | Settings, another list (Nifty Midcap 150), "How many shares" | both | The choice "6, which follows the list" shows "Deepest fall 66%": that is 20 shares of the Nifty 500, never counted for 6 shares of this list | r_390_01_shares_mid.png | 1 | page.js:1014, 1046 |
| 3 | Backtest, own test | Result of today's rule over dates of your own (for example ?test=1~from_270) | both | The table has no column "Yours", the picture under it has "yours" and "today's rule" with the same sum, one line wholly over the other | r_390_05_from_270.png | 2 | page.js:1101 ff (grow gets R.you, the table gets null) |
| 4 | Backtest, own test | Result over a short span, or one that grew less than ten times | both | The picture has one line across only (1 lakh) and no scale beside it, and the sentence says "each line across is ten times as much as the one below it" | r_390_06_done_mid.png | 2 | page.js:1076-1078 |
| 5 | Backtest, My tests | "Copy link" | 390 | The answer "Copied" is written at the end of the list, y 803, below the seen part (ends 735): nothing seems to happen. | s3p/r_390_09_copied.png | 2 | page.js:1205 |
| 6 | Backtest, own test | a number field that is emptied | 390 | The old number stays in force (head, chip and Apply still say "10 shares") while the field is empty | s5p | 2 | page.js:1186 |
