#!/usr/bin/env python3
"""v1.53: Nam's own Chiêu hiền / Kết bái pictures (ChieuHien_512, KetBai_512) placed in the bottom-bar tile frame
(tools/img153/*.png, built from the v1.52 tiles: old picture painted over with the lacquer colour, label kept).
usage: icons153.py <in> <out>"""
import base64, io, re, sys
from pathlib import Path
from PIL import Image
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
for k in ('t_chieuhien', 't_ketbai'):
    b = io.BytesIO(); Image.open(Path(__file__).parent / 'img153' / f'{k}.png').save(b, 'WEBP', quality=90, method=6)
    s, n = re.subn(r'UIP2\.%s = "data:image/[a-z]+;base64,[^"]*";' % k, f'UIP2.{k} = "data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}";', s)
    assert n == 1, k
open(dst, 'w', encoding='utf-8').write(s)
