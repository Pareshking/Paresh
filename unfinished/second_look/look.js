// look.js <server> <address> [w=1440] [night=1] [out=NAME] [text=1] [js=FILE] [frames=1]
// Opens a page of the site as a visitor does. text=1 writes NAME.txt (all words, folds opened). out=NAME writes the
// whole page as NAME-1.png, NAME-2.png ... (one screen each). js=FILE: a file whose code runs as async (page, frame, log) => {...}.
const {chromium}=require('playwright'),fs=require('fs');const [,,B,addr,...r]=process.argv,o=Object.fromEntries(r.map(x=>x.split(/=(.*)/s)));
(async()=>{const w=+(o.w||1440),b=await chromium.launch(),c=await b.newContext({viewport:{width:w,height:w<600?844:900},deviceScaleFactor:1,isMobile:w<600,hasTouch:w<600}),g=await c.newPage(),errs=[];
g.on('pageerror',e=>errs.push(String(e).slice(0,200)));g.on('console',m=>{if(m.type()==='error')errs.push('console: '+m.text().slice(0,160))});
if(o.night)await g.addInitScript(()=>{try{localStorage.setItem('theme','dark')}catch{}});
const t=Date.now();await g.goto(B+addr,{waitUntil:'domcontentloaded'});let f=null;
for(let i=0;i<360&&!f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1200)){f=x}}catch{}}}
await g.waitForTimeout(1500);console.log(f?'drawn':'NOT DRAWN',((Date.now()-t)/1000).toFixed(1)+' s',g.url());f=f||g.mainFrame();
if(o.frames)for(const x of g.frames()){try{console.log(x.url().slice(0,90),await x.evaluate(()=>[innerWidth,innerHeight,document.documentElement.scrollHeight,document.documentElement.scrollWidth,document.body.innerText.length]))}catch{}}
if(o.js){const fn=new (Object.getPrototypeOf(async()=>{}).constructor)('page','frame','log',fs.readFileSync(o.js,'utf8'));await fn(g,f,(...a)=>console.log(...a))}
if(o.out&&!o.text||o.out&&o.pics){const H=await f.evaluate(()=>document.documentElement.scrollHeight),h=await f.evaluate(()=>innerHeight),own=H>h+40;let n=0;
 const full=own?H:await g.evaluate(()=>{const s=[...document.querySelectorAll('*')].filter(e=>e.scrollHeight>e.clientHeight+40&&/auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a,b)=>b.scrollHeight-a.scrollHeight)[0]||document.documentElement;s.id=s.id||'scroll-er';window.__s=s;return s.scrollHeight});
 const step=(own?h:await g.evaluate(()=>innerHeight))-80;for(let y=0;y<full&&n<40;y+=step){await (own?f.evaluate(y=>scrollTo(0,y),y):g.evaluate(y=>{__s.scrollTop=y},y));await g.waitForTimeout(350);await g.screenshot({path:`${o.out}-${++n}.png`})}console.log('pictures',n,'height',full)}
if(o.text){await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(600);const x=await f.evaluate(()=>document.body.innerText);fs.writeFileSync(o.out+'.txt',x);console.log('words',x.split(/\s+/).length,'->',o.out+'.txt')}
console.log('errors',errs.length,[...new Set(errs)].slice(0,6));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
