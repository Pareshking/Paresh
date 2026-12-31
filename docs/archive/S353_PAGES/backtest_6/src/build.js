// node build.js : theme + backtest.css + backtest.body.html + data.json + say.js + pics.js + tool.js + wake.js -> ../backtest.html, one file without network
const fs=require('fs'),path=require('path'),P=require('./one_page.js'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
fs.writeFileSync(at('backtest.js'),['say.js','pics.js','tool.js','wake.js'].map(txt).join('\n'));
const html=P.named(txt('backtest.body.html')).replace('/*CSS*/',()=>P.theme()+'\n'+txt('backtest.css')).replace('/*JS*/',()=>P.script(['const DATA='+txt('data.json').replace(/<\//g,'<\\/')+';',txt('backtest.js')]));
fs.writeFileSync(at('../backtest.html'),require('./links.js').real(html));console.log((Buffer.byteLength(html)/1024).toFixed(0)+' KB');
