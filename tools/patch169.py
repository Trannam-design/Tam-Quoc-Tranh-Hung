#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.69 (Nam 2026-12-25: "Chỉnh tìm kiếm bây giờ lương và tiền tìm giá trị tương đương, tuy nhiên tỉ lệ ra tiền là 80/20"):
when a search ends in gold or food it is gold 80% / food 20% of the time (before 50/50, up to 90/10 for a clever searcher
in a realm with many officers), and both use one draw of 150-500; food = that × foodPerGold. Default 1 = the same number;
2 = the market's buying price (1.000 lương = 500 lượng). 72 games each, wins/losses: before 6/22, ×1 9/25, ×2 5/37
(the computer realms search a lot, so ×2 feeds them).
usage: patch169.py <in> <out> <ver> [foodPerGold]"""
import re
import sys

src, dst, ver = sys.argv[1:4]
FPG = sys.argv[4] if len(sys.argv) > 4 else '1'
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


rep('"foodRange":[100,300],"comment":"Nam (v0.3, v0.8)', '"goldChance":0.8,"foodPerGold":' + FPG + ',"_v169":"v1.69 (Nam): ra ngân lượng 80%, lương thảo 20%; '
    'giá trị ngang nhau, lương = ngân lượng × foodPerGold","comment":"Nam (v0.3, v0.8)')
rep("      const pGold = need < 0 ? 0.5 + 0.4 * smart : 0.5;\n", "")
rep("few officers (under 3 a city)\n      // -> twice the chance of finding talent; many (over 5 a city) -> mostly gold",
    "few officers (under 3 a city)\n      // -> twice the chance of finding talent; many (over 5 a city) -> less talent, so more gold and food")
a = s.index("      } else if (rand(st) < pGold) {\n")
end = "f.food += g; msg = `${who} tìm được ${g} lương`;\n      }\n"
b = s.index(end, a) + len(end)
s = s[:a] + """      } else {
        // v1.69 (Nam): gold 80% / food 20%, from the same draw
        const isGold = rand(st) < spec.goldChance;
        const g = searchThin(B, st, c.key, o.fac) * Math.max(spec.goldMin ?? 0, Math.min(spec.goldMax ?? Infinity, Math.round(randInt(st, ...spec.goldRange) * m * sk))) | 0;
        if (isGold) { f.gold += g; msg = `${who} tìm được ${g} lượng`; }
        else { const q = Math.round(g * spec.foodPerGold / 10) * 10; f.food += q; msg = `${who} tìm được ${q} lương`; }
      }
""" + s[b:]
rep("return `Tìm ngân lượng (150–500), lương hoặc nhân tài (${st})`;",
    "return `Tìm ngân lượng (${sp.goldMin}–${sp.goldMax}), lương (${fmt(sp.goldMin * sp.foodPerGold)}–${fmt(sp.goldMax * sp.foodPerGold)}) hoặc nhân tài (${st})`;")

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
