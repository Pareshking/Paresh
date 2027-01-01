// Puts one page together from the theme: node one_page.js <name> reads <name>.body.html, <name>.js and, if there is one, <name>.css, and writes ../<name>.html: one file, no network.
// build.js (the Dashboard) uses the same three functions, so every page takes the theme in the same way.
const fs=require('fs'),path=require('path');
const at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8'),b64=f=>fs.readFileSync(at(f)).toString('base64');
/* theme.css with its two letter files inside it */
const theme=()=>txt('theme.css').replace('%%ANEK%%',()=>b64('anek.woff2')).replace('%%ANEKRS%%',()=>b64('anek-rs.woff2'));
/* theme.js first, then the page's own scripts, in one closed function */
const script=own=>'(()=>{\'use strict\';\n'+[txt('theme.js'),...own].join('\n')+'\n})();';
/* a colour the page's markup needs as a value (the browser's own bar): %%day-z1%% is filled from theme.css */
const named=html=>{const css=txt('theme.css');return html.replace(/%%((?:day|night)-[a-z0-9-]+)%%/g,(m,n)=>{const v=new RegExp('--'+n+':([^;]+);').exec(css);if(!v)throw Error('no colour '+n);return v[1]})};
module.exports={theme,script,named};
if(require.main===module){
  const n=process.argv[2];if(!n)throw Error('node one_page.js <name>');
  const css=theme()+(fs.existsSync(at(n+'.css'))?'\n'+txt(n+'.css'):'');
  const html=named(txt(n+'.body.html')).replace('/*CSS*/',()=>css).replace('/*JS*/',()=>script([txt(n+'.js')])),out=path.join(__dirname,'..',n+'.html');
  fs.writeFileSync(out,html);console.log(n+'.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
}
