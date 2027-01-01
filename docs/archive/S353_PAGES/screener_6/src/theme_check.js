// Keeps every page to the theme. node theme_check.js            the Dashboard: page.css, body.html and its scripts
//                                node theme_check.js <name>     another page: <name>.css, <name>.body.html, <name>.js
//                                node theme_check.js --self     tries the check itself on sixteen wrong lines and seven right ones
// It fails when a page holds a colour value, a size of type outside the scale, a name the theme does not have, or a class that redefines a shared part.
const fs=require('fs'),path=require('path');
const at=f=>path.join(__dirname,f),THEME=fs.readFileSync(at('theme.css'),'utf8');
const bare=s=>s.replace(/\/\*[\s\S]*?\*\//g,m=>m.replace(/[^\n]/g,' '));
/* ---------- css as [selector or @rule, declarations, line] ---------- */
function rules(css){
  const s=bare(css),out=[];let line=1,buf='',start=1;const stack=[];
  for(const ch of s){if(ch==='\n')line++;
    if(ch==='{'){stack.push([buf.trim(),start]);buf='';start=line}
    else if(ch==='}'){const [sel,l]=stack.pop();if(!sel.startsWith('@')||/^@font-face/.test(sel))out.push([sel,buf,l,stack.map(q=>q[0]).join(' ')]);buf='';start=line}
    else{if(!buf.trim())start=line;buf+=ch}}
  return out;
}
const declarations=b=>b.split(/;(?![^(]*\))/).map(d=>{const i=d.indexOf(':');return i<0?null:[d.slice(0,i).trim(),d.slice(i+1).trim()]}).filter(Boolean);
const split=sel=>{const a=[];let d=0,b='';for(const c of sel){if(c==='('||c==='[')d++;if(c===')'||c===']')d--;if(c===','&&!d){a.push(b.trim());b=''}else b+=c}a.push(b.trim());return a};
const classes=sel=>[...sel.replace(/\[[^\]]*\]/g,'').matchAll(/[.#]([A-Za-z_][\w-]*)/g)].map(m=>m[1]);
/* ---------- what the theme holds ---------- */
const TR=rules(THEME),NAMES=new Set(),SHARED=new Set(),SCRIPTSET=new Set(['w0','w1','w2','navh','gauge']);
TR.forEach(([sel,body])=>{declarations(body).forEach(([p])=>p.startsWith('--')&&NAMES.add(p.slice(2)));split(sel).forEach(q=>classes(q).forEach(c=>SHARED.add(c)))});
const px=v=>{const m=/^([\d.]+)(px|rem)$/.exec(v);return m?+m[1]*(m[2]==='rem'?16:1):null},chart={step:new Set(),between:new Set()};
TR.forEach(([,body])=>declarations(body).forEach(([p,v])=>{if(/^--picx?-/.test(p))chart[p.startsWith('--picx')?'between':'step'].add(px(v))}));
/* the first page keeps the sizes between two steps, because no pixel of it may change; no other page may use one */
const OLD=new Set(['dashboard']);
/* shared parts whose place, not look, a page sets; a page's own name must stand in the selector */
const LOOK=/^(color|background(-color|-image)?|border(-[a-z]+)*-color|font-family|fill|stroke)$/;
const COLOURS='aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen'.split(' ');
const NAMED=new RegExp('(?<![\\w-])('+COLOURS.join('|')+')(?![\\w-])','i'),FUNC=/(?<![\w-])(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(/i,HEX=/(?<![\w&])#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![\w-])/i;
const colourIn=v=>{const m=HEX.exec(v)||FUNC.exec(v)||NAMED.exec(v.replace(/var\([^)]*\)/g,'').replace(/url\([^)]*\)/g,'').replace(/"[^"]*"|'[^']*'/g,''));return m&&m[0]};
/* ---------- the checks ---------- */
function sizeOf(v,page){
  if(v==='inherit')return'';const m=/^var\(--(fx?|picx?)-([\w]+)\)$/.exec(v);
  if(!m)return'not a name of the scale';if(!NAMES.has(m[1]+'-'+m[2]))return'no such size in the theme';
  return m[1].endsWith('x')&&!OLD.has(page)?'a size between two steps: only the first page keeps those':'';
}
function css(txt,file,page,say){
  let placed=0;
  for(const [sel,body,line] of rules(txt)){
    const D=declarations(body),where=`${file}:${line}`;
    for(const [p,v] of D){
      const c=colourIn(v);if(c)say(where,'colour value',`${p}:${v.slice(0,60)}`);
      if(p==='font-size'){const e=sizeOf(v,page);if(e)say(where,'size of type',`${v}: ${e}`)}
      if(p==='font'&&v!=='inherit')say(where,'size of type','font: in one line hides the size; write font-size with a name of the scale');
    }
    if(/^(from|to|[\d.]+%)$/.test(sel)||/^@/.test(sel))continue;
    for(const q of split(sel)){const own=classes(q).filter(c=>!SHARED.has(c)),last=q.split(/[\s>+~]+/).pop();
      if(!own.length){say(where,'redefines a shared part',q);continue}
      if(classes(last).length&&classes(last).every(c=>SHARED.has(c))){placed++;const bad=D.filter(([p])=>LOOK.test(p)&&page!=='dashboard');if(bad.length)say(where,'changes the look of a shared part',`${q} { ${bad.map(d=>d.join(':')).join(';')} }`)}}
  }
  return placed;
}
/* an expression inside `font-size:${...}px`: every number it can come to must be in the scale of the pictures */
function numbers(expr,js,seen=new Set()){
  const strip=expr.replace(/'[^']*'|"[^"]*"/g,'');let n=[],e=strip;
  const q=/^([\s\S]*?)\?([\s\S]*):([\s\S]*)$/.exec(e);if(q)return[...numbers(q[2],js,seen),...numbers(q[3],js,seen)];
  if(/^\s*[\d.]+\s*$/.test(e))return[+e];
  const id=/^\s*([A-Za-z_$][\w$]*)(\.toFixed\(\d\))?\s*$/.exec(e);
  if(id&&!seen.has(id[1])){seen.add(id[1]);const d=[...js.matchAll(new RegExp('(?<![\\w$.])'+id[1].replace('$','\\$')+'\\s*=\\s*(?!=)([^,;]+(?:\\([^)]*\\))?)','g'))].map(m=>m[1]).filter(x=>!x.startsWith('`'));if(d.length)return d.flatMap(x=>numbers(x.replace(/^[^|]*\|\|/,''),js,seen))}
  return[NaN];
}
function script(txt,file,page,say){
  const free=new Set([...txt.matchAll(/theme_check: (\w+) /g)].map(m=>m[1]));
  bare(txt).split('\n').forEach((l,i)=>{const where=`${file}:${i+1}`,code=l.replace(/(^|[^:'"`\\])\/\/.*$/,'$1');
    for(const m of code.matchAll(new RegExp(HEX.source,'gi')))if(/\d/.test(m[0])||/(fill|stroke|color|background)["'\s]*[:=]["'\s]*$/i.test(code.slice(0,m.index)))say(where,'colour value',m[0]);
    for(const m of code.matchAll(/(?<![\w-])(rgba?|hsla?|hwb|oklab|oklch)\(\s*[\d.$]/gi))say(where,'colour value',code.slice(m.index,m.index+24));
    for(const m of code.matchAll(new RegExp('(?:fill|stroke|color|background(?:Color|-color)?)\\s*[:=]\\s*["\'`]?('+COLOURS.join('|')+')(?![\\w-])','gi')))say(where,'colour value',m[0]);
    for(const m of code.matchAll(/font-size:\s*(?:\$\{((?:[^{}]|\{[^{}]*\})*)\}|([\d.]+))(px|rem|em|%)?/g)){
      const N=m[1]!=null?(free.has(m[1].trim().replace(/\.toFixed\(\d\)/,''))?[]:numbers(m[1],txt).filter(()=>1)):[+m[2]],left=N.filter(n=>!(m[3]==='px'&&(chart.step.has(n)||OLD.has(page)&&chart.between.has(n))));
      if(left.length&&!(free.size&&m[1]&&[...free].some(f=>new RegExp('\\b'+f+'\\b').test(m[1]))&&left.every(n=>Number.isNaN(n))))say(where,'size of type',`${m[0].slice(0,60)} comes to ${left.map(n=>Number.isNaN(n)?'something this check cannot read':n+(m[3]||'')).join(', ')}`)}
    for(const m of code.matchAll(/\.font(?:Size)?\s*=(?!=)|fontSize\s*:/g))say(where,'size of type',m[0]+' set by script');
  });
}
function markup(txt,file,page,say){
  const t=txt.replace(/<!--[\s\S]*?-->/g,m=>m.replace(/[^\n]/g,' ')).replace(/<script[^>]*type="application\/json"[\s\S]*?<\/script>/g,'');
  const line=i=>t.slice(0,i).split('\n').length;
  for(const m of t.matchAll(/\s(style|fill|stroke|content|color|bgcolor|stop-color)="([^"]*)"/g)){const where=`${file}:${line(m.index)}`;
    if(m[1]==='style'){for(const [p,v] of declarations(m[2])){const c=colourIn(v);if(c)say(where,'colour value',`${p}:${v}`);if(p==='font-size'||p==='font'){const e=p==='font'?'write font-size with a name':sizeOf(v,page);if(e)say(where,'size of type',`${p}:${v}: ${e}`)}}}
    else if(m[1]==='content'?HEX.test(m[2]):colourIn(m[2]))say(where,'colour value',m[0].trim())}
  for(const m of t.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g))if(m[1].trim()!=='/*CSS*/')say(`${file}:${line(m.index)}`,'style in the markup','put it in the page\u2019s css file');
}
/* a name that nobody defines paints nothing: caught here, not on the page */
function unknown(files,say){
  const own=new Set(SCRIPTSET);files.forEach(([,t])=>{for(const m of t.matchAll(/--([\w-]+)\s*:/g))own.add(m[1])});
  files.forEach(([f,t])=>bare(t).split('\n').forEach((l,i)=>{for(const m of l.matchAll(/var\(--([\w-]+)/g)){if(!NAMES.has(m[1])&&!own.has(m[1]))say(`${f}:${i+1}`,'no such name','--'+m[1]);else if(/^(day|night)-/.test(m[1]))say(`${f}:${i+1}`,'a value\u2019s own name','--'+m[1]+': use the name without day or night')}}));
}
function check(page,files){
  const bad=[],say=(w,k,t)=>bad.push(`${w}  ${k}: ${t}`);let placed=0;
  files.forEach(([f,t])=>f.endsWith('.css')?placed+=css(t,f,page,say):f.endsWith('.js')?script(t,f,page,say):markup(t,f,page,say));unknown(files,say);
  return{bad,placed};
}
if(process.argv[2]==='--self'){
  const T=[['a.css','.mybox{color:#123456}',1],['a.css','.mybox{background:rgb(1 2 3/.5)}',1],['a.css','.mybox{border:1px solid orange}',1],['a.css','.mybox{font-size:13px}',1],['a.css','.mybox{font-size:var(--fx-180)}',1],['a.css','.mybox{font:600 1rem Anek}',1],['a.css','.btn{padding:2rem}',1],['a.css','.zone .btn{padding:0}',1],['a.css','h3{margin:0}',1],['a.css','.mybox .btn{background:var(--fill)}',1],['a.css','.mybox{color:var(--inkk)}',1],['a.css','.mybox{color:var(--day-ink)}',1],
    ['a.js','s+=`<path style="stroke:#3FA3C8"/>`',1],['a.js','s+=T(1,2,"x","n","start",`style="font-size:${sm?13:15}px"`)',1],['a.body.html','<p style="color:red">x</p>',1],['a.body.html','<meta name="theme-color" content="#FBFDFC">',1],
    ['a.css','.mybox{color:var(--ink2);font-size:var(--f-small);background:color-mix(in srgb,var(--mkt) 20%,var(--bg))}',0],['a.css','#dates{margin:0}.mybox .btn{margin-block-start:var(--s4)}',0],['a.css','.mybox{border-color:transparent;color:currentColor}',0],['a.js','$("#c-add");$("#fade");s+=`<path style="stroke:var(--mkt)"/>`',0],['a.js','const F=sm?14:16;s+=`<text style="font-size:${F}px">orange: the list, in red ink</text>`',0],['a.body.html','<p>Orange &#8377;38 <a href="#b2">x</a></p><meta name="theme-color" content="%%day-z1%%">',0],['a.js','/* #123456 in a note */',0]];
  let miss=0;T.forEach(([f,t,w])=>{const n=check('a',[[f,t]]).bad;if(!!n.length!==!!w){miss++;console.log(w?'MISSED':'WRONGLY CAUGHT',t,n.join(' | '))}});console.log('tried',T.length,'wrong',miss);process.exit(miss?1:0);
}
const page=process.argv[2]||'dashboard',names=page==='dashboard'?['page.css','body.html','base.js','today.js','list.js','market.js','deep.js','wire.js']:[page+'.css',page+'.body.html',page+'.js'].filter(f=>fs.existsSync(at(f)));
const {bad,placed}=check(page,names.map(f=>[f,fs.readFileSync(at(f),'utf8')]));
bad.forEach(b=>console.log(b));
console.log(`${page}: ${names.length} files, ${bad.length} faults; ${placed} rules place a shared part inside a part of the page's own (allowed); the theme has ${SHARED.size} shared classes and ${NAMES.size} names`);
process.exit(bad.length?1:0);
