// node shoot.js : fills ../shots at scale 2. computer_ and phone_: the ordinary evening screen by screen, then the other evenings' first screens, one by night
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),D=path.join(__dirname,'../shots'),U='file://'+path.join(__dirname,'../actions.html');
fs.mkdirSync(D,{recursive:true});fs.readdirSync(D).forEach(f=>/\.png$/.test(f)&&fs.unlinkSync(path.join(D,f)));
(async()=>{const b=await chromium.launch();for(const [who,w,h] of [['computer',1440,900],['phone',390,844]]){let n=0;
 const open=async(q,night,act)=>{const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:2,isMobile:w<600,hasTouch:w<600,colorScheme:night?'dark':'light',reducedMotion:'reduce'}),p=await c.newPage();await p.goto(U+q);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);if(act)await act(p);return[c,p]};
 const shot=async(p,name)=>{await p.waitForTimeout(200);await p.screenshot({path:path.join(D,`${who}_${String(++n).padStart(2,'0')}_${name}.png`)})},to=(p,y)=>p.evaluate(v=>window.scrollTo({top:v,behavior:'instant'}),y),part=(p,s,up=80)=>p.evaluate(([s,u])=>window.scrollTo({top:document.querySelector(s).getBoundingClientRect().top+scrollY-u,behavior:'instant'}),[s,up]);
 let [c,p]=await open('');const H=await p.evaluate(()=>document.documentElement.scrollHeight),step=h-(w<600?130:110);await shot(p,'ordinary');for(let y=step;y<H-60;y+=step){await to(p,y);await shot(p,'ordinary')}
 await to(p,0);await p.evaluate(()=>document.querySelectorAll('#lookup details').forEach(d=>d.open=true));await p.waitForTimeout(200);await part(p,'#lookup',w<600?20:80);await shot(p,'folds_open');await c.close();
 [c,p]=await open('?day=one');await shot(p,'28_december');if(w<600){await part(p,'#c-room',20);await shot(p,'28_december_room')}await c.close();
 [c,p]=await open('?day=check');await shot(p,'check_evening');await part(p,'#file',w<600?120:300);await p.evaluate(()=>document.querySelector('#file').open=true);await shot(p,'check_evening_order_file');await c.close();
 [c,p]=await open('?day=after');await shot(p,'evening_after');await c.close();
 [c,p]=await open('?day=own');await part(p,'#yours',w<600?20:80);await shot(p,'own_shares');await c.close();
 [c,p]=await open('?day=missing');await part(p,'#dates',w<600?300:500);await shot(p,'dates_missing');await c.close();
 [c,p]=await open('?day=nobook');await shot(p,'before_the_first_list');await c.close();[c,p]=await open('?day=ended');await shot(p,'a_record_that_ends');await c.close();
 [c,p]=await open('');await p.fill('#mytext','Acutaas 40\nSG Mart 100\nPearl Global 57\nGreaves Cotton 10\nKotak Mahindra Bank 10\nAllied Blenders 3\nSigma\nRAYMOND 12');await p.click('#go');await p.goto(U+'?day=check');await p.click('#file>summary');await p.click('#filebox input[value=own]');await part(p,'#file',w<600?20:80);await shot(p,'order_file_own_counts');if(w<600){await part(p,'.filed tbody+tbody',60);await shot(p,'order_file_own_counts')}await c.close();
 [c,p]=await open('?day=check',true);await shot(p,'night_check_evening');await c.close();
 [c,p]=await open('?list=n1000');await shot(p,'nifty_1000');await c.close();[c,p]=await open('?list=small');await shot(p,'smaller_companies');await c.close();
 [c,p]=await open('?day=one',true);await shot(p,'night_28_december');await c.close();[c,p]=await open('?day=own',true);await part(p,'#yours',w<600?20:80);await shot(p,'night_own_shares');await c.close();
 console.log(who,n)}await b.close()})();
