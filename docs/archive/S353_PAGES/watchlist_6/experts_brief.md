# Watchlist, Data, Guide: the four experts see the finished pages (S371, check 3)

Paths from `/tmp/claude-0/s/737984279691/scratchpad/studio`. Earlier you made the first lists and voted on these pages; now they are drawn, checked by a statistician twice and by a critic twice, and mended. Read, in this order:
1. Your own first lists `work/four_<you>/{watchlist,data,guide}.md` and your vote `four_step5/votes/<you>.md` (skim: what did you want most?).
2. What was decided: `four_step6/table.md`. What the user decided out stays out.
3. The pages: pictures in `s371/small/seen/<page>/` (computer and phone, first screen and whole page; `watchlist_empty`, `watchlist_old`, `data_late` are states). Then the pages themselves: `work/small_pages/<page>/<page>.html`; open them with node and the Playwright installed (`node s371/pack.js "FILE?state=…" OUT`, or a script of your own in your folder), press what can be pressed, look with the Read tool at what opens. Watchlist states: `?state=empty|typed|missing|old`, `?add=ITC,SUZLON`; Data `?state=late|unchecked`; Guide `#word`.
4. The designer's notes: `work/small_pages/notes.md` (figures, definitions, what is not checked).

The settings page has no page of its own any more; its rules go to the Backtest.
The prices are those of 24 December on purpose. The site is a private person's, gives no advice, and the owner is not a registered adviser. The site is read by people who own a few shares, mostly on a phone.

**Write `s371/small/expert_<you>.md`**, at most 6 KB, one part per page:
1. **What misleads?** Words, pictures, or what a hurried reader takes away instead. Quote the words; give the better sentence, no longer than the old one. Mark each "must" (a reader is misled) or "better".
2. **What is missing** that our data holds and this reader needs? Only what is worth a place on a page that is already full; say what would go for it.
3. **What would you take away?** One thing at least per page.
4. **One new idea at most per page**, that none of the samples had and nobody listed: what the reader learns, from which file, where it stands, the figure worked out today, and how you would know it is true. None is a good answer.
5. **Vote:** ready to show the user, or not yet, and why, in one line. And: which page is the weakest, and why.

Recount at least three figures per page yourself, from the raw files in `data/` or the files the notes name, chosen where your own field would look first. Do not repeat what `s371/small/{statistician_2,critic_2}.md` found and what was mended (skim their headings).

About 40 commands, each under a minute, short output; save as you go; done within 35 minutes. No web. No git; nothing under `/home/user/Paresh` is changed. Do not open `s371/keys/` or `s371/readers/`. Name no price website or data vendor. Your own scripts go in `s371/small/x_<you>/`. Python: `. /tmp/claude-0/s/737984279691/scratchpad/venv/bin/activate`. Reply in at most ten lines: the musts, the one idea, the votes.
