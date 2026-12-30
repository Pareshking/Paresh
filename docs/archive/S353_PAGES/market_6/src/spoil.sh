# does the check see a wrong figure? twenty-one are spoiled together, the last five in the middle share by size and by year, in a copy; each must be reported
mkdir -p ../tmp; cp ../market.html ../tmp/keep.html
python3 - <<'P'
p='../market.html';s=open(p).read()
for a,b in [('exchange \u22122.35, <span>','exchange \u22122.36, <span>'),('+\u20b95.76 lakh','\u2212\u20b95.76 lakh'),('224 of its shares rose','225 of its shares rose'),('14 closed at a one-year high','15 closed at a one-year high'),('fell by 54 to 81%','fell by 54 to 82%'),('on 28 February 2025','on 27 February 2025'),('53 of 69 falls','54 of 69 falls'),('+77.8%','+77.9%'),('20,500 Cr more by','33,400 Cr more by'),('24 of 100 shares fell','25 of 100 shares fell'),('38 of 100 shares are above','39 of 100 shares are above'),('costs 22.2 times now','costs 22.1 times now'),('54 trading days so far','55 trading days so far'),('+7.2%<small>end of November','+7.3%<small>end of November'),('<td>−6.0%</td><td>27 of 100','<td>−6.0%</td><td>28 of 100'),('healthcare 20%','healthcare 21%'),
  ('worse in&nbsp;10:','worse in&nbsp;11:'),('companies rose 7.1%, while','companies rose 7.2%, while'),('[2019,"Midcap 150",150,-45.1,','[2019,"Midcap 150",150,-45.2,'),('[2021,23.7,41.4,17.7,','[2021,23.7,41.4,17.6,'),('dot(m,Y,IN','dot(m+1,Y,IN')]:
    assert a in s,a; s=s.replace(a,b,1)
open(p,'w').write(s)
P
node check_figures.js; cp ../tmp/keep.html ../market.html
