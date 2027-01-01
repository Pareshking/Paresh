mkdir -p "$(dirname "$0")/tmp"; . /tmp/claude-0/s/737984279691/scratchpad/venv/bin/activate; cd "$(dirname "$0")"; python3 mk_body.py; node build.js; for a in "$@"; do q=${a%%:*}; w=${a##*:}; n=${q//[=&]/_}$w; node snap.js "$q" $w tmp/$n $OPT; python3 - "$n" "$w" <<'P'
import sys,math
from PIL import Image
im=Image.open(f'tmp/{sys.argv[1]}.png'); W,H=im.size; w=int(sys.argv[2])
if w<600:
    h=1500; n=math.ceil(H/h); k=4
    for p in range(0,n,k):
        o=Image.new('RGB',(W*k+60,h),'#888')
        for j in range(k):
            if p+j<n: o.paste(im.crop((0,(p+j)*h,W,min(H,(p+j+1)*h))),(j*(W+20),0))
        o.save(f'tmp/{sys.argv[1]}_{p//k}.png')
else:
    h=1500
    for i in range(math.ceil(H/h)): im.crop((0,i*h,W,min(H,(i+1)*h))).save(f'tmp/{sys.argv[1]}_{i}.png')
P
done
