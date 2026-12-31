// node build.js : one file, ../actions.html, from the theme, actions.css, actions.body.html, actions.js, the entries of approved.json that actions.js asks for with A('id'), data.json (data.py) and live28.js
const fs=require('fs'),path=require('path'),P=require('./one_page.js'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
const by={};JSON.parse(fs.readFileSync(at('approved.json'))).entries.forEach(c=>by[c.id]=c);
const js=txt('actions.js'),F={};for(const m of js.matchAll(/A\('([A-Za-z0-9_]+)'\)/g)){if(!by[m[1]])throw Error('no entry '+m[1]);F[m[1]]={figures:by[m[1]].figures,series:by[m[1]].series}}
delete F.AC2_how_settled.series.nifty_500;
const D=JSON.parse(txt('data.json')),L=require('./live28.js');
/* the exchange's code of a company the two other lists name and the 750 do not hold: from NSE's own list of the companies below the 750. KPL is printed as its code already */
const SYMX={},CODE={};fs.readFileSync('/home/user/Paresh/data/indices/ind_nanocap_list.csv','utf8').split(/\r?\n/).slice(1).forEach(l=>{const c=l.split(',');CODE[c[0]]=c[2]});
/* a company that has left that list since: its code as the page's version of 31 December had it (codes_kept.json) */
for(const [c,s] of Object.entries(JSON.parse(txt('codes_kept.json'))))CODE[c]??=s;
JSON.stringify(F).replace(/"company":"((?:[^"\\\\]|\\\\.)*)"/g,(_,c)=>{c=JSON.parse('"'+c+'"');if(!D.U.some(u=>u[1]===c)&&c!=='KPL'){if(!CODE[c])throw Error('no code for '+c);SYMX[c]=CODE[c]}});
/* the 750 as one text: symbol|name|place|below high|not below both its averages */
const data='const F='+JSON.stringify(F)+',LIVE='+JSON.stringify(L)+',OUTW='+JSON.stringify(D.OUTW)+',WASX='+JSON.stringify(D.WASX)+',WAS3='+JSON.stringify(D.WAS3)+',RANKED='+JSON.stringify(D.RANKED)+',OLD='+JSON.stringify(D.OLD)+',DATES='+JSON.stringify(D.DATES)+',LIMITED='+JSON.stringify(D.LIMITED)+',EXITS='+txt('exits.json')+',WHOLE='+D.WHOLE+',SYMX='+JSON.stringify(SYMX)+',U750='+JSON.stringify(D.U.map(u=>u.join('|')).join('\n'))+'.split("\\n").map(r=>{const q=r.split("|");return{s:q[0],c:q[1],p:+q[2],b:+q[3],a:!!(q[4]&1),h:q[4]>1}});\n';
const html=P.named(txt('actions.body.html')).replace('/*CSS*/',()=>P.theme()+'\n'+txt('actions.css')).replace('/*JS*/',()=>P.script([data+js]));
fs.writeFileSync(at('../actions.html'),html);console.log('actions.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB',Object.keys(F).length,'entries');
