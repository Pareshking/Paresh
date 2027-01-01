const L=require('./lib.js'),fs=require('fs');(async()=>{for(const p of ['market','indices','sectors']){const {b,g,f}=await L.open('/'+p);fs.writeFileSync(__dirname+'/'+p+'.html',await f.content());
console.log(p,f.url().slice(0,120),g.errs);
console.log(JSON.stringify(await f.evaluate(()=>[...document.scripts].map(s=>[s.type,s.id,s.src,s.textContent.length,s.textContent.slice(0,160)]))).slice(0,1500));
console.log(await f.evaluate(()=>[document.querySelectorAll('button').length,document.querySelectorAll('details').length,document.querySelectorAll('a[href]').length,document.querySelectorAll('input,select').length]));await b.close()}})()
