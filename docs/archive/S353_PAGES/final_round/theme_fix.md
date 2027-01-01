# Two shared faults, the exact lines (S371; critic of Indices, must 1 and should 7; 30 December 2026)

| Change | File | Pages that carry the same lines |
|---|---|---|
| 1. A touch on a row answers for that row | `theme.js`, line 61 | Market, Portfolio, Actions, Stock, Sectors (all five have md5 553b8b3b..., the line stands once in each) and Indices (done) |
| 2a. Back keeps the reader's place | `theme.js`, new, before `/* ---------- tabs ----------` | the same six |
| 2b. ... and the page's own jump lets it | `common.js`, the end of `lands` (line 70 in Indices, 69 in Sectors) | Sectors only (Indices: done). Market and Portfolio have no such jump (`openIt` only opens a fold), Actions and Stock none |

Build each page again after it. The Dashboard (`fin_dashboard/src/base.js`, line 127) carries the line of change 1 too, only indented; not tried there.

## 1. theme.js, line 61
Before:
```
const b=box.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let m=0,d=1e9;g.pts.forEach((p,i)=>{const q=(p[0]-x)**2+(p[1]-y)**2;if(q<d){d=q;m=i}});return m%o.n};
```
After:
```
const b=box.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,R=[...new Set(g.pts.map(p=>Math.round(p[1])))].sort((a,b)=>a-b),k=R.every((v,i)=>!i||v-R[i-1]>19)?1e-6:1;/* rows under one another: the height says which, sideways only parts the marks of one row */let m=0,d=1e9;g.pts.forEach((p,i)=>{const q=k*(p[0]-x)**2+(p[1]-y)**2;if(q<d){d=q;m=i}});return m%o.n};
```
`R`: the heights of the marks. Where no two rows are closer than 20 px it is a picture of rows: sideways distance then counts a millionth, so the height picks the row and sideways only parts the marks inside one row. Pictures of scattered marks (closer rows) and pictures over time (`!o.near`, the line above) answer as before.

## 2a. theme.js, new, directly before the comment `/* ---------- tabs ----------`
```
/* ---------- Back ----------
   a touch on a link inside the page notes how far the reader was; Back puts him there again, not at the top of the last tab. Two frames later, so that it comes after the browser's own jump and a page's */
addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]'))try{history.replaceState({...history.state,y:scrollY},'')}catch{}},true);
addEventListener('popstate',e=>{const y=e.state?.y;if(y!=null)requestAnimationFrame(()=>requestAnimationFrame(()=>scrollTo({top:y,behavior:'instant'})))});
```
Before: after a tab, then a link, Back went to the top of the tab, on all six pages. It is the browser itself that does it, not only `common.js`.

## 2b. common.js, last line of `lands`
Before:
```
addEventListener('hashchange',go);go()};
```
After:
```
addEventListener('hashchange',()=>{if(history.state?.y==null)go()});go()};
```

## Tests
- `node s371/round/theme_touch.js /ABS/page.html 390,1280` touches each name, the middle and the right end of every row in every row picture; prints name touched > name answered, and 1 at the end if one is wrong (`all`: the right ones too).
- `node s371/round/theme_back.js /ABS/page.html` second tab, 500 px on, a link, Back.

Tried on copies of the pages (`work/fin_indices/tmp/others/`; the pages themselves were not touched), 390 px:

| Page | Touches on rows wrong: before → after | Back: before → after |
|---|---|---|
| Indices | 61 of 234 → 0 of 234 (and 0 of 261 at 1280) | lost → right |
| Sectors | `c-one` 27 of 54 → 0; the other row pictures 0 → 0 | lost → right |
| Market | 0 → 0 of 180 | lost → right |
| Portfolio | 0 → 0 of 273 | lost → right |
| Actions | names 0 → 0; `c-room` has two names at one height, there the side still decides | lost → right |
| Stock | no wrong row before or after | lost → right |

Back was tried at 390 and 1280. Not a row picture, so not changed by this: the map on Sectors (`c-map`). There a touch on 9 of 17 names answers for a neighbour in my test, before and after, though `sectors_repaired.md` calls it mended; worth a look.
