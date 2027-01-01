# one table over the days built: pages that fail, later dates outside what is known, my count beside the page's (flag: further apart than 1.5 points / 2%)
import glob,re,json,sys,collections
num=re.compile(r'-?\d+(?:\.\d+)?')
fails=collections.Counter(); odd=[]; later=collections.Counter(); n=0
for o in sorted(glob.glob('out_20*')):
    d=o[4:]
    try: lines=open(o+'/check3.txt').read().splitlines()
    except OSError: continue
    n+=1
    for l in open(o+'/figs.log'):
        if '"FAIL"' in l: fails[re.sub(r'\s+',' ',l)[:110]]+=1
    for l in lines:
        if '| page' not in l: continue
        a,b=l.split('| page',1); name,a=a.split(': mine',1) if ': mine' in a else (a,'')
        A=[float(x) for x in num.findall(re.sub(r'float64|np','',a))]; B=[float(x) for x in num.findall(b)]
        if len(A)!=len(B): odd.append((d,'LEN',l[:200])); continue
        if any(abs(x-y)>max(1.5 if abs(x)<100 else 5,.02*abs(x)) for x,y in zip(A,B)): odd.append((d,'DIFF',l[:220]))
    for l in open(o+'/later.txt'):
        p=l.split()
        if len(p)>1 and p[1].startswith('.'): later[p[0].split('_')[0]+' '+re.sub(r'\d+','#',p[1])]+=1
print(n,'days'); print('FAILS'); [print(v,k) for k,v in fails.most_common()]
print('APART'); [print(*x) for x in odd]
known=re.compile(r'calendar|\.due|\.shut|rule\.|before\.|practice|past\.|days\.|check|sold|fill|after|\.next|cal\.|wait|new_rules|jolt|W\.')
print('LATER, not of a known kind'); [print(v,k) for k,v in later.most_common() if not known.search(k)]
