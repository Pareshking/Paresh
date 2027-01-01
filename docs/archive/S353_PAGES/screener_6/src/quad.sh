# quad.sh out "name|w|h|query|at|night" ... : up to four pictures side by side
cd "$(dirname "$0")"; O=$1; shift; i=0; N=""
for a in "$@"; do IFS='|' read -r w h q at ni <<<"$a"; i=$((i+1)); timeout 55 node shot.js q$i "$w" "$h" "$q" "${at:-0}" $ni & N="$N q$i"; [ $((i%2)) = 0 ] && wait; done; wait
. /tmp/claude-0/s/737984279691/scratchpad/venv/bin/activate; python - $O $N <<'P'
import sys
from PIL import Image
a=[Image.open(f'../tmp/{n}.png').convert('RGB') for n in sys.argv[2:]];W=sum(m.width+20 for m in a)-20;o=Image.new('RGB',(W,max(m.height for m in a)),'red');x=0
for m in a: o.paste(m,(x,0)); x+=m.width+20
o=o.resize((min(2000,W),int(o.height*min(1,2000/W))));o.save(f'../tmp/{sys.argv[1]}.png')
P
