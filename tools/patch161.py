#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.61 (Nam 2026-12-23: "Trong các phần có attribute tướng giờ có bổ sung thêm nam và nữ, ví dụ như triệu hồi"):
a Nam / Nữ filter next to the stat sort in the officer lists: Tướng page, Trang bị > Tướng ta, Xuất chinh, Triệu tập.
One setting A.gx ('' all, 'm' men, 'w' women) shared by these lists; tapping the lit button again shows everyone.
Danh sách tướng (title) already had Tất cả / Nam / Nữ (v1.40); Đòi nhân vật already has a Nữ sort.
usage: patch161.py <in> <out> <ver>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# helpers, next to STATS_VI
rep("const STATS_VI = ['Thống', 'Võ', 'Trí', 'Chính', 'Mị'];",
    "const STATS_VI = ['Thống', 'Võ', 'Trí', 'Chính', 'Mị'];\n"
    "// v1.61 (Nam): Nam / Nữ filter in the officer lists, one setting for all of them\n"
    "const gxOk = id => !A.gx || (A.gx === 'w') === !!A.D.officers[id]?.f;\n"
    "const gxChips = t => `<span class=\"gxs\">${[['m', 'Nam'], ['w', 'Nữ']].map(([k, l]) => `<button class=\"gx${A.gx === k ? ' on' : ''}\" data-a=\"gx\" data-v=\"${k}\" data-t=\"${t}\">${l}</button>`).join('')}</span>`;")
rep("  .sort2 .on { background: #5a2a12; color: #ffeec4; }",
    "  .sort2 .on { background: #5a2a12; color: #ffeec4; }\n"
    "  .gxs { display: inline-flex; gap: 3px; } .gxs .gx { padding: 4px 7px; border-radius: 5px; border: 1px solid #8a5a2a; background: #f6e6c4; font-weight: 700; color: #4a2c10; font-size: 13px; }\n"
    "  .gxs .gx.on { background: #7a1f3d; color: #ffeef4; border-color: #7a1f3d; }\n"
    "  .atktools .gxs .gx { padding: 3px 6px; }")

# Tướng page
rep("  let list = base.filter(o => g.f === 'idle' ? !o.task : true);",
    "  let list = base.filter(o => (g.f === 'idle' ? !o.task : true) && gxOk(o.id));")
rep("""data-a="of-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}
    <label class="cty">""", """data-a="of-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}${gxChips('of')}
    <label class="cty">""")

# Trang bị > Tướng ta
rep("""data-a="eq-s" data-v="${i}">${l}${si === i ? ' ▾' : ''}</button>`).join('')}</div><div class="eq-list">`);""",
    """data-a="eq-s" data-v="${i}">${l}${si === i ? ' ▾' : ''}</button>`).join('')}${gxChips('eq')}</div><div class="eq-list">`);""")
rep("  const rows = offs.map(o => ({ o, n: itemsOf(st, o.id).length })).sort(",
    "  const rows = offs.filter(o => gxOk(o.id)).map(o => ({ o, n: itemsOf(st, o.id).length })).sort(")

# Xuất chinh
rep("  const list = idle.slice().sort((a, b) => stat(D, b.id, sk) - stat(D, a.id, sk));",
    "  const list = idle.filter(o => gxOk(o.id) || g.ids.includes(o.id)).sort((a, b) => stat(D, b.id, sk) - stat(D, a.id, sk));")
rep("""data-a="atk-sort" data-v="${k}">${l} ▾</button>`).join('')}</div>`;""",
    """data-a="atk-sort" data-v="${k}">${l} ▾</button>`).join('')}${gxChips('atk')}</div>`;""")

# Triệu tập
rep("  const list = pool.filter(o => !g.city || o.city === g.city).sort(",
    "  const list = pool.filter(o => (!g.city || o.city === g.city) && (gxOk(o.id) || g.ids.includes(o.id))).sort(")
rep("""<button class="mini mpk" data-a="mvp" data-v="cl">${gi('world', 'ii')} Chọn trên bản đồ</button></div>`;""",
    """<button class="mini mpk" data-a="mvp" data-v="cl">${gi('world', 'ii')} Chọn trên bản đồ</button>${gxChips('cl')}</div>`;""")

# action
rep("    case 'cl-sort': A.cl.sort = v; A.cl.scroll = 0; openCall(A.cl.to); break;",
    "    case 'cl-sort': A.cl.sort = v; A.cl.scroll = 0; openCall(A.cl.to); break;\n"
    "    case 'gx': { A.gx = A.gx === v ? '' : v; const t = b.dataset.t;\n"
    "      if (t === 'atk' && A.atk) { A.atk.scroll = 0; openAttack(A.atk.from); }\n"
    "      else if (t === 'cl' && A.cl) { A.cl.scroll = 0; openCall(A.cl.to); }\n"
    "      else { draw(); $('#sheetbody .nt-body') && ($('#sheetbody .nt-body').scrollTop = 0); }\n"
    "      break; }")

s, k = re.subn(r"const GAME_VER = '[^']*'", f"const GAME_VER = '{ver}'", s)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
print('ok', ver)
