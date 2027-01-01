# The finished pages: repairs after the statistician and the critic (S371; 30 December 2026)

Paths from `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your page: `work/fin_<page>/`. First copy page and `src` to `tmp/before_round/`. Read `notes.md` (how to build and check), then `s371/round/<page>_statistician.md` and `s371/round/<page>_critic.md`.

**The owner has approved this page: it stays as it is. You mend faults, nothing else.** No new part, no part taken away, no other look, no other order. A finding that would take something away, add a part or change what the owner approved: do not do it, list it under "For the owner".

**A. Mend now**
1. Everything that is false, misleading, cut off, laid over or broken **today**, in any state, list, example day or share the page shows.
2. A wrong rule in the page's own data step (a count, a split or bonus, a changed company code, a rounding before counting, a missing minus): mend the rule, not the printed figure. Changed codes: `/home/user/Paresh/data/reference/nse/symbolchange.csv`; since 24 December 2025 these members have a new code: JCHAC, SGLTL, SEQUENT, INFIBEAM, MEGASOFT, SABTNL, LTIM, AKZOINDIA, VPL, MIRCELECTR, GUJGASLTD, HEG, ICICIPRULI, NOVARTIND, MAHSCOOTER, TAJGVK: no company may fall out of a count because of it.
3. Anything that makes the page stop with an error or stay empty on other data: it must draw everything else and say what is missing.
4. Sentences that are filled by code but wrong in the opposite case: give them the opposite.
5. The critic's **must** and **should** as far as they are faults (not matters of taste).

**B. Do not mend now, list instead** in `s371/round/<page>_sentences.md`: every heading, sentence, date or picture label **typed by hand** that depends on the day's data (S367: in January code fills each one). One line each: where · today's words · what figure or fact it hangs on · the words for the opposite, for none, for all or a tie. Group what one rule covers ("rose / fell / level"). This list is what the builder works from: be complete, be short.

**Checks on the final build:** the page's own checks; `cd ../jump && node jump_page.js /ABS/page.html 320,390,1280` 0; `node ../anchor/press.js 390 /ABS/page.html` 0; `theme_check.js` 0; every state opened once at 390 and 1280 and looked at where you changed something. Never soften a check to pass it.

**Report** `s371/round/<page>_repaired.md`, at most 5 KB: every finding of both papers by number: mended (before, after) / listed in B / not a fault, why / for the owner. Then what you did not check.

One browser at a time, commands under a minute, stop only processes you started. Write only in your page's folder and `s371/round/`. No git, no web, no other agents. No price website or data vendor by name. **Save as you go; stop at 20:35 IST** (`TZ=Asia/Kolkata date`) with a page that builds. Answer in at most ten lines, weak points first.
