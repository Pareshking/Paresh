/* seconds, megabytes and requests of one visit, first (an empty browser) and second (the same browser again).
   node measure.js OUT.json RUNS name=url=pid ... */
const {chromium}=require('/opt/node-tools/node_modules/playwright'),fs=require('fs');
const [,,OUT,RUNS,...T]=process.argv,targets=T.map(t=>{const[n,pid,...u]=t.split('=');return{n,pid,u:u.join('=')}});
const TCK=100,cpu=pid=>{const s=fs.readFileSync(`/proc/${pid}/stat`,'utf8').split(') ')[1].split(' ');return(+s[11]+ +s[12])/TCK},mem=pid=>+fs.readFileSync(`/proc/${pid}/status`,'utf8').match(/VmRSS:\s+(\d+)/)[1]/1024;
const NET={none:null,home:{latency:40,down:20},slow:{latency:150,down:1.6}};
const SET=[['computer','none'],['computer','slow'],['phone','none'],['phone','slow'],['computer','home'],['phone','home'],['phone, slow processor','slow']].filter(s=>!process.env.ONLY||process.env.ONLY.split(',').includes(s.join('/')));
const watch=()=>{const t={};window.__t=t;const see=()=>{const r=document.querySelector('#nl'),old=document.querySelector('[data-testid="stMain"]');
  const shown=e=>e&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible'&&e.innerText.trim().length>2;
  if(!t.words&&(r?shown(r.querySelector('header.bar')):old&&old.innerText.trim().length>20))t.words=performance.now();
  if(!t.say&&shown(r?.querySelector('h1')))t.say=performance.now();
  if(document.getElementById('umiya-startup-metrics')&&!t.run)t.run=performance.now();
  if(!t.words||!t.say||!t.run)requestAnimationFrame(see)};requestAnimationFrame(see)};
(async()=>{const rows=[];const b=await chromium.launch();
for(let k=0;k<+RUNS;k++)for(const[dev,net]of SET)for(const t of(k%2?[...targets].reverse():targets)){
 const phone=dev!=='computer',c=await b.newContext({viewport:phone?{width:390,height:844}:{width:1440,height:900},isMobile:phone,hasTouch:phone,deviceScaleFactor:phone?3:1});await c.addInitScript(watch);
 for(const visit of['first','second']){const p=await c.newPage(),d=await c.newCDPSession(p);let n=0,kept=0,bytes=0,ws=0,bad=0;const cached=new Set(),real=new Map();
  await d.send('Network.enable');d.on('Network.requestWillBeSent',e=>{if(/^https?:/.test(e.request.url))real.set(e.requestId,e.request.url)});d.on('Network.requestServedFromCache',e=>cached.add(e.requestId));
  d.on('Network.responseReceived',e=>{if(e.response.fromDiskCache||e.response.fromPrefetchCache)cached.add(e.requestId);if(e.response.status>=400)bad++});d.on('Network.loadingFinished',e=>{if(real.has(e.requestId)&&!cached.has(e.requestId))bytes+=e.encodedDataLength});
  d.on('Network.webSocketCreated',()=>n++);const len=r=>r.opcode===1?Buffer.byteLength(r.payloadData):r.payloadData.length*3/4;d.on('Network.webSocketFrameReceived',e=>{ws+=len(e.response)});
  const q=NET[net];if(q)await d.send('Network.emulateNetworkConditions',{offline:false,latency:q.latency,downloadThroughput:q.down*125000,uploadThroughput:q.down*62500});
  if(dev.includes('slow processor'))await d.send('Emulation.setCPUThrottlingRate',{rate:4});
  const c0=cpu(t.pid);let err='';try{await p.goto(t.u,{waitUntil:'commit',timeout:120000});
   await p.waitForFunction(o=>o?window.__t?.run&&window.__t?.words:performance.getEntriesByName('newlook-whole').length>0,t.n==='old',{timeout:180000,polling:50});}catch(e){err=String(e).slice(0,150)}
  const m=await p.evaluate(()=>({...window.__t,whole:performance.getEntriesByName('newlook-whole')[0]?.startTime,fcp:performance.getEntriesByName('first-contentful-paint')[0]?.startTime,parts:Object.fromEntries(performance.getEntriesByType('mark').filter(x=>x.name.startsWith('newlook-')).map(x=>[x.name.slice(8),Math.round(x.startTime)]))})).catch(()=>({}));
  await p.waitForTimeout(1500);for(const id of real.keys())if(cached.has(id))kept++;
  rows.push({k,dev,net,t:t.n,visit,words:m.words,say:m.say,whole:t.n==='old'?m.run:m.whole,run:m.run,fcp:m.fcp,parts:m.parts,mb:bytes/1e6,ws:ws/1e6,req:n+real.size-kept,kept,bad,cpu:+(cpu(t.pid)-c0).toFixed(2),rss:Math.round(mem(t.pid)),err});
  await p.close()}
 await c.close();fs.writeFileSync(OUT,JSON.stringify(rows))}
await b.close()})()
