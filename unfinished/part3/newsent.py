"""newsent.py DAY [SEEN DAY]... : sentences of DAY whose pattern (numbers, months, names levelled) stands on none of the days seen; page by page, 1440 wide"""
import sys,re,glob,os
S='/tmp/claude-0/s/023438141657/scratchpad/past/'
M=r'(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
def sents(f):
    for line in open(f,encoding='utf-8'):
        line=line.strip()
        if len(line)<45: continue
        for s in re.split(r'(?<=[.!?:])\s+(?=[A-Z“₹0-9])',line):
            if len(s)>=35: yield s
def pat(s):
    s=re.sub(M,'M',s); s=re.sub(r'\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|none|no|a|an|all)\b','#',s,flags=re.I); s=re.sub(r'[+−-]?₹?[\d][\d,.]*(?:%|st|nd|rd|th)?','#',s)
    s=re.sub(r'\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\w*','D',s); s=re.sub(r'(?<!^)(?<![.!?] )\b[A-Z][\w&’.-]+(?: (?:and|&|of) [A-Z][\w&’.-]+| [A-Z][\w&’.-]+)*','N',s); s=re.sub(r'(?:N|#)(?:[, ]+(?:and )?(?:N|#))+','N',s); return re.sub(r'[^A-Za-z#]+',' ',s).lower().strip()
day,*seen=sys.argv[1:]; known=set()
for d in seen:
    for f in glob.glob(f'{S}out_{d}/look/*-1440.txt'): known|={pat(s) for s in sents(f)}
n=0
for f in sorted(glob.glob(f'{S}out_{day}/look/*-1440.txt')):
    p=os.path.basename(f)[:-9]; new=[]
    for s in sents(f):
        k=pat(s)
        if k not in known: known.add(k); new.append(s)
    if new: print('##',p,len(new)); print('\n'.join(x[:420] for x in new)); n+=sum(map(len,new))
print('characters',n,file=sys.stderr)
