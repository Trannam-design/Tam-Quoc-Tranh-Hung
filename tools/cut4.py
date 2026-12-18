# v1.01: cut Nam's new icon/button sheets into PNGs (whole: picture + baked text + frame). Usage: python3 -I cut4.py SRC_DIR OUT_DIR
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut3 import cutout, cut_rr
import numpy as np
from PIL import Image
S, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
L = lambda f: Image.open(os.path.join(S, f)).convert('RGB')
def main_only(im):  # keep the largest opaque component (drops bits of neighbouring art and stray parchment)
    from collections import deque
    a = np.asarray(im).copy(); op = a[..., 3] > 100; H, W = op.shape; lab = np.zeros((H, W), np.int32); n = 0; sizes = [0]
    for sy in range(H):
        for sx in range(W):
            if op[sy, sx] and not lab[sy, sx]:
                n += 1; lab[sy, sx] = n; q = deque([(sy, sx)]); c = 0
                while q:
                    y, x = q.popleft(); c += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < H and 0 <= nx < W and op[ny, nx] and not lab[ny, nx]: lab[ny, nx] = n; q.append((ny, nx))
                sizes.append(c)
    if n > 1:
        keep = lab == int(np.argmax(sizes))
        for _ in range(2):
            p = np.pad(keep, 1); keep = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        a[..., 3] = np.where(keep, a[..., 3], 0)
    out = Image.fromarray(a, 'RGBA'); return out.crop(out.getbbox())
def save(k, im):
    if not k.startswith(('k_', 'q_hoc', 'q_kinh', 'q_luong', 'q_trung', 'q_tan', 'q_phong', 'q_dac', 's_')): im = main_only(im)
    im.save(os.path.join(O, k + '.png'))
def near_bg(ref, tol=38):
    def f(a): return np.abs(a - np.array(ref)).sum(2) < tol
    return f
def corner_bg(im, box, tol=40):
    a = np.asarray(im.crop(box)).astype(int); ref = np.median(np.concatenate([a[:3].reshape(-1, 3), a[-3:].reshape(-1, 3), a[:, :3].reshape(-1, 3), a[:, -3:].reshape(-1, 3)]), 0)
    return near_bg(ref, tol)
def parch(a):  # parchment backdrop (warm, light) or its grey ink mountains; silver/white stays (R~B and very light)
    L_ = a.mean(2); sat = a.max(2) - a.min(2); warm = a[..., 0] - a[..., 2]
    return ((L_ > 150) & (sat < 100) & (warm > 12)) | ((sat < 36) & (L_ > 70) & (L_ < 185))
def octa(im, box, inner, k):  # flood-fill cutout united with a chamfered-rectangle mask (keeps silver frames)
    from PIL import ImageDraw, ImageChops
    out = cutout(im, box, parch, keep_size=True)
    x0, y0, x1, y1 = [v - o for v, o in zip(inner, (box[0], box[1], box[0], box[1]))]
    m = Image.new('L', out.size, 0); d = ImageDraw.Draw(m)
    d.polygon([(x0 + k, y0), (x1 - k, y0), (x1, y0 + k), (x1, y1 - k), (x1 - k, y1), (x0 + k, y1), (x0, y1 - k), (x0, y0 + k)], fill=255)
    a = ImageChops.lighter(out.getchannel('A'), m); out.putalpha(a); return out.crop(out.getbbox())
qs = L('qs.png')
QX = [(48, 272), (288, 514), (530, 756), (773, 999), (1016, 1243), (1259, 1487), (1502, 1730)]
for k, (x0, x1) in zip(['hoc', 'kinh', 'luong', 'trung', 'tan', 'phong', 'dac'], QX):
    save('q_' + k, cut_rr(qs, (x0, 108, x1, 348), r_frac=.08, chamfer=True))
save('q_go', cutout(qs, (36, 470, 640, 640), parch))
for k, b in zip(['n', 's', 'p', 'd'], [(664, 500, 934, 608), (934, 498, 1212, 610), (1212, 500, 1480, 608), (1480, 500, 1742, 608)]):
    save('q_go_' + k, cut_rr(qs, b, r_frac=.16, chamfer=True, thr=.15) if k == 'd' else cutout(qs, b, parch))
save('r_gold', cutout(qs, (765, 690, 1005, 832), parch))
save('r_food', cutout(qs, (1028, 680, 1258, 836), parch))
sc = L('scroll.png'); save('r_rp', cutout(sc, (0, 0, sc.width, sc.height), lambda a: corner_bg(sc, (0, 0, sc.width, sc.height), 60)(a) | parch(a)))
cp = L('camp.png')
save('c_title', cutout(cp, (330, 4, 1372, 240), parch))
for k, b, i in zip(['easy', 'normal', 'hard', 'veryhard'], [(24, 212, 880, 500), (888, 212, 1754, 503), (20, 496, 880, 792), (888, 496, 1754, 852)],
                   [(36, 263, 870, 492), (899, 263, 1745, 495), (31, 531, 870, 782), (899, 531, 1745, 790)]):
    save('d_' + k, octa(cp, b, i, 24))
ci = L('city.png')
for k, b in zip(['pop', 'army', 'stab', 'gov', 'lvl'], [(34, 34, 152, 132), (156, 34, 266, 132), (281, 34, 394, 132), (401, 34, 514, 132), (516, 34, 632, 132)]):
    save('s_' + k, cut_rr(ci, b, r_frac=.1))
save('c_scen', cutout(ci, (20, 276, 632, 356), parch))
fr = L('frame.png')
ring = cutout(fr, (30, 40, 182, 168), parch, keep_size=True)
ra = np.asarray(ring).astype(int); H, W = ra.shape[:2]
gold = (ra[..., 0] > 150) & (ra[..., 1] > 95) & (ra[..., 0] - ra[..., 2] > 60)
cy, cx = H * .47, W * .5
for _ in range(3):  # refine centre/radii from the ring's inner gold edge along rays
    pts = []
    for t in np.linspace(0, 2 * np.pi, 180, endpoint=False):
        for r in range(8, int(min(H, W) * .6)):
            y, x = int(cy + r * np.sin(t)), int(cx + r * np.cos(t))
            if not (0 <= y < H and 0 <= x < W): break
            if gold[y, x]: pts.append((x, y)); break
    P = np.array(pts, float); cx, cy = (P[:, 0].max() + P[:, 0].min()) / 2, (P[:, 1].max() + P[:, 1].min()) / 2
    rx, ry = np.median(np.abs(P[:, 0] - cx)[np.abs(P[:, 1] - cy) < 6]), np.median(np.abs(P[:, 1] - cy)[np.abs(P[:, 0] - cx) < 6])
yy, xx = np.mgrid[:H, :W]; inside = ((xx - cx) / (rx + .5)) ** 2 + ((yy - cy) / (ry + .5)) ** 2 < 1
al = ra[..., 3].copy(); al[inside] = 0; rr = ring.copy(); rr.putalpha(Image.fromarray(al.astype(np.uint8))); rr = main_only(rr); save('f_ring', rr)
print('ring hole', round(cx, 1), round(cy, 1), round(rx, 1), round(ry, 1), rr.size, 'bbox off', rr.getbbox())
save('f_date', cutout(fr, (190, 36, 512, 164), parch))
tk = L('task.png')
TX = [(16, 512), (520, 1014), (1024, 1520)]; TY = [(164, 350), (358, 545), (553, 740), (748, 940)]
names = [['khaikhan', 'mocho', 'daptuong'], ['xaydung', 'tuyenquan', 'huanluyen'], ['dichuyen', 'vanbinh', 'ngoaigiao'], ['banthuong', 'muachuoc', 'chieuhien']]
for r, (y0, y1) in enumerate(TY):
    for c, (x0, x1) in enumerate(TX):
        save('k_' + names[r][c], cut_rr(tk, (x0, y0, x1, y1), r_frac=.07, chamfer=True))
print('ok', len(os.listdir(O)))
