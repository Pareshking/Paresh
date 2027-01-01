# Brief: layout samples of four small pages, Watchlist, Configuration, Data, Guide (30 December 2026)

Rules, look, sources of the look, deliverables and limits: as in `pf_step4/BRIEF.md`; what the finished pages taught: the last part of `ix_sec_step4/BRIEF.md`. What differs is below. You draw **all four pages** as four files of one family: `watchlist.html`, `configuration.html`, `data.html`, `guide.html`. You have not seen today's pages of this kind and must not look for them. Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`.

**Content:** the four tables `four_step4/watchlist_3_one_table.md`, `configuration_…`, `data_…`, `guide_…`: first screen, rows in their order, what is open and what is folded. **Figures and sentences** from `four_step4/four_pages_3_statistician_approved.json`; the reasons, and what he changed in the tables, in `four_step4/four_pages_3_statistician_verdicts.md`: where he differs, he is right. Read "Settled for all pages" and the part of each page. Facts looked up on the web: `four_pages_3_looked_up.md`.

| Page | A reader comes with | First screen answers |
|---|---|---|
| **Watchlist** | five to fifteen shares of his own, once a week, on a phone | Did something happen to one of mine since I last looked? If not: "Nothing unusual", and he may leave |
| **Configuration** | "what if I counted the months otherwise?" | Whose order am I looking at, and how little changes if I count otherwise? |
| **Data** | a doubt: "your price is not the one in my app" | Are the prices fresh, are they right, and what do you know to be wrong? |
| **Guide** | one word he does not understand, by a "?" on another page | That one answer, open, in forty words and one small picture |

**Quiet pages.** None of them needs to impress; each must save time. Small, calm, quick, one idea each. Give your strength to the first screen and to **one** picture of each page: Watchlist, the shares as dots on one scale with the index as a line; Configuration, twenty dots of which three are hollow; Data, the printed price falling off a cliff and the true line going on; Guide, ten small pictures, one for each of the ten answers. All other rows must have their place and their true words, in plain form.

**Open questions for the user, draw so that both answers fit:** Configuration could shrink to the ranking alone, or become a fold on the Screener; the shares he types could stand in one list for the whole site, with a tick "I hold it". Show in your sample where that tick stands.

**Behaviour that belongs in the sample:** Watchlist: the seven shares can be removed and put back, week, month, year change the picture. Configuration: the three choices change the twenty dots and the sentence. Data: "Check one share" answers for the three shares held in the approved file. Guide: the ten answers open, the search finds a word, a link with `#word` opens that answer. Nothing else.

**Three samples, three ideas of the family:**
1. **One answer first:** every page opens with one large sentence that is the answer; all else under it, in the order of the table.
2. **A tool first:** every page opens with the thing the reader touches (his shares, the five months, the search box, the check of one share), and the answer appears in it.
3. **A picture first:** every page opens with its one picture, large, and the words belong to its parts.

**Never:** "Strong shares tend to stay strong"; a bare place that is not "of 750"; "Safe", "secure"; a green tick for "all is well"; an exchange's or a vendor's price site by name; a promise that a browser keeps the list (an iPhone may empty it after a week).

**Look:** copy `work/indices_page/src/theme.css`, `theme.js`, `page.css`, `common.js`; nearest relatives: `work/actions_page/shots/`, `work/indices_page/shots/`: look at two pictures of each. No colour or size of your own. Phone tabs at the bottom left end 140 px before the right edge; pages this short may need none: then say so.

**Deliver** in `work/four_layout_<number>/`: the four files, `src/`, `shots/` (for each page computer 1440 and phone 390, whole, and the first screen of each), `notes.md` (at most 5 KB: the idea; for each page one line for each row, where it stands; what you are least sure of), a script that compares every printed figure with the approved file (tables included). About 45 commands, at most one browser at a time: other designers share this computer. No jump: `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280`; presses: `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html`. Save after each page: a limit can stop you. No git, no other agents, no web. Reply in at most ten lines: the idea, the strongest page, the weakest, what you left out.
