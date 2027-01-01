// node build.js : theme + screener.css + screener.body.html + data.json + screener.js -> ../screener.html, one file without network. node build.js other.json out.html: the same page on other rows
const fs=require('fs'),path=require('path'),P=require('./one_page.js'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
const data=process.argv[2]||at('data.json'),out=process.argv[3]||at('../screener.html');
const html=P.named(txt('screener.body.html')).replace('/*CSS*/',()=>P.theme()+'\n'+txt('screener.css')).replace('/*JS*/',()=>P.script(['const DATA='+fs.readFileSync(data,'utf8').replace(/<\//g,'<\\/')+';',txt('names.js'),txt('screener.js')]));
fs.writeFileSync(out,html);console.log(path.basename(out),(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
