// node w6_sim_shot2.js PAGE WIDTH OUTPREFIX sel sel ... ("top" = first screen)
const L=require('./lib.js');(async()=>{const [pg,W,o,...q]=process.argv.slice(2);const b=await L.chromium.launch();const x=await L.open(b,pg,+W);await x.p.waitForTimeout(900);let i=0;
for(const s of q){if(s==='top'){await x.p.screenshot({path:`pics/${o}_${i++}.png`});continue}const e=await x.f.$(s);if(!e){console.log('none',s);continue}await e.scrollIntoViewIfNeeded();await x.p.waitForTimeout(500);await e.screenshot({path:`pics/${o}_${i++}.png`})}await b.close()})()
