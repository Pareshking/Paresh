P='static/newlook/pages/backtest/page.js'; s=open(P,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# 11, the rest
sub("${PL1(num(+(v.split('-')[1]||6)),'month').replace(/^one months/,'one month')}`","${(m=>num(m)+(m===1?' month':' months'))(+(v.split('-')[1]||6))}`")
sub("`stop at ${v.slice(1)} times its own swings`","`stop at ${PL1(v.slice(1),'time')} its own swings`")
sub("${n} shares are bought, and all below","${PL1(n,'share')} ${n===1?'is':'are'} bought, and all below")
# 14
sub("const addr=r=>{try{","let AT='';/* the test in the address, '' when there is none */\nconst addr=r=>{AT=r;try{")
sub("/* the page's own buttons lead here; a change standing in the sentence comes along */\n","""/* Back closes the sheet and stays on the page, and Forward opens it again: opened by hand, the sheet is a step of its own in the browser's history, as on the Screener. The `key` in both entries tells frame.js that they are one page. However it is closed, that step is taken back, so no Back is left that does nothing. Opened by an address (?test=), there is no page before it, and Back leaves as it did */
let OFF=false;const stepped=()=>history.state?.key==='sheet',stepIn=()=>{if(!stepped())try{history.replaceState({...history.state,key:'page',y:scrollY},'');history.pushState({...history.state,key:'sheet'},'',location.href)}catch{}};
SH.addEventListener('close',()=>{if(!SH.open&&stepped()&&!OFF){OFF=true;history.back()}});
addEventListener('popstate',()=>{const up=stepped(),off=OFF;OFF=false;if(up){if(!SH.open)sheet({my:'mine',set:'all'}[ST.view]||'res',false)}else if(SH.open){if(off)stepIn();else SH.close()}
  if((new URLSearchParams(location.search).get('test')||'')!==AT)addr(AT)});
/* the page's own buttons lead here; a change standing in the sentence comes along */
""")
sub("sheet=function(kind){const p=","sheet=function(kind,step=true){if(step)stepIn();const p=")
sub("if(t){if(!was1)byLink(t);sheet('link')}else if(all){bring(all);sheet(ST.note?'link':'mine')}}","if(t){AT=t;if(!was1)byLink(t);sheet('link',false)}else if(all){bring(all);sheet(ST.note?'link':'mine',false)}else if(stepped())sheet('all',false)}")
open(P,'w',encoding='utf-8').write(s)
