# v1.33: import an officer art set redrawn by ChatGPT to Nam's standard (icon 512², portrait/battle 2:3).
# Files in a folder, named O####_<Name>_icon.* / O####_<Name>_portrait*.* / O####_<Name>_battle*.*
# portrait/battle: centre-cropped to 2:3 if needed, resized to 400x600 (no re-framing, the source is already waist-up);
# icon: re-cut to the old icons' face framing (face ~43% wide, centred), 112px -> ART_IC;
# if the icon is drawn so close that the head can't fit, the icon is cut from the set's portrait instead.
# usage: python3 import137.py in.html out.html ver srcdir
import sys, re, os, json, base64, io
import numpy as np, onnxruntime as ort
from PIL import Image
ort.set_default_logger_severity(3)
sess = ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def face(im):
    W, H = im.size; sc = min(320 / W, 240 / H); can = Image.new('RGB', (320, 240)); can.paste(im.resize((int(W * sc), int(H * sc))), (0, 0))
    a = (np.asarray(can).astype(np.float32) - 127) / 128; s, b = sess.run(None, {inp: a.transpose(2, 0, 1)[None]}); p = s[0, :, 1]; i = p.argmax()
    assert p[i] > .6, 'no face'
    return b[0, i] * np.array([320, 240, 320, 240]) / sc
def tall(path):
    im = Image.open(path).convert('RGB'); W, H = im.size
    if abs(W / H - 2 / 3) > .01:
        if W / H > 2 / 3: w = H * 2 / 3; im = im.crop((int((W - w) / 2), 0, int((W + w) / 2), H))
        else: h = W * 1.5; im = im.crop((0, 0, W, int(h)))
    return im.resize((400, 600), Image.LANCZOS)
def icon(path, alt=None):
    im = Image.open(path).convert('RGB'); W, H = im.size; x1, y1, x2, y2 = face(im)
    S = (x2 - x1) / .43; cx = (x1 + x2) / 2; cy = (y1 + y2) / 2
    if S > min(W, H) and alt:  # icon drawn too close (v1.34, Trương Giác: top of the hair cut) -> cut it from the same set's portrait
        return icon(alt)
    S = min(W, H, S)
    l = min(max(0, cx - S / 2), W - S); t = min(max(0, cy - S * .47), H - S)
    b = io.BytesIO(); im.crop((int(l), int(t), int(l + S), int(t + S))).resize((112, 112), Image.LANCZOS).save(b, 'WEBP', quality=82)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
src, dst, ver, sd = sys.argv[1:5]
sets = {}
for f in sorted(os.listdir(sd)):
    m = re.search(r'(O\d{4})_.*?_(icon|portrait|battle)', f)
    if m: sets.setdefault(m.group(1), {})[m.group(2)] = os.path.join(sd, f)
s = open(src, encoding='utf8').read()
def jget(name): m = re.search(r'const %s = (\{.*?\});' % name, s); return json.loads(m.group(1))
def jset(name, v, **kw):
    global s; m = re.search(r'const %s = (\{.*?\});' % name, s); s = s[:m.start(1)] + json.dumps(v, **kw) + s[m.end(1):]
ic, has, rev = jget('ART_IC'), jget('ART_HAS'), jget('ART_REV')
for k, d in sets.items():
    if 'portrait' in d: tall(d['portrait']).save(f'art/p/{k}.webp', quality=82)
    if 'battle' in d: tall(d['battle']).save(f'art/b/{k}.webp', quality=82)
    if 'icon' in d: ic[k] = icon(d['icon'], d.get('portrait'))
    hv = has.get(k, '') + ('p' if 'portrait' in d else '') + ('b' if 'battle' in d else '')
    has[k] = ''.join(c for c in 'pb' if c in hv); rev[k] = rev.get(k, 1) + 1; print(k, sorted(d))
jset('ART_IC', ic, separators=(',', ':')); jset('ART_HAS', has); jset('ART_REV', rev)
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
