// Spoils one figure at a time in a copy of the page; check.js must notice each one.
const fs=require('fs'),path=require('path'),{execSync}=require('child_process');const src=fs.readFileSync(path.join(__dirname,'../dashboard.html'),'utf8'),out=path.join(__dirname,'tmp/spoilt.html');
const at=/<script id="data" type="application\/json">([\s\S]*?)<\/script>/.exec(src),T=[
 ['December of the list, one tenth up',d=>{d.lists.total_market.use.list_december_pct=3.1}],
 ['one live day',d=>{d.lists.nifty_1000.line[20][1]+=.1}],
 ['one step',d=>{d.lists.total_market.steps[4][1]+=.02}],
 ['one share\u2019s month',d=>{d.lists.smaller_companies.h[7].c+=.1}],
 ['one place',d=>{d.lists.total_market.h[1].p[2]=57}],
 ['one dot hung one row lower',d=>{d.depth[200]+=2.6}],
 ['one dot over the 20% line',d=>{const i=d.depth.findIndex(q=>q>20);d.depth[i]=19.9}],
 ['the band counts alone',d=>{d.dots.rows[3][1]++;d.dots.rows[4][1]--}],
 ['price in profits, rounded again',d=>{d.usual[3][1]=22}],
 ['the replay runs on to December',d=>{d.waits.push(['2026-12',0,null])}],
 ['a stuck share drawn as easy to sell',d=>{d.lists.smaller_companies.h.find(h=>h.s==='RATNAVEER').k=0}],
 ['one week of the fall',d=>{d.deep[100][1]-=.1}],
 ['foreign money',d=>{d.foreign.december_crore=30616}],
 ['the usual middle',d=>{d.usual[0][2]=17}],
 ['the months table alone',d=>{d.lists.total_market.res[1].a=2.6}],
 ['new lows, the old count',d=>{d.usual[2][1]=43}],
 ['the average share, from the wrong day',d=>{d.lists.total_market.ways.average_share_pct=1}],
 ['the small companies\u2019 index',d=>{d.lists.total_market.sizes.rows[3].i=.4}],
 ['the day before, for one day\u2019s change',d=>{d.lists.smaller_companies.line.at(-2)[1]+=.2}],
 ['the weight of one share',d=>{d.lists.nifty_1000.h[3].w+=.1}]];
let missed=0;for(const [n,f] of T){const d=JSON.parse(at[1]);f(d);fs.writeFileSync(out,src.replace(at[1],()=>JSON.stringify(d).replace(/</g,'\\u003c')));const r=/different (\d+)/.exec(execSync(`FILE=${out} QUIET=1 node ${path.join(__dirname,'check.js')}`,{encoding:'utf8'}))[1];if(+r<1)missed++;console.log(r==='0'?'MISSED':'caught',n,r)}
fs.unlinkSync(out);console.log('missed',missed)
