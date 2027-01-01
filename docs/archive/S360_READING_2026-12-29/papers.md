# Earnings momentum: what the research papers say (for S360), 29 December 2026

"SUE" = year-on-year change in quarterly EPS divided by how much that change usually varies. "EAR/CAR3" = the share's return against the market in about three days around the result.
"Opened" = the page or PDF was read. "Not opened" = known only from a search summary or from another paper quoting it.
Quotes are as printed (PDF line breaks joined). US figures are long-short unless said otherwise: a long-only 20-share book gets much less.

## Sources (key used below)

| Key | Paper, address | Read? |
|---|---|---|
| NM15 | Novy-Marx, Fundamentally momentum is fundamental momentum, US 1975-2012. https://mysimon.rochester.edu/novy-marx/research/FMFM.pdf | Opened |
| HXZ | Hou, Xue, Zhang, Replicating anomalies (2017 draft), US 1967-2014. https://conference.nber.org/conf_papers/f102921/f102921.pdf | Opened |
| BKSV | Brandt et al, Earnings announcements are full of surprises (June 2007), US 1987-on. https://www.anderson.ucla.edu/documents/areas/fac/finance/ear.pdf | Opened |
| HN18 | He, Narayanamoorthy, Earnings acceleration (2018 draft), US 1972-2015. https://www.naaim.org/wp-content/uploads/2018/05/2018_00M_Earnings-Acceleration-and-Stock-Returns_NAAIM-Submission-with-title-page.pdf | Opened |
| MAR | Martineau, Rest in peace PEAD (CFR 2022), US 1973-2019. https://cfr.ivo-welch.org/published/papers/martineau2021rest.pdf | Opened |
| MP16 | McLean, Pontiff (J Finance 2016). https://www.gwern.net/doc/economics/2016-mclean.pdf | Opened |
| KMZ | Kettell, McInnis, Zhao, Why has PEAD declined (2022). https://business.columbia.edu/sites/default/files-efs/imce-uploads/CEASA/Events%20Page/PEAD_Declined_over_time.pdf | Opened |
| ACL | UCLA Anderson Review on the reply to Martineau. https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again | Opened (press summary) |
| CG09 | Chordia, Goyal, Sadka, Sadka, Shivakumar, Liquidity and PEAD (FAJ 2009). https://rpc.cfainstitute.org/research/financial-analysts-journal/2009/liquidity-and-the-post-earnings-announcement-drift | Abstract opened |
| JL | Jegadeesh, Livnat, Revenue surprises (2004 draft). https://pages.stern.nyu.edu/~jlivnat/JAE%20submission.pdf | Opened (abstract) |
| FINK | Fink, A review of PEAD (2020). https://static.uni-graz.at/fileadmin/sowi/Working_Paper/2020-04_Fink.pdf | Opened (parts) |
| SJ15 | Sehgal, Jain, price, earnings, revenue momentum, India 2002-2010. http://eprints.usm.my/40030/1/AAMJAF_11(1)_2015-Art._3(47-84).pdf | Opened |
| HSY18 | Harshita, Singh, Yadav, PEAD in India, 2002-2017. https://www.scirp.org/journal/paperinformation?paperid=88060 | Opened |
| GJM | Griffin, Ji, Martin, Global momentum strategies (J Portfolio Mgmt, winter 2005). https://www.sem.tsinghua.edu.cn/__local/D/DD/78/78AD45274C85845E7EB553A2FE4_702663DF_3A0B37.pdf?e=.pdf | Opened |
| CJL96 | Chan, Jegadeesh, Lakonishok, Momentum strategies. https://econpapers.repec.org/RePEc:bla:jfinan:v:51:y:1996:i:5:p:1681-1713 | Abstract only; NBER refused (403) |

Not opened: Ball and Brown 1968; Bernard and Thomas 1989/1990 (SSRN/JSTOR); Chordia and Shivakumar 2006 (no free copy found); Livnat and Mendenhall 2006; Sehgal and Bijoy 2015 (journal page); NSE-IGIDR insider-trading paper (503). No IIM working paper on this was found.

## 1. Measures, and which worked best

| Measure | Formula | Source |
|---|---|---|
| SUE | (EPS now - EPS 4 quarters ago) / st. dev. of that change over last 8 quarters, at least 6; split-adjusted | NM15, HXZ |
| Change over price | (EPS_q - EPS_q-4) / price 6 to 12 days before the announcement; 1% trimmed at each end | HSY18 |
| EAR / CAR3 / Abr | share minus market, day -1 to +1 (NM15, BKSV); day -2 to +1 (HXZ) | |
| Analyst surprise, revisions | actual minus forecast; change in forecast over 6 months / price | CJL96, GJM |
| Revenue surprise | same form as SUE on sales | JL, SJ15 |
| Acceleration | (growth this quarter) - (growth last quarter), growth = year-on-year EPS change / deflator | HN18 |

Side by side, value-weighted, breakpoints that stop tiny shares dominating (HXZ, US 1967-2014, % a month, t in brackets):

| Signal | held 1 month | held 6 | held 12 |
|---|---|---|---|
| SUE | 0.47 (3.4) | 0.19 (1.65, not significant) | 0.11 (1.0, not) |
| EAR (Abr) | 0.74 (5.9) | 0.30 (3.2) | 0.22 (2.8) |
| Analyst revisions | 0.81 (3.3) | 0.54 (2.5) | not significant |
| Sales surprise | 0.31 (2.2) | 0.14 (1.0, not) | not |
| Price momentum, 6-month past | 0.60 (2.0) | 0.82 (3.5) | 0.55 (2.9) |
| Price momentum, 11-month past | 1.19 (4.1) | 0.81 (3.1) | not in the significant list |

- "The high-minus-low Sue deciles at the 6- and 12-month horizons earn on average 0.19% and 0.11% per month" (HXZ). The same paragraph: CJL's equal-weighted 6 and 12 months were 6.8% and 7.5%.
- EAR against SUE: "an annual abnormal return of 6.3%. This return is better than the 5.6% obtained in a similar trading strategy based on the traditional SUE" (BKSV). Both together: "11.5% per year"; "the two strategies are largely independent". (Another version prints 7.55% and 12.5%.)
- Acceleration: "market-adjusted returns of 1.8% (3.4%) over the month-long (quarter-long) window" from two days after the result (HN18, equal-weighted, one unpublished-draft reading).
- Analyst-based surprise gives more drift than the year-ago kind (Livnat-Mendenhall, not opened; MAR says to prefer it). We have no analyst history.
- Sales: "significant abnormal returns in the post announcement period for stocks that have large revenue surprises, after controlling for earnings surprises" (JL). In India it adds "incrementally very small" (SJ15).
- Profit margin surprise: no paper opened.

## 2. How long, and what a monthly buyer misses

- Drift by holding time (BKSV, long-short, from 2 days after): SUE 2.95% at 60 trading days, 4.57% at 120, 5.65% at 180, then flat; EAR 2.84 / 3.69 / 5.39, 6.28 at 240.
- "A significant fraction of the PEAD return is concentrated in the three-day announcement window of the subsequent quarter." (FINK) "An economically and statistically signficant PEAD can be observed for two to three quarters" (FINK, citing Bernard-Thomas 1989).
- EAR's later returns are "concentrated almost entirely around the earnings announcements in the following four quarters" (BKSV). A monthly re-rank that drops a share before the next result loses them.
- The announcement itself is big: perfect foresight of SUE earns 2.99% in the three days (BKSV), about the same as the whole 60-day drift. MAR, US large and mid shares, analyst surprise: coefficient 0.007 on days 0-1 against 0.002 on days 2-60 (1984-2019); in 2016-2019 it is 0.012 against -0.002.
- Fast fade within the month: HXZ's SUE spread at 1-month holding (0.47) is over twice the 6-month average (0.19).
- India: no first-days split found. HSY18 measures days +2 to +64 only.

## 3. Does it add to price momentum?

Says price momentum is mostly earnings momentum:
- "price momentum is merely a weak expression of earnings momentum" (NM15). Price momentum's alpha against the two earnings factors: -0.48% a month (t -2.55). Earnings factors keep theirs: SUE 0.38 (5.3).
- Cross-section: with SUE and CAR3 added, the 12-month return coefficient falls from 0.59 (t 2.84) to 0.15 (t 0.70) (NM15 table 1). Among large caps: 0.51 to 0.32 (t 1.33).
- Chordia-Shivakumar 2006: "the price momentum anomaly is a manifestation of the earnings momentum anomaly" (as quoted in NM15, who notes their tests rest mostly on small caps; original not opened).
- India: "Earnings momentum is able to subsume price and revenue momentum." (SJ15, 6-month/6-month)

Says they are different things:
- "past return and past earnings surprise each predict large drifts in future returns after controlling for the other" (CJL96, as quoted by NM15).
- "the EAR strategy is profitable even when controlling for momentum" (BKSV).
- 40 countries: "there is incremental information in both" (GJM).
- Price momentum survives costs better in NM15's late sample than "nothing", but both become insignificant (section 4).

Filter, score or own list (no paper tests our exact three):
- Own list: long-short, earnings often wins; long-only it does not in India. "price momentum winners provide the highest return vis-à-vis earnings and revenue momentum winners" (SJ15).
- SJ15 table 1, 6-6, winners' mean % a month: price alone 4.58, earnings alone 3.80, both (independent sort) 3.28. So adding earnings LOWERED the raw long return. Risk-adjusted (their 3-factor alpha) it rose: price 1.24, earnings 1.27, earnings-then-price 1.62. (Monthly means this high are odd; treat levels with caution.)
- Both together, long-short: US 13.45% a year in GJM; EAR+SUE 11.5 in BKSV; India SJ15 triple sort 2.28% a month.
- NM15's best is earnings momentum built to AVOID price momentum (lower risk, no crash). That is the opposite of a filter on a momentum list, and is a long-short design.
- No study found on "veto the weak half of a price-momentum list". Untested.

## 4. Has it faded?

| Finding | Source |
|---|---|
| "Portfolio returns are 26% lower out-of-sample and 58% lower post-publication." (97 signals, not earnings alone) | MP16 |
| "For large stocks, PEAD have been non-existent since 2006 but has only disappeared recently for microcap stocks." | MAR |
| Year-ago (random-walk) surprise, non-micro shares: no 60-day drift after 1990. That is the measure we would use. | MAR table 4 |
| Reply: drift still exists (two 2025 papers); a replication 2001-2024 gets t 2.18 with microcaps, 1.43 without | ACL |
| "indistinguishable from zero at the end of our sample" (SUE, to 2020); cause offered: earnings news persists less | KMZ |
| SUE returns "have gradually dropped since 1998", EAR returns rose (sample ends about 2004) | BKSV |
| Top 1000 shares: SUE spread negative in 70% of cells; EAR smaller but positive (0.9 to 1.4% a quarter) | BKSV table 7 |
| Largest size fifth 1975-2012, % a month: price momentum 0.35 (t 1.5), SUE 0.26 (2.5), CAR3 0.20 (2.1); smallest fifth 1.43, 1.50, 1.29 | NM15 table 3 |

After costs:
- "transaction costs account for 70–100 percent of the paper profits"; monthly 0.04% in the most liquid shares against 2.43% in the most illiquid (CG09).
- NM15 table A1, net, with a buy/hold band, % a month: whole period SUE 0.32 (t 3.4), price 0.45 (2.0). 1994-2012: SUE 0.22 (t 1.47), price 0.30 (0.80). Neither clearly positive net after 1994.

## 5. India and other emerging markets

| Study | Sample, period | Result | Costs | Weakness |
|---|---|---|---|---|
| HSY18 | Nifty 500 members of 31 Mar 2014; 2002 Q4 - 2017 Q3 | Days +2 to +64, market-adjusted: lowest SUE -1.4%, highest +3.4%, spread 4.8 (5.7 to 2008, 4.2 after). Long side alone +3.4%. SUE slope with controls 0.05 | None | One member list for all years (survivors); event-time, not a monthly book |
| SJ15 | 493 BSE 500 shares; Jan 2002 - Jun 2010 | Long-short % a month, 6-6: earnings 1.98 (t 3.9), price 1.35 (1.5, not), revenue 0.61 (not). 12-12: 1.09, 0.44, 0.19 | None ("incorporating transaction costs" left as further work) | Short, fixed list, one bull market; SUE = EPS minus its 8-quarter average (not year-ago); re-ranked half-yearly, ignores result dates |
| GJM | India within 40 markets; ends Dec 2000; signal = change in analyst forecast | % a year: price momentum inside earnings groups 17.6 (significant), earnings momentum inside price groups 5.0 (not); both together 26.7 | None | Old, few shares, analyst signal |

- Also named, not opened: Sen 2009; Sehgal-Bijoy 2015 (469 firms, drift reported); NSE-IGIDR insider paper (drift present; insiders trade after results in its direction).
- Emerging markets (GJM, average): earnings momentum inside price groups 4.9% a year (significant); price inside earnings groups -3.6. China: one study named in FINK (Truong 2011), not opened.
- The two Indian long-short results disagree with GJM on which is stronger. Nothing found on India after 2017.

## 6. Results on different days

| Rule in the literature | Source |
|---|---|
| Each month, use each share's "most recent past Sue", dated by announcement date | HXZ |
| "require the end of the fiscal quarter ... to be within six months prior to the portfolio formation ... to exclude stale information" | HXZ |
| Announcement date must be after the quarter end (drops bad records) | HXZ |
| Before dates were recorded: fiscal quarter end at least four months old | HXZ |
| Cut-offs come from the PREVIOUS quarter: "using the previous quarter observations to define the decile cutoffs" | MAR (Bernard-Thomas did the same, not opened) |
| Monthly: rank shares "that announced earnings in the previous three months" (0.9% a month, against 1.8% from the event day) | HN18 |
| Monthly ranks from EAR of months m-2 to m-4 | BKSV table 6 |
| Losses: no growth rate is used at all. Change is divided by its variation (SUE) or by price | NM15, HSY18 |
| Splits: EPS split-adjusted before differencing; exclude extraordinary items | HXZ, NM15 |

Index makers: left to the other person.

## 7. What goes wrong

| Risk | What the papers say |
|---|---|
| Restated figures | Livnat-Mendenhall: restatement did not explain the analyst/time-series gap (not opened). Says nothing for India. Keep first-printed |
| One-off items | Studies use EPS excluding extraordinary items. None tests "profit without other income" |
| Loss a year ago | Handled by scaling (section 6) |
| Small, dear shares | The main home of drift: CG09, NM15, MAR, BKSV, FINK ("inversely related to firm size") |
| Survivors | HSY18 and SJ15 use one fixed list; their India figures lean upward |
| Leaks before the day | SUE moves with past 12-month return (rank correlation 29%) more than with the announcement move (20%): "more of the information ... is incorporated into prices before announcements" (NM15). So price momentum already holds much of it |
| Late reporters | US delay notices: about -3.7% (Rice summary of 545 cases, not opened). Nothing found for India |
| Crash | SUE momentum also crashed in 2009; the version free of price momentum did not (NM15) |

## 8. The plan, point by point

What the evidence says to expect: a small gain or none. 750 liquid shares, a 20-share long-only book that already ranks on 6 and 12 months, monthly, at closes, is where papers find the least. The best Indian support is pre-2018, before costs, on survivor lists.

| Plan point | Keep or change | Why |
|---|---|---|
| A. Show figures | Keep. Add the announcement move and, with 8+ quarters, the change against its own usual variation; call year-on-year growth a fact, not a signal | NM15, HXZ: the studied signals are SUE and EAR, not percent growth |
| B1. Known from the filing evening, after 15:30 next session | Keep. Also reject a result dated before its quarter end | HXZ |
| B2. First-printed figures | Keep | no look-ahead |
| B3. Place among the same quarter's results | CHANGE: place every new result against the whole previous quarter's values, all season. A share's place then depends on no one who reports later | MAR; Bernard-Thomas. Early reporters are not a random sample (our inference) |
| B4. Switch at 100 reports | DROP: not needed once B3 changes; it is a made-up threshold that moves ranks mid-season | same |
| B5. Old after 135 days | CHANGE to the published rule: quarter end no more than 6 months before the ranking day | HXZ |
| B6. Loss a year ago: change over price, for everyone | Keep "for everyone" (never growth rates in the score). Price 6-12 days before the result, not today's; trim or cap 1% each end | HSY18; today's price mixes price momentum into the signal |
| B7. Per share; mark one-offs | Keep; say it is our rule, untested | section 7 |
| C measure 1 (change over price) | Keep as the India-precedented form. Run SUE beside it where 8 quarters of history exist; it is the standard one | HSY18, NM15, HXZ |
| C measure 2 ("is the change growing") | CHANGE to the written definition: this quarter's (change over price) minus last quarter's. Fix it before the run | HN18 |
| C measure 3 (move around result) | Keep, and make it the MAIN test: best US record, longest history here, needs no accounts. Fix window at day -1 to +1 (from close two sessions before, to close after); for after-hours results day 0 is the next session | BKSV, HXZ, NM15, MAR (2-day) |
| C. Three measures tested singly | ADD one pre-declared combination (measure 3 and 1), where data allow; otherwise add nothing | BKSV: independent, 11.5 against 6.3 and 5.6 |
| C. Four ways of use | Make "filter: drop the weaker part" the primary and name it in advance; the rest are looks. A top-half filter may lower raw return (SJ15) | otherwise 3 measures x 4 uses = 12 chances to be lucky |
| C. 1,000 random filters, two stretches, worst year | Keep. Add: report turnover and return after costs; report top-250 and other 500 separately; treat 2019-on as the stretch that decides, older as support | CG09, MAR, NM15 (decay, size) |
| C. Members of each date | Keep; better than either Indian study | section 5 |
| C. Selling rule | Keep the live one. Do not add an earnings exit without its own plan; note EAR gains arrive at later results, so turnover may lose them | BKSV |
| C. Nine quarters for measures 1, 2 "looked at only" | Keep, strictly. No conclusion from them | about 9 observations |
| D. Order | Keep | |

## Well shown, disputed, unknown

- Well shown (US, to about 2000): drift after surprises exists; it is strongest in small, illiquid shares; announcement move and SUE carry different information; returns fall after publication.
- Disputed: whether price momentum is only earnings momentum; whether drift survives after 2006 in larger shares; whether SUE or price momentum is stronger in India.
- Unknown for India: anything after 2017; after costs; with members of each date; in a monthly long-only book; as a filter on a momentum list; how much of the move is in the first days; late reporters; leaks before results.

## The three changes that matter most

1. Make the move around the result (day -1 to +1) with the "drop the weaker part" filter the one primary test, named before any result; everything else is a look.
2. Place each new result against the previous quarter's full set, and drop the 100-report switch.
3. Judge net of costs, by size group, with 2019-on deciding; write down beforehand that "no improvement" is the likely outcome.
