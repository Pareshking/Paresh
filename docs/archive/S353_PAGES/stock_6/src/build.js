// node build.js : theme + stock.css + stock.body.html + data.json + stock.js -> ../stock.html, one file without network
const fs=require('fs'),path=require('path'),P=require('./one_page.js'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
const html=P.named(txt('stock.body.html')).replace('/*CSS*/',()=>P.theme()+'\n'+txt('stock.css')).replace('/*JS*/',()=>P.script(['const DATA='+txt('data.json')+';',txt('words.js'),'const STATES='+txt('states.json')+';',txt('states.js'),txt('stock.js')]));
fs.writeFileSync(at('../stock.html'),html);console.log('stock.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
