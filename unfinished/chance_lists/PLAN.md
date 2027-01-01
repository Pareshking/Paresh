# S381: January's rule against lists drawn by chance. Written before the first run (1 Jan 2027, 15:57 IST)
Question: does January's rule (20 shares, bought above the 50-day average and within 20% of the one-year high, kept to place 90 while above the 200-day average) pick better than chance, and how in 2022 to 2025 alone? Beside it the rule until December 2026 (sold below the 50-day average or past place 40).
Known before: old rule on the 750, 59 months: beats 62 of 100; 2022-2025 together 0.5 of 100 (P13). S337: January's rule on the Nifty 500 since July 1999 beats all 1,000.

Lists: Nifty Total Market (750) from November 2021; Nifty 500 from January 2010; Nifty 500 from July 1999 if the old closes can be read. To 30 November 2026.
Method: the site's own (src/engine/rule_past.random_lists): 2,000 lists of 20, drawn from the shares that passed the same filters that evening, as many changes as the rule made, its cost (0.3% a round trip), equal parts each month. Seed 11.
One addition: January's rule may KEEP a share that is below the 50-day average but above the 200-day one. So its lists may keep such a share too ("keep pool": member, above the 200-day average, within 20% of the high). The site's function, where a kept share must pass the buying filters, is shown beside it.
Checks first: (a) the old rule on the 750 must give the published strips (2022: 16, 2023: 65, 2024: 7, 2025: 0.2 of 100) within a few points; (b) every share the rule kept must be in its keep pool.
Also: the rule's own shares in equal parts each month (only the picking, no drift of weights), and the four other review days (4, 8, 12, 16 sessions earlier).
Periods: each year; 2010-2017, 2018-2021, 2022-2025, January to November 2026, all.
Words: 95 of 100 or more: better than chance. 5 to 95: chance alone can do it. Under 5: worse than chance. A period is called so only if the mean of the five review days is on the same side.
Nothing is chosen from this; no rule changes.
