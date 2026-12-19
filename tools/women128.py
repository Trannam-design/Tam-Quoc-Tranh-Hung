import sys, json, os
src = open('/home/user/repo/tools/proc2.py').read(); src = src[:src.index('rep = dict')]
os.environ['WOMEN'] = '1'
sys.argv = ['x', '/tmp/art2women.json', '/home/user/repo/index.html', '/tmp/sq2/o']; g = {}; exec(src, g)
Image = g['Image']
T = {'p': (.26, .15), 'b': (.19, .14)}
todo = {('O1135','p'),('O1135','b')}
ids = 'O1135 O0963 O0711 O0193 O0847 O1018 O1113 O0688 O0042 O0802 O0051 O0897'.split()
todo = {(o, k) for o in ids for k in 'pb'} | {('O0323', 'b')}
os.makedirs('/tmp/sq2/new/p', exist_ok=True); os.makedirs('/tmp/sq2/new/b', exist_ok=True)
for (oid, k), r in g['best'].items():
    if (oid, k) not in todo: continue
    im = Image.open(r['path']).convert('RGB'); W, H = im.size
    f = g['face_x'](im)
    tw, tt = T[k]
    fwpx = f[2] * W
    w = min(W, H / 1.5, fwpx / tw); h = w * 1.5
    x = min(max(0, f[0] * W - w / 2), W - w)
    y = min(max(0, f[4] * H - tt * h), H - h)
    out = im.crop((int(x), int(y), int(x + w), int(y + h))).resize((400, 600), Image.LANCZOS)
    out.save(f'/tmp/sq2/new/{k}/{oid}.webp', quality=82)
    print(oid, k, round(f[2], 3), 'crop w', int(w), 'of', W)
