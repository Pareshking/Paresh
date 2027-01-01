import json,glob,re
S={}
T=lambda s: re.sub('<[^>]+>','',s or '')
for f in glob.glob('t/*.json')+glob.glob('t2/*.json')+glob.glob('t3/*.json'):
    j=json.load(open(f));c=j['co']
    if not j.get('DATA'): continue
    txt=open(f[:-5]+'.txt').read(); S[c]=(j['W'][c]['full'],txt,j['DATA'][c])
rows={}
L=open('x_screener.txt').read().split('\n')
for i,l in enumerate(L):
    p=l.split('\t')
    if len(p)>=10 and l.startswith('\t'):
        k=i-1
        while L[k].strip() in('','On the list'): k-=1
        rows.setdefault(L[k].strip(),p[1:])
print(len(rows),L[95:100])
num=lambda s: float(s.replace('−','-').replace('+','').replace(',',''))
n=0
for c,(nm,t,D) in sorted(S.items()):
    if nm not in rows: continue
    r=rows[nm]; n+=1; out=[]
    px=re.search(r'closed at ₹([\d,.]+\d)',t).group(1)
    a=num(px);b=num(r[0]); 
    if abs(a-b)/a>0.006: out.append(('px',px,r[0]))
    pl=re.search(r'(\d+)(?:st|nd|rd|th) of the \d+ that\s+pass both',t)
    if (pl.group(1) if pl else None)!=r[1]: out.append(('place',pl and pl.group(1),r[1]))
    six=[x for x in D['bars'] if x[0]=='6 months']
    try:
        if abs(six[0][2]-num(r[6]))>0.15: out.append(('6m',six[0][2],r[6]))
    except Exception as e: out.append(('6m',six and six[0][2],r[6]))
    at=re.search(r'After tax\n(?:[^\n]*\n){0,3}?\+?([−+][\d.]+)%',t)
    tm=re.search(r'costs ([\d,.]+) times, as on the Screener',t)
    hd=re.search(r'It costs ([\d,.]+) times a year',t)
    val=tm.group(1) if tm else hd and hd.group(1)
    if str(val)!=r[8]: out.append(('times',val,r[8]))
    tr=re.search(r'₹([\d.,]+) Cr a day',t)
    if (tr.group(1) if tr else None)!=r[9]: out.append(('traded',tr and tr.group(1),r[9]))
    g=at.group(1) if at else None
    try:
        if g is None or abs(num(g)-num(r[7]))>0.51: out.append(('profit',g,r[7]))
    except: out.append(('profit',g,r[7]))
    print(c,r[1],out)
print(n)
