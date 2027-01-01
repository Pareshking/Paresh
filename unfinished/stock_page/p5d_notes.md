# p5d (page.js of the stock page), notes
Work dir: S/p5d_page_work (h.js = drawing + measuring of every share with the site's own letters, sum.py = counts, base/ = static of 6070bf39 for "before", out/fig-0.lines = figures of all 3,213 codes by p5d's own Python).
Run: `cd S/p5d_page_work; QUICK=1 W=1280 ROOT=S/p5d node h.js out/fig-0.lines out/after.jsonl; python sum.py out/after.jsonl` (without QUICK also draw.js's deep look for undefined, words).
Found: the finder's pictures were drawn without the site's letters (Anek), with a wider font: most of "wider than its bar" and of "slides sideways" are not there with the real letters.
Done: d8348fc9 (1,2,3,4,13,14), ea0f463d (8,10,11, small). Next: 15 (area, hundred, VERANDA), then 390 px (c-own, c-place, c-steps past the edge), then counts on out/fig-0.lines before/after, pictures, pytest s388/s4, ruff.
Done too: baa0171e (15, VERANDA). Next: e7 = 390 px (c-own year at the left edge, c-place and c-steps labels past the edge, c-lend), top line (codes).
Done too: 6cb5de5a (390 px: codes and chips wrap, c-place, c-steps, c-own, c-lend, c-times). Next: real app at 320-1280 (own cache S/p5d_page_cache, port 8641), full counts before/after on out/fig-0.lines, pictures day/night, pytest s388/s4, merge-tree.
045e36fa: all groups done; running: counts (S/p5d_page_work/runall.sh -> *.sum), then app at 4 widths, pytest s388/s4*.

PAUSED 1 Jan 2027 at the session's limit. Code: ALL groups mended and committed on b5/s2, last commit 045e36fa, tree clean. Tests: test_s404_stock_page 67 passed; s388 + s4* 544 passed, 1 skipped; ruff clean.
Counts with the site's own letters, all 2,688 shares (before = 6070bf39 -> after = 045e36fa), from base1280.sum/base390.sum/after1280.sum/after390.sum:
- 1280 first view: bar over a year label 91 -> 0; bar past the picture 51 -> 0; white on dots 57 -> 0; white wider than its bar 1 -> 0 (12 after a press -> 0); words over words: c-area 23, c-hundred 16, c-place 1, c-times 1 -> 0.
- 390: page slides sideways 1 (MANAKSTEEL, 2 px) -> 0; words past the edge c-place 88, c-own 80, c-steps 32, c-hundred 10 -> 0; words over words c-hundred 66, c-area 42, c-lend 10 -> 0.
- Left, from Python ("0.00 crore" owners, report group 7): ATOMBERG, FIBE (both widths), TMCINDIA (390).
NOT done yet (next, in this order):
1. Deep pass for words/undefined in every choice: `W=1280 ROOT=S/p5d node h.js out/fig-0.lines out/deep.jsonl` (goes on where it stopped), then count as in S/pstk_work/clean.py plus: newest as-filed quarter in p_qshare = filed eps.
2. h2.js HASH=1 on base and on p5d: what changed on pages without a fault.
3. App (stopped; up.sh starts it on 8641) at 320/390/768/1280 for a few shares; so far only 320/390 on four shares.
4. Look at the night pictures of TRIVENIPT, GVPIL, ETERNAL in shots/.
5. Tests of the 390 px group were not run against the old page.js.
6. Full final report (500 words) through SubagentHandback.
