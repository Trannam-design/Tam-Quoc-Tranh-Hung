# v1.68 (Nam 2026-12-25): "Icon thì có thể cắt trực tiếp từ ảnh ... lấy từ ngực trở lên" / "Các ảnh icon xem lại vì nó được cắt từ ngực trở lên"
# -> every woman's icon is cut again from her default portrait, from just below the chest up (bust() in women147.py; Nam 08:09 "Hãy cắt từ ngực dưới trở lên").
# v1.71 (Nam 2026-12-25 "Icon nữ tướng là từ phần cổ thôi"): same run, bust() now frames from the neck up.
# PICK = women whose icon comes from another portrait (Nam: Thái Diễm portrait 6).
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
PICK = {'O0029': 'art/fp/O0029_6.webp'}
n = 0
for o in D['officers']['officers']:
    oid = o['id']
    if not o.get('f') or 'p' not in HAS.get(oid, ''): continue
    src_ = PICK.get(oid) or f"art/{'f' if 'p' in FULL.get(oid, '') else ''}p/{oid}.webp"
    IC[oid] = ns['bust'](src_); IC2[oid] = ns['bust'](src_, 'neck'); n += 1
m = re.search(r'const ART_IC = (\{.*?\});', s)
s = s[:m.start(1)] + json.dumps(IC, separators=(',', ':')) + s[m.end(1):]
m = re.search(r'const ART_IC2 = (\{.*?\});', s)
J = json.dumps(IC2, separators=(',', ':'))
s = s[:m.start(1)] + J + s[m.end(1):] if m else s.replace('const ART_IC = ', f'const ART_IC2 = {J};\nconst ART_IC = ', 1)
open(dst, 'w', encoding='utf8').write(s); print('icons', n)
