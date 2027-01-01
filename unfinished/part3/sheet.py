"""sheet.py DAY [name...]: the pictures of a day's pages side by side, to look at: 1440 wide four to a sheet, 390 wide five. Into out_DAY/sheets/."""
import glob, re, sys
from pathlib import Path
from PIL import Image
P = Path('/tmp/claude-0/s/023438141657/scratchpad/past'); day, want = sys.argv[1], sys.argv[2:]
src, out = P / f'out_{day}/look', P / f'out_{day}/sheets'; out.mkdir(exist_ok=True)
names = sorted({re.sub(r'-\d+$', '', f.stem) for f in src.glob('*.png')})
for n in names:
    if want and not any(n.startswith(w) for w in want): continue
    fs = sorted(src.glob(n + '-*.png'), key=lambda f: int(f.stem.rsplit('-', 1)[1]))
    wide = n.endswith('1440'); per, cols, z = (4, 2, .66) if wide else (5, 5, 1)
    for i in range(0, len(fs), per):
        im = [Image.open(f).convert('RGB') for f in fs[i:i + per]]
        w, h = int(im[0].width * z), int(im[0].height * z); rows = (len(im) + cols - 1) // cols
        s = Image.new('RGB', (cols * (w + 8), rows * (h + 8)), (255, 0, 120))
        for j, x in enumerate(im): s.paste(x.resize((w, h), Image.LANCZOS), ((j % cols) * (w + 8), (j // cols) * (h + 8)))
        s.save(out / f'{n}-{i // per + 1}.png')
print(len(list(out.glob('*.png'))), 'sheets')
