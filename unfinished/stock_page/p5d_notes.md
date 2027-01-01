# p5d (page.js of the stock page), notes
Work dir: S/p5d_page_work (h.js = drawing + measuring of every share with the site's own letters, sum.py = counts, base/ = static of 6070bf39 for "before", out/fig-0.lines = figures of all 3,213 codes by p5d's own Python).
Run: `cd S/p5d_page_work; QUICK=1 W=1280 ROOT=S/p5d node h.js out/fig-0.lines out/after.jsonl; python sum.py out/after.jsonl` (without QUICK also draw.js's deep look for undefined, words).
Found: the finder's pictures were drawn without the site's letters (Anek), with a wider font: most of "wider than its bar" and of "slides sideways" are not there with the real letters.
Done: d8348fc9 (1,2,3,4,13,14), ea0f463d (8,10,11, small). Next: 15 (area, hundred, VERANDA), then 390 px (c-own, c-place, c-steps past the edge), then counts on out/fig-0.lines before/after, pictures, pytest s388/s4, ruff.
Done too: baa0171e (15, VERANDA). Next: e7 = 390 px (c-own year at the left edge, c-place and c-steps labels past the edge, c-lend), top line (codes).
Done too: 6cb5de5a (390 px: codes and chips wrap, c-place, c-steps, c-own, c-lend, c-times). Next: real app at 320-1280 (own cache S/p5d_page_cache, port 8641), full counts before/after on out/fig-0.lines, pictures day/night, pytest s388/s4, merge-tree.
045e36fa: all groups done; running: counts (S/p5d_page_work/runall.sh -> *.sum), then app at 4 widths, pytest s388/s4*.
