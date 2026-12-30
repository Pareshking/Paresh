# Two lines for every page (S371, critic of Indices, must 1 and should 7; 30 December 2026)

`theme.js` was the same file on all six pages (md5 553b8b3b...); the line below stands once in it. `common.js` belongs to Indices and Sectors; a page with its own `lands()` takes the second change there.

## 1. theme.js, line 61 (in `at`, the picture that looks for the nearest mark)

Before:
```
const b=box.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let m=0,d=1e9;g.pts.forEach((p,i)=>{const q=(p[0]-x)**2+(p[1]-y)**2;if(q<d){d=q;m=i}});return m%o.n};
```
After:
```
const b=box.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top,R=[...new Set(g.pts.map(p=>Math.round(p[1])))].sort((a,b)=>a-b),k=R.every((v,i)=>!i||v-R[i-1]>19)?1e-6:1;/* rows under one another: the height says which, sideways only parts the marks of one row */let m=0,d=1e9;g.pts.forEach((p,i)=>{const q=k*(p[0]-x)**2+(p[1]-y)**2;if(q<d){d=q;m=i}});return m%o.n};
```
What it does: `R` are the heights of the marks. When no two rows stand closer than 20 px, the picture is one of rows: sideways distance then counts a millionth, so that the height picks the row and sideways only parts the marks inside one row. A picture of scattered marks (the 104 indices: rows of 11 to 18 px) and every picture over time (the line above it, `!o.near`) answer as before. No page has to say anything.

## 2. common.js, `lands` (line 70 before)

Before:
```
const lands=()=>{const go=()=>{const e=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(!e)return;for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;requestAnimationFrame(()=>e.scrollIntoView({behavior:'instant'}))};addEventListener('hashchange',go);go()};
```
After:
```
const lands=()=>{let by=0;addEventListener('click',e=>{if(e.target.closest?.('a[href^="#"]')){by=1;setTimeout(()=>by=0,500)}},true);const go=()=>{const e=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(!e)return;for(let d=e.closest('details');d;d=d.parentElement.closest('details'))d.open=true;requestAnimationFrame(()=>e.scrollIntoView({behavior:'instant'}))};addEventListener('hashchange',()=>by&&go());go()};
```
What it does: the jump follows a touch on a link only. Back and forward change the address too; there the browser itself puts the reader back.

## Test
`node s371/round/theme_touch.js /ABS/page.html 390,1280` touches each name, the middle and the right end of each row in every row picture and prints name touched > name answered (`all`: the right ones too).
Indices before: 234 touches at 390, 61 wrong. After: RESULT_HERE
