// node build.js [watchlist|data|guide ...] : one file without network for each page: theme.css, family.css, <page>.css, <page>.body.html, data_<page>.json, theme.js, family.js, <page>.js
// node build.js guide --data=/other.json --out=/x.html : the same page on other figures (the proof that words follow the data)
const fs=require('fs'),path=require('path'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8'),b64=f=>fs.readFileSync(at(f)).toString('base64');
const opt=Object.fromEntries(process.argv.slice(2).filter(a=>a.startsWith('--')).map(a=>a.slice(2).split('='))),want=process.argv.slice(2).filter(a=>!a.startsWith('--'));
const PG={watchlist:['Watchlist','What have my shares done, and is it unusual?',[['first','Shares'],['due','Due'],['mine','My list']]],
 data:['Data','Can I trust the prices today?',[['first','Check'],['lately','Changes'],['known','Faults'],['age','Age']]],
 guide:['Guide','What does this word mean, how does it work?',[['first','Ask'],['made','A place'],['more','More'],['words','Words']]]};
const HREF={Dashboard:'../../theme/dashboard.html',Actions:'../../actions_page/actions.html',Screener:'../../screener_page/screener.html',Portfolio:'../../portfolio_page/portfolio.html',Market:'../../market_page_2/market.html',Indices:'../../indices_page/indices.html',Sectors:'../../sectors_page/sectors.html',Watchlist:'../watchlist/watchlist.html',Backtest:'../../backtest_page/backtest.html',Data:'../data/data.html',Guide:'../guide/guide.html'};
const theme=txt('theme.css').replace('%%ANEK%%',()=>b64('anek.woff2')).replace('%%ANEKRS%%',()=>b64('anek-rs.woff2')),named=h=>h.replace(/%%((?:day|night)-[a-z0-9-]+)%%/g,(m,n)=>new RegExp('--'+n+':([^;]+);').exec(theme)[1]);
const FIND='<symbol id="i-find" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5 21 21" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></symbol>';
const S0=fs.readFileSync('/home/user/Paresh/docs/archive/S354_THEME/src/sample.body.html','utf8'),signs=/<svg width="0"[\s\S]*?<\/svg>\n/.exec(S0.slice(S0.lastIndexOf('<svg width="0"')))[0].replace('</svg>',()=>FIND+'</svg>'),legal=/<p class="fine legal">[\s\S]*?<\/p>/.exec(S0)[0];
for(const f of want.length?want:Object.keys(PG)){
 const [name,ask,stops]=PG[f],[main,ages,kinds]=txt(f+'.body.html').split(/<!--(?:AGES|KINDS)-->/),css=theme+'\n'+txt('family.css')+'\n'+txt(f+'.css'),own=opt.data?fs.readFileSync(opt.data,'utf8'):txt('data_'+f+'.json');
 const html=named(`<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${name}: ${ask}</title><meta name="description" content="${ask}">
<meta name="theme-color" content="%%day-z1%%" media="(prefers-color-scheme: light)"><meta name="theme-color" content="%%night-z1%%" media="(prefers-color-scheme: dark)">
<style>/*CSS*/</style></head><body class="fam pg-${f}">
<a class="skip" href="#${stops[0][0]}">Skip to the first part</a><p id="say" class="vh" role="status"></p>
<header class="bar" id="bar"><div class="bar-in"><nav class="site" id="site" aria-label="Site"><button class="menu-btn" type="button" popovertarget="menu" aria-controls="menu"><svg class="ic"><use href="#i-menu"/></svg>${name}</button><ul id="menu" class="menu" popover="auto">${Object.keys(HREF).map(p=>`<li><a href="${p===name?'#first':HREF[p]}"${p===name?' aria-current="page"':''}>${p}</a></li>`).join('')}</ul></nav>
<nav class="stops" id="stops" aria-label="Parts of this page">${stops.map(([a,b],i)=>`<a href="#${a}"${i?'':' aria-current="true"'}><b>${b}</b></a>`).join('')}</nav><p class="asof"><a href="#ages"><span class="wide">Prices to the close of </span><span class="slim">Close of </span><b data-t="asof"></b></a></p></div></header>
<main>${main}</main>
<footer class="foot"><div class="wrap"><div class="ftop"><details class="look" id="ages"><summary><b>How old each figure is</b> <span data-t="agesline"></span></summary><div class="more"><h2 class="h3 deskhead">How old each figure is</h2><table class="ages"><tbody>${ages}</tbody></table></div></details>
<details class="look" id="kinds"><summary><b>What the marks mean</b> <span>Blue, orange, ink and yellow.</span></summary><div class="more"><h2 class="h3 deskhead">What the marks mean</h2><ul class="kinds">${kinds}</ul></div></details></div>${legal}</div></footer>
${signs}<noscript><p>This page draws its figures with JavaScript. Please turn it on.</p></noscript><script>/*JS*/</script></body></html>`).replace('/*CSS*/',()=>css).replace('/*JS*/',()=>"(()=>{'use strict';\n"+txt('theme.js')+'\nconst D='+own+',NAMES='+txt('data_names.json')+',HREF='+JSON.stringify(HREF)+';\n'+txt('family.js')+'\n'+txt(f+'.js')+(f==='data'?'\n'+txt('own.js'):'')+'\n})();');
 const out=opt.out||at('../'+f+'/'+f+'.html');fs.writeFileSync(out,html);console.log(out.split('/').pop(),(Buffer.byteLength(html)/1024).toFixed(0)+' KB')}
