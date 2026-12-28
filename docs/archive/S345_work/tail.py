# April 2025 on: the Integrated Filing list
import sys,time,requests,json,calendar,random;sys.path.insert(0,'/home/user/Paresh')
from src.core import http_headers as h
O='/tmp/claude-0/s/193589310734/scratchpad/res/idx/'
P='https://www.nseindia.com/companies-listing/corporate-integrated-filing';H={**h.NSE,'Accept':'application/json','Referer':P}
s=requests.Session();s.get(P,headers=h.NSE,timeout=30);n=0
for y,m in [(2025,x) for x in range(2,13)]+[(2026,x) for x in range(1,12)]:
    out=[];page=1
    while True:
        time.sleep(random.uniform(1.8,2.6));r=s.get('https://www.nseindia.com/api/integrated-filing-results',params={'index':'equities','from_date':f'01-{m:02d}-{y}','to_date':f'{calendar.monthrange(y,m)[1]}-{m:02d}-{y}','page':page,'size':1000},headers=H,timeout=60)
        if r.status_code!=200:print(y,m,r.status_code,flush=True);sys.exit(1)
        d=r.json();a=d.get('data') or [];out+=a
        if page==1 and not n:print({k:v for k,v in d.items() if k!='data'},a[:1])
        n+=1
        if not a or len(out)>=int(d.get('totalCount') or 0) or page>12:break
        page+=1
    json.dump(out,open(O+f'I{y}{m:02d}.json','w'));print(y,m,len(out),d.get('totalCount'),flush=True)
    if '--one' in sys.argv:break
