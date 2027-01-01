import re
exec(open('s5.py').read().split("w1=book('750'")[0].replace('print(','(lambda *a:None)('))
r1=set(pd.read_csv(D+'indices/ind_nifty1000_list.csv').Symbol)
# nano
w1=book('nano','2026-11','2026-10-01'); w2=book('nano','2026-11','2026-11-02'); w3=book('nano','2026-12','2026-12-01')
p=sc.loc['2026-12-01':'2026-12-31',w3.index]; q=(p/p.iloc[0]*w3); e=q.iloc[-1]/(q.iloc[-1].sum()+1-w3.sum())
print('dec list in N1000 today:',[x for x in w3.index if x in r1],'outside',[x for x in w3.index if x not in r1])
print('oct list in N1000:',len([x for x in w1.index if x in r1]))
keep=['ALIVUS','KABRAEXTRU','SHUKRAMED']; new='SYNCOMF FINEORG APLLTD MENONBE EIMCOELECO SANATHAN AJAXENGG BAFNAPH NINSYS ARYAMAN FREDUN NRL PANACHE CORONA SUNRAKSHAK KOVAI MANAKSTEEL'.split()
print([x for x in new if x not in sc.columns]); print(e[keep])
w4=e[keep].copy(); 
for x in new: w4[x]=.048
w4['SYNCOMF']=.033
print('sum',w4.sum())
ser,endw=run('nano',[('2026-10-01',w1),('2026-11-02',w2),('2026-12-01',w3),('2026-12-31',w4)],None,None)
m=bi.microcap250.reindex(ser.index); x=ser/ser.iloc[0]; y=m/m.iloc[0]; dd=x/x.cummax()-1
print('nano since 1 oct',x.iloc[-1],y.iloc[-1],'dd',dd.min(),dd.idxmin(),dd.iloc[-1],x.idxmax()); print('since 2 nov',x.iloc[-1]/x['2026-11-02'],'4d',x.iloc[-1]/x.iloc[-5]-1,y.iloc[-1]/y.iloc[-5]-1); g=(x-y)*100; print('gap',g.iloc[-1],g.min(),g.idxmin())
print((endw*100).round(1).to_dict())
for a in ['2026-10-30','2026-11-02','2026-11-30','2026-12-01','2026-12-31','2027-01-01']: print(a,x.get(a), y.get(a))
# 1000
w2=book('1000','2026-11','2026-11-02'); w3=book('1000','2026-12','2026-12-01'); print(sorted(w3.index))
p=sc.loc['2026-12-01':'2026-12-31',w3.index]; q=(p/p.iloc[0]*w3); e=q.iloc[-1]/(q.iloc[-1].sum()+1-w3.sum()); print(e.round(4).to_dict())
cur='SSWL SETL FILATEX MBAPL THELEELA KRISHANA LAURUSLABS GLENMARK ATHERENERG GREAVESCOT DIVISLAB GLAND SIGMAADV ANANDRATHI SONACOMS ABDL CRAFTSMAN SANSERA WELSPUNLIV SAILIFE'.split()
print('new',[x for x in cur if x not in w3.index],'sold',[x for x in w3.index if x not in cur])
w4=e.reindex([x for x in cur if x in w3.index]); fr=1-w4.sum()
for x in cur:
    if x not in w4.index: w4[x]=fr/5
ser,endw=run('1000',[('2026-11-02',w2),('2026-12-01',w3),('2026-12-31',w4)],None,None); x=ser/ser.iloc[0]; n=ntm.reindex(ser.index); y=n/n.iloc[0]; print(x.iloc[-1],y.iloc[-1],x['2026-12-31'],y['2026-12-31'],'4d',x.iloc[-1]/x.iloc[-5]-1); dd=x/x.cummax()-1; print('dd',dd.min(),dd.idxmin(),dd.iloc[-1],x.idxmax()); print((endw*100).round(1).to_dict())
ir=pd.read_csv(D+'nse_indices_recent.csv'); print(ir[ir.key.str.contains('1000')&ir.date.ge('2026-12-29')].to_string())
