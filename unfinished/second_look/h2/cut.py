import sys
from PIL import Image
f,ch,nc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); im=Image.open(f).convert('RGB'); w,h=im.size; i=0;n=0
while i<h:
    s=Image.new('RGB',((w+12)*nc,ch),(200,0,200))
    for c in range(nc):
        if i>=h: break
        s.paste(im.crop((0,i,w,min(i+ch,h))),(c*(w+12),0)); i+=ch
    n+=1; s.save(f.replace('.png',f'_s{n}.png'))
print(w,h,n)
