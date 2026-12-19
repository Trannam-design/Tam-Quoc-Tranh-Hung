# v1.27: re-cut every ART_IC icon (112px) from its portrait art/p/<id>.webp, square, centred on the face
# (UltraFace /tmp/fd/rfb320.onnx). Old icons came from icon packs: some showed another face, had white
# edge stripes or cut faces. Output: /tmp/a7/new/<id>.webp + /tmp/a7/icons132.json {id: dataURL}
import onnxruntime as ort, numpy as np, os, json, base64, io, sys
from PIL import Image
REPO = '/home/user/repo'
sess = ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def detect(im):
    W, H = im.size; sc = min(320 / W, 240 / H); nw, nh = int(W * sc), int(H * sc)
    can = Image.new('RGB', (320, 240)); can.paste(im.resize((nw, nh)), (0, 0))
    a = (np.asarray(can).astype(np.float32) - 127) / 128
    s, b = sess.run(None, {inp: a.transpose(2, 0, 1)[None]}); p = s[0, :, 1]
    # best face in the upper 60% of the picture
    order = np.argsort(-p)
    for i in order[:50]:
        if p[i] < .4: break
        x1, y1, x2, y2 = b[0, i] * np.array([320, 240, 320, 240]) / sc
        if (y1 + y2) / 2 < H * .6 and x2 - x1 > W * .08: return float(p[i]), x1, y1, x2, y2
    return None
def trim(im):
    # drop bright/dark straight bands at the edges (separator lines baked into some art)
    a = np.asarray(im.convert('L')).astype(int); H, W = a.shape
    def band(prof, ref):
        n = 0
        for i in range(12):
            if abs(prof[i] - ref) > 45: n = i + 1
        return n
    l = band(a.mean(0), np.median(a.mean(0)[12:40])); r = band(a.mean(0)[::-1], np.median(a.mean(0)[::-1][12:40]))
    t = band(a.mean(1), np.median(a.mean(1)[12:40]))
    return im.crop((l, t, W - r, H)), (l, t, r)
out, log = {}, {}
ids = sorted(f[:-5] for f in os.listdir(REPO + '/art/p') if f.endswith('.webp'))
for k in ids:
    im = Image.open(f'{REPO}/art/p/{k}.webp').convert('RGB'); im, tr = trim(im); W, H = im.size
    f = detect(im)
    if f:
        _, x1, y1, x2, y2 = f; fw = x2 - x1; cx = (x1 + x2) / 2; cy = (y1 + y2) / 2
        S = min(W, max(fw * 2.3, W * .5)); top = cy - S * .46
    else:
        S = W * .8; cx = W / 2; top = H * .04
    l = max(0, min(cx - S / 2, W - S)); t = max(0, min(top, H - S))
    ic = im.crop((round(l), round(t), round(l + S), round(t + S))).resize((112, 112), Image.LANCZOS)
    ic.save(f'/tmp/a7/new/{k}.webp', quality=82)
    out[k] = 'data:image/webp;base64,' + base64.b64encode(open(f'/tmp/a7/new/{k}.webp', 'rb').read()).decode()
    log[k] = [bool(f), tr]
json.dump(out, open('/tmp/a7/icons132.json', 'w'))
json.dump(log, open('/tmp/a7/icons132_log.json', 'w'))
print(len(out), 'noface', [k for k, v in log.items() if not v[0]], 'trim', {k: v[1] for k, v in log.items() if any(v[1])})
