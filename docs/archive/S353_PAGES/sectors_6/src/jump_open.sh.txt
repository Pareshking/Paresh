# every fold and row open, then the jump check: bash jump_open.sh widths [industry]
cd "$(dirname "$0")";python3 - "$2" <<'P'
import sys
h=open('../sectors.html').read();x=sys.argv[1] if len(sys.argv)>1 else ''
s="<script>addEventListener('load',()=>{"+("document.querySelector('#lv input[value=industry]').click();document.querySelector('.others')?.click();document.querySelector('.gap:not(.others)').click();" if x=='industry' else "document.querySelector('.others')?.click();")+"setTimeout(()=>{for(let i=0;i<2;i++)document.querySelectorAll('details').forEach(d=>{d.open=true;d.dispatchEvent(new Event('toggle'))})},250)})</script></body>"
open('../tmp/open.html','w').write(h.replace('</body>',s))
P
cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /tmp/claude-0/s/737984279691/scratchpad/studio/work/fin_sectors/tmp/open.html $1
