const L=require('./lib.js');(async()=>{const o=await L.open('/sectors');const {g}=o;let f=o.f;
const st=()=>f.evaluate(()=>[...document.querySelectorAll('input[type=radio]:checked')].map(i=>(i.closest('label')||{}).innerText?.trim().slice(0,30)).join(', ')+' | y='+Math.round(window.scrollY)+' | '+(document.querySelector('h1')||{}).innerText);
const all=await f.evaluate(()=>[...document.querySelectorAll('a[href^="#i-"]')].map(a=>a.getAttribute('href')+':'+a.innerText.trim().slice(0,30)));console.log('i-links',all.length,all.slice(0,4));
if(all.length){await f.evaluate(()=>document.querySelector('a[href^="#i-"]').click());await g.waitForTimeout(1200);console.log('pressed',await st(),await g.evaluate(()=>location.href),await f.evaluate(h=>{const e=document.getElementById(h);return e?[Math.round(e.getBoundingClientRect().top),e.innerText.slice(0,80)]:'no target'},all[0].split(':')[0].slice(1)))}
const J=JSON.parse(require('fs').readFileSync(__dirname+'/links.json'));const H=new Set();for(const p in J){for(const l of (J[p].links||J[p])){const h=typeof l==='string'?l:(l.href||l[0]||l[1]);if(h&&/\?/.test(h)&&!/stock\?stock/.test(h))H.add(h)}}
const list=[...H];console.log('query links',list.length,list.slice(0,40).join('  '));
const pick=list.filter((h,i)=>/screener/.test(h)).slice(0,14);
for(const h of pick){f=await o.go('/'+h.replace(/^\.?\//,''));console.log(h,'=>',await f.evaluate(()=>{const t=document.body.innerText;const m=t.match(/\n(\d[\d,]* (?:of [\d,]+ )?shares?[^\n]{0,60})/);const on=[...document.querySelectorAll('[aria-pressed=true]')].map(b=>b.innerText.replace(/\s+/g,' ').slice(0,30)).slice(0,5).join(',');return [(document.querySelector('h1')||{}).innerText,m&&m[1],on].join(' | ')}))}
await o.b.close()})();
