import json,sys,re
T=lambda s: re.sub('<[^>]+>','',s or '') if isinstance(s,str) else json.dumps(s,ensure_ascii=False)
skip=set('name full on lender young fresh stuck lasts nobook goes offlist older q8 n3 agwhat owners agown agesum agpx amiss spanall sec1 sector k4 l5 agcash res rdnot twice'.split())
seen={}
for t in sys.argv[1:]:
    import os
    f='t2/'+t+'.json'
    if not os.path.exists(f): f='t/'+t+'.json'
    j=json.load(open(f))
    c=j.get('co'); 
    if not j.get('DATA') or not j['DATA'].get(c): print('#####',t,{k:v for k,v in j.items() if k not in('due',)}); continue
    W=j['W'][c]; D=j['DATA'][c]; print('#####',t,c,'| flags',{k:W.get(k) for k in('on','lender','young','fresh','stuck','offlist') if W.get(k)})
    for k,v in W.items():
        if k in skip or v in('',None,[],{}): continue
        s=T(v)
        if s in seen: continue
        seen[s]=1; print(f'{k}: {s}'[:700])
    print('RULES',json.dumps(j['RULES'].get(c),ensure_ascii=False)[:500]); print('bars',D.get('bars'))
