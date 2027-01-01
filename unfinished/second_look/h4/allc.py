import json,re,collections,datetime as D
S='/tmp/claude-0/s/023438141657/scratchpad/'
def facts(p):
    c=collections.defaultdict(list); pages=0
    for l in open(p):
        s,k,x=json.loads(l)
        if k!='ok': c['fail'].append(s); continue
        if 'DATA' not in x: c['no page'].append((s,x.get('kind'))); continue
        for n,w in x['W'].items():
            if n not in x['DATA']: continue
            d=x['DATA'][n]; pages+=1; t=' '.join(v for v in w.values() if isinstance(v,str)); ath=d.get('ath')
            if d.get('px') and d.get('first') and ath:
                last=(D.date.fromisoformat(d['d0'])+D.timedelta(days=d['px'][-1][0])).isoformat()
                if ath[1]<d['d0'] and d['first']!=last: c['first untrue'].append(n)
            if re.search(r'first this high in|was first reached in',t) and ath and ath[1]<d['d0']: c['first untrue in words'].append(n)
            if re.match(r'At its highest close\.',w.get('s1') or '') : c['bare highest, few' if len(d['px'])<60 else 'bare highest'].append((n,len(d['px']),(ath or [0,0,0])[2]))
            m=re.search(r'The ([+\u2212]?\d+)% (\w+) even at the same price:</b> to ([+\u2212]?\d+)% by .*? and ([+\u2212]?\d+)%',t)
            if m:
                a,b,z=[int(m[i].replace('\u2212','-')) for i in (1,3,4)]; c[m[2]].append(n)
                if m[2]!='changes' and (a*b<=0 or a*z<=0): c['wrong word'].append((n,a,m[2],b,z))
            elif 'even at the same price' in t: c['unread'].append(n)
            for b in ('undefined','NaN','None'):
                if re.search(r'\b'+b+r'\b',t): c[b].append(n)
    return pages,c
for n,p in (('old',S+'part2/c3/all0.jsonl'),('new',S+'audit2/h4/all.jsonl')):
    k,c=facts(p); print(n,k); [print('  ',a,len(v),v[:7]) for a,v in c.items()]
