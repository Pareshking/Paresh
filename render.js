// node render.js page figures.json [list=tm|n1000|small] [width] [patch.js]  : draws a page as frame.js does, in Chromium with no network; prints faults and the page's words
const {chromium}=require('playwright'),fs=require('fs');
const R=(process.env.ST||'static/newlook')+'/',[,,page,file,list='tm',W='1280',patch,out]=process.argv;
(async()=>{
 const b=await chromium.launch({args:['--no-sandbox'],proxy:{server:'http://127.0.0.1:9'}}),p=await b.newPage({viewport:{width:+W,height:900}});
 await p.route('**/*',r=>r.request().url().startsWith('http://page.test/')?r.fulfill({contentType:'text/html',body:`<!doctype html><html><head><style>${fs.readFileSync(R+'theme.css')}${fs.readFileSync(R+'pages/'+page+'/page.css')}</style></head><body><div id="root">${fs.readFileSync(R+'pages/'+page+'/page.html')}</div></body></html>`}):r.abort());
 const errs=[];p.on('pageerror',e=>errs.push('pageerror '+e.stack.slice(0,300)));
 await p.goto('http://page.test/'+page+'?list='+({tm:'total',n1000:'nifty1000',small:'small'})[list]);
 let D=JSON.parse(fs.readFileSync(file,'utf8'));if(patch&&patch!=='-')D=new Function('D','list',fs.readFileSync(patch,'utf8')+';return D')(D,list);
 /* WITH: the tables several pages share, as frame.js takes them; MADE=<static folder that holds made/> */ for(const[k,v]of Object.entries(D._with||{}))if(typeof v==='string'&&process.env.MADE){const b=fs.readFileSync(process.env.MADE+'/'+v.replace(/^app\/static\//,''));let x;try{x=require('zlib').gunzipSync(b)}catch{try{x=require('zlib').inflateRawSync(b)}catch{x=b}}D[k]=JSON.parse(x.toString('utf8'))}
 const r=await p.evaluate(async({D,t,js,now})=>{const bad=[];D._take??=()=>null;D._rows??={};
   if(now){const T=Date.parse(now),R0=performance.now(),Od=Date;globalThis.Date=class extends Od{constructor(...a){a.length?super(...a):super(T+performance.now()-R0)}static now(){return T+performance.now()-R0}}}
   try{const q=new Function('FIGURES','FAULT',`${t}\nQUEUE.guard(()=>{\n${js}\n},FAULT);return QUEUE`)(D,e=>bad.push('FAULT '+(e?.stack||e).toString().slice(0,500)));
     await new Promise(r=>setTimeout(r,500));q.all();await new Promise(r=>setTimeout(r,400))}catch(e){bad.push('THROWN '+e.stack.slice(0,500))}
   return bad},{D,t:fs.readFileSync(R+'theme.js','utf8'),js:fs.readFileSync(R+'pages/'+page+'/page.js','utf8'),now:process.env.NOW||''});
 console.log('faults:',JSON.stringify([...new Set([...r,...errs])],null,1));
 const text=await p.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true);return document.querySelector('#root').innerText});
 if(out){fs.writeFileSync(out+'.txt',text);if(process.env.SHOT)await p.screenshot({path:out+'.png',fullPage:true})}
 if(process.env.Q)console.log('Q:',JSON.stringify(await p.evaluate(new Function('return ('+process.env.Q+')'))));
 if(process.env.EL)await (await p.$(process.env.EL)).screenshot({path:out+'-el.png'});
 await b.close()})();
