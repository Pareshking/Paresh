import sys,glob,re
from PIL import Image
for p in sys.argv[2:]:
    n=int(sys.argv[1]); f=sorted(glob.glob(p+'-*.png'),key=lambda x:int(re.findall(r'-(\d+)\.png',x)[0]))
    for k in range(0,len(f),n):
        im=[Image.open(x).convert('RGB') for x in f[k:k+n]]; w,h=im[0].size
        s=Image.new('RGB',((w+8)*len(im),h),'red')
        for i,x in enumerate(im): s.paste(x,(i*(w+8),0))
        s.save(f'm_{p}_{k//n}.png')
