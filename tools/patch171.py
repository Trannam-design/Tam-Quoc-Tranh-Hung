#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.71 (Nam 2026-12-25: "Tạm tắt thông báo của các tính năng mượn vợ"): lending notices are off until switched on in Ủy nhiệm
("Thông báo mượn vợ", st.lendMsg). While off: no requests from the player's own people (nobody loses loyalty over an unseen one),
no request windows, no lines in the monthly report; lending by hand answers with a short toast; a Đô đốc may still lend, silently.
usage: patch171.py <in> <out> <ver>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


rep("const lendOf = (st, w) =>", """// the player's notices about lending are off unless he switched them on
const lendQuiet = st => st.lendMsg !== true;
// open requests are taken back without any loss of loyalty
function lendHush(st) { if (!lendQuiet(st)) return; st.scenes = []; st.offers = (st.offers || []).filter(x => x.kind !== 'lend'); }
const lendOf = (st, w) =>""")
rep("    say(W.fac, t);\n  }\n  st.lend = [];", "    if (W.fac !== st.player || !lendQuiet(st)) say(W.fac, t);\n  }\n  st.lend = [];")
rep("  st.scenes = [];\n  // a request left", "  st.scenes = []; lendHush(st);\n  // a request left")
rep("    const me = f.id === st.player;\n    for (const [p, find] of [[me ? LEND.askP", "    const me = f.id === st.player;\n    if (me && lendQuiet(st)) continue;\n    for (const [p, find] of [[me ? LEND.askP")
rep("    if (judge) (st.nowLog", "    if (judge && !lendQuiet(st)) (st.nowLog")
rep("""  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: t });
  closeModal(); if (A.sheet) A.sheet.keepScroll = true; draw(); saveGame(st, 'auto'); openScene(q, said, t);""", """  const quiet = lendQuiet(st);
  if (!quiet) (st.nowLog = st.nowLog || []).push({ fac: st.player, text: t });
  closeModal(); if (A.sheet) A.sheet.keepScroll = true; draw(); saveGame(st, 'auto');
  if (quiet) toast(t); else openScene(q, said, t);""")
rep("  h += `<div class=\"sec2\"><div class=\"rib2\">Đô đốc <small>${L.length}/${B.delegation.max}</small></div>`;", """  h += `<div class="sec2"><div class="rib2">Thông báo</div><div class="dg2"><span class="p">${ntIco('flag')}</span><span class="t"><b>Thông báo mượn vợ</b><small>${lendQuiet(st) ? 'Đang tắt: không ai đến thỉnh cầu' : 'Đang bật: hiện thỉnh cầu và báo cáo hằng tháng'}</small></span><span class="b"><button class="sw2${lendQuiet(st) ? '' : ' on'}" data-a="lend-msg" aria-label="Bật tắt thông báo mượn vợ"></button></span></div></div>`;
  h += `<div class="sec2"><div class="rib2">Đô đốc <small>${L.length}/${B.delegation.max}</small></div>`;""")
rep("    case 'lend-ok':", "    case 'lend-msg': st.lendMsg = lendQuiet(st); lendHush(st); draw(); break;\n    case 'lend-ok':")
m = re.search(r"\nfunction startGame\((\w+)[^)]*\) \{\n", s)
s = s[:m.end()] + f"  lendHush({m.group(1)});\n" + s[m.end():]
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
