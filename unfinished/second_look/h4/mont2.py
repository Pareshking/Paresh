import glob,re
from PIL import Image
for p in ['n_MBAPL','n_VEDL']:
    f=sorted(glob.glob(p+'-*.png'),key=lambda x:int(re.findall(r'-(\d+)\.png',x)[0]))[:8]
    im=[Image.open(x).convert('RGB') for x in f]; w,h=im[0].size; k=780/w; im=[i.resize((780,int(h*k))) for i in im]; h=im[0].size[1]
    for z in range(0,8,4):
        s=Image.new('RGB',(1568,2*h+8),'red')
        for i,x in enumerate(im[z:z+4]): s.paste(x,((i%2)*788,(i//2)*(h+8)))
        s.save(f'mm_{p}_{z//4}.png')
