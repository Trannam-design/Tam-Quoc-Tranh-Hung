#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.63 (Nam 2026-12-23, screenshot of Triệu tập: "Bị lỗi hiển thị icon rồi. Ngoài ra trong phần này cho thêm mục tất cả.
Ví dụ sau khi chọn nữ xong có thể chọn tất cả nữ"):
- the phone rule `.crow { display: flex }` / `.crow img { 64x48 contain }` (made for city rows) also hit the Triệu tập rows
  (class "orow crow"): portraits slid out of their circle and the numbers stopped lining up under Thống Võ Trí Chính Mị.
  Rows of Triệu tập get their own stronger rules back.
- Triệu tập: "Tất cả" ticks every officer now shown (after Nam/Nữ, city and name search); tapped again it unticks them.
  With more than 6 chosen, the chosen names fold into one line "Đã chọn N tướng" with Xem / Ẩn.
- children born in a save before a same-named officer was added (Tào Anh, Viên Anh in v1.57) are renamed on load
  to a free name of the same family, so two people never share one name.
usage: patch163.py <in> <out> <ver>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


rep(".atkhead.crow i.srt.on { background: #7a2412; color: #fff3d6; }",
    ".atkhead.crow i.srt.on { background: #7a2412; color: #fff3d6; }\n"
    "/* v1.63: the phone rules for city rows (.crow flex, .crow img 64x48) must not reach the officer rows */\n"
    ".atklist .orow.crow, .atkhead.crow { display: grid !important; grid-template-columns: 20px 30px minmax(0, 1fr) repeat(5, 24px) !important; gap: 3px; width: auto; padding: 5px 6px; border-bottom: 1px solid #e0cba3; text-align: initial; }\n"
    ".atklist .orow.crow .pw img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; flex: none; }\n"
    ".atklist .orow.crow b { font-size: 14px; color: inherit; }\n"
    ".atklist .orow.crow b small { font-size: 10.5px; color: #7a5f3a; }\n"
    ".clpk { display: flex; align-items: center; gap: 6px; margin: 4px 0; font-size: 14px; } .clpk b { flex: 1; }\n"
    ".atktools .mini.clall { white-space: nowrap; }\n"
    "#modal .atktools:has(#clq) { flex-wrap: wrap; } #clq { flex: 1 1 100%; }")

# picked chips fold when many
rep("""  h += `<div class="atkpicked">${g.ids.map(id => `<button class="dgchip" data-a="cl-unoff" data-v="${id}">${esc(D.officers[id].n)} ✕</button>`).join('') || `<span class="muted small">${pool.length} tướng rảnh ở các thành khác có thể gọi về</span>`}</div>`;""",
    """  const chipsH = `<div class="atkpicked">${g.ids.map(id => `<button class="dgchip" data-a="cl-unoff" data-v="${id}">${esc(D.officers[id].n)} ✕</button>`).join('') || `<span class="muted small">${pool.length} tướng rảnh ở các thành khác có thể gọi về</span>`}</div>`;
  h += g.ids.length > 6 ? `<div class="clpk"><b>Đã chọn ${g.ids.length} tướng</b><button class="mini" data-a="cl-pk">${g.pk ? 'Ẩn ▴' : 'Xem ▾'}</button><button class="mini" data-a="cl-none">Bỏ chọn hết</button></div>${g.pk ? chipsH : ''}` : chipsH;""")
rep("""<button class="mini mpk" data-a="mvp" data-v="cl">${gi('world', 'ii')} Chọn trên bản đồ</button>${gxChips('cl')}</div>`;""",
    """<button class="mini mpk" data-a="mvp" data-v="cl">${gi('world', 'ii')} Chọn trên bản đồ</button>${gxChips('cl')}<button class="mini clall" data-a="cl-allv">Tất cả</button></div>`;""")
rep("    case 'cl-sort': A.cl.sort = v; A.cl.scroll = 0; openCall(A.cl.to); break;",
    "    case 'cl-sort': A.cl.sort = v; A.cl.scroll = 0; openCall(A.cl.to); break;\n"
    "    case 'cl-allv': { const vis = [...document.querySelectorAll('.cllist .orow:not([hidden]) input[data-a=\"cl-off\"]')].map(x => x.value);\n"
    "      const g = A.cl; if (!g) break; const all = vis.length && vis.every(id => g.ids.includes(id));\n"
    "      g.ids = all ? g.ids.filter(id => !vis.includes(id)) : [...new Set([...g.ids, ...vis])]; openCall(g.to); break; }\n"
    "    case 'cl-pk': if (A.cl) { A.cl.pk = !A.cl.pk; openCall(A.cl.to); } break;\n"
    "    case 'cl-none': if (A.cl) { A.cl.ids = []; openCall(A.cl.to); } break;")

# kids renamed when their name is taken by an officer added later
rep("  for (const k of st.kids || []) { D.officers[k.id] = k; ch = true; }\n  if (ch) D._kin = null;",
    "  for (const k of st.kids || []) { D.officers[k.id] = k; ch = true; }\n"
    "  // v1.63: a child born before a same-named officer was added gets a free name of the same family\n"
    "  const taken = new Set(Object.values(D.officers).filter(o => !o.kid).map(o => o.n));\n"
    "  for (const k of st.kids || []) if (taken.has(k.n)) {\n"
    "    const sur = SUR2.find(x => k.n.startsWith(x + ' ')) || k.n.split(' ')[0], used = new Set(Object.values(D.officers).map(o => o.n));\n"
    "    const nn = (k.f ? KID_F : KID_M).map(x => `${sur} ${x}`).find(n => !used.has(n));\n"
    "    k.n = nn || k.n + ' (con)';\n"
    "  }\n"
    "  if (ch) D._kin = null;")

s, k = re.subn(r"const GAME_VER = '[^']*'", f"const GAME_VER = '{ver}'", s)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
print('ok', ver)
