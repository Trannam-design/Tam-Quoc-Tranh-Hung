# v1.41 (Nam): pictures cut at the edge -> "thu gọn": the figure is scaled down inside the 400x600 frame and the free space
# is filled with a blurred, darkened, enlarged copy of the same picture. Optional: cut N source pixels off the top first
# (a strip of another picture), an optional crop box 'l,t,r,b' of the source, and a horizontal anchor (0 = left, .5 = centre, 1 = right).
# usage: python3 shrink141.py in.html out.html ver  "<id> <p|b> <src.png> <scale> <ax> <ay> <cut_top>" ...
import sys, re, json
from PIL import Image, ImageFilter, ImageEnhance
src, dst, ver, *jobs = sys.argv[1:]
s = open(src, encoding='utf8').read()
m = re.search(r'const ART_REV = (\{.*?\});', s); rev = json.loads(m.group(1))
for job in jobs:
    oid, kind, path, sc, ax, ay, cut, *box = job.split('|'); box = box[0] if box else ''
    sc, ax, ay, cut = float(sc), float(ax), float(ay), int(cut)
    im = Image.open(path).convert('RGB')
    if box: im = im.crop(tuple(int(v) for v in box.split(',')))
    if cut: im = im.crop((0, cut, im.width, im.height))
    W, H = 400, 600
    # background: cover-fit, blurred, darker
    k = max(W / im.width, H / im.height) * 1.15
    bg = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = ImageEnhance.Brightness(bg.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)).enhance(.85)
    # figure: contain-fit * scale
    k = min(W / im.width, H / im.height) * sc
    fg = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = round((W - fg.width) * ax), round((H - fg.height) * ay)
    # soft edge so the seam to the blurred fill is not a hard line
    mask = Image.new('L', fg.size, 255); e = 28
    from PIL import ImageDraw
    d = ImageDraw.Draw(mask)
    for t in range(e):
        a = int(255 * (t + 1) / (e + 1))
        if x > 0: d.line([(t, 0), (t, fg.height)], fill=a)
        if x + fg.width < W: d.line([(fg.width - 1 - t, 0), (fg.width - 1 - t, fg.height)], fill=a)
        if y > 0: d.line([(0, t), (fg.width, t)], fill=a)
        if y + fg.height < H: d.line([(0, fg.height - 1 - t), (fg.width, fg.height - 1 - t)], fill=a)
    bg.paste(fg, (x, y), mask)
    bg.save(f'art/{kind}/{oid}.webp', quality=82)
    rev[oid] = rev.get(oid, 1) + 1; print(oid, kind, fg.size, (x, y))
s = s[:m.start(1)] + json.dumps(rev) + s[m.end(1):]
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
