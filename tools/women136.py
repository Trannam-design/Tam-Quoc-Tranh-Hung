# v1.32 (Nam 23:27): a character taken from "duel\New folder (2)" uses ONLY that folder's 3 images
# (icon, portrait, 3rd = battle); icon re-cut to the framing of the old officer icons (face ~43% wide, centred).
# Portrait/battle framed like women128 (true 2:3, face width 26% / 19%, face top 15% / 14%).
# usage: python3 women136.py in.html out.html ver
import sys, re, json, base64, io
import numpy as np, onnxruntime as ort
from PIL import Image
ort.set_default_logger_severity(3)
sess = ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def face(im):
    W, H = im.size; sc = min(320 / W, 240 / H); can = Image.new('RGB', (320, 240)); can.paste(im.resize((int(W * sc), int(H * sc))), (0, 0))
    a = (np.asarray(can).astype(np.float32) - 127) / 128; s, b = sess.run(None, {inp: a.transpose(2, 0, 1)[None]}); p = s[0, :, 1]; i = p.argmax()
    assert p[i] > .6
    return b[0, i] * np.array([320, 240, 320, 240]) / sc
A = '/tmp/art2/'; CD = A + 'TamQuoc_ChanMat_DieuThuyen/ChanMat_DieuThuyen/'; KI = A + 'TamQuoc_ChestLevels/Batch_Kieu/'; HN = A + 'TamQuoc_HoangNguyetAnh_NewStyle/HoangNguyetAnh_NewStyle/'
SETS = {'O0133': (CD + 'DieuThuyen_icon.jpg', CD + 'DieuThuyen_seductive_portrait.jpg', CD + 'DieuThuyen_variation.jpg'),
        'O1072': (CD + 'ChanMat_icon.jpg', CD + 'ChanMat_ethereal_portrait.jpg', CD + 'ChanMat_variation.jpg'),
        'O0579': (KI + 'TieuKieu_icon.jpg', KI + 'TieuKieu_moderate_portrait.jpg', KI + 'TieuKieu_variation.jpg'),
        'O0323': (HN + 'HoangNguyetAnh_icon.jpg', HN + 'HoangNguyetAnh_portrait.jpg', HN + 'HoangNguyetAnh_battle.jpg')}
T = {'p': (.26, .15), 'b': (.19, .14)}
def frame(path, k):
    im = Image.open(path).convert('RGB'); W, H = im.size; x1, y1, x2, y2 = face(im); tw, tt = T[k]
    w = min(W, H / 1.5, (x2 - x1) / tw); h = w * 1.5
    x = min(max(0, (x1 + x2) / 2 - w / 2), W - w); y = min(max(0, y1 - tt * h - (y2 - y1) * .25), H - h)
    return im.crop((int(x), int(y), int(x + w), int(y + h))).resize((400, 600), Image.LANCZOS)
def icon(path):
    im = Image.open(path).convert('RGB'); W, H = im.size; x1, y1, x2, y2 = face(im)
    S = min(W, H, (x2 - x1) / .43); cx = (x1 + x2) / 2; cy = (y1 + y2) / 2
    l = min(max(0, cx - S / 2), W - S); t = min(max(0, cy - S * .47), H - S)
    b = io.BytesIO(); im.crop((int(l), int(t), int(l + S), int(t + S))).resize((112, 112), Image.LANCZOS).save(b, 'WEBP', quality=82)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf8').read()
def jget(name): m = re.search(r'const %s = (\{.*?\});' % name, s); return json.loads(m.group(1))
def jset(name, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % name, s); s = s[:m.start(1)] + json.dumps(v, **kw) + s[m.end(1):]
ic, has, rev = jget('ART_IC'), jget('ART_HAS'), jget('ART_REV')
for k, (fi, fp, fb) in SETS.items():
    frame(fp, 'p').save(f'art/p/{k}.webp', quality=82); frame(fb, 'b').save(f'art/b/{k}.webp', quality=82)
    ic[k] = icon(fi); has[k] = 'pb'; rev[k] = rev.get(k, 1) + 1; print(k)
jset('ART_IC', ic, separators=(',', ':')); jset('ART_HAS', has); jset('ART_REV', rev)
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
