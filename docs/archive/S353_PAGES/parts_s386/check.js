// node check.js [page.html] : what the page shows (words, numbers, bar ends) against docs/archive/S386_ODDS/page_text.md and README.md. Exit 1 on any difference.
const fs=require('fs'),path=require('path'),{chromium}=require('playwright'),D='/home/user/Paresh/docs/archive/S386_ODDS/';
const md=fs.readFileSync(D+'page_text.md','utf8'),rm=fs.readFileSync(D+'README.md','utf8').split('## The first answer')[0],page=path.resolve(process.argv[2]||path.join(__dirname,'page.html'));
const norm=s=>s.replace(/\*\*/g,'').replace(/[’]/g,"'").replace(/\s+/g,' ').trim(),row=(src,name)=>{const l=src.split('\n').find(l=>l.startsWith('|')&&norm(l.split('|')[1])===norm(name));if(!l)throw new Error('no row '+name);return l.split('|').slice(2,6).map(c=>norm(c).replace('about ','').replace(' in 100','').replace('-',' to '))};
const J=row(md,'The rules from January 2027'),NONE=row(md,'If none of the lead is left'),ALL=row(md,'If all of it stays'),old=md.match(/Under "Until December 2026":\*\* (.*?)\. The rules from January are ahead of them in (.*?) of 100/),DEC=old[1].split(', '),BEAT=old[2].split(/, | and /);
let n=0,bad=[];const eq=(what,got,want)=>{n++;if(String(got)!==String(want))bad.push(`${what}: page "${got}", text "${want}"`)};
/* the two papers agree with each other */
eq('README January',row(rm,"January 2027's rules ahead of the Nifty 500"),J);eq('README December',row(rm,"December's rules ahead"),DEC);eq('README January v December',row(rm,"January's ahead of December's"),BEAT);eq('README none',row(rm,'No lead left'),NONE);eq('README all',row(rm,'The whole lead'),ALL);
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:390,height:844}});await p.goto('file://'+page);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const read=()=>p.evaluate(()=>{const s=document.querySelector('#expect'),svg=s.querySelector('#c-expect svg'),r=s.querySelector('.scrub');
  /* the scale, from its own numbers, then each bar and mark read back into chances */
  const ax=v=>+[...svg.querySelectorAll('text')].filter(t=>t.textContent==v).at(-1).getAttribute('x'),x40=ax(40),k=(ax(100)-x40)/60,val=x=>Math.round(40+(x-x40)/k);
  const bars=[...svg.querySelectorAll('rect.exbar')].map(e=>{const a=+e.getAttribute('x'),w=+e.getAttribute('width');return w<9.5?String(Math.round(40+(a+w/2-x40)/k)):val(a)+' to '+val(a+w)});
  const marks=[...svg.querySelectorAll('rect[width="4"]')].map(e=>val(+e.getAttribute('x')+2)),lab=[...svg.querySelectorAll('text.v')].map(e=>e.textContent.replace('about ',''));
  const nums=[...svg.querySelectorAll('text:not([class]),text[class=""]')].filter(t=>t.getAttribute('style')).map(t=>+t.textContent);
  const reads=[];for(let i=0;i<4;i++){r.value=i;r.dispatchEvent(new Event('input',{bubbles:true}));reads.push([...s.querySelectorAll('.rd strong')].map(e=>e.textContent.replace('about ','')))}r.blur();
  const f=s.querySelector('.figs');if(f.getAttribute('aria-expanded')!=='true')f.click();const table=[...s.querySelectorAll('.under tbody tr')].map(t=>[...t.children].slice(1).map(c=>c.textContent.replace('about ','')));f.click();
  const t=q=>[...s.querySelectorAll(q)].map(e=>e.textContent);
  return{bars,marks,lab,nums,reads,table,h:t('h2')[0],under:t('.exhead .say')[0],lines:t('.exl p'),fold:t('#f-expect .more p'),dec:s.querySelector('#exdec').hidden?'':t('#exdec')[0],
    ten:[...s.querySelectorAll('.exten[data-n]')].map(e=>[e.querySelectorAll('i.on').length,e.querySelectorAll('i.may').length+e.querySelectorAll('i.on').length]),exb:[...s.querySelectorAll('.exb')].map(e=>e.style.getPropertyValue('--a')+' to '+e.style.getPropertyValue('--b'))}});
const txt=md.match(/\*\*Heading:\*\* (.*)/)[1],under=md.match(/\*\*Line under it:\*\* (.*)/)[1];
const lines=md.split('\n').filter(l=>/^- \*\*/.test(l)).map(l=>norm(l.slice(2))),fold=norm(md.match(/\*\*Fold, "How we worked it out":\*\* (.*)/)[1]),own=md.match(/no odds, one line: "(.*?)"/)[1];
for(const set of ['jan','old']){if(set==='old'){await p.evaluate(()=>document.querySelector('#whose input[value=old]').click());await p.waitForTimeout(600)}
  const g=await read(),w=set==='jan'?J:DEC;
  eq(set+' heading',norm(g.h),norm(txt)+'.');eq(set+' line under',norm(g.under),norm(under));
  eq(set+' bar ends',g.bars,w);eq(set+' bar words',g.lab,w);
  eq(set+' marks',g.marks,set==='jan'?NONE.flatMap((v,i)=>[v,ALL[i]]):[]);eq(set+' mark numbers',g.nums,set==='jan'?NONE.flatMap((v,i)=>[v,ALL[i]]):[]);
  eq(set+' reading line',JSON.stringify(g.reads),JSON.stringify(w.map((v,i)=>set==='jan'?[v,NONE[i],ALL[i]]:[v,BEAT[i]])));
  eq(set+' table',JSON.stringify(g.table),JSON.stringify(w.map((v,i)=>set==='jan'?[NONE[i],v,ALL[i]]:[v,BEAT[i]])));
  if(set==='old')eq('old: January ahead',(g.dec.match(/in (.*?) of 100/)||[])[1],old[2]);
  g.lines.forEach((l,i)=>eq(set+' line '+(i+1),norm(l),lines[i]));eq(set+' fold',norm(g.fold.slice(0,2).join(' ')),fold);eq(set+' own test line',norm(g.fold[2]),norm(own));
  /* the small marks under the three lines */
  const num=(s,re)=>s.match(re).slice(1).map(Number);
  eq(set+' middle bars',g.exb,num(lines[0],/(\d+) to (\d+)% after tax; the index (\d+) to (\d+)%/).reduce((a,v,i,x)=>i%2?a:[...a,x[i]+' to '+x[i+1]],[]));
  const [lose,beh]=num(lines[1],/(\d+) in 10 lose money; in (\d+) of 10/),[a,c,d,e]=num(lines[2],/in (\d+) to (\d+) of 10 cases; the index in (\d+) to (\d+)/);
  eq(set+' ten squares',JSON.stringify(g.ten),JSON.stringify([[lose,lose],[beh,beh],[a,c],[d,e]]));}
console.log('compared',n,'differences',bad.length);bad.slice(0,12).forEach(x=>console.log(' ',x));await b.close();process.exit(bad.length?1:0)})();
