// own contexts: night at 1440 and 390, contrast of every visible text; 1024 day too
const {chromium}=require('playwright');const B='http://127.0.0.1:8623',P='/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/';
const scan=()=>{const lum=c=>{const a=c.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*a[0]+.7152*a[1]+.0722*a[2]};
 const cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true});const P=s=>{cv.clearRect(0,0,1,1);cv.fillStyle='#000';cv.fillStyle=s;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;return[d[0],d[1],d[2],d[3]/255]};
 const out={};let n=0;const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
 while(w.nextNode()){const t=w.currentNode.nodeValue.trim();if(!t)continue;const e=w.currentNode.parentElement,r=e.getBoundingClientRect();if(!r.width||!r.height)continue;const cs=getComputedStyle(e);if(cs.visibility==='hidden'||+cs.opacity<.1)continue;
  if(/^(SCRIPT|STYLE|TITLE|OPTION)$/.test(e.tagName))continue;
  let bg=[0,0,0,0],x=e,st=[];while(x){const c=P(getComputedStyle(x).backgroundColor);if(c[3]>0){st.push(c);if(c[3]>=.99)break}x=x.parentElement}
  if(!st.length||st[st.length-1][3]<.99)st.push(matchMedia('(prefers-color-scheme:dark)').matches?[16,20,22,1]:[255,255,255,1]);
  let b=st.pop().slice(0,3);while(st.length){const c=st.pop();b=b.map((v,i)=>v*(1-c[3])+c[i]*c[3])}
  const svg=e.namespaceURI.includes('svg');let fg=P(svg?cs.fill:cs.color);let f=[0,1,2].map(i=>fg[i]*fg[3]+b[i]*(1-fg[3]));const a=lum(f),d=lum(b),k=(Math.max(a,d)+.05)/(Math.min(a,d)+.05);n++;
  const big=parseFloat(cs.fontSize)>=24||(parseFloat(cs.fontSize)>=18.6&&+cs.fontWeight>=700);if(k<(big?3:4.5)){const key=(e.className?.baseVal??e.className??'').toString().slice(0,30)+'|'+e.tagName+'|'+k.toFixed(2)+'|'+f.map(Math.round)+' on '+b.map(Math.round);(out[key]??=[0,t.slice(0,50)])[0]++}}
 return {n,out,body:getComputedStyle(document.body).backgroundColor,sw:document.documentElement.scrollWidth,iw:innerWidth}};
(async()=>{const b=await chromium.launch();for(const w of [1440,390]){const c=await b.newContext({viewport:{width:w,height:w<600?844:900},colorScheme:'dark',isMobile:w<600,hasTouch:w<600});
 for(const a of ['/screener','/watchlist?w=HDFCBANK','/guide','/data']){const g=await c.newPage();await g.goto(B+a,{waitUntil:'domcontentloaded'});let f=null;for(let i=0;i<80&&!f;i++){await g.waitForTimeout(250);for(const x of g.frames()){try{if(await x.evaluate(()=>!!document.querySelector('#root,main')&&document.body.innerText.length>1000))f=x}catch{}}}
  await g.waitForTimeout(1200);if(!f){console.log(w,a,'NOT DRAWN');f=g.mainFrame()}
  if(a==='/screener'){try{await f.click('tr.r td:nth-child(3)');await g.waitForTimeout(700)}catch(e){console.log('row',String(e).slice(0,80))}}
  await g.screenshot({path:P+`n_${w}_${a.slice(1,5)}.png`});
  await f.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await g.waitForTimeout(700);
  const r=await f.evaluate(scan);console.log(w,a,'texts',r.n,'bg',r.body,r.sw+'/'+r.iw);for(const [k,v] of Object.entries(r.out).slice(0,14))console.log('   ',k,v.join(' x '));
  const H=await f.evaluate(()=>document.documentElement.scrollHeight);await f.evaluate(y=>scrollTo(0,y),Math.round(H*.4));await g.waitForTimeout(500);await g.screenshot({path:P+`n_${w}_${a.slice(1,5)}b.png`});await g.close()}await c.close()}await b.close()})();
