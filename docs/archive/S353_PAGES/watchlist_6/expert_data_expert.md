# Data expert on the finished Watchlist, Data, Guide (30 December 2026, completed)

**Corrected since my first version:** the "missing fault" about split-offs is withdrawn, and fault 4 itself is wrong (Data, 2). Scripts: `x_data_expert/`.

## Data
**1. What misleads**
1. **must** · Search: "not ranked here: no price", "we hold no price". Of the 1,525 shares it says this of, two have none.

| Group | Shares | The close is in | Print |
|---|---|---|---|
| Ranked in the Nifty 1000 only | 54 | `data/rankings/nifty_1000.parquet` | "Kwality Pharmaceuticals: ₹3,982.00 on 24 December, the exchange's own close. 85th of the Nifty 1000." |
| Not ranked, traded on the 24th | 1,437 | `data/prices/raw_daily_2010_on.parquet` | "Encube Ethicals: ₹1,103.35 on 24 December, the exchange's own close. Not ranked here." |
| Not ranked, no trade on the 24th | 31 | same, last row | "Kalyani Commercials: no trade on 24 December. Last close ₹144.99, 28 August." |
| Renamed, ranked under its old name | 1 | `smaller_companies.parquet`, MAHSCOOTER | "Bajaj Nivesh, until 7 December Maharashtra Scooters: ₹12,777.00. 168th of 405." |
| Really unknown | 2 | none | "Anjali LabTech is listed; we hold no close for it." The other, CAMLIN-RE1, is a right, not a share: take it out of the search |

 - "HEG" + Enter gives "no price". It is two shares since 7 September, as Tata Motors: **"HEG is two shares now: HEG Advanced Materials ₹323.25, HEG ₹573.65."**
 - "We do not know 'TAJGVK'": 194 old codes of unranked shares are missing, 22 of them changed in 2026 (`data/reference/nse/symbolchange.csv`). **"TAJGVK is now Krishna GVK: ₹287.70. Not ranked here."**
 - All closes together: at most 24 KB.
2. **must** · Fault 4: "times its profit is wrong for Bosch … 3.1 here, 62.1 with them." The finished Screener prints **62.1** (Tech Mahindra 31.6, Choice 68.1), and no figure for the three smaller ones. I found a single share's figure on no other finished page. Three faults are left in today's figures: 143 shares touched, 1,012 not. Print: headline **"Three faults"**; under Older days: **"Our file of profits knows no split since 25 November. The Screener corrects it."** The live site was not checked.
3. **better** · "On 23 December your app showed −94%". Nobody looked. The exchange's file gives −94%, but Bosch's high that day (3,275) fits a 20% limit on 2,736.75: it traded on the corrected price. **"your app may have shown −94%"**, "may show". (I voted for the old words; I was wrong.)
4. **better** · "Ten of the last eleven splits": of companies we hold; Varvee Global (27 November, −60%) and BN Agrochem (16 November, −89%) are not there. "Eight of these twelve are ranked": nine, with Camlin Fine (850th of 1,000).

**Profit per share after a split-off.** Profits: `data/companies/quarterly_results.csv`; days: `data/events/corporate_actions.parquet`. "Raw" is the close over four quarters.

| Share (list) | Split off | Raw | Better | Screener |
|---|---|---|---|---|
| India Glycols (750) | 2 Sep | 7.4 | 14 to 16 | left out |
| Vedanta (750) | 30 Apr | 4.0 | 5.9 | left out |
| Hindustan Unilever (750) | 5 Dec 2025 | 33.2 | 44.3 | left out |
| HEG Advanced (750) | 7 Sep | 14.5 | about 9, mostly other income | left out |
| Genus Power (750) | 6 Feb | 10.0 | 9.4 | left out |
| Veranda (1,000) | 6 Oct | 0.1 | none: one-off gain | none |
| Gujarat Energy (405) | 2 Jul | 9.1 | 10.6 | none |
| Triveni, Inox Green (405) | 22, 31 Jul | 15.8, 35.9 | not known | none |

"Better" = the whole quarters since, times four: my estimate, on one to three quarters. Leaving it out, as the Screener does, is right. Nothing to add on Data.

**2. Missing:** the closes above.
**3. Take away:** "Can I have the figures?" (weekly price to profit of 49 indices): not about whether a price is right.
**4. New idea:** none.
**States.** `late`: clear; one missing day, eight of 26 files. `unchecked`: honest, "ours" stays empty; but fault 4 still names Bosch there.
**5. Vote: not yet**, for 1 and 2.
**Recounted, right:** 1,155 closes; changed days (mine 171, page 172, edge of the half point); 17 split-offs at 0%; six shares at their lowest price; five shares whose files differ (1.7 to 3.2%).

## Watchlist
**1. What misleads**
1. **must** · Bosch on the list, "Did a split fool me?": "none of yours changed its number of shares … with Bosch as the picture." It became 20 on 23 December. The same for Choice (18th) and Shivalik (24th). `shares_changed` reads `corporate_actions.parquet`, which ends on 11 December; `corporate_actions_log.json` reaches the 28th. Avenues AI (10 became 1, 19 October) is missing too. The same sentence stands when there is no list (`empty`, `old`), where the rule is never to say "nothing happened": leave it out there. Check: every split on Data must stand here.
2. **must** · Bosch: "needs no look", ₹2,900, no note, in the week one share became 20. The page promises "a split or a new code is a note". Print beside the name **"1 became 20"**; for Maharashtra Scooters **"now Bajaj Nivesh"**.
3. **must** · "For your share we hold no price today" (MTNL: ₹23.60): the groups above. Bajaj Nivesh and Maharashtra Scooters can both stand on one list.
4. **better** · Vedanta, year +5.7% beside ₹222.00. The figure is fair (₹598.15 a year ago; the five shares together ₹647.31, if one of each was given). In the opened row: "Its four new companies are not counted."

**2. Missing:** a state for the evening when a split is not checked yet. Data has one; here Bosch would head the page with −94%.
**3. Take away:** "In about half of all weeks this page has nothing to say", with its 100 squares: about the page, not his shares.
**4. New idea:** none. **State `old`:** good; first screen says what happened and what to do.
**5. Vote: not yet**, for 1 to 3.
**Recounted, right:** Ratnaveer −42.4% and ₹6.7 crore; Raymond −22.7%, delivery only since the 11th; market −1.5% and −0.4%; 44 in 100 (44.5 of 733).

## Guide
**1. What misleads.** Nothing "must". **better** · "What are the three lists?": 54 of the Nifty 1000 are in neither other list, so 1,209 shares are ranked, not 1,155. **better** · "'87 times its profit' … a split since 25 November is not in it": the Screener has it in; say which holds for the 87 (I did not count it).
**2. Missing:** nothing found.
**3. Take away:** "Between 51 and 57, before costs": put it behind Figures.
**4. New idea:** none.
**5. Vote: ready.**
**Recounted, right:** 210 of 750 pass; Vodafone Idea ₹37.75 to ₹10.83, shares ×12.4, worth ×3.6; HDFC Bank 128th and 121st, the same up to the 96th; ₹92, 66, 27 crore; 14 of 20 shared; 17 young shares; Quality Power +133%, Aurobindo +59%; ITC's 200-day ₹297.76; +6.6%, +6.0%.

## Weakest page
Data: it answers its own question, "is my price right?", with "we hold no price" for 1,523 shares whose price we hold.

**Not looked at:** night colours, the live site, the second exchange, whether apps show −94%.
