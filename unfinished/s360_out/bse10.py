import sys,time,json; S="/tmp/claude-0/s/023438141657/scratchpad"; sys.path.insert(0,S+"/w360")
import requests
from src.core.http_headers import BSE_API
T=[("PETRONET","532522","20121010","20121025","19 Oct 2012 13:12"),("ABB","500002","20131030","20131110","06 Nov 2013 12:11"),("HINDPETRO","500104","20120201","20120215","09 Feb 2012 16:07"),("SUPREMEINF","532904","20150814","20150828","24 Aug 2015 09:45"),("PFC","532810","20130122","20130202","30 Jan 2013 15:48"),("NILKAMAL","523385","20120727","20120808","03 Aug 2012 18:28"),("CONCOR","531344","20161108","20161118","15 Nov 2016 18:04"),("BAJAJ-AUTO","532977","20110112","20110122","19 Jan 2011 13:20"),("SUPREMEIND","509930","20110718","20110728","25 Jul 2011 14:11"),("MOTHERSON","517334","20100803","20100813","10 Aug 2010 10:27")]
s=requests.Session(); s.headers.update(BSE_API)
for sym,code,a,b,ours in T:
    r=s.get("https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w",params={"pageno":1,"strCat":"-1","strPrevDate":a,"strScrip":code,"strSearch":"P","strToDate":b,"strType":"C","subcategory":"-1"},timeout=40)
    if r.status_code!=200: print(sym,r.status_code,r.text[:200]); break
    j=r.json().get("Table",[])
    print("\n",sym,"ours",ours)
    for x in sorted(j,key=lambda x:x.get("NEWS_DT") or "")[:12]: print("   ",x.get("NEWS_DT"),"|",x.get("CATEGORYNAME"),"|",(x.get("NEWSSUB") or "")[:110],"|",(x.get("HEADLINE") or "")[:90].replace("\n"," "))
    time.sleep(2.5)
