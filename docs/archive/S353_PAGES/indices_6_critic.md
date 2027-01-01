# Indices: the critic (29 December 2026)

Read as the owner of an index fund, 390 px first, then 1440; folds closed and open; 9 charts touched, all 147 rows opened, tabs and links pressed. My screenshots: `/tmp/claude-0/s/737984279691/scratchpad/critic_ix/` (finding 1: j4.png, j7.png).

**First five seconds:** I learn that small companies beat the market over a year and the largest did worst. Good. What else the page holds the tabs should say, and do not (5).

## Must
1. **Every index, opened row: a broken line in 20 of 147.** Open "Power", "Insurance", "Retail", "AI Catalysts": the line drops to nothing and runs out of its picture, straight down through the rows below to the end of the list. The close of 8 November 2026 is missing for these 20 (all public since June 2026 or later) and `yearChart` in `common.js` draws the gap as 0. Do: leave the day out, as the reading already does (6 Nov, then 9 Nov); `gapPath` is there. Add a check that no line leaves its picture: the present checks passed this.
2. **"Not every index can be bought: only 9 have a fund that trades more than ₹10 crore on a usual day."** I own a plain Nifty 500 or Midcap 150 index fund from a fund house, and this tells me I cannot. The approved sentence speaks of exchange funds, about 150 on some 65 indices. Print: "About 65 of them have an exchange-traded fund; 9 have one that trades more than ₹10 crore on a usual day. Ordinary index funds, bought from a fund house, are not counted here." It is what a fund owner wants, so move it above the table.
3. **The picture of 104 indices: its only line is not zero.** The words say "31 stand higher"; the reader counts the squares right of the only line and gets 44, because that line is the Nifty 500 at -3.4%. Do: a thin grey line at 0% through all four bands, marked "as on 26 Sep 2024"; the blue one marked "Nifty 500, -3.4%".
   Also "Higher up: its own record is newer" is true from band to band, false inside a band, where height is only stacking. Print: "Four bands, by when an index last set its own record. Inside a band, height means nothing." Phone fold title: "Every index since the market's record" shows 104 of 147. Print: "104 indices since the market's record", and once: "those already public on 26 September 2024".
4. **"The six among their own days": the sign is that of the wrong date.** Above the picture a thin line stands before "73 on 23 Nov", and "85 on 24 Sep" has no sign. In the picture the thin line is 24 September; 23 November is the hollow mark. Do: the three signs as drawn: full, hollow, line. The same fault, milder, in "The same as a picture" (hollow drawn as a line) and "Last year's best" (two lines for a hollow and a full bar).

## Should
5. **Tab names.** "List" opens on best and worst, and the list itself is folded; "Price" sounds like the index level and also holds profits; "Better" says nothing alone. Market's (Money, Shares, Years) are nouns one can guess. Print: **Today, All 147, Dear or cheap, Which one**. If the phone bar allows one word only: **Today, All, Value, Choose**.
6. **"Look up any index" lands on 147 rows sorted by return, with no box to type in.** On a phone it is a scroller inside a scroller. Do: a search field above the five buttons; from this link, sorted by name.
7. **"Which index should I measure my shares against?" "The one of your companies' size."** The picture shows something else: how many lists drawn by chance beat the Nifty 500 each year. Head it: "In 2023 95 of 100 lists drawn by chance beat the Nifty 500. In 2018, none." Then: "So compare with the index of your companies' size, and over several years." "Blind lists" is not explained before it is used.
8. **"Of the six sizes, only the Smallcap 250 costs more than usual", and right under it, large: Nifty 50, 20.6 times, below its usual range.** The picture that proves the heading comes 800 px later on the phone. Do: the six first, the picker second.
9. **"Half of them did: 12 of 24" over a picture of four.** Open on all 24 on the computer; on the phone, one line above the four: "Four of the 24". "It takes 14 to rule out luck" needs its noun: "it would take 14 years".
10. **Profit: +31% here in one year, +23% on Market in 27 months.** Both for the whole Nifty 500; a reader of both pages thinks one is wrong. Under the picture: "One quarter, our count. The exchange's count of a whole year's profit grew 23% since September 2024 (Market)." Since the designer trusts this sum least, let the middle company, which the heading names, be the full bar.
11. **24 or 27?** "Style indices with at least five years of public life" are 24 under "Better" and 27 in "How long can a good one stay behind?". Say why three are left out, or use one number.
12. **"In a usual year the Nifty 50 fell 10%" (2022 to 2025); Market says "in a usual year the index falls about 15%" (since 2000).** Four calm years are not usual. Print: "In the four years 2022 to 2025, all without a crash, the typical fall was...".
13. **Styles: the question "Which style leads?" gets "none", and the same figure three times.** +4.4 stands over the bar, in the Nifty 500 column and as "+4.4 the same". Do: on the phone drop the Nifty 500 column and "the same"; keep only the second figure where the index differs. That saves about 300 px. "Momentum has two signs" and "young, old": "Of the two momentum indices one is 4.4 points ahead of the Nifty 500 over twelve months, the other 3.2 behind."
14. **Medicines or Pharma, "Healthcare, 500" or Nifty 500 Healthcare.** The heading says Medicines, the reading Pharma, the list only Pharma. I look for the heading's word in the list and do not find it. Do: "Pharma (medicines)" in all three.
15. **"Yours is the one with companies of the size you own"** speaks to owners of shares. Add: "Own a fund? Look for the index in its name."

## Could
16. "Below its best lead for 31 months": "its lead was largest 31 months ago", and over which index: the line below measures against the Nifty 200, the bars against the Nifty 500.
17. "Last year's best": the full bar over 2023 is the result of 2024. Name the axis "year they led".
18. Ten-month average: the blue line runs below the bottom of its picture in 2002.
19. Market says "Filled, open", this page "full, hollow". One pair for the site.

## Length on the phone
10,256 px, against 18,168 for Market: bearable, and each part has one answer. The longest part is "Better" (2,800). If one thing goes, fold the blind lists (about 700 px): it answers a question about shares, not about indices. With 13 that leaves about 9,300.

**Strongest:** the opening table of six with its headline; and the honest "None has led by more than luck could explain".
**Weakest:** the picture of 104, clever but unreadable without its three lines of instruction; then the list, which cannot be searched.
**Not checked:** any figure against `approved.json` or `data/`; screen readers; tablets; the states "season" and "late". Family with Market: same head, tabs, folds, colours and order; yes. Links to Sectors lead nowhere yet, as the notes say.
