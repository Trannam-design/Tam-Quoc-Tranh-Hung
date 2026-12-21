import sys, numpy as np, onnxruntime as ort
from PIL import Image
ort.set_default_logger_severity(3)
sess = ort.InferenceSession('/tmp/fd/rfb320.onnx'); inp = sess.get_inputs()[0].name
def face(im):
    W, H = im.size; sc = min(320 / W, 240 / H); can = Image.new('RGB', (320, 240)); can.paste(im.resize((int(W * sc), int(H * sc))), (0, 0))
    a = (np.asarray(can).astype(np.float32) - 127) / 128; s, b = sess.run(None, {inp: a.transpose(2, 0, 1)[None]}); p = s[0, :, 1]; i = p.argmax()
    return (b[0, i] * np.array([320, 240, 320, 240]) / sc) if p[i] > .6 else None
def tall(im):
    W, H = im.size
    if W / H > 2 / 3:
        w = H * 2 / 3; f = face(im); cx = (f[0] + f[2]) / 2 if f is not None else W / 2
        l = min(max(0, cx - w / 2), W - w); im = im.crop((int(l), 0, int(l + w), H))
    return im
B = '/mnt/user-data/uploads/07. Tam quốc tranh hùng/game_data/duel/New folder (3)/'
J = {  # id: file, icon box, portrait box, battle box
 'O0133': ('Diêu Thuyền.png', (0, 0, 400, 551), (0, 556, 400, 1312), (404, 0, 1199, 1312)),
 'O1055': ('Triệu Phu Nhân.png', (0, 0, 591, 887), (593, 0, 1170, 887), (1172, 0, 1774, 887)),
 'O0185': ('Phục Thọ/198abee9-6475-4adb-904f-e1f01ed367f2.png', (0, 0, 714, 821), (731, 0, 1307, 821), (1327, 0, 1916, 821)),
 'O0014': ('O0014_BienPhuNhan_3/2a864c24-4632-4558-8555-1ef3daa5d367.png', (0, 0, 476, 819), (487, 0, 1350, 819), (1361, 0, 1920, 819)),
}
out = sys.argv[1]
for k, (f, ib, pb, bb) in J.items():
    im = Image.open(B + f).convert('RGB')
    ic = im.crop(ib); w, h = ic.size; s = min(w, h); ic.crop(((w - s) // 2, 0, (w - s) // 2 + s, s)).save(f'{out}/{k}_x_icon.png')
    tall(im.crop(pb)).save(f'{out}/{k}_x_portrait.png'); tall(im.crop(bb)).save(f'{out}/{k}_x_battle.png')
    print(k)
