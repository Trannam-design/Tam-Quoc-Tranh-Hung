#!/usr/bin/env python3
"""Icons of the v1.86 treasures: 15 drawn in icons.html (rendered by Chromium), 9 recoloured from the painted item icons.
usage: mkicons.py <index.html> <out dir>   (writes bg.png next to icons.html: the parchment of the item icons)"""
import base64, io, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
html, out = sys.argv[1], Path(sys.argv[2]).resolve(); HERE = Path(__file__).resolve().parent; out.mkdir(exist_ok=True, parents=True)
s = open(html, encoding='utf-8').read()
im, _ = json.JSONDecoder().raw_decode(s[s.index('const ITEM_IMG = ') + 17:])
load = lambda k: Image.open(io.BytesIO(base64.b64decode(im[k].split(',')[1]))).convert('RGB').resize((144, 144))
bg = Image.fromarray(np.percentile(np.stack([np.asarray(load(k)) for k in im if k[0] in 'WCT' and k[1] == '-']), 72, axis=0).astype('uint8'))
m = Image.new('L', (144, 144), 0); m.paste(255, (24, 24, 120, 120)); bg.paste(bg.filter(ImageFilter.GaussianBlur(9)), (0, 0), m.filter(ImageFilter.GaussianBlur(8)))
bg.save(HERE / 'bg.png')
# source, tint (r,g,b), which pixels: 'cool' = greys only, 'all' = everything that is not parchment
RE = {'U-001': ('W-007', (120, 235, 190), 'cool'), 'U-002': ('W-037', (255, 120, 80), 'cool'), 'U-003': ('W-037', (120, 165, 255), 'cool'),
      'U-004': ('M-007', (255, 205, 90), 'cool'), 'U-005': ('M-012', (205, 170, 130), 'cool'), 'U-008': ('T-034', (110, 140, 235), 'all'),
      'U-009': ('T-009', (190, 90, 70), 'all'), 'U-010': ('C-005', (215, 90, 235), 'cool'), 'U-011': ('T-027', (120, 215, 170), 'all')}
B = np.asarray(bg).astype(float)
for k, (src, tint, how) in RE.items():
    a = np.asarray(load(src)).astype(float); g = a @ [.3, .59, .11]; sat = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1)
    w = np.clip((.5 - sat) / .2, 0, 1) if how == 'cool' else np.clip((np.abs(a - B).max(2) - 45) / 45, 0, 1)
    w[:9] = w[-9:] = 0; w[:, :9] = w[:, -9:] = 0
    w = np.asarray(Image.fromarray((w * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))) / 255.
    t = np.array(tint, float); c = np.clip(g[..., None] / 255 * t * 1.25 + (g[..., None] / 255) ** 3 * 90, 0, 255)
    Image.fromarray((a * (1 - w[..., None] * .8) + c * w[..., None] * .8).astype('uint8')).save(out / f'{k}.webp', quality=84)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1152,height:1200}}}});
await p.goto('file://{HERE}/icons.html');await p.waitForTimeout(400);for(const e of await p.$$('svg[id]')){{const id=await e.getAttribute('id');await e.screenshot({{path:process.argv[2]+'/'+id+'.png'}});}}await b.close();}})();"""
with tempfile.TemporaryDirectory() as t:
    (Path(t) / 'r.cjs').write_text(js); subprocess.run(['node', f'{t}/r.cjs', t], check=True)
    for f in Path(t).glob('*.png'): Image.open(f).convert('RGB').resize((144, 144), Image.LANCZOS).save(out / f'{f.stem}.webp', quality=84)
