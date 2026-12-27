#!/usr/bin/env python3
"""Icons of the vault treasures: a painted object of the project's icon sheet on the parchment of the item icons.
usage: mkicons.py <index.html> <icons_v2/sheet.png> <out dir>"""
import base64, io, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
html, sheet, out = sys.argv[1:4]
s = open(html, encoding='utf-8').read()
im, _ = json.JSONDecoder().raw_decode(s[s.index('const ITEM_IMG = ') + 17:])
A = np.stack([np.asarray(Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGB').resize((144, 144)))
              for k, v in im.items() if k[0] in 'WCT' and k[1] == '-'])
bg = Image.fromarray(np.percentile(A, 72, axis=0).astype('uint8'))   # the objects differ, the parchment stays
c = bg.filter(ImageFilter.GaussianBlur(9)); m = Image.new('L', (144, 144), 0); m.paste(255, (24, 24, 120, 120))
bg.paste(c, (0, 0), m.filter(ImageFilter.GaussianBlur(8)))
CELL = {'K-001': (4, 0), 'K-002': (0, 3), 'K-003': (1, 0), 'K-004': (5, 1), 'K-005': (1, 1), 'K-006': (0, 0), 'K-007': (2, 3),
        'K-008': (2, 5), 'K-009': (4, 2), 'K-010': (3, 4), 'K-011': (0, 4), 'K-012': (2, 4), 'K-013': (1, 3), 'K-014': (3, 2),
        'K-015': (0, 5), 'K-016': (1, 5), 'K-017': (5, 0), 'K-018': (5, 5), 'K-019': (4, 1)}
S = Image.open(sheet).convert('RGBA'); w, h = S.width / 6, S.height / 6
Path(out).mkdir(parents=True, exist_ok=True)
for k, (r, q) in CELL.items():
    o = S.crop((int(q * w), int(r * h), int((q + 1) * w), int((r + 1) * h)))
    a = np.asarray(o).copy(); al = a[..., 3].astype(int); al[al < 110] = 0; a[..., 3] = al
    o = Image.fromarray(a); o = o.crop(o.getchannel('A').filter(ImageFilter.MedianFilter(5)).getbbox()); o.thumbnail((112, 112), Image.LANCZOS)
    x, y = (144 - o.width) // 2, (144 - o.height) // 2
    p = bg.copy(); sh = Image.new('RGBA', p.size, (0, 0, 0, 0)); sh.paste((60, 25, 5, 150), (x + 3, y + 5), o.getchannel('A'))
    p.paste(sh, (0, 0), sh.filter(ImageFilter.GaussianBlur(3))); p.paste(o, (x, y), o)
    p.save(f'{out}/{k}.webp', quality=82)
