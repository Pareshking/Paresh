p='findings.md'; s=open(p).read().rstrip('\n')
assert '## Not sure' not in s
s+='''
| 13 | Stock against Sectors: the middle share of the sector, "In 12 months", all widths | Healthcare +17% on Stock (GLAND, DIVISLAB and others; 17.45 in the page's data), +17.8% on `/sectors?sector=Healthcare`; oil and gas -5% on Stock (RELIANCE, -4.85), -6.1% on Sectors. In six months healthcare +11.1% against +10.5% | One figure. Both pages say they count the companies that were on the list on the first day; Stock leaves out those that merged or left the exchange since, Sectors counts them | Own recount from `screener_prices.parquet`, `membership_history.json` and `nse_classification.csv`, 1 Jan 2026: healthcare without JBCHEPHARM 17.45; oil and gas without GSPL -4.85. Sectors: `window.__newlook.S.at.data.data.g.sector[...].sp`, 17.79 and -6.11 | 1 (small) | 6 sectors of 18 (healthcare, oil and gas, everyday goods, finance, technology, capital goods), each share of them |
| 14 | Stock, "Profit a share" and the chart "For each share" against the chart "By quarter" below it | VEDL, July to September 2026: "₹8.76 without other income", below it "₹8.68 from the business", both called +173% on a year before | One figure for one quarter (₹8.68 over the ₹3.20 of a year before is +171%) | page text `h4/t2/VEDL.txt` lines 236-280; BOSCHLTD 11.35 / 11.37, KANOHAR 6.53 / 6.55, PRASOLCHEM 6.30 / 6.31, SIGMAADV 2.05 / 2.02, GUJENERGY 4.27 / 4.28, MONEYVIEW 1.04 / 1.03, BUILDPRO 3.78 / 3.81 | 2 | 8 of the 63 pages that show both |
| 15 | Stock, fold "What did the price do after each result?", every width | The label of the deepest fall is printed over the name of its month: CONCORDBIO "-19.9%" over "Feb", CSBBANK "-15.5%" over "Jan" | Label clear of the months; neither can be read now, and it is the largest move of all | picture `h4/lap_c.png`; `h4/sweep390.out` (overlap about 21 x 11 pixels), the same at 1440 on VEDL and HINDWAREAP | 2 | 27 of 129 pages |
| 16 | Stock MBAPL, five boxes, 1024 wide | The label "the middle one" of box 3 runs into "lent, new shares" of box 4: reads "the middle ondent, new shares" | Two labels apart | picture `h4/n_MBAPL-1.png` (1024, night; the same by day) | 2 | 1 of 40 measured |

## Not sure

- HINDWAREAP: says "no longer listed", but not that its owners get shares of the companies that took it over (`nse_actions_pack.parquet`: MERGER / DEMERGER, ex 11 December 2026). I did not see the company's scheme.
- "A usual day" (money traded): the bars stand 5 to 60% over the exchange's own value (CRAFTSMAN, May 2026: page 55.2 Cr, middle day of `nse_raw_pack.parquet` 33.1 Cr). Probably both exchanges together; the page does not say so.
- "Half of its days move less than": GTLINFRA 1.2% (mine 1.01), RELINFRA 2.2% (mine 2.0); all others agree.
- TVSHLTD: free preference shares (46 for 1, August 2026) are not told.
- Each opening asks twice for an address that is not there (`/stock/_stcore/health`, `/stock/_stcore/host-config`, 404); the page works all the same.
- SIGMAADV: the rule's line is said to be 2% away "at its check on 28 January", while its trading is limited since 11 December (said on Actions); I did not see the Stock page say that it may not be possible to sell it then.

## Reached

| Page | Width, colours | Figures checked | Buttons and links pressed |
|---|---|---|---|
| Stock, 78 of the sample (74 share pages, the chooser, an unknown name, old names) | words at 1440 day, all folds open, read side by side | each page by script against the raw files: last close, day's change, 5 periods, one-year high, highest close and day, deepest falls, 50- and 200-day averages, market value, about 250 chart points, splits and bonus; quarters, times of profit, owners, cash, dividends, result dates: about 60 a page | own addresses only |
| Stock, 35 of my own and 17 more with a fresh split, bonus or rights | as above | as above | old names, lower case, `M%26M`, no name, unknown name, a trust |
| Stock MBAPL | 1440 day | as above | all: spans, overlays, quarter and year, what to count, Open the result, Watchlist, More, short link, 12 "Figures", all folds |
| Stock MBAPL, VEDL, GICL, SDE, KOTAKBANK, HINDWAREAP | 390 day; pictures of MBAPL, VEDL, SDE (top half of SDE) | sliding, cut text, touch size, overlaps | a touch on every chart of MBAPL, KOTAKBANK, GICL |
| Stock, 129 pages | 390 day, measured by script, no pictures | sliding, cut text, overlaps of chart labels | none |
| Stock MBAPL, VEDL, KOTAKBANK | night: 1024, 1440, 390; pictures of the first two | contrast of every text outside the charts | none |
| Stock GICL and the first 40 of the sample | 1024 day | sliding; labels of the five boxes | none |
| Stock against Screener, Portfolio, Actions, Sectors | 1440 day, words | the 20 held shares: place, day bought, price paid, change, room to the line, traded a day, times, profit growth, next result; all sectors' middles | none |

**Not reached:** Safari's engine; the buttons on other shares than MBAPL and the spans at 390; chart labels' contrast at night by measure (seen in the pictures only); Stock against Watchlist, Market, Indices and Dashboard; the companies' filings on NSE's or BSE's pages (not tried); profit before 2023 against annual reports; the place of each past week in the chart "12th of 217" (only that the words fit its points).
'''
open(p,'w').write(s)
