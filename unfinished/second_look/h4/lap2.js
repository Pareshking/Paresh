await page.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true)});await page.waitForTimeout(500);
const h=await page.evaluateHandle(()=>{const t=[...document.querySelectorAll('svg text')].find(t=>t.textContent==='−19.9%');return t.ownerSVGElement});
await h.asElement().screenshot({path:'h4/lap_c.png'});
