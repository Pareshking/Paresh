# The odds, second statistician (S386, 31 Dec 2026)

## Part 1: my own answer (written first; later only shortened)
Scripts: `work/odds_stat/`. Lead = log points a year over the Nifty 500, both without ordinary dividends, on the Nifty 500 list.

**How much of the lead I believe.** Backtest 11.4 a year before tax (standard error 3.0). Pulled towards 3, what 20 momentum shares should earn anywhere (my prior): 8.4. Of that I keep 45% (sd 25), less 0.3 for real fills: **3.5 a year, sd 2.9**. Why 45%:
published signals lost about 26% outside their sample and 58% once published ([McLean and Pontiff](https://www.gwern.net/doc/economics/2016-mclean.pdf), figures from memory); banks' rule books lost a median 73% of their Sharpe ratio ([summary](https://alphaarchitect.com/?p=36892));
NSE's momentum indices since their launch days lead their parents by +0.6 (6.3 years), +0.5 (4.4), -4.6 (2.6), against 5 or more in NSE's own backtest; the rules' own lead is 7.1 since 2022 and -0.1 since July 2024.
**December against 2027:** 2.5 in the test (error 1.5); I keep 1.2 (sd 1.2), half of it plainly lower cost.
**Paths:** 12,000 ten-year histories, year-long blocks of real weeks; half drawn from 1999 on, half from 2010 on. Index 10% a year in the middle (my assumption). Tax on yearly gains 15.3% and 18.0%, fitted to the site's own after-tax lines; the index taxed at the end.

| Chance in 100 of being ahead | 1 year | 3 | 5 | 10 |
|---|---|---|---|---|
| 2027 rules, before tax | 61 | 65 | 69 | 74 |
| 2027 rules, after tax | 58 | 61 | 65 | 68 |
| December rules, before tax | 60 | 63 | 65 | 68 |
| December rules, after tax | 57 | 58 | 59 | 60 |
| 2027 beats December, before / after tax | 57 / 55 | 62 / 63 | 65 / 67 | 69 / 72 |

| After tax, no dividends | 2027 | December | Nifty 500 |
|---|---|---|---|
| Ten years, a year: middle (8 in 10) | 12% (0 to 25) | 10% (-1 to 22) | 9% (0 to 19) |
| One year: middle (8 in 10) | 9% (-20 to 55) | 8% (-19 to 52) | 7% (-11 to 37) |
| A losing year / over 10 points behind | 32 / 22 | 32 / 16 | 29 / - |
| Fall of 30 / 40 / 50% in ten years (week's low) | 93 / 62 / 38 | 96 / 65 / 39 | 78 / 51 / 29 |

**How far it moves.** 2027 rules after tax, 1/3/5/10 years: a fifth of the lead survives, 53/52/52/53; seven tenths, 62/69/73/80; the backtest at its word, 69/87/92/98. Keeping only the cost saving, 2027 beats December 52/56/60/65.
A fall of 50%: 15 from years since 2010 only, 62 from all years.
**Nifty Total Market:** it led the Nifty 500 by 0.3 a year since October 2021. The odds move by 1 at most. Picking from its 750 shares has only five years of test: no odds.

## Part 2: the other answer
**Fed the same lead, both programmes agree within 2 in 100 (falls apart)**: the method is sound.
Its odds, 1/3/5/10 years: 2027 before tax 62/69/74/81, after 61/65/69/75; December 61/67/71/76, after 59/62/64/68; 2027 beats December 57/62/64/69 (as mine).
Gaps over 5: 2027 at ten years (7), December before tax at five and ten (6, 8) and after tax at ten (8). One cause: it keeps a lead of 4.8 in logs, I keep 3.5. Fall of 50%, 45 against my 38: I mix in the years since 2010.

**Faults, largest first**
1. "Half the lead" is not half: 5.5 points on an 11% index is 4.8 in logs, 44% of 10.9. True half gives 64/71/77/85. Keep the odds; write "a little under half".
2. "Whole lead" uses 11, a log figure, as points. With 12.7: 74/88/94/99, not 71/85/92/98.
3. "Near 30 years" to prove the lead is only an even chance; 8 in 10 needs about 65, as S337 says.
4. "Since July 2024: -1.1" starts on 5 July and loses a week; from 28 June it is -0.1 (3.2 against 3.3, as our files say). "Since 2022" is about 8, not 7.5. Odds unmoved; two pages would disagree.
5. Three evidence rows are weak stretches of the same backtest; 1999-2009 (12.4 a year, unread when "sell later" was chosen), 2010-15 and 2020-21 are missing. NSE's indices overlap and end 24 December, the rules 30 November (Midcap 50: +0.6 becomes -0.1). Published fading and the number of tries are not named. About 3 either way.
6. The two recorded months are the Total Market list under December's rules; the odds are for the Nifty 500 list.
7. Its results count dividends (16%, 11%); the page's 27.1 and 13.2 do not.
8. Tax on 2027 a little heavy (17% against 15.3): +1. Month-end falls are too shallow. "40,000 futures" is still 27 years.

**What I would print** (Nifty 500 list, after tax, chances in 100)

| | 1 year | 3 | 5 | 10 |
|---|---|---|---|---|
| 2027 rules ahead of the index | about 60 | 61-65 | 65-69 | 68-75 |
| December rules ahead | 57-59 | 58-62 | 59-64 | 60-68 |
| 2027 beats December | 55 | 63 | 67 | 72 |
| No lead left / all of it | 50 / 72 | 46 / 86 | 44 / 92 | 40 / 98 |

Middle 12 to 13% a year, index 9 to 10. A losing year 3 in 10; over 10 points behind 2 in 10. Within ten years a fall of 30%: 9 in 10; 40%: 6 to 7; 50%: about 4 (index 3 to 4).

**Beside it:** "These odds rest on our judgement that a little under half of the tested lead survives; if none does, the index is more likely to win after tax. Made on 31 December 2026 for these rules on the Nifty 500 list; not a promise."
