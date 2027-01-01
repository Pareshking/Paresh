// node build.js : a copy of ../backtest_page/backtest.html with "What to expect" put in -> page.html (the source folder is only read)
const fs=require('fs'),path=require('path'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
let h=txt('../backtest_page/backtest.html');
const put=(mark,add,where=0)=>{const i=h.indexOf(mark);if(i<0||h.indexOf(mark,i+1)>=0)throw new Error('mark not found once: '+mark);h=h.slice(0,i+where)+add+h.slice(i+where)};
/* the first </style> closes the page's one sheet */
h=h.replace('</style>',()=>txt('expect.css')+'</style>');
/* inside #top, after the long line: the tab "Result" covers it */
put('</div>\n\n<!-- ============ the rule as a sentence',txt('expect.html'));
/* the ten squares, then the picture: before the parts wake */
put('/* ---------- the parts wake ---------- */',`$$('#expect .exten[data-n]').forEach(e=>{for(let i=0;i<10;i++)e.append(el('i',i<+e.dataset.n?'on':i<+(e.dataset.m||0)?'may':''))});\n`+txt('expect.js')+'\n');
fs.writeFileSync(at('page.html'),h);console.log((Buffer.byteLength(h)/1024).toFixed(0)+' KB');
