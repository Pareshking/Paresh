// the theme's build against the approved page with its new wording: full pages, pixel by pixel
const {chromium}=require('playwright'),crypto=require('crypto');(async()=>{const b=await chromium.launch(),W='/tmp/claude-0/s/737984279691/scratchpad/studio/work/';let n=0,bad=0;
for(const w of [320,390,768,1440])for(const s of ['light','dark'])for(const q of ['?day=today&list=total_market&strip=0','?day=buying&list=nifty_1000&strip=0','?day=today&list=smaller_companies&strip=0']){const h=[];
 for(const f of ['designer_d','theme']){const c=await b.newContext({viewport:{width:w,height:900},colorScheme:s,reducedMotion:'reduce'}),p=await c.newPage();await p.goto('file://'+W+f+'/dashboard.html'+q);await p.waitForTimeout(500);h.push(crypto.createHash('sha256').update(await p.screenshot({fullPage:true})).digest('hex'));await c.close()}
 n++;if(h[0]!==h[1]){bad++;console.log('differs',w,s,q)}}
console.log('pairs',n,'different',bad);await b.close()})();
