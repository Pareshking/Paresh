/* The host's outer page in small (S433): on Streamlit's own servers the site stands in a frame, /~/+/market, inside a page that has the address the reader
   sees, /market, and lays its marks over the lower right corner. None of it is there on a plain local server, so Back did nothing on the real host and every
   check here was green (user, 2 Jan 2027). Written after that page's own code, read that day, and it shows the same faults with the code of before:
   - the app tells it of each page and question by two messages. SET_QUERY_PARAM: a push of the new question under the page it LAST KNEW (its router does not
     see what others write to the address). SET_CURRENT_PAGE_NAME: a replace with the new page's name;
   - its frame is a sandbox that may not move the page around it: history.back() from inside does nothing when the newest step is the outer page's;
   - the marks are 137 x 46 px.

       node scripts/newlook_host.mjs 8700 http://127.0.0.1:8612        then open http://127.0.0.1:8700/market                                      */
import http from 'node:http';
import net from 'node:net';
import {fileURLToPath} from 'node:url';

const PAGE = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>host</title>
<style>html,body{margin:0;height:100%;overflow:hidden}iframe{border:0;width:100%;height:100%;display:block}#mark{position:fixed;right:0;bottom:0;width:137px;height:46px;background:#0e1117}</style>
<iframe sandbox="allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads"></iframe><div id="mark"></div><script>
const f=document.querySelector('iframe'),read=()=>({path:location.pathname,search:location.search,hash:location.hash});let at=read(),idx=history.state?.idx??0;history.replaceState({...history.state,idx},'');
const go=(to,replace)=>{at={...at,...to};const u=at.path+at.search+at.hash;if(replace)history.replaceState({idx},'',u);else history.pushState({idx:++idx},'',u)};
addEventListener('message',({data:m,source})=>{if(source!==f.contentWindow||m?.stCommVersion!==1)return;
  if(m.type==='SET_QUERY_PARAM')go({search:m.queryParams});if(m.type==='UPDATE_HASH')go({hash:m.hash});if(m.type==='SET_CURRENT_PAGE_NAME')go({path:'/'+m.currentPageName},true)});
addEventListener('popstate',e=>{idx=e.state?.idx??0;at=read()});
f.src='/~/+'+location.pathname+location.search+location.hash;
</script></html>`;

export function host(port, app) {
  const to = new URL(app), plain = u => u.replace(/^\/~\/\+/, '') || '/';
  const s = http.createServer((q, r) => {
    if (!q.url.startsWith('/~/+/')) {r.writeHead(200, {'content-type': 'text/html; charset=utf-8'}); return r.end(PAGE)}
    const config = /_stcore\/host-config$/.test(q.url), headers = {...q.headers, host: to.host}; if (config) delete headers['accept-encoding'];
    const p = http.request({host: to.hostname, port: to.port, path: plain(q.url), method: q.method, headers}, a => {
      if (!config || a.statusCode !== 200) {r.writeHead(a.statusCode, a.headers); return void a.pipe(r)}
      /* whom the app speaks to: the real host's address stands in this list, ours is added */
      let t = ''; a.setEncoding('utf8').on('data', x => t += x).on('end', () => {const c = JSON.parse(t); c.allowedOrigins = [...c.allowedOrigins || [], `http://127.0.0.1:${port}`]; r.writeHead(200, {'content-type': 'application/json'}); r.end(JSON.stringify(c))});
    });
    p.on('error', () => {r.writeHead(502); r.end()}); q.pipe(p);
  });
  s.on('upgrade', (q, c, head) => {
    const u = net.connect(to.port, to.hostname, () => {
      const h = {...q.headers, host: to.host, origin: to.origin};
      u.write(`GET ${plain(q.url)} HTTP/1.1\r\n` + Object.entries(h).map(([k, v]) => `${k}: ${v}\r\n`).join('') + '\r\n'); u.write(head); u.pipe(c); c.pipe(u);
    });
    for (const x of [u, c]) x.on('error', () => {u.destroy(); c.destroy()});
  });
  return new Promise(yes => s.listen(port, '127.0.0.1', () => yes(s)));
}
if (process.argv[1] === fileURLToPath(import.meta.url)) host(+process.argv[2], process.argv[3]).then(() => console.log(`the outer page: http://127.0.0.1:${process.argv[2]}/`));
