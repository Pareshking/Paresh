"""crop.py OUT.png DAY:name-width-n:x0,y0,x1,y1 ...: pieces of the pictures side by side"""
import sys
from PIL import Image
P='/tmp/claude-0/s/023438141657/scratchpad/past/'; im=[]
for a in sys.argv[2:]:
    d,n,b=a.split(':'); im.append(Image.open(f'{P}out_{d}/look/{n}.png').convert('RGB').crop(tuple(map(int,b.split(',')))))
s=Image.new('RGB',(sum(i.width+10 for i in im),max(i.height for i in im)),(255,0,120)); x=0
for i in im: s.paste(i,(x,0)); x+=i.width+10
s.save(P+'tmp/'+sys.argv[1]); print(s.size)
