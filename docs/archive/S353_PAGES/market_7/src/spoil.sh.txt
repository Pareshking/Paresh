# does the check see a wrong figure? thirty are spoiled together, five of them in the middle share by size and by year, in a copy; each must be reported
mkdir -p ../tmp; cp ../market.html ../tmp/keep.html
python3 - <<'P'
p='../market.html';s=open(p).read()
for a,b in [('exchange \u22122.35, <span>','exchange \u22122.36, <span>'),('+\u20b95.76 lakh','\u2212\u20b95.76 lakh'),('224 of its shares rose','225 of its shares rose'),('14 closed at a one-year high','15 closed at a one-year high'),('fell by 54 to 81%','fell by 54 to 82%'),('on 28 February 2025','on 27 February 2025'),('53 of 69 falls','54 of 69 falls'),('+77.8%','+77.9%'),('20,500 Cr more by','33,400 Cr more by'),('24 of 100 shares fell','25 of 100 shares fell'),('38 of 100 shares are above','39 of 100 shares are above'),('costs 22.2 times now','costs 22.1 times now'),('54 trading days so far','55 trading days so far'),('<td>+4.8%</td>','<td>+4.9%</td>'),('<td>24.4</td>','<td>24.5</td>'),('the Nifty 50 rose 11.8%','the Nifty 50 rose 12.7%'),('["Next 50",2.7,8.2,','["Next 50",3.8,8.2,'),('About 4% a year','About 5% a year'),('58 trading days and','57 trading days and'),('The year so far: \u22120.9%','The year so far: \u22120.8%'),('<td>−6.0%</td><td>27 of 100','<td>−6.0%</td><td>28 of 100'),('healthcare 20%','healthcare 21%'),
  ('worse in&nbsp;10:','worse in&nbsp;11:'),('companies rose 7.1%, while','companies rose 7.2%, while'),('[2019,"Midcap 150",150,-45.1,','[2019,"Midcap 150",150,-45.2,'),('[2021,23.7,41.4,17.7,','[2021,23.7,41.4,17.6,'),('dot(m,Y,IN','dot(m+1,Y,IN'),('₹53 is the Nifty 50, ₹4','₹45 is the Nifty 50, ₹4'),('of all shares, 43 rose','of all shares, 44 rose'),('None of the eight signs','None of the nine signs')]:
    assert a in s,a; s=s.replace(a,b,1)
open(p,'w').write(s)
P
node check_figures.js; (cd ../count && python3 check_ntm.py | tail -8; python3 check_vote.py); cp ../tmp/keep.html ../market.html
