#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-30: "Thêm phần tung tin đồn, giảm sĩ khí và trị an, ly gián giảm trung thành, có thể làm nhiều lần, tướng
trí thấp hoặc quan hệ thấp dễ bị ly gián". Two officer tasks, rumor and sow (rules: dat_kegian/engine.js, window: ui.js);
computer realms use them too. Button pictures: dat_kegian/icons.py.
usage: patch_kegian.py <index.html in> <out> <version, plain digits>"""
import base64
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat_kegian')
rd = lambda n: open(os.path.join(here, n), encoding='utf-8').read()
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- data
rep('"diplo":{"cost":0,"stat":"CHA"', '"rumor":{"cost":300,"stat":"INT"},"sow":{"cost":300,"stat":"INT"},"diplo":{"cost":0,"stat":"CHA"')
rep('"desc":"Mua chuộc tướng địch: cơ hội ×1,3"', '"desc":"Mua chuộc và ly gián tướng địch: cơ hội ×1,3"')
rep('"desc":"Mua chuộc tướng địch ×1,6; chiêu hiền ×1,3"', '"desc":"Mua chuộc tướng địch ×1,6, ly gián ×1,3; chiêu hiền ×1,3"')
rep('địch mua chuộc khó hơn 70%"', 'địch mua chuộc, ly gián khó hơn 70%"')

# ---- engine
rep("'build', 'bribe', 'diplo'];\n", "'build', 'bribe', 'diplo', 'rumor', 'sow'];\n")
rep("const MOVEMENT = new Set(['move', 'transport', 'attack']);", rd('engine.js') + "const MOVEMENT = new Set(['move', 'transport', 'attack']);")
rep("const cheerOf = (B, st, c) => (cheerLeft(st, c) ? B.sinks.cheer.morale : 0);",
    "const cheerOf = (B, st, c) => (cheerLeft(st, c) ? B.sinks.cheer.morale : 0) - rumorOf(st, c);   // rumours weigh on it too")
rep("    case 'diplo': {\n      const { fac, kind, arg } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf || ",
    "    case 'rumor': case 'sow': return plotCheck(D, st, o, t);\n    case 'diplo': {\n      const { fac, kind, arg } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf || ")
rep("    case 'diplo': {\n      const { fac, kind, arg } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf?.alive)",
    "    case 'rumor': case 'sow': { const x = plotResolve(D, st, o, t); msg = x.msg; other = x.other; plotWon = !!x.win; break; }\n"
    "    case 'diplo': {\n      const { fac, kind, arg } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf?.alive)")
rep("    else if (t.type === 'bribe' && other) gm = growAdd(D, st, oid, 'i', 2);",
    "    else if (t.type === 'bribe' && other) gm = growAdd(D, st, oid, 'i', 2);\n    else if (plotWon) gm = growAdd(D, st, oid, 'i', 1);")
rep("        if (tg) { plan.unshift({ type: 'bribe', target: tg.x.id }); bribed = true; }\n      }\n",
    "        if (tg) { plan.unshift({ type: 'bribe', target: tg.x.id }); bribed = true; }\n      }\n"
    "      if ((!scope.cities || scope.ai) && !plotted && (plotDo.me || plotDo.ai) && stat(D, o.id, 'INT') >= 60) {\n"
    "        const t = plotAi(D, st, fid, S, o, c, spare, plotDo);\n        if (t) { plan.unshift(t); plotted = true; }\n      }\n")
rep("  let bribed = false;\n", "  let bribed = false, plotted = false;\n  const plotDo = plotRoll(st, S);\n")
rep("    c.stability = Math.round(c.stability < target ? Math.min(target, c.stability + step) : Math.max(target, c.stability - step));\n",
    "    c.stability = Math.round(c.stability < target ? Math.min(target, c.stability + step) : Math.max(target, c.stability - step));\n"
    "    if (c.rm) { c.rm.v = rumorOf(st, c) - PLOT.rumor.heal; if (c.rm.v <= 0) delete c.rm; }\n")

rep("  delete o._ref;\n  if (t.done) { o.task = null; return null; }", "  delete o._ref;\n  let plotWon = false;\n  if (t.done) { o.task = null; return null; }")

# ---- interface
rep("  fought: ['⚔️', 'Đã xuất chinh'],", "  rumor: ['🗣️', 'Tung tin đồn'], sow: ['🎭', 'Ly gián'],\n  fought: ['⚔️', 'Đã xuất chinh'],")
rep("['persuade', 'reward', 'bribe', 'diplo', 'move']", "['persuade', 'reward', 'bribe', 'rumor', 'sow', 'diplo', 'move']")
rep("['Nhân tài và ngoại giao', ['search', 'persuade', 'reward', 'bribe', 'diplo']]", "['Nhân tài và ngoại giao', ['search', 'persuade', 'reward', 'diplo']], ['Kế sách với địch', ['bribe', 'rumor', 'sow']]")
rep("bribe: 'k_muachuoc',", "bribe: 'k_muachuoc', rumor: 'k_tungtin', sow: 'k_lygian',")
rep("bribe: 'off', diplo: 'off',", "bribe: 'off', rumor: 'off', sow: 'off', diplo: 'off',")
rep("bribe: 'gold', diplo: 'world',", "bribe: 'gold', rumor: 'flag', sow: 'officers', diplo: 'world',")
rep("build: 'build', bribe: 'gold',\n", "build: 'build', bribe: 'gold', rumor: 'flag', sow: 'persuade',\n")
rep("    case 'bribe': return 'chọn tướng';\n", "    case 'bribe': case 'sow': return 'chọn tướng';\n    case 'rumor': return 'chọn thành';\n")
rep("    case 'diplo': return 'Tặng ngân lượng, xin", "    case 'rumor': return 'Thành địch kề bên giảm trị an và sĩ khí (Trí)';\n    case 'sow': return 'Tướng địch ở thành kề giảm trung thành với chúa công (Trí)';\n    case 'diplo': return 'Tặng ngân lượng, xin")
rep("  if (type === 'diplo') return Object.values(st.factions)",
    "  if (type === 'rumor') return D.adj[o.city].filter(k => st.cities[k].owner && st.cities[k].owner !== st.player);\n"
    "  if (type === 'sow') return D.adj[o.city].filter(k => st.cities[k].owner && st.cities[k].owner !== st.player).flatMap(plotKnown).map(x => x.id).sort((a, b) => sowChance(D, st, oid, b) - sowChance(D, st, oid, a));\n"
    "  if (type === 'diplo') return Object.values(st.factions)")
rep("if (['build', 'bribe', 'diplo'].includes(type) && !needs.some(", "if (['build', 'bribe', 'rumor', 'sow', 'diplo'].includes(type) && !needs.some(")
rep(": type === 'bribe' ? 'Không có tướng địch dễ lôi kéo' : 'Chưa thể đi sứ' }", ": type === 'bribe' ? 'Không có tướng địch dễ lôi kéo' : PLOTS.has(type) ? 'Đang hòa hoãn' : 'Chưa thể đi sứ' }")
rep("const ppl = ['persuade', 'bribe', 'reward'].includes(type);", "const ppl = ['persuade', 'bribe', 'sow', 'reward'].includes(type);")
rep("type === 'bribe' ? 'Dễ lôi kéo' : 'Mặc định', list.length", "type === 'bribe' ? 'Dễ lôi kéo' : type === 'sow' ? 'Dễ ly gián' : 'Mặc định', list.length")
rep("    } else if (D.cities[t]) {\n      const c = st.cities[t], f = c.owner && st.factions[c.owner];\n      const army",
    "    } else if (type === 'sow') {\n      const so = st.officers[t], w = sowWhy(D, st, t);\n"
    "      label = `${portrait(t)}<div><b>${esc(D.officers[t].n)}</b> ${skillTag(t)}<span>${esc(st.factions[so.fac].name)} · ${esc(cname(D, so.city))} · Trí ${stat(D, t, 'INT')} · TT ${Math.round(so.loy)} (−${sowLoss(D, st, t)})${w.length ? ' · ' + w.join(', ') : ''} · cơ hội ${Math.round(sowChance(D, st, oid, t) * 100)}%</span>`;\n"
    "      r = checkTask(D, st, oid, { type, target: t });\n"
    "    } else if (type === 'rumor') {\n      const c = st.cities[t], q = rumorHit(D, oid);\n"
    "      label = `<div><b>${esc(cname(D, t))}</b><span>${esc(st.factions[c.owner].name)} · trị an ${c.stability} (−${q.stab}) · sĩ khí ${100 + cheerOf(B, st, c)} (−${q.mor}) · cơ hội ${Math.round(rumorChance(D, st, oid, t) * 100)}%</span>`;\n"
    "      r = checkTask(D, st, oid, { type, target: t });\n"
    "    } else if (D.cities[t]) {\n      const c = st.cities[t], f = c.owner && st.factions[c.owner];\n      const army")
rep("<b>Tấn công thành này</b></button></div>`;", "<b>Tấn công thành này</b></button></div>${plotButtons(key)}`;")
rep("['s_stab', 'Trị an', c.stability], ['s_lvl'", "['s_stab', 'Trị an', c.stability + (rumorOf(st, c) ? ` <small class=\"pln\">sĩ khí −${rumorOf(st, c)}</small>` : '')], ['s_lvl'")
rep("function openAssign(oid, pre) {", rd('ui.js') + "function openAssign(oid, pre) {")
rep("    case 'ocard': openOff(v); break;",
    "    case 'ocard': openOff(v); break;\n"
    "    case 'plot': { const [t, k, id] = v.split(':'); plotOpen(t, k, id); break; }\n"
    "    case 'plot-t': if (A.plot) { A.plot.target = v || null; A.plot.res = []; A.plot.ids = []; A.plot.fresh = true; openPlot(); } break;\n"
    "    case 'plot-o': if (A.plot) { const g = A.plot; g.ids = g.ids.includes(v) ? g.ids.filter(x => x !== v) : [...g.ids, v]; openPlot(); } break;\n"
    "    case 'plot-go': plotGo(); break;")
rep("""    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button>${(hf =>""",
    """    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button>${o?.st === 'active' && o.fac && !mine && fac?.ruler !== oid && husbandOf(st, oid) !== fac?.ruler && adjMine(o.city).length ? `<button class="parch-btn" data-a="plot" data-v="sow:${o.city}:${oid}">Ly gián</button>` : ''}${(hf =>""")
rep("Tướng trung thành thấp dễ bị địch mua chuộc hoặc bỏ sang địch.</li>", "Tướng trung thành thấp dễ bị địch mua chuộc hoặc bỏ sang địch.</li>\n    <li>Chạm vào thành địch kề bên để <b>Tung tin đồn</b> (giảm trị an, sĩ khí) hoặc <b>Ly gián</b> (giảm trung thành của tướng). Làm được nhiều lần; tướng Trí thấp, trung thành thấp dễ mắc kế. Địch cũng dùng với ta: lo Trị an, Khao quân, Ban thưởng để chống lại.</li>")
rep("|ban thưởng|mua chuộc|ra mắt/i]", "|ban thưởng|mua chuộc|ly gián|tin đồn|ra mắt/i]")
pic = {k: base64.b64encode(open(os.path.join(here, k + '.webp'), 'rb').read()).decode() for k in ('k_tungtin', 'k_lygian')}
rep("const uB = (k, l) =>", ''.join(f"UIP2.{k} = 'data:image/webp;base64,{v}';\n" for k, v in pic.items()) + "const uB = (k, l) =>")
i = s.rindex('</style>', 0, s.index('<script>window.__TQ_DATA__='))
s = s[:i] + rd('style.css') + s[i:]

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
