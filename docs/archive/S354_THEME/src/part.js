// one or more parts of the page, any list, day, width: node part.js "<selector>" <width> out.png [dark] [day:list ...]
const {chromium}=require('playwright'),path=require('path');
(async()=>{const [sel,w,out,dk,...v]=process.argv.slice(2),b=await chromium.launch();let i=0;for(const q of v.length?v:['today:total_market','today:nifty_1000','today:smaller_companies']){const [d,l]=q.split(':'),p=await b.newPage({viewport:{width:+w,height:900},reducedMotion:'reduce',colorScheme:dk==='dark'?'dark':'light',deviceScaleFactor:+w<600?1.5:1});await p.goto('file://'+path.join(__dirname,'..','dashboard.html')+`?day=${d}&list=${l}&strip=0`);await p.evaluate(()=>document.fonts.ready);await p.addStyleTag({content:'.bar,.txt,.stops{position:static!important}'});await p.waitForTimeout(200);await (await p.$(sel)).screenshot({path:`tmp/part_${i++}.png`})}await b.close();
require('child_process').execSync(`python3 - <<'P'
from PIL import Image
m=[Image.open(f'tmp/part_{i}.png').convert('RGB') for i in range(${i})]
o=Image.new('RGB',(sum(q.width for q in m)+20*len(m),max(q.height for q in m)),'#888');x=0
for q in m:o.paste(q,(x,0));x+=q.width+20
o.save('${out}');print(o.size)
P`,{stdio:'inherit'})})();
