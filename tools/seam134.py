# v1.31: remove strips of a neighbouring picture baked into the top/bottom of some art (art/b mostly),
# then refit to 400x600 (horizontal crop centred on the face when one is found). Uses /tmp/fd/rfb320.onnx.
import numpy as np, os, json, sys
from PIL import Image
import onnxruntime as ort
ort.set_default_logger_severity(3)
sess = ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def facex(im):
    W, H = im.size; sc = min(320 / W, 240 / H); can = Image.new('RGB', (320, 240)); can.paste(im.resize((int(W * sc), int(H * sc))), (0, 0))
    a = (np.asarray(can).astype(np.float32) - 127) / 128; s, b = sess.run(None, {inp: a.transpose(2, 0, 1)[None]}); p = s[0, :, 1]; i = p.argmax()
    return None if p[i] < .6 else float((b[0, i, 0] + b[0, i, 2]) / 2 * 320 / sc)
def seams(a):
    d = np.abs(a[1:] - a[:-1]); frac = (d > 28).mean(1); H = a.shape[0]; t, b = 0, H
    for r in range(4, int(H * .4)):
        if frac[r] > .45 and frac[r] > 4 * np.median(frac[max(0, r - 20):r + 20]): t = r + 3
    for r in range(int(H * .6), H - 1):
        if frac[r] > .45 and frac[r] > 4 * np.median(frac[max(0, r - 20):r + 20]): b = min(b, r - 1)
    return t, b
fixed = []
for t in 'pb':
    for f in sorted(os.listdir(f'art/{t}')):
        p = f'art/{t}/{f}'; im = Image.open(p).convert('RGB'); a = np.asarray(im.convert('L')).astype(int)
        top, bot = seams(a)
        if top == 0 and bot == a.shape[0]: continue
        im = im.crop((0, top, im.width, bot)); h = im.height; w = round(h * 2 / 3)
        cx = facex(im); cx = im.width / 2 if cx is None else cx
        x = int(max(0, min(im.width - w, cx - w / 2)))
        im.crop((x, 0, x + w, h)).resize((400, 600), Image.LANCZOS).save(p, quality=82)
        fixed.append(t + '/' + f[:5] + f' {top}-{bot}')
print(len(fixed), fixed)
