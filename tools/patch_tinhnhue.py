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
    "      const elA = eliteFought(D, st, DA.ids, t.pos, res.atkLost / Math.max(1, troops)), elD = DA.defIds.length ? eliteFought(D, st, DA.defIds, null, res.win ? 0.6 : res.defLost / Math.max(1, res.defLost + tc.troops)) : [];\n"
    "      st.lastBattle.el = [elA, elD];\n"
    "      const elT = (elA.length ? ` · ${elA.join(', ')} xung trận` : '') + (elD.length ? ` · địch có ${elD.join(', ')}` : '');\n"
    "      const odds = Number.isFinite(res.r) ? ")
rep("địch mất ${res.defLost.toLocaleString('vi')}` + hero + conT : hero + conT;", "địch mất ${res.defLost.toLocaleString('vi')}` + elT + hero + conT : elT + hero + conT;")

# ---- interface
rep("// ---- v1.52 (Nam): Chiêu hiền page:", rd('ui.js') + "// ---- v1.52 (Nam): Chiêu hiền page:")
rep("if (k === 'officers') return ntHead('TƯỚNG') + '<div class=\"nt-body\">' + officersPage() + '</div>';",
    "if (k === 'officers') { const el = t === 'elite'; return ntHead(el ? 'ĐỘI TINH NHUỆ' : 'TƯỚNG') + ntTabs([['', 'Tướng'], ['elite', 'Tinh nhuệ']], el ? 'elite' : '') + '<div class=\"nt-body\">' + (el ? elitePage() : officersPage()) + '</div>'; }")
rep("    case 'ocard': openOff(v); break;",
    "    case 'ocard': openOff(v); break;\n"
    "    case 'el-info': eliteInfo(v); break;\n"
    "    case 'el-ask': eliteAsk(v); break;\n"
    "    case 'el-raise': { const r = eliteRaise(st, v); r.ok ? eliteDone(`Đã lập ${ELITE[r.k].n}, tháng sau ra trận`) : toast(r.reason); break; }\n"
    "    case 'el-up': { const r = eliteUp(st, st.player, v); r.ok ? eliteDone(`${ELITE[v].n} lên cấp ${ELV[st.elite[st.player][v].lv - 1]}`) : toast(r.reason); break; }\n"
    "    case 'el-lead': eliteLeadPick(v); break;\n"
    "    case 'el-lead-go': { const r = eliteLead(st, st.player, b.dataset.k, v); r.ok ? eliteDone(`${D.officers[v].n} nhận dẫn ${ELITE[b.dataset.k].n}`) : toast(r.reason); break; }\n"
    "    case 'el-drop': modal(`<div class=\"ribbon\"><b>Giải tán ${esc(ELITE[v].n)}?</b></div><p class=\"tls\">Quân phí và mọi cấp đã nâng sẽ mất. Muốn có lại phải lập từ đầu.</p><div class=\"actions\"><button class=\"parch-btn\" data-a=\"close\">Giữ lại</button><button class=\"endturn\" data-a=\"el-drop-go\" data-v=\"${v}\">Giải tán</button></div>`); break;\n"
    "    case 'el-drop-go': eliteDrop(st, st.player, v); eliteDone(`Đã giải tán ${ELITE[v].n}`); break;")
# money shown to the player
rep("- u.gold - adminOf(B, D, cs) - salary, goldNet: market - u.gold - adminOf(B, D, cs), salary,", "- u.gold - adminOf(B, D, cs) - eliteKeep(st, st.player) - salary, goldNet: market - u.gold - adminOf(B, D, cs) - eliteKeep(st, st.player), salary,")
rep(".gold - adminOf(B, D, cs);\n", ".gold - adminOf(B, D, cs) - eliteKeep(st, st.player);\n", 2)
rep("${lr('castle', `Cai quản ${cs.length} thành`", "${eliteKeep(st, st.player) ? lr('troops', 'Quân phí đội tinh nhuệ', '−' + fmt(eliteKeep(st, st.player)), 'neg') : ''}${lr('castle', `Cai quản ${cs.length} thành`")
# attack window: which units march, which ones wait there (only when their officer is known)
rep("    <p class=\"posn\">${(p => ", "    ${(L => L.length ? `<p class=\"elm\">⚑ ${L.map(k => { const e = A.st.elite[A.st.player][k]; return `${esc(elTag(A.st, A.st.player, k))}: ${e.r > A.st.turn ? 'tháng sau mới ra trận' : esc(elWords(A.st, A.st.player, k, e))}`; }).join('<br>⚑ ')}</p>` : '')(elMine(A.st, posIds(g.pos)))}\n    <p class=\"posn\">${(p => ")
rep("${row('🌾', 'Lương hành quân', `×${(1 +", "${(L => L.length ? row('⚑', 'Tinh nhuệ địch', L.map(([k]) => esc(elTag(st, c.owner, k))).join(', ')) : '')(c.owner ? elitesOf(st, c.owner).map(k => [k, st.elite[c.owner][k].c]).filter(([, id]) => defIds.includes(id) && knownOff(id)) : [])}${row('🌾', 'Lương hành quân', `×${(1 +")
rep("<b>${esc(d.n)}${at ? `<small class=\"lead\">${at.n}</small>` : ''}", "<b>${esc(d.n)}${eliteBy(st, o.id) ? `<small class=\"lead\">⚑ ${esc(ELITE[eliteBy(st, o.id)].n)}</small>` : ''}${at ? `<small class=\"lead\">${at.n}</small>` : ''}")
# officer card
rep("  let h = `<div class=\"oc\"><div class=\"oc-art\">", "  { const k = o && eliteBy(st, oid); if (k) extra.push(`Dẫn ${elTag(st, o.fac, k)}${mine ? `: ${elWords(st, o.fac, k, st.elite[o.fac][k])}` : ''}`); else if (EL_BY[oid]) extra.push(`Có thể lập ${ELITE[EL_BY[oid]].n}`); }\n  let h = `<div class=\"oc\"><div class=\"oc-art\">")
i = s.rindex('</style>', 0, s.index('<script>window.__TQ_DATA__='))
s = s[:i] + rd('style.css') + s[i:]

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
