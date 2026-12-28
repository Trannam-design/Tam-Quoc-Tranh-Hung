#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-28: "Giảm việc tăng chỉ số của nhân vật nữ xuống. Tăng nhanh quá."
A wife of the ruler gained 6 to 10 points a year, nearly all of them from loans; now 1 to 2, her own work included.
usage: patch_nutang.py <index.html in> <out> <version>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    if s.count(old) != count:
        sys.exit(f'expected {count}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


rep("again: 1, per: 3, strong: 80,", "again: 1, per: 8, strong: 80,")
rep("gap: 12, perMax: 10,", "gap: 8, perMax: 20,")
rep("(hs[i] >= 90 ? 2 : hs[i] >= 80 ? 1 : 0)", "(hs[i] >= 90 ? 4 : hs[i] >= 80 ? 2 : 0)")
rep("  const pts = lendPts(D, h) + (top >= LEND.quick ? 1 : 0);", "  const pts = hs[i] >= 90 && top >= LEND.quick ? 2 : 1;   // v1.87 (Nam: too fast): two points only between two outstanding people")
rep("king: pts >= 4 ? 2 : 1,", "king: 1,")
rep("const lendPts = (D, h) => { const t = topStat(D, h); return t >= 95 ? 4 : t >= 90 ? 3 : t >= 80 ? 2 : 1; };\n", "")
rep("// every LEND.per stays: +1 to +4 in a random stat, more after an outstanding officer\n", "")
rep("gainStat(D, W, 1, 3 + Math.floor((Math.min(100, str) - LEND.strong) / 7))", "gainStat(D, W, 1, 1)")
rep("bù lại Võ tăng nhiều.", "bù lại Võ +1.")
rep("4 * p.pts / p.need", "16 * p.pts / p.need")
rep("Sau vài lần, nàng và quân chủ", "Sau nhiều lần, nàng và quân chủ", 2)
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
