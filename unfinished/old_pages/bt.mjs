import { createRequire } from 'module'; import fs from 'fs';
import { settle, appFrame } from '/tmp/claude-0/s/023438141657/scratchpad/p6b/scripts/_settle.mjs';
const require = createRequire('/tmp/'); const { chromium } = require('playwright'); const D='/tmp/claude-0/s/023438141657/scratchpad/oldp';
const [which,...tests]=process.argv.slice(2); const port=which==='A'?8611:8612; const b=await chromium.launch();
const src=fs.readFileSync(D+'/cap.mjs','utf8'); const grab=eval(src.slice(src.indexOf('const grab = ')+13, src.indexOf('const b = await')).trim().replace(/;$/,''));
for(const t of tests){ const [name,index,holdings]=t.split(':'); const t0=Date.now(); const p=await(await b.newContext({viewport:{width:1400,height:1200}})).newPage();
 try{ await p.goto(`http://127.0.0.1:${port}/backtest`,{timeout:240000}); await settle(p); await p.getByText('Change the test',{exact:true}).first().click(); await settle(p);
  if(index){ await p.locator('[data-testid="stSelectbox"] [role=combobox], [data-testid="stSelectbox"] input').first().click(); await p.waitForTimeout(500); await p.getByRole('option',{name:index,exact:true}).click(); await settle(p);} 
  if(holdings){ const x=p.getByLabel('Holdings',{exact:true}).first(); await x.fill(holdings); await x.press('Tab'); }
  await p.getByRole('button',{name:/Apply/}).first().click(); await p.waitForTimeout(1500); await settle(p); const f=await appFrame(p);
  const h=await f.evaluate(()=>document.querySelector('[data-testid="stMain"]').scrollHeight); await p.setViewportSize({width:1400,height:Math.min(h+40,14000)}); await settle(p);
  const txt=await f.evaluate(grab); let k=0; for(const fr of p.frames()){ if(fr===f)continue; txt.push(`== frame ${++k}`,...await fr.evaluate(grab).catch(()=>[])); }
  fs.writeFileSync(`${D}/txt/bt_${name}.${which}.txt`,txt.join('\n')); await p.screenshot({path:`${D}/shots/bt_${name}.${which}.png`}); console.log(which,name,'lines',txt.length,'height',h,((Date.now()-t0)/1000).toFixed(0)+'s',txt.find(x=>/holdings · keep/.test(x))?.slice(0,80));
 }catch(e){console.log(which,name,'FAILED',String(e).slice(0,300)); await p.screenshot({path:`${D}/shots/fail_${name}.${which}.png`});} await p.context().close(); }
await b.close();
