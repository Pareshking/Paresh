import sys,time,requests,json,calendar,os,random;sys.path.insert(0,'/home/user/Paresh')
from src.core import http_headers as h
O='/tmp/claude-0/s/193589310734/scratchpad/res/idx/'
P='https://www.nseindia.com/companies-listing/corporate-filings-financial-results';H={**h.NSE,'Accept':'application/json','Referer':P}
s=requests.Session();s.get(P,headers=h.NSE,timeout=30)
KEEP=('symbol','isin','companyName','toDate','fromDate','relatingTo','consolidated','cumulative','audited','bank','broadCastDate','exchdisstime','filingDate','seqNumber','resultDetailedDataLink','xbrl','format','indAs','params')
W=[]
for y in range(2026,2005,-1):
    for m in range(12,0,-1):
        if (y,m)>(2026,12):continue
        e=calendar.monthrange(y,m)[1]
        for a,b in((1,10),(11,20),(21,e)) if m in(1,2,4,5,7,8,10,11) else ((1,e),):W.append((y,m,a,b))
zero=0
for y,m,a,b in W:
    f=O+f'{y}{m:02d}{a:02d}.json'
    if os.path.exists(f):continue
    for t in range(3):
        time.sleep(random.uniform(1.8,2.6))
        try:r=s.get('https://www.nseindia.com/api/corporates-financial-results',params={'index':'equities','period':'Quarterly','from_date':f'{a:02d}-{m:02d}-{y}','to_date':f'{b:02d}-{m:02d}-{y}'},headers=H,timeout=60)
        except requests.RequestException as e:print(y,m,repr(e)[:80],flush=True);continue
        if r.status_code in(401,403,429):print('refused',r.status_code,y,m,flush=True);sys.exit(1)
        if r.status_code==200:
            d=r.json();d=d if isinstance(d,list) else d.get('data',[]);json.dump([{k:x.get(k) for k in KEEP} for x in d],open(f,'w'));print(y,m,a,len(d),flush=True);break
    zero=zero+1 if not d else 0
    if zero>12:print('nothing older');break
print('finished')
