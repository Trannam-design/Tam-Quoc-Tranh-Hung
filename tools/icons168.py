# v1.68 (Nam 2026-12-25): "Icon thì có thể cắt trực tiếp từ ảnh ... lấy từ ngực trở lên" / "Các ảnh icon xem lại vì nó được cắt từ ngực trở lên"
# -> every woman's icon is cut again from her default portrait, from just below the chest up (bust() in women147.py; Nam 08:09 "Hãy cắt từ ngực dưới trở lên").
# v1.71 (Nam 2026-12-25 "Icon nữ tướng là từ phần cổ thôi"): same run, bust() now frames from the neck up.
# PICK = women whose icon comes from another portrait (Nam: Thái Diễm portrait 6; v1.74 Hoàng Nguyệt Anh portrait 6 "làm ảnh icon có ngực").
# v1.73 (Nam 2026-12-26 "Cho 2 chế độ icon có ngực và không có ngực ... bật tắt", "mặc định là từ ngực"): ART_IC = chest up (default), ART_IC2 = neck up.
# usage: python3 tools/icons168.py in.html out.html
import sys, re, json, importlib.util
src, dst = sys.argv[1:3]
code = open('tools/women147.py', encoding='utf8').read()
code = code[:code.index('args = sys.argv[1:]')]   # only the helpers (face, bust)
ns = {}; exec(code, ns)
s = open(src, encoding='utf8').read()
i = s.index('window.__TQ_DATA__=') + 19; D, _ = json.JSONDecoder().raw_decode(s[i:])
g = lambda n: json.loads(re.search(r'const %s = (\{.*?\});' % n, s).group(1))
IC, HAS, FULL = g('ART_IC'), g('ART_HAS'), g('ART_FULL'); IC2 = {}
PICK = {'O0029': 'art/fp/O0029_6.webp', 'O0323': 'art/fp/O0323_6.webp'}   # Nam 2026-12-26: Hoàng Nguyệt Anh icon from portrait 6
# v1.96 (Nam 2026-12-30 "rà soát lại các ảnh nữ nhân vật tôi muốn từ phần ngực dưới trở lên"): default portrait seen from behind / lying / face only
# -> icon from a front-facing portrait (or the battle picture when every portrait is from behind). Defaults Nam picked as "chính" (Cam PN) kept.
PICK.update({'O0374': 'art/fp/O0374_2.webp', 'O0818': 'art/fb/O0818.webp', 'O0145': 'art/fp/O0145_10.webp', 'O9706': 'art/fp/O9706_6.webp',
             'O0044': 'art/fb/O0044.webp', 'O0831': 'art/fp/O0831_2.webp', 'O1364': 'art/fp/O1364_2.webp', 'O0826': 'art/fp/O0826_5.webp',
             'O9709': 'art/fp/O9709_13.webp', 'O0014': 'art/fp/O0014_12.webp', 'O0027': 'art/fb/O0027.webp', 'O0136': 'art/fp/O0136_2.webp',
             'O0983': 'art/fp/O0983_9.webp', 'O0579': 'art/fp/O0579_5.webp'})
# v1.98 (Nam 2026-12-30 "Kiếm ảnh nào có ngực mà cắt. Ưu tiên mấy ảnh có kính"): close-ups where the chest square did not fit -> a picture where it fits, glasses first
PICK.update({'O0145': 'art/fp/O0145_3.webp', 'O1071': 'art/fp/O1071_2.webp', 'O0850': 'art/fb/O0850.webp', 'O9709': 'art/fp/O9709_4.webp',
             'O9715': 'art/fp/O9715_3.webp', 'O0441': 'art/fb/O0441_6.webp', 'O0489': 'art/fb/O0489_12.webp', 'O0555': 'art/fb/O0555.webp',
             'O0607': 'art/fp/O0607_27.webp', 'O0983': 'art/fp/O0983_2.webp'})
# v1.99 (Nam 2026-12-30, his own list "Thay ảnh khác của icon ..."): number = portrait, "cđ n" = battle picture n. Hoàng Nguyệt Anh kept (Nam: "Icon hna hiện tại ok r").
# Tân Hiến Anh 9 = portrait 9 after her portrait 5 became the default (slots 6+ unchanged). Lưu Mạn 1 / Tiểu Kiều 1 = default portrait.
def _f(o, k, n): return f"art/f{k}/{o}{'' if n == 1 else '_%d' % n}.webp"
PICK.update({'O0006': _f('O0006', 'p', 3), 'O0692': _f('O0692', 'b', 1), 'O9716': _f('O9716', 'p', 2),
             'O1113': _f('O1113', 'p', 2), 'O1129': _f('O1129', 'p', 15), 'O0528': _f('O0528', 'b', 1), 'O0231': _f('O0231', 'b', 1),
             'O0021': _f('O0021', 'p', 15), 'O0193': _f('O0193', 'p', 7), 'O0578': _f('O0578', 'p', 6), 'O1364': _f('O1364', 'b', 22),
             'O0983': _f('O0983', 'p', 14), 'O0278': _f('O0278', 'p', 3), 'O0828': _f('O0828', 'p', 10), 'O0441': _f('O0441', 'p', 1),
             'O0847': _f('O0847', 'p', 9), 'O0029': _f('O0029', 'p', 6), 'O0579': _f('O0579', 'p', 1), 'O1049': _f('O1049', 'p', 5)})
# v2.05: Nam's files "Icon và chân dung" (Đinh Phu Nhân, now her default portrait) and "chân dung và icon" (Nghiêm Thị, now portrait 3)
PICK.pop('O0136', None); PICK['O0897'] = _f('O0897', 'p', 3)
# v2.06 (Nam 2026-12-31 "thay các icon cắt ra từ các ảnh chân dung"): icons from portraits. Vương Dị "Chân dung chính và icon" = portrait 6;
# Tập Thị / Ngô Hiện default seen from behind -> front portrait 4 (Ngô Hiện with glasses); Thái Uyển "cd và icon chính" is her default now.
# Từ Phu Nhân, Lục Úc Sinh (glasses), Phan Thục (glasses) back from battle pictures to portraits. Tào Tiết keeps a battle picture (both portraits from behind).
PICK.pop('O0027', None)
PICK.update({'O0765': _f('O0765', 'p', 6), 'O0818': _f('O0818', 'p', 4), 'O0808': _f('O0808', 'p', 4), 'O0850': _f('O0850', 'p', 1),
             'O0489': _f('O0489', 'p', 25), 'O0555': _f('O0555', 'p', 22)})
PICK['O0044'] = _f('O0044', 'b', 2)   # v2.08 Nam "lấy icon tào tiết từ ảnh cđ 2"
def top_sq(frac):   # close-up portrait where the usual chest framing stops at the collarbone: full-width square from frac x height down
    def f(path):
        import io, base64
        from PIL import Image
        im = Image.open(path).convert('RGB'); W, H = im.size; S = min(W, H); t = min(int(H * frac), H - S)
        b = io.BytesIO(); im.crop((0, t, S, t + S)).resize((112, 112), Image.LANCZOS).save(b, 'WEBP', quality=82)
        return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    return f
TOP = {'O0323': top_sq(.2)}   # Hoàng Nguyệt Anh portrait 6 is a close-up: "icon có ngực" needs the square lower
n = 0
for o in D['officers']['officers']:
    oid = o['id']
    if not o.get('f') or 'p' not in HAS.get(oid, ''): continue
    src_ = PICK.get(oid) or f"art/{'f' if 'p' in FULL.get(oid, '') else ''}p/{oid}.webp"
    IC[oid] = TOP[oid](src_) if oid in TOP else ns['bust'](src_); IC2[oid] = ns['bust'](src_, 'neck'); n += 1
m = re.search(r'const ART_IC = (\{.*?\});', s)
s = s[:m.start(1)] + json.dumps(IC, separators=(',', ':')) + s[m.end(1):]
m = re.search(r'const ART_IC2 = (\{.*?\});', s)
J = json.dumps(IC2, separators=(',', ':'))
s = s[:m.start(1)] + J + s[m.end(1):] if m else s.replace('const ART_IC = ', f'const ART_IC2 = {J};\nconst ART_IC = ', 1)
open(dst, 'w', encoding='utf8').write(s); print('icons', n)
