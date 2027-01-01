page.on('response',r=>{if(r.status()>=400)log('BAD',r.status(),r.url())}); await page.reload(); await page.waitForTimeout(6000);
