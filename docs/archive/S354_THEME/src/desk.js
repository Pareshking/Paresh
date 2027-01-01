// the computer page in slices: node desk.js <outdir> [w=1440] [list] [day] [dark|light] [slice=900]
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const [out,w='1440',l='total_market',d='today',dk='light',sl='900']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const b=await chromium.launch(),c=await b.newContext({viewport:{width:+w,height:900},deviceScaleFactor:1,colorScheme:dk==='dark'?'dark':'light',reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>console.log('PAGEERR',e.stack.slice(0,500)));
await p.goto('file://'+(process.env.FILE||path.join(__dirname,'..','dashboard.html'))+`?day=${d}&list=${l}&strip=0`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.addStyleTag({content:'.bar{position:static!important}'});
const H=await p.evaluate(()=>document.documentElement.scrollHeight);console.log(w,d,l,dk,'height',H);const f=path.join(out,'all.png');await p.screenshot({path:f,fullPage:true});await b.close();
require('child_process').execFileSync('python3',['-c',`
import sys
from PIL import Image
m=Image.open(sys.argv[1]).convert('RGB');s=int(sys.argv[2]);d=sys.argv[3];n=-(-m.height//s)
for i in range(n):m.crop((0,i*s,m.width,min(m.height,i*s+s))).save(f'{d}/{i+1:02d}.png')
print(n)`,f,sl,out],{stdio:'inherit'});fs.unlinkSync(f)})();
