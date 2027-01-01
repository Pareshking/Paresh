// node build.js [page] [out] : puts the reader's own test into a copy of the Backtest page -> own_backtest.html. It changes nothing in the page's folder. Style before </style>, script as the last block of the page's own closed function, so it uses the page's words, verdicts and frame()
const fs=require('fs'),path=require('path'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
const src=process.argv[2]||at('../backtest_page/backtest.html');let h=fs.readFileSync(src,'utf8');
['function sheet(','const LINK=','const MW=','const odd=','const CLEAR=','function verdict(','const setName=',',SW={','const tried=','const BASE=','function frame(','const money='].forEach(n=>{if(!h.includes(n))throw Error('the page no longer has '+n)});
const js='{\nconst OWN='+txt('own_test.json').replace(/<\//g,'<\\/')+';\n'+['own_settings.js','own_test.js','own_result.js'].map(txt).join('\n')+'\n}\n';
const i=h.lastIndexOf('\n})();');if(i<0)throw Error('no end of the script');h=h.slice(0,i)+'\n'+js+h.slice(i);
const j=h.indexOf('</style>');h=h.slice(0,j)+'\n'+txt('own_test.css')+h.slice(j);
fs.writeFileSync(process.argv[3]||at('own_backtest.html'),h);const s=h.slice(h.lastIndexOf('<script>')+8,h.lastIndexOf('</script>'));new (require('vm').Script)(s);console.log((Buffer.byteLength(h)/1024).toFixed(0)+' KB, the script reads without a fault');
