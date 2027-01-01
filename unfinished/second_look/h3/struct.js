log(frame.url());
log(await frame.evaluate(()=>{const s=[...document.scripts].map(x=>[x.id,x.type,x.src,x.textContent.length]);return JSON.stringify(s)}));
require=null;
