const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),g=await (await b.newContext({viewport:{width:1440,height:900}})).newPage();
const fr=async()=>{for(let i=0;i<200;i++){for(const f of g.frames()){try{if(await f.evaluate(()=>document.body.innerText.length>1500))return f}catch{}}await g.waitForTimeout(300)}};
const at=async n=>{await g.waitForTimeout(2500);const f=await fr();console.log(n,g.url().slice(21),await f.evaluate(()=>[document.querySelector('input[name=list]:checked')?.value,localStorage.getItem('list'),location.search,document.querySelector('h1')?.innerText.slice(0,70)]))};
const go=async t=>{let n=0;for(const f of g.frames()){const l=f.locator(`a[href]`,{hasText:new RegExp('^'+t+'$')}).first();if(await l.count()){await l.click();n=1;break}}if(!n)console.log('no link',t)};
await g.goto('http://127.0.0.1:8629/screener');await at('screener');let f=await fr();await g.waitForTimeout(6000);f=await fr();await f.locator('label',{hasText:/^Smaller/}).first().click();await at('chose small');
for(const t of ['Actions','Screener']){await go(t);await at(t)}await b.close()})()
