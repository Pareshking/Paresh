P='static/newlook/pages/backtest/page.js'; s=open(P,encoding='utf-8').read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
sub("""$('#t-tries').innerHTML='<thead><tr>'+""","""$('#t-tries').innerHTML=!H.length?'<tbody><tr><td style="white-space:normal;text-align:start">No change by that word. Try another, such as “stop” or “sector”.</td></tr></tbody>':'<thead><tr>'+""")
sub("""'</tr></thead><tbody>'+(H.map(x=>""","""'</tr></thead><tbody>'+H.map(x=>""")
sub(""".join('')+'</tr>').join('')||'<tr><td colspan="4" style="text-align:start">No change by that word. Try another, such as “stop” or “sector”.</td></tr>')+'</tbody>'}""",""".join('')+'</tr>').join('')+'</tbody>'}""")
sub("const pair=()=>{if(ST.cmp.length===2&&!ST.ask)mineList()};","const pair=()=>{const h=$('.ocmp',SH);if(h&&ST.cmp.length===2)h.innerHTML=SIDE+cmpTable()};")
sub("""<section class="ocmp"><h3 class="h4">Two side by side</h3>${two?cmpTable()""","""<section class="ocmp">${SIDE}${two?cmpTable()""")
sub("function mineList(){","const SIDE='<h3 class=\"h4\">Two side by side</h3>';\nfunction mineList(){")
sub("else if(a==='pair')both();","else if(a==='pair'){both();$('#o-my').focus({preventScroll:true})}")
open(P,'w',encoding='utf-8').write(s)
