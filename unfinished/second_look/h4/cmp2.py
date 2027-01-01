import json,re
P=open('x_portfolio.txt').read().split('\n');A=open('x_actions.txt').read().split('\n');SC=open('x_screener.txt').read().split('\n')
def rows(L,minp):
    R={}
    for i,l in enumerate(L):
        p=l.split('\t')
        if len(p)>=minp and l.startswith('\t'):
            k=i-1
            while k>0 and L[k].strip() in('','On the list'): k-=1
            R.setdefault(L[k].strip(),p[1:])
    return R
RP=rows(P,16);RA=rows(A,8);RS=rows(SC,10)
n=0
for l in open('../stocks.txt'):
    c,s=l.split()
    if s!='J': continue
    j=json.load(open(f't/{c}.json'));t=open(f't/{c}.txt').read();nm=j['W'][c]['full'];D=j['DATA'][c]
    m=re.search(r'held it since (\d+ \w{3})\w* 2026, from ₹([\d,.]+\d): ([^.]*)',t)
    pl=re.search(r'(\d+)(?:st|nd|rd|th) of the 217',t);tr=re.search(r'₹([\d.]+) Cr a day',t)
    line=re.search(r'(\d+)% above the line',t); 
    p=RP.get(nm);a=RA.get(nm);r=RS.get(nm)
    print(c,m and m.groups(),pl and pl.group(1) or '-',tr and tr.group(1),line and line.group(1),'| PF',p and (p[7],p[9],p[5],p[3],p[4]),'| ACT',a and a[:4],a and a[5],'| SCR',r and (r[1],r[9]))
