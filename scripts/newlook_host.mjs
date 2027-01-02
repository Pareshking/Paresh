/* The host's outer page in small (S433): on Streamlit's own servers the site stands in a frame, /~/+/market, inside a page that has the address the reader
   sees, /market. That outer page adds a step of its own to the browser's history whenever the app changes its page or question, and lays its marks over
   the lower right corner. None of it is there on a plain local server, so Back did nothing on the real host and every check here was green
   (user, 2 Jan 2027). Measured on the real host that day: the step comes about 0.1 s after ours; the marks are 137 x 46 px.

       node scripts/newlook_host.mjs 8700 http://127.0.0.1:8612        then open http://127.0.0.1:8700/market                                      */
import http from 'node:http';
import net from 'node:net';
import {fileURLToPath} from 'node:url';

const PAGE = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>host</title>
<style>html,body{margin:0;height:100%;overflow:hidden}iframe{border:0;width:100%;height:100%;display:block}#mark{position:fixed;right:0;bottom:0;width:137px;height:46px;background:#0e1117}</style>
<iframe></iframe><div id="mark"></div><script>
const f=document.querySelector('iframe'),at=()=>location.pathname+location.search;let idx=0,known=at();history.replaceState({idx},'');
f.addEventListener('load',()=>{const w=f.contentWindow;w.addEventListener('popstate',()=>setTimeout(()=>{           // what the app tells its host after it has heard of a step
  const now=w.location.pathname.slice(4)+w.location.search;if(now===known)return;known=now;history.pushState({idx:++idx},'',now)},100))});
addEventListener('popstate',e=>{idx=e.state?.idx??0});
f.src='/~/+'+at()+location.hash;
</script></html>`;

export function host(port, app) {
  const to = new URL(app), plain = u => u.replace(/^\/~\/\+/, '') || '/';
  const s = http.createServer((q, r) => {
    if (!q.url.startsWith('/~/+/')) {r.writeHead(200, {'content-type': 'text/html; charset=utf-8'}); return r.end(PAGE)}
    const p = http.request({host: to.hostname, port: to.port, path: plain(q.url), method: q.method, headers: {...q.headers, host: to.host}}, a => {r.writeHead(a.statusCode, a.headers); a.pipe(r)});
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
