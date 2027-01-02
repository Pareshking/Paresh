# S434: a reader's own test gets its statistics (2 January 2027)

The reader changes a setting on Backtest, presses Apply, and until now saw seven figures, one line and "nobody can say how much of the gap is luck".
Now the Result answers how sure it is, how rough the ride was, how long falls lasted, and in which years and months it was ahead. Nothing live changed.

## What the Result holds now

1. One sentence that answers: "Yours was ahead in 22 of 100 reshuffled pasts: not clear." 90 or more, or 10 or fewer, is clear; 9 to 11 and 89 to 91 is "just at the
   line"; 40 to 60 is "a coin toss". A single run is never called "better": that word needs five buying days and double costs (the page's own rule).
2. One small picture: the gap in points a year against today's rule and against the Nifty 500, the past as it was (a dot), 90 of 100 reshuffled pasts (a bar), no gap (an
   upright line).
3. The short table, with one new row: the Sharpe ratio, no interest taken off.
4. Seven folds; each heading is a question with its answer beside it: what ₹1 lakh became; how sure it is; how rough the ride was; held for one, three or five years; how deep
   it fell and how long; in which years it was ahead; in which months.

The pictures in the folds are the page's own (fallPic, yearsPic, monthsPic, rollPic, leadPic in page.js). They took their lines from the page; now they get them as an argument.
The markup of all 112 pictures of the page (28 figures, both sets of rules, 390 and 1440 px) is the same as before, letter for letter but for one `.26` that reads `0.26`.

The sentence says "reshuffled pasts" and not "replays": that is the page's word since S385 and its explanation stands there ("What are reshuffled pasts, and what is clear?");
"replay" is already the site's word for the months worked out afterwards on Portfolio.

## Where it is counted

`src/engine/owntest/measures.py`, on the server, from the daily closes of the run. Definitions are those of the page (`counts.facts`, `counts.Verdicts`), so today's rule has one
figure in both places. 10,000 pasts from pieces of 12 months, wrapped round, a fixed seed, the same pieces for both lines. With fewer than 60 months there is no replay: the pieces
would be the whole past over and over.

**One decision of the plan was changed.** The plan took the months of today's rule from `data/backtest_page.json` when all months are tested. `run_one` now always runs today's
rule on the same prices as the test and keeps that run. Reason: find W2 of the press round. The two columns came from two programs and two days' prices, so a test that changed no
trade stood beside a slightly different "today's rule". It costs up to half a second once per set of months, and 1 to 2 seconds where another list has to be read for it.

## Seconds and size of one result, before and after

Measured by `own_test.run_one` on this machine, other work running beside it, one after the other (the first one reads the prices).

| Test | Before | After |
|---|---|---|
| 25 shares (reads the prices first) | 6.0 s, 6.4 kB | 7.4 s, 22.7 kB |
| place 40, 20% below the highest price ever, 3 sectors, no average | 0.7 s, 6.5 kB | 0.8 s, 22.8 kB |
| place 40, sold 20% below the highest price ever | 0.8 s, 6.4 kB | 1.0 s, 22.8 kB |
| from January 2022 | 1.1 s, 3.3 kB | 1.1 s, 7.4 kB |
| Nifty Midcap 150 (another list) | 4.6 s, 5.6 kB | 3.3 s, 11.4 kB |
| 12 trading days earlier | 3.8 s, 6.5 kB | 5.9 s, 22.8 kB |
| a review every 10 days | 7.3 s, 6.4 kB | 7.3 s, 22.7 kB |

Packed (zlib), as it travels: 2.8 kB before, 8.7 kB after. The site keeps 40 results: 0.9 MB instead of 0.3 MB. Twelve of the new 16 kB are the month ends with seven figures
instead of four decimals (today's rule too) and the monthly depth of the falls.

## The statistics: whose they are, what they answer, built or refused

| Statistic | The reader's question | Source | Built or refused, and why |
|---|---|---|---|
| Share of reshuffled pasts in which yours was ahead, whole years in one piece | Was it skill or luck? | The page's own (S385); block bootstrap as in Ledoit and Wolf 2008 | **Built**, against today's rule and against the index, before 2010 and since apart |
| Range of the gap a year (5th to 95th of 100) | How far could the gap have gone the other way? | the same draw | **Built**, as the small picture |
| How often the Sharpe ratio was the higher one | Was it better for its swings, or only higher? | Ledoit and Wolf 2008 test the difference of two Sharpe ratios by a time series bootstrap, because the older formula fails with heavy tails and months that hang together | **Built** in the plain form: "in 43 of 100". No studentized interval: a second range beside the first would be read as another verdict |
| What is left after the number of tries: 1 − (1 − p)^N | I have tried twelve. What is the best of them worth? | Harvey and Liu 2015, equation 4; Arnott, Harvey and Markowitz 2019, "Keep Track of What Is Tried" | **Built**: "in up to K of 100". "Up to", because tries that are alike count as fewer (Harvey and Liu: correlation "effectively reduces the number of independent tests") |
| Deflated Sharpe ratio | the same | Bailey and López de Prado 2014 | **Refused.** It needs the spread of the Sharpe ratios of all tries and the number of independent ones (their equations 1 and 2). A reader's browser keeps which mixes he tried, not their lines. Its result is one probability near 100, which reads like "right 97%", a phrase the owner removed on 30 December |
| Haircut Sharpe ratio (Bonferroni, Holm, BHY) | By how much must I lower the ratio? | Harvey and Liu 2015; Harvey, Liu and Zhu 2016 (a new factor needs a t-statistic above 3.0) | **Refused** as a figure: three methods, three answers. Its idea is in the row above |
| Probability of backtest overfitting (CSCV) | Would the best of my tries have stayed above the middle one? | Bailey, Borwein, López de Prado and Zhu 2017 | **Refused.** It needs the returns of every try side by side; a reader has run one, or a handful |
| Sharpe ratio, no interest taken off | How much return for its swing? | The page's own; practice | **Built**, named on the page's table of measures too. No ± beside it (removed on 30 December) |
| Sharpe ratio after 6.5% interest | And against a deposit? | `config.RISK_FREE_RATE` | **Built** as a second row and called an assumption: overnight rates are on file only since June 2016 |
| Sortino ratio, swing in a year, beta | Does it swing down as much as up, and with the market? | The page's own | **Built** |
| Held for 1, 3 and 5 years: middle, worst, best, made money, ahead | What would I have lived through? | Practice; Arnott and others warn of the few real samples | **Built**, as counts ("287", under "of 319, 295 and 271 starts"), with the line that only nine stretches of three years do not overlap |
| Falls with dates, days down and back up, days below a high, worst month, worst 12 months | How long would I have waited? | Practice | **Built** |
| Today's rule with as much in cash | Is the calm ride only cash? | Own | **Built**: a constant share in cash leaves the Sharpe ratio as it is and lowers the fall. Said in the note and in the fold when more than today's rule was in cash |
| Spread over choices nobody reports ("nonstandard errors") | Would another tester have found the same? | Menkveld and others 2024: 164 teams, same data, same questions, large differences; Soebhag, Van Vliet and Verwijmeren 2024: for factor portfolios this spread is larger than the standard error | **Partly.** The Result already says how far another buying day alone moved today's rule (25.5% to 28.2% a year). The same test on other days comes as a button (item 9) |
| Timing luck of the buying day | The same | Zarattini and Pagani 2025 (a monthly US momentum portfolio, 1991 to 2024): about 3.5 points a year between the best and the worst day | As above; our 2.7 points are of that size |
| Decay after it is known | Will it last? | McLean and Pontiff 2016: 97 predictors lost 26% out of sample and 58% after publication | **Not new.** The page says "a little under half of the past lead stays". Not repeated per test: no figure of ours stands behind it for a single mix |
| Another program would give another figure | Is the program right? | Yin and others 2026: the same strategies through five engines; mostly under 0.75 points, up to 3.7 with many orders | **Answered by the change above** (one program, one set of prices), and by the second counts below |
| One grade from 0 to 100 | Just tell me | Santoni, Jouanne and Scullin 2026 (MinervaScore) | **Refused.** Its own authors found no relation to what came afterwards (rank correlation 0.013) |
| Audit of the whole search on data without any signal | Could my search find "something" in noise? | Nikolopoulos 2026 | **Refused here**: hundreds of runs. The page shows our own version (random shares with the same filters) |
| Sharpe ratio with serial dependence and skew | Is the ratio itself sure? | López de Prado, Lipton and Zoonekynd 2025/2026, "How to Use the Sharpe Ratio" | **Not used**: abstract only. The pieces of a year keep the months that hang together, and the heavy tails |

### What was opened

- Read in full text: Bailey and López de Prado, *The Deflated Sharpe Ratio* (2014, author's copy); López de Prado and Bailey, *The False Strategy Theorem* (2021); Bailey, Borwein, López de
  Prado and Zhu, *The Probability of Backtest Overfitting* (author's copy); Harvey and Liu, *Backtesting* (2015); Arnott, Harvey and Markowitz, *A Backtesting Protocol in the Era of
  Machine Learning* (2019); McLean and Pontiff (2016, the journal's text); O'Connor, on the power of tests of the Sharpe ratio (Econ Journal Watch, March 2024: with returns as they are such a
  test seldom has the power to say "no difference", so "not clear" here never means "equal"); Yin and others (arXiv 2603.20319).
  "Read" means: the passages used here were looked up in the text, not every page.
- **Only the abstract could be opened:** Ledoit and Wolf 2008 (the university's server answered 503), Harvey, Liu and Zhu 2016 (403), Menkveld and others 2024 (503), Soebhag and others 2024,
  Nikolopoulos 2026, Santoni and others 2026.
- **Not opened at all:** López de Prado, Lipton and Zoonekynd (403; known from a search result), Zarattini and Pagani 2025 (known from a summary on Quantpedia), Walter, Weber and Weiss on
  portfolio sorts (403).

## Every figure by a second way

- `tests/test_s434_measures.py`: planted lines; the swings and ratios by the `statistics` module, the spans by products of simple changes, the falls by a walk from day to day, the years and the
  worst months by plain products, the replays by the page's own `counts.pieces` month by month (equal) and by a loop with another draw (within 3 of 100).
- The swing, ratios and beta of today's rule from the months in `data/backtest_page.json` against the page's own table of measures: equal to two decimals.
- Four real tests (the owner's own mix, 12 days earlier, Nifty Midcap 150, 25 shares): 548 to 1,210 figures each, once more by plain loops over the daily lines and 4,000 reshuffled pasts from
  another generator; none differed. For the owner's mix: ahead in 22 (loop 23.4) of 100, range −7.0 to 2.6 (−6.9 to 2.6), Sharpe ratio higher in 43 (44.2).
- Found on the way and mended: a check on another day of the month fills its first order in June 1999, so its line stood one month beside the others in the picture.
- The two places differ in one thing: the page dates its falls by weeks (the low of March 2009 on the 13th), the Result by days (the 9th). The depths are the same.

Planted cases in the tests: two identical runs, a clearly better one, one like the rule, three years only, mostly cash, another list, only the cost, only the tax, an answer from before S434.

## The five best months (item 7)

Question: would the lead be there without its five best months? Counted with every result (`measures.few`), for yours on today's rule, yours on the index and today's rule on the index. Without a month means: in it
the run made only what the other made. The months are chosen by the gap in points, as the squares of the months fold show it. The five worst stand beside them.

That few months carry a lead is normal, so three yardsticks stand with it:
- the index by itself: 13.1% a year since July 1999, 9.3% without its own five best months, 18.3% without its five worst;
- today's rule on the index: 14.1 points, 11.2 without its five best;
- of the reshuffled pasts in which the run was ahead, in how many of 100 the lead was gone without the five best months of that past.

Looked at first over 34 settings: on the index the five best carry 2.5 to 4.5 points a year, on today's rule 0.4 to 3.2; of the 10 settings that were ahead of today's rule by 0.05 points or more, 6 were level with it or behind
without five months. So "gone" alone would read like a fault of one setting; the yardsticks say that it is not.

Under two years there is no such figure, under five no reshuffled pasts. Where only the cost is another, no month makes the gap, and the fold says so.
Second way (`second_b.py`): from the month ends of the answer, by plain products and a loop of 4,000 pasts from another generator: three tests, 216 figures, none differs (32 of 100 against 33.1, 50 against 49.5,
42 against 42.9). It adds 1.3 kB to an answer (23.8 to 25.1 kB, 1.1 of the 23.8 for the single sales) and no time that can be measured (0.98 s and 0.95 s).

## What is counted only when its fold is opened (items 5 to 9)

`src/engine/owntest/parts.py` counts it, `own_test.part_of` runs it for the reader's rules and for today's rule, on the same bench, one after another and never beside a test. The first answer
names what this server can count (`more`), so an older answer shows no such fold. What came back is kept packed. Of rules that look at the whole list on most evenings one run takes about a
minute: a fold that takes several runs says so and does not run.

| | before | after |
|---|---|---|
| The first answer, prices at hand | 0.9 to 1.5 s, 22.7 kB | 0.8 to 0.9 s, 22.7 to 22.8 kB |
| Costs: when its fold is opened | – | 1.1 to 1.9 s (six runs), 0.5 kB; 0 s for today's rule once it was counted |
| The trades: when their fold is opened | – | 0.1 s (0.6 s when another test came between), 124 kB for 1,903 purchases, kept packed in 48 kB; 33 kB for 418 on the 750 |
| Cash and sectors: when their fold is opened | – | At hand, 8.6 kB, packed 3 kB (0.4 s when another test came between); the first answer takes 0.07 s more for each of its runs |
| Other buying days: when their fold is opened | – | 30 s the first time, 14 s once today's rule is at hand (five runs of each rule; the readings of four other evenings are made anew); 0.4 kB; the most memory in use is the same |

- **Costs** (item 6). Question: what is left when a sale and its purchase cost 0.3, 0.6 or 1.0% together, and what cost ends the lead? Real runs at each, without tax. With the costs of the time
  before 2010 on, what a reader sets acts only from January 2010, so only those months count. The cost at which a lead ends: the line through the runs at 0.3 and 1.0%, up to 5%. Second way
  (`second_a.py`): one run's line freed of each deal's cost by the turnover of its reviews and charged anew: four tests, equal within 0.03 points a year; and a real run at the cost named
  (10 shares against the index, 2.63%): a gap of 0.03 points a year, a hundredth of a per cent of cost. Turnover by the reviews' own figures: 1.92 for 1.9, 2.27 for 2.3.
- **The trades** (item 5; beside "What did single sales make?"): every purchase with its sale, the newest first, ten at a time, a name to look for, and a file made in the browser with days,
  places, prices, part of the money, reason and waits. They are the trades of the test itself: it leaves the list with the prices, so no second run is needed unless another test came between. Today's
  rule is not sent beside it: its list stands on the page. Second way (`second_c.py`): the file as it was downloaded, each result from the two closes of the price files: 30 shares, 1,817 of 1,873 sales (the
  other 56 run over January 2010 or had no trade that day), and all 388 on the 750: none differs. Its sums by pandas are those of the single sales: 48 of 100, +59.7%, −13.8%, ₹4.07 for each rupee lost,
  184 and 89 days. Mended on the way: the middle days of today's rule stood as "157.500001".
- **Cash and sectors** (item 8). Question: which sectors was the money in, and how much in cash? A strip for the cash, for each of the five largest sectors and for the others together, month after
  month and by one measure, drawn with the bars of the page's own cash strip; then each sector on an average day beside today's rule, and each year with its cash and its largest sector. A share
  counts in the sector that the limit for one sector counts it in. The index has no column: how it was split by sector over the years is not on file. Second way (`second_d.py`): every day once more
  by plain loops over the shares, and the averages, peaks and years made from those: four tests, 8,049 figures, none differs; and today's rule at all 331 month ends against the lists in the page's
  own file, which were made by another run: cash and every sector equal to a thousandth of a point.
- **Other buying days** (item 9). Question: how far does the day alone move the figure? The same rules ranked and bought 0, 3, 6, 9 and 12 trading days before the month's last: five whole runs of the
  reader's rules and five of today's rule. The fold says the lowest and the highest of them, on how many of the five days the test was ahead, and whether the average gap is larger than what the day
  moves. It never says "better", and it says that five runs over the same years are one past. A day the reader set is put aside; rules that look every few trading days have no such day. Second way
  (`second_e.py`): from each run only its books (units, cash, cost) are taken, and the value is walked from day to day with the closes, share by share: ten runs, each within 0.006 points a year and
  0.03 points of the deepest fall. Today's rule: 27.2, 27.0, 26.1, 25.5 and 27.6%, on average 26.7% as in `data/backtest_page.json`; place 40: 24.5% there and here.

**The cash of a test is now that of an average day.** Until 2 January 2027 it was the average of the reviews. A stop sells between two reviews and its money waits for the next one, so no review saw it:
with a stop 8% below the price paid the page said 2% in cash where it was 8%, with one 15% below the best close 3% where it was 11%. So "today's rule with as much in cash" was set too low for just
those rules, and their calm passed for skill. Today's rule itself: 1.8% instead of 2.2%. The shares held are counted by the day as well (today's rule 19.8, as before within 0.1).

## A gap in points is one measure (2 January 2027)

Everywhere on the page "points a year" is the plain difference of two yearly rates over the same months. The file holds the lead of each change before 2010 and since in average months (1,200 times the
log return), as its odds are counted on months; the page showed that as points. So 10 shares stood 2.8 points behind over all years, yet 1.3 and 2.7 behind in the halves. Now `figures/backtest.in_points`
lays the lead on the rule's own rate of each half: 1.7 and 3.3. Of 165 changes (average of five buying days) the whole lay outside both halves for 22 before, for none after; of ten ready sets with that
average for 5 before, none after. The odds are untouched. Where a ready set is told on our own day only, the halves say that they are the average of five days. The replays of an own test
(`measures.replays`), the lead by start year and since 2022, and the costs were plain differences before. The three-year alarm was in average months as well (1.9 is now 2.0). The points a
single purchase gave are parts of the growth, and the picture says so.

The 750 keep the 20 shares of the portfolio that picks from them, and beside them stands the Nifty Total Market; an address sent before names no number of shares there and still means 30.

## What single sales made (2 January 2027, 15:40)
The user asked at 15:31 whether the output is really ready. Beside today's old page it lacked four measures: the average gain, the average loss, the best and
the worst sale. They are in the part "What did single sales make?" now, with the days held before a gain and a loss and the gain for each rupee lost.
Checked: for today's rule the part gives the figures of `data/backtest_page.json`, counted by another program: 1,447 sales, 48 of 100 with a gain, +50.7%, −13.7%;
without Unitech (+4,966%, November 2004 to July 2006) +43.7%. Best mix: 1,338 sales, 49, +54.2%, −14.1%.
