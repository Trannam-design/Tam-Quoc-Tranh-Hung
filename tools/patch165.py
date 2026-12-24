#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.65 (Nam 2026-12-24, screenshots: "Tại sao tôi không tuyển quân được, lỗi màn hình kìa"):
- recruiting stopped below 50% of the population cap, and the cap grows with the city level, so a city that had just
  recruited or levelled up was locked for months. The floor is now 30% of the cap (tasks.recruit.popFloorShare),
  for the player and the computer alike.
- the reason says which limit was hit, with numbers and the months left, instead of "Hết sức chứa binh hoặc dân quá ít".
- Tướng chỉ đạo (Quốc sách) and Ban cho tướng (Trang bị): the v1.63 rule for Triệu tập rows also hit these rows
  (class "orow crow" inside .atklist); it now applies to .cllist only.
- Quân sự tab: "Tường thành 176 / 1.000" stays on one line.
usage: patch165.py <in> <out> <ver> [floor]"""
import re
import sys

src, dst, ver = sys.argv[1:4]
floor = sys.argv[4] if len(sys.argv) > 4 else '0.3'
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---- rule
rep('"popFloorShare":0.5,', f'"popFloorShare":{floor},')
rep("function checkTask(D, st, oid, t) {", """// v1.65: how many can still be recruited here: free barracks, and people above the floor
const recruitFloor = (B, c) => Math.ceil(B.tasks.recruit.popFloorShare * popCap(B, c));
const recruitRoom = (B, c) => Math.min(troopCap(B, c) - c.troops, c.pop - recruitFloor(B, c));
function recruitBlock(B, c) { // why nobody can be recruited, '' = possible
  const vi = x => x.toLocaleString('vi');
  if (recruitRoom(B, c) >= 100) return '';
  if (troopCap(B, c) - c.troops < 100) return `Thành đã đầy quân (tối đa ${vi(troopCap(B, c))})`;
  const need = recruitFloor(B, c) + 100, x = { ...c };
  let m = 0;
  while (x.pop < need && m < 60) { x.pop += Math.max(1, Math.round(popGrowth(B, x) / 12)); m++; }
  return `Dân ${vi(c.pop)}, cần ${vi(need)} mới tuyển được${m < 60 ? ` (khoảng ${m} tháng nữa)` : ''}`;
}
function checkTask(D, st, oid, t) {""")
rep("""      const room = Math.min(troopCap(B, c) - c.troops, c.pop - Math.ceil(B.tasks.recruit.popFloorShare * popCap(B, c)));
      return room < 100 ? fail('Hết sức chứa binh hoặc dân quá ít') : OK;""",
    "      const why = recruitBlock(B, c);\n      return why ? fail(why) : OK;")
rep("      const room = Math.min(troopCap(B, c) - c.troops, c.pop - Math.ceil(spec.popFloorShare * popCap(B, c)));",
    "      const room = recruitRoom(B, c);")
rep("Math.min(troopCap(B, c) - c.troops, c.pop - Math.ceil(B.tasks.recruit.popFloorShare * popCap(B, c))) - recPend;",
    "recruitRoom(B, c) - recPend;")

# ---- short labels on the Giao việc tiles
rep(" 'Hết sức chứa binh hoặc dân quá ít': 'Hết sức chứa',", "")
rep("function tkShort(x) { return TK_SHORT[x] || x; }",
    "function tkShort(x) { return TK_SHORT[x] || (/^Thành đã đầy quân/.test(x) ? 'Đã đầy quân' : /^Dân .*mới tuyển được/.test(x) ? 'Dân quá ít' : x); }")

# ---- rows
s, k = re.subn(r"\.atklist \.orow\.crow(?=[ ,])", ".cllist .orow.crow", s)
assert k == 4, k
rep(".tdlist .tdnone .gi { width: 28px; height: 28px; }", """.tdlist .tdnone .gi { width: 28px; height: 28px; }
.tdlist .tdrow b { font-size: 16px; color: inherit; } .tdlist .tdrow b small { line-height: 1.25; } .tdlist .tdrow i { font-size: 14px; white-space: nowrap; }
.tdlist .tdrow img, .eqgive .orow.crow .pt img { width: 100%; height: 100%; object-fit: cover; }
.eqgive .orow.crow .pt { flex: none; }""")
rep(".nt-body:has(.dr2) > .nt-sec:first-child .nt-bar .bt { font-size: 14.5px; }",
    ".nt-body:has(.dr2) > .nt-sec:first-child .nt-bar .bt { font-size: 14.5px; }\n"
    "  @media (min-width: 410px) { .nt-body:has(.dr2) > .nt-sec:first-child .nt-bar .bt { white-space: nowrap; letter-spacing: -.2px; gap: 3px; } }")

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
