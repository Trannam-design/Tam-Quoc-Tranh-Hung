# v1.73 (Nam 2026-12-26): "Cho 2 chế độ icon có ngực và không có ngực của nữ tướng có thể bật tắt thay đổi được", "mặc định là từ ngực".
# ART_IC = women's icons from just below the chest up (default), ART_IC2 = from the neck up (tools/icons168.py makes both).
# A switch "Icon nữ: Ngực / Cổ" sits next to the Nam/Nữ chips (Tướng page) and in the title-screen Danh sách tướng; kept in tq_pref.icn.
# usage: python3 tools/patch173.py in.html out.html ver
import sys, re
src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
rep("  const own = ART_IC[id] || photoUrl(id);",
    "  const own = (ICN() === 'neck' && typeof ART_IC2 !== 'undefined' && ART_IC2[id]) || ART_IC[id] || photoUrl(id);")
rep("function portrait(id, cls = 'pt') {",
    "const ICN = () => window.__icn || (window.__icn = prefGet('icn') || 'chest');   // v1.73: women's icon framing (chest up default, neck up)\n"
    "const icnBtn = () => `<button class=\"icnb\" data-a=\"icn\">Icon: ${ICN() === 'neck' ? 'Cổ' : 'Ngực'}</button>`;\n"
    "function portrait(id, cls = 'pt') {")
rep("${gxChips('of')}", "${gxChips('of')}${icnBtn()}")
rep("""`<button class="${(g.gd || '') === k ? 'on' : ''}" data-a="ros-g" data-v="${k}">${l} <small>${n}</small></button>`).join('')}</div>""",
    """`<button class="${(g.gd || '') === k ? 'on' : ''}" data-a="ros-g" data-v="${k}">${l} <small>${n}</small></button>`).join('')}${icnBtn()}</div>""")
rep("    case 'ros-g':",
    "    case 'icn': { window.__icn = ICN() === 'neck' ? 'chest' : 'neck'; prefSet('icn', window.__icn);\n"
    "      if (document.querySelector('.roster')) { const y = document.querySelector('.roster').scrollTop; showRoster(); const r = document.querySelector('.roster'); if (r) r.scrollTop = y; }\n"
    "      else { if (A.sheet) A.sheet.keepScroll = true; draw(); } break; }\n"
    "    case 'ros-g':")
rep("</style>", ".icnb{font-size:11px;padding:3px 8px;margin-left:4px;border:1px solid #b08a3e;border-radius:10px;background:#f6ecd2;color:#5a2a12;white-space:nowrap}\n</style>")
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
