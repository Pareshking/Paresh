// node header.js FILE... : does the header take the page's colour again after a jump from the dark part to the top, and in every other jump
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const f of process.argv.slice(2)){let bad=0,n=0;for(const rm of ['reduce','no-preference']){const p=await(await b.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:rm})).newPage();await p.goto('file://'+f+'?day=today&strip=0');await p.waitForTimeout(600);
const at=async(y,want)=>{await p.evaluate(y=>scrollTo({top:y,behavior:'instant'}),y);await p.waitForTimeout(350);const got=await p.evaluate(()=>document.querySelector('.bar').dataset.on);n++;if(got!==want){bad++;console.log(rm,'at',y,'got',got,'want',want)}};
const tops=await p.evaluate(()=>[...document.querySelectorAll('.zone,.foot')].map(e=>[e.getBoundingClientRect().top+scrollY,e.matches('.deep')?'deep':['z1','z2','z3'].find(z=>e.classList.contains(z))||'z1',e.offsetHeight]).filter(x=>x[2]>900));
for(const a of tops)for(const c of tops){await at(a[0]+400,a[1]);await at(c[0]+400,c[1])}
for(const a of tops){await at(a[0]+400,a[1]);await at(0,'z1')}}
console.log(f.split('/').slice(-2).join('/'),'jumps',n,'wrong',bad)}await b.close()})();
