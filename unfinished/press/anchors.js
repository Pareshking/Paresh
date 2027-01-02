// every link to a part of a page, opened from outside in a fresh browser window, with and without motion: where does the part come to stand under the bar? node anchors.js WIDTH reduce|no-preference PART OF
process.env.SITE=process.env.SITE||'http://127.0.0.1:8664/';const L=require('./lib.js'),fs=require('fs');const W=+process.argv[2],RM=process.argv[3],i=+process.argv[4]||0,n=+process.argv[5]||1,A=JSON.parse(fs.readFileSync('anchors.json')).filter((_,k)=>k%n===i);
(async()=>{const b=await L.chromium.launch();
 for(const[page,hash] of A){const c=await b.newContext({viewport:{width:W,height:W<700?844:900},hasTouch:W<700,isMobile:W<700,reducedMotion:RM}),p=await c.newPage();let r;
  try{await p.goto(process.env.SITE+(page==='dashboard'?'':page)+(page==='stock'?'?stock=ITC':'')+'#'+hash,{timeout:90000});const f=await L.frame(p);
   r=await f.evaluate(h=>{const e=document.getElementById(h);if(!e)return'no such part';const bar=document.querySelector('.bar')?.getBoundingClientRect(),hd=[e,...e.querySelectorAll('h1,h2,h3,h4,summary,p')].find(x=>x.matches('h1,h2,h3,h4,summary,p')&&__P.vis(x))||e,g=hd.getBoundingClientRect();
    return{part:Math.round(e.getBoundingClientRect().top),head:Math.round(g.top),bar:bar?Math.round(bar.bottom):0,end:Math.abs(scrollY+innerHeight-document.documentElement.scrollHeight)<3,y:Math.round(scrollY),h:hd.tagName+' '+hd.innerText.slice(0,40).replace(/\n/g,' ')}},hash)}catch(e){r=String(e).slice(0,100)}
  const bad=typeof r==='string'||!r.end&&(r.head<r.bar-1||r.head>r.bar+150);if(bad||process.env.ALL)console.log(bad?'BAD':'ok ',page+'#'+hash,JSON.stringify(r));await c.close()}
 console.log('tried',A.length,W,RM);await b.close()})();
