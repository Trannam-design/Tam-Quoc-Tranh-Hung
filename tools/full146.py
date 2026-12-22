# v1.46: large pictures (768x1152) for the full-screen view of women: art/fp (portrait), art/fb (battle) from the import folders.
# usage: python3 full146.py in.html out.html dir1 [dir2 ...]   (later dirs win; files O####_*_portrait/battle.*)
import sys, os, re, json
from PIL import Image
src, dst, *dirs = sys.argv[1:]
def tall(path):
    im = Image.open(path).convert('RGB'); W, H = im.size
    if abs(W / H - 2 / 3) > .01:
        if W / H > 2 / 3: w = H * 2 / 3; im = im.crop((int((W - w) / 2), 0, int((W + w) / 2), H))
        else: im = im.crop((0, 0, W, int(W * 1.5)))
    return im.resize((768, 1152), Image.LANCZOS)
sets = {}
for d in dirs:
    for f in sorted(os.listdir(d)):
        m = re.search(r'(O\d{4})_.*?_(portrait|battle)', f)
        if m: sets.setdefault(m.group(1), {})[m.group(2)] = os.path.join(d, f)
s = open(src, encoding='utf8').read()
m = re.search(r'const ART_FULL = (\{.*?\});', s); full = json.loads(m.group(1)) if m else {}
for k, d in sets.items():
    if 'portrait' in d: tall(d['portrait']).save(f'art/fp/{k}.webp', quality=80)
    if 'battle' in d: tall(d['battle']).save(f'art/fb/{k}.webp', quality=80)
    full[k] = ''.join(c for c in 'pb' if c in full.get(k, '') + ('p' if 'portrait' in d else '') + ('b' if 'battle' in d else ''))
J = 'const ART_FULL = ' + json.dumps(full, separators=(',', ':')) + ';'
s = s[:m.start()] + J + s[m.end():] if m else s.replace('const ART_BASE =', J + '\nconst ART_BASE =', 1)
open(dst, 'w', encoding='utf8').write(s); print(len(full))
