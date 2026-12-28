# S346: final review of data, cleaning and pages, 28 December 2026

Asked by the user before the January freeze. Read only on the live site; no Backtest was run there. The branch is `claude/vibrant-shannon-i0iq0d`,
merged after the freeze read of 5 January.

## Data: the one price file (branch, switch off)

7,313 sessions, 1 Aug 1997 to 24 Dec 2026, 1,917 columns. No doubled date or column, no zero or negative close. Every index member has a column;
0.31% of member-days have no close.

| Check | Result |
|---|---|
| Against BSE's own daily closes, 859 columns: lasting gaps of 7% or more | 1,171. 1,081 stand at an action on our list, 1,067 of those within 6% of its size |
| The other 90 | 20 while an index member. 17 are actions listed under the share's later ticker (such as Castrol, KPIT, Zee News), one a dividend of 14 sessions before (Chemplast), two are Hubtown's crash of 2009, one undoing the other. Looked up under old and new tickers as well, 57 of the 70 outside an index are left: mostly shares near their end, where a paisa is several percent, and a few of 1997 to 2003 (ISMT, Peacock, GLFL). Two were read: Supreme Petrochem's split and Evonile's (Novartis India) rights issue of 11 Nov 2026, both right. **The other 55 were not read one by one** |
| One company in two columns (old and new ticker) | 78 pairs with one price history; none was in the Nifty 500 or the 750 under both names on one review day |
| Sizes that differ, 14 | Six while a member: demergers where the share stayed locked at its daily limit; the list holds each locked day |
| Against Screener, 3-month returns since 2016, 1,236 shares | 99.76% of 427,275 readings within one point. The nine largest differences read one by one: payouts of 10% or more, which we take out and Screener does not, or a demerger |
| One-day moves under -40% or over +50% while a member | 66. Since 2003 BSE shows the same in every one it priced. From 1999 to 2002 about 40 are NSE's own thin dealing; none was held then by the live rule on the site's review day |

## Data: live today

- Screener's store against BSE's close on 24 December: 355 shares, 91.8% within 0.5%; the one large gap is a wrong pair (SKF India against its demerged sister).
- NSE's file against Screener's store: 12-month returns within one point in 99.33% of readings; seven shares differ by more, large payouts and demergers (F93).
- Large falls of the past year: Policybazaar -36% on 24 Sep 2026 and Magellanic Cloud in Nov 2025 are the same in NSE's closes.
- The Data page reads every source current. Bosch's bonus and split of 23 December is taken in. Hindware "not checked" is a merger: its last deal was 10 December.

## Pages and code

- Tests: 6,843 passed, 1 skipped. Lint clean.
- Page checks of CI on this branch: 22 of 23 passed, the fault below is fixed and passes at 412 and 1400 px; numbers and glossary clean; 3,618 links on three systems, none broken; smoke test passes. The checks ran before the label fix, except the links, the smoke test and the repeat.
- Live: eight pages and a stock page opened, no error text, no page error.

## Faults found

1. **Fixed here.** Backtest on a phone: with the fourth column (the index with dividends) the label of the Sharpe row took three lines and would have failed CI. It is shorter;
   on phones narrower than 412 px it still takes three.
2. **Fixed here.** The nightly symbol check warned of ICICIPRULI to SMT. SMT is Sahajanand Medical Technologies, a new listing of 23 Oct 2026. The warning repeats on main until the merge.
3. **Healed, to be confirmed.** Production QA failed twice on 27 December: Portfolio took 12.5 and 36.8 s of 11 allowed. The closes added by hand at 09:06 UTC changed the
   prices after the ranking was published, so the site worked it out itself. That night's sync published a ranking with the fingerprint the site had worked out. The next Production QA should read "hit".
   Portfolio also took 11.6 s before that (06:58), so this is not its only cause; S339 holds the other.

## Not checked

The 641 or so index members that BSE's table does not hold were compared with Screener only, and only since 2016. Volumes and traded values were not audited again. No Backtest was run on the live site.
