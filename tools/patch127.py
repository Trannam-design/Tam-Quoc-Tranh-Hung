# v1.23: Giao việc buttons equal size and captions not cut.
# - k_congtrinh / k_timkiem / k_trian were wider (3.1-3.2:1) than the other
#   banners (2.65:1) -> seam-carved to 260x98 outside the title text (/tmp/k2/sc.py).
# - .tki fixed aspect 260/98; captions wrap to at most 2 centred lines,
#   long reasons shortened for the button only.
import sys, re, base64, io
from PIL import Image
p = sys.argv[1]; src = sys.argv[2]
s = open(p, encoding='utf-8').read()
for k in ['k_congtrinh', 'k_timkiem', 'k_trian']:
    b = io.BytesIO(); Image.open(f'{src}/{k}.png').save(b, 'WEBP', quality=88, method=6)
    u = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    s, n = re.subn(r'("%s":")data:image/webp;base64,[A-Za-z0-9+/=]+' % k, lambda m: m.group(1) + u, s)
    assert n == 1, k
old = '.tk.k .tki { width: 100%; height: auto; display: block;'
assert s.count(old) == 1
s = s.replace(old, '.tk.k .tki { width: 100%; height: auto; aspect-ratio: 260 / 98; object-fit: fill; display: block;')
css = ('\n.tk.k .tks { white-space: normal; text-align: center; line-height: 12px; flex-wrap: wrap; overflow: hidden; max-height: 24px; padding: 0 2px; }'
       '\n.tk.k .tks.no { font-size: 10.5px; }'
       '\n.tk.k { justify-content: flex-start; }\n')
anchor = '.tk.k.off .tkf { filter: grayscale(.9); opacity: .5; }'
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + css)
old = "<small class=\"tks${ok ? '' : ' no'}\">${sub}</small>"
assert s.count(old) == 1
s = s.replace(old, "<small class=\"tks${ok ? '' : ' no'}\">${ok ? sub : tkShort(sub)}</small>")
fn = ("const TK_SHORT = { 'Quân đã huấn luyện tối đa': 'Đã luyện tối đa', 'Không có tướng địch dễ lôi kéo': 'Không ai dễ lôi kéo',"
      " 'Hết sức chứa binh hoặc dân quá ít': 'Hết sức chứa', 'Chưa xây được công trình nào': 'Chưa xây được', 'Thành không có quân': 'Không có quân' };\n"
      "function tkShort(x) { return TK_SHORT[x] || x; }\n")
s = s.replace('function tkFace(t, sub, ok) {', fn + 'function tkFace(t, sub, ok) {', 1)
assert s.count("const GAME_VER = '1.22'") == 1
s = s.replace("const GAME_VER = '1.22'", "const GAME_VER = '1.23'")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
