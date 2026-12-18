# Cut whole buttons (picture + baked text + frame) with transparent outside, from Nam's artboards
from PIL import Image, ImageFilter
import numpy as np
from collections import deque
def cutout(im, box, bgtest, pad=0, keep_size=False):
    c = im.crop(box).convert('RGB'); a = np.asarray(c).astype(int); H, W = a.shape[:2]
    bg = bgtest(a)
    seen = np.zeros((H, W), bool); q = deque()
    for y in range(H):
        for x in (0, W - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = 1; q.append((y, x))
    for x in range(W):
        for y in (0, H - 1):
            if bg[y, x] and not seen[y, x]: seen[y, x] = 1; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny, nx = y+dy, x+dx
            if 0 <= ny < H and 0 <= nx < W and bg[ny, nx] and not seen[ny, nx]: seen[ny, nx] = 1; q.append((ny, nx))
    al = Image.fromarray(((~seen) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out = c.convert('RGBA'); out.putalpha(al)
    return out if keep_size else out.crop(out.getbbox())
def dark_bg(a):  # artboard's dark brown backdrop: not gold, fairly dark or greyish
    L = a.mean(2); sat = a.max(2) - a.min(2)
    gold = (a[..., 0] > 150) & (a[..., 1] > 95) & (a[..., 0] - a[..., 2] > 55)
    return ~gold & ((L < 120) | (sat < 45))
def white_bg(a): return a.min(2) > 225
def black_bg(a): return a.max(2) < 40

def cut_rr(im, box, r_frac=0.12, chamfer=False, thr=0.25):
    from PIL import ImageDraw
    c = im.crop(box).convert('RGB'); a = np.asarray(c).astype(int)
    gold = (a[..., 0] > 140) & (a[..., 1] > 90) & (a[..., 0] - a[..., 2] > 50)
    cols = gold.mean(0); rows = gold.mean(1)
    xs = np.where(cols > thr * cols.max())[0]; ys = np.where(rows > thr * rows.max())[0]
    x0, x1, y0, y1 = xs[0], xs[-1] + 1, ys[0], ys[-1] + 1
    c = c.crop((x0, y0, x1, y1)); W, H = c.size; r = int(min(W, H) * r_frac)
    S = 4; m = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(m)
    if chamfer:
        k = r * S; d.polygon([(k, 0), (W*S-k, 0), (W*S, k), (W*S, H*S-k), (W*S-k, H*S), (k, H*S), (0, H*S-k), (0, k)], fill=255)
    else: d.rounded_rectangle((0, 0, W*S-1, H*S-1), radius=r*S, fill=255)
    m = m.resize((W, H), Image.LANCZOS); out = c.convert('RGBA'); out.putalpha(m); return out
