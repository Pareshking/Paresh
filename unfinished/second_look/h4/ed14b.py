def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('static/newlook/pages/stock/page.js',[
 ('''the thin line is the profit as filed.')+(why?' '+why:''),''','''the thin line is the profit as filed.')+(why?' '+why:'')+like_,'''),
 ('''why=bad?`${N>4?'After tax and''','''b0=D().q.at(-1),like_=!bad&&b0.ex!=null&&now.ex!=null&&b0.ex.toFixed(2)!==now.ex.toFixed(2)?` The year before has no filing of this kind, so both are counted by our file here: ${inr(now.ex,2)} for each share, by its own filing ${inr(b0.ex,2)}.`:'',why=bad?`${N>4?'After tax and'''),
 # row 15: the figure of the deepest fall stands clear of the months
 ('''draw(w,g){const h=w<600?230:270,top=26,v=a.map(r=>r[3]),mx=Math.max(o,...v),mi=Math.min(-o,...v),z_=v[n-1],bot=h-44-(z_<0&&top+(mx-z_)/(mx-mi)*(h-44-top)>h-54?16:0),''',
  '''draw(w,g){const h=w<600?230:270,top=26,v=a.map(r=>r[3]),mx=Math.max(o,...v),mi=Math.min(-o,...v),low=q=>q<0&&top+(mx-q)/(mx-mi)*(h-44-top)>h-62,bot=h-44-(low(v[n-1])||low(v.reduce((m,q)=>Math.abs(q)>Math.abs(m)?q:m,0))?18:0)/* a figure under the lowest bar stands clear of the months (Concord Biotech: "\\u221219.9%" over "Feb") */,'''),
])
