await frame.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true)); await page.waitForTimeout(700);
const r=await frame.evaluate(()=>{const W=document.documentElement.clientWidth,o=[];o.push('W '+W+' sw '+document.documentElement.scrollWidth+' body '+document.body.scrollWidth);
const vis=e=>{const s=getComputedStyle(e);return s.visibility!=='hidden'&&s.display!=='none'&&+s.opacity>.05};
const inScroll=e=>{for(let p=e.parentElement;p;p=p.parentElement){const s=getComputedStyle(p);if(/auto|scroll/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+1)return p}return null};
const sc=new Set();let n=0;
document.querySelectorAll('body *').forEach(e=>{const b=e.getBoundingClientRect();if(!b.width||!b.height||!vis(e))return;const t=(e.innerText||e.textContent||'').trim();
 if([...e.childNodes].some(c=>c.nodeType===3&&c.textContent.trim())){ if((b.right>W+1||b.left<-1)){const p=inScroll(e);if(p){sc.add(p)}else if(n++<25)o.push('OUT '+e.tagName+' '+(b.left|0)+'-'+(b.right|0)+' '+t.slice(0,60))}
  const s=getComputedStyle(e);if(/hidden|clip/.test(s.overflowX)&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>2)o.push('CUT '+e.tagName+'.'+e.className+' '+e.clientWidth+'/'+e.scrollWidth+' '+t.slice(0,60));
  const f=parseFloat(s.fontSize);if(f<10.5&&!e.ownerSVGElement)o.push('SMALL '+f+' '+t.slice(0,40));}
});
sc.forEach(p=>o.push('SCROLLER '+p.tagName+'.'+p.className+' '+p.clientWidth+'/'+p.scrollWidth+' tab '+p.tabIndex+' '+p.innerText.slice(0,50).replace(/\n/g,' ')));
// svg text overlaps
let k=0;document.querySelectorAll('svg').forEach(s=>{const q=[...s.querySelectorAll('text')].filter(t=>vis(t)&&t.textContent.trim()).map(t=>[t.textContent.trim(),t.getBoundingClientRect()]).filter(x=>x[1].width);for(let i=0;i<q.length;i++){const a=q[i][1];if(a.right>W+1||a.left<-1)o.push('SVGOUT '+q[i][0]);const sb=s.getBoundingClientRect();if(getComputedStyle(s).overflow==='hidden'&&(a.right>sb.right+2||a.left<sb.left-2||a.bottom>sb.bottom+2||a.top<sb.top-2))o.push('SVGCUT '+q[i][0]+' | '+(s.getAttribute('aria-label')||'').slice(0,40));for(let j=i+1;j<q.length;j++){const b=q[j][1];const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>2&&h>4&&k++<40)o.push('OVER "'+q[i][0]+'" x "'+q[j][0]+'" '+w.toFixed(0)+'x'+h.toFixed(0)+' | '+(s.getAttribute('aria-label')||'').slice(0,40))}}});
return o});
log([...new Set(r)].join('\n'));
