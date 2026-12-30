#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-30: elite units of the Three Kingdoms (Hổ Báo kỵ, Bạch Nhĩ binh, Hãm Trận Doanh...): raised and improved
with gold, dear to keep, they change a battle to a certain degree; computer realms have them too.
usage: patch_tinhnhue.py <index.html in> <out> <version>"""
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat_tinhnhue')
rd = lambda n: open(os.path.join(here, n), encoding='utf-8').read()
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- engine
rep('// ---------- random events ----------', rd('engine.js') + '// ---------- random events ----------')
rep("+ facFx(CUR_ST, CUR_ST?.officers?.[ids[0]]?.fac, key)) : 0);", "+ facFx(CUR_ST, CUR_ST?.officers?.[ids[0]]?.fac, key) + eliteTop(CUR_ST, ids, key)) : 0);")
rep("  techMonth(D, st, say, rep, opts);   // v0.53\n", "  techMonth(D, st, say, rep, opts);   // v0.53\n  eliteMonth(D, st, say, opts);\n")
rep("      const odds = Number.isFinite(res.r) ? ",
    "      const elA = eliteFought(D, st, DA.ids, t.pos, res.atkLost / Math.max(1, troops), true), elD = DA.defIds.length ? eliteFought(D, st, DA.defIds, null, res.win ? 0.6 : res.defLost / Math.max(1, res.defLost + tc.troops)) : [], elN = L => L.map(k => ELITE[k].n).join(', ');\n"
    "      const elT = (elA.length ? ` · ${elN(elA)} xung trận` : '') + (elD.length ? ` · địch có ${elN(elD)}` : '');\n"
    "      const odds = Number.isFinite(res.r) ? ")
rep("        for (const x of army) x.city = tc.key;\n", "        for (const x of army) x.city = tc.key;\n        eliteEnter(st, o.fac, elA, tc.key);\n")
rep("    if (!factionCities(st, loser).length) st.factions[loser].alive = false;", "    if (!factionCities(st, loser).length) { st.factions[loser].alive = false; if (fac) exodus += eliteSpoil(st, loser, fac); }")
rep("địch mất ${res.defLost.toLocaleString('vi')}` + hero + conT : hero + conT;", "địch mất ${res.defLost.toLocaleString('vi')}` + elT + hero + conT : elT + hero + conT;")

# ---- interface
rep("// ---- v1.52 (Nam): Chiêu hiền page:", rd('ui.js') + "// ---- v1.52 (Nam): Chiêu hiền page:")
rep("    if (k === 'equip') return ntHead(", "    if (k === 'elite') return ntHead('ĐỘI TINH NHUỆ', 'nt-back') + '<div class=\"nt-body\">' + elitePage(t) + '</div>';\n    if (k === 'equip') return ntHead(")
rep("    h += `<div class=\"cheer1\">${cheerBtn(key)}</div>`;", "    h += eliteBox(key);\n    h += `<div class=\"cheer1\">${cheerBtn(key)}</div>`;")
rep("    case 'ocard': openOff(v); break;",
    "    case 'ocard': openOff(v); break;\n"
    "    case 'el-info': eliteInfo(v); break;\n"
    "    case 'el-page': openPage('elite', v); A.sheetBack = { kind: 'city', key: v, tab: 'mil' }; break;\n"
    "    case 'el-ask': eliteAsk(v, b.dataset.k); break;\n"
    "    case 'el-raise': { const r = eliteRaise(st, st.player, v, b.dataset.k); r.ok ? eliteDone(`Đã lập ${ELITE[v].n}, tháng sau sẵn sàng`) : toast(r.reason); break; }\n"
    "    case 'el-up': { const r = eliteUp(st, st.player, v); r.ok ? eliteDone(`${ELITE[v].n} lên cấp ${ELV[st.elite[st.player][v].lv - 1]}`) : toast(r.reason); break; }\n"
    "    case 'el-move': eliteMovePick(v); break;\n"
    "    case 'el-move-go': { const r = eliteMove(st, st.player, b.dataset.k, v); r.ok ? eliteDone(`${ELITE[b.dataset.k].n} lên đường tới ${D.cities[v].name.vi}`) : toast(r.reason); break; }\n"
    "    case 'el-drop': modal(`<div class=\"ribbon\"><b>Giải tán ${esc(ELITE[v].n)}?</b></div><p class=\"tls\">Quân phí và mọi cấp đã nâng sẽ mất. Muốn có lại phải lập từ đầu.</p><div class=\"actions\"><button class=\"parch-btn\" data-a=\"close\">Giữ lại</button><button class=\"endturn\" data-a=\"el-drop-go\" data-v=\"${v}\">Giải tán</button></div>`); break;\n"
    "    case 'el-drop-go': eliteDrop(st, st.player, v); eliteDone(`Đã giải tán ${ELITE[v].n}`); break;")
# money shown to the player
rep("- u.gold - adminOf(B, D, cs) - salary, goldNet: market - u.gold - adminOf(B, D, cs), salary,", "- u.gold - adminOf(B, D, cs) - eliteKeep(st, st.player) - salary, goldNet: market - u.gold - adminOf(B, D, cs) - eliteKeep(st, st.player), salary,")
rep(".gold - adminOf(B, D, cs);\n", ".gold - adminOf(B, D, cs) - eliteKeep(st, st.player);\n", 2)
rep("${lr('castle', `Cai quản ${cs.length} thành`", "${eliteKeep(st, st.player) ? lr('troops', 'Quân phí đội tinh nhuệ', '−' + fmt(eliteKeep(st, st.player)), 'neg') : ''}${lr('castle', `Cai quản ${cs.length} thành`")
# attack window: which units march, which ones wait there (only when an officer there is known)
rep("    <p class=\"posn\">${(p => ", "    ${(L => L.length ? `<p class=\"elm\">⚑ ${L.map(k => { const e = A.st.elite[A.st.player][k]; return `${esc(elTag(A.st, A.st.player, k))}: ${e.r > A.st.turn || e.f === A.st.turn ? elWhen(A.st, e) : esc(elWords(A.st, k, e))}`; }).join('<br>⚑ ')}</p>` : '')(elWith(A.st, posIds(g.pos)))}\n    <p class=\"posn\">${(p => ")
rep("${row('🌾', 'Lương hành quân', `×${(1 +", "${(L => L.length ? row('⚑', 'Tinh nhuệ địch', L.map(k => esc(elTag(st, c.owner, k))).join(', ')) : '')(c.owner && defIds.some(knownOff) ? elHere(st, c.key) : [])}${row('🌾', 'Lương hành quân', `×${(1 +")
i = s.rindex('</style>', 0, s.index('<script>window.__TQ_DATA__='))
s = s[:i] + rd('style.css') + s[i:]

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
