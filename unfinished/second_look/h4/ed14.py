def edit(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
edit('static/newlook/pages/stock/page.js',[
 ('''  const F_=/₹/.test(f[0])&&a.eps>0?'':`as filed ${r(b.eps)} after ${r(a.eps,0)}`,M_=/₹/.test(m[0])&&a.ex>0?'':`without other income ${r(own,F_?0:1)} after ${r(a.ex,0)}`,told=F_||M_?cap([F_,M_].filter(Boolean).join(', '))+'.':'';''',
  '''  /* a quarter with a filing beside one without is counted in two ways: the picture under it, the year and the times have the filing's figure, so that one is told, and then the one that is compared (Vedanta: 8.68, and 8.76 after 3.20) */
  const drawn_=b0.ex!=null&&!asPic&&r(b0.ex)!==r(b.ex)?r(b0.ex):'',M0=/₹/.test(m[0])&&a.ex>0;
  const F_=/₹/.test(f[0])&&a.eps>0?'':`as filed ${r(b.eps)} after ${r(a.eps,0)}`,M_=M0?'':`without other income ${drawn_?`${drawn_}; counted as the year before is, `:''}${r(own,F_&&!drawn_?0:1)} after ${r(a.ex,0)}`,
    told=(F_||M_?cap([F_,M_].filter(Boolean).join(', '))+'.':'')+(M0&&drawn_?`${F_?' ':''}By its own filing it is ${drawn_} without other income, as in the picture below; the year before has none, so the two are counted by our file here.`:'');'''),
 ('''if(g)x.push(['',g,isQ?'on a year before':'on the year before']);''','''const o4=isQ&&k!=='sales'?qOf(twin(r.e)):null,like=o4?fm(val(fit(r,o4),k)[0]):'';if(g)x.push(['',g,(isQ?'on a year before':'on the year before')+(o4&&like!==fm(a)?`, counted as that is, at ${like}`:'')]);'''),
])
