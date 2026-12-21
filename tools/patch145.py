#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.45 (Nam): marriages, harem, ban hôn, sworn brotherhood, children; Uy -> Mị; stronger women; biographies.
usage: patch145.py <index.html in> <out> [version]"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'hon145'))
import data145  # noqa: E402

src, dst = sys.argv[1:3]
ver = sys.argv[3] if len(sys.argv) > 3 else '1.45'
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        sys.exit(f'expected {n}, found {c}: {old[:110]!r}')
    s = s.replace(old, new)


def part(name):
    return open(os.path.join(HERE, 'hon145', name), encoding='utf-8').read()


# ---------- data ----------
a = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
D, b = json.JSONDecoder().raw_decode(s, a)
data145.apply(D, log=lambda *a: None)
js = json.dumps({'b': D['balance'], 'g': D['scenarios']}, ensure_ascii=False, separators=(',', ':'))
js = js.replace('× Uy', '× Mị')
x = json.loads(js)
D['balance'], D['scenarios'] = x['b'], x['g']
s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]

# ---------- Uy -> Mị ----------
rep("['Thống', 'Võ', 'Trí', 'Chính', 'Uy']", "['Thống', 'Võ', 'Trí', 'Chính', 'Mị']", 3)
rep("['Th', 'Võ', 'Tr', 'Ch', 'Uy']", "['Th', 'Võ', 'Tr', 'Ch', 'Mị']", 5)
rep("['Th', 'Võ', 'Trí', 'Ch', 'Uy']", "['Th', 'Võ', 'Trí', 'Ch', 'Mị']")
rep('<th>Chính</th><th>Uy</th>', '<th>Chính</th><th>Mị</th>')
rep("CHA: 'Uy' }", "CHA: 'Mị' }")
rep('đình chiến hoặc đồng minh (Uy)', 'đình chiến hoặc đồng minh (Mị)')
rep("(Uy ${stat(D, env.id, 'CHA')})", "(Mị ${stat(D, env.id, 'CHA')})", 2)

# ---------- engine ----------
rep("scenarios: raw.scenarios };\n}", "scenarios: raw.scenarios, marriages: raw.officers.marriages || [], fated: raw.officers.fated || [] };\n}")
rep("+ (CUR_ST?.officers?.[oid]?.g?.[STAT[name]] || 0);", "+ (CUR_ST?.officers?.[oid]?.g?.[STAT[name]] || 0) + (CUR_ST?.mar ? rulerPlus(D, CUR_ST, oid, STAT[name]) : 0);")
rep("const kinOf = (D, a, b) => kinMap(D).get(a)?.get(b) || null;", "const kinOf = (D, a, b) => kinMap(D).get(a)?.get(b) || wedLink(CUR_ST, a, b);")
rep("if (t === 'blood' || t === 'sworn') n++;", "if (t) n++;")
rep("* ma * bondMul(D, atk.ids);", "* ma * bondMul(D, atk.ids) * valorMul(D, atk.ids);")
rep("* (atk.defMul || 1) * md;", "* (atk.defMul || 1) * md * valorMul(D, defIds);")
rep("function duelTemper(D, oid) {\n", "function duelTemper(D, oid) {\n  if (D.officers[oid].f) return 2;   // v1.45 (Nam): women who can fight love to fight\n")
rep("(1 + itemFx(st, oid).duel / 100); }", "(1 + itemFx(st, oid).duel / 100) * (hasTrait(D, oid, 'anh') ? 1.05 : 1); }")
i = s.index('function duelChamp(D, st, ids) {')
j = s.index('\n', i)
s = s[:i] + """function duelChamp(D, st, ids) {
  const L = ids.filter(id => duelOk(D, id)).sort((p, q) => duelPow(D, st, q) - duelPow(D, st, p)), top = L[0];
  // v1.45 (Nam): a woman fighter nearly as strong as the best steps out first
  return (top && L.find(id => D.officers[id].f && duelPow(D, st, id) >= duelPow(D, st, top) * 0.85)) || top || null;
}""" + s[j:]
rep("const E = techE0(D, st, fid), S = st?.items ? itemSetsOf(st, fid) : [];\n  if (!S.length) return E;\n  const key = S.join(','),",
    "const E = techE0(D, st, fid), S = st?.items ? itemSetsOf(st, fid) : [], H = harem(D, st, fid);\n  if (!S.length && !H.key) return E;\n  const key = S.join(',') + '|' + H.key,")
rep("  TE2.set(fid, { E0: E, key, E: E2 });", "  for (const [k, v] of Object.entries(H.E)) if (v) E2[k] = (E2[k] || 0) + v;\n  TE2.set(fid, { E0: E, key, E: E2 });")
rep("const isKin = (D, a, b) => a === b ||", "const isKin = (D, a, b) => a === b || !!wedLink(CUR_ST, a, b) ||")
rep("    const rc = D.officers[f.ruler]?.s[4] ?? 50;\n", "    const rc = (D.officers[f.ruler]?.s[4] ?? 50) + rulerPlus(D, st, f.ruler, 4);\n")
rep("      const kin = isKinR(D, o.id, f.ruler);\n      const TE = techE(D, st, f.id);", "      if (husbandOf(st, o.id) === f.ruler) { o.loy = 100; continue; }   // v1.45 (Nam): the ruler's wives never waver\n      const kin = isKinR(D, o.id, f.ruler);\n      const TE = techE(D, st, f.id);")
rep("(kin ? L.kinBonus : 0) + (TE.loy || 0));", "(kin ? L.kinBonus : 0) + (TE.loy || 0) + wedLoy(D, st, o));")
rep("  itemsCheck(st, true);\n  strayFix(D, st, say);\n", "  itemsCheck(st, true);\n  wedMonth(D, st, say);\n  strayFix(D, st, say);\n")
rep("const kin = D.officers[tid].r.some(([, id]) => id === lf.ruler) || D.officers[lf.ruler]?.r.some(([, id]) => id === tid);", "const kin = isKinR(D, tid, lf.ruler);")
rep("const kin = D.officers[tid].r.some(([, id]) => st.officers[id]?.fac === o.fac && st.officers[id]?.st === 'active');",
    "const kinHere = id => st.officers[id]?.fac === o.fac && st.officers[id]?.st === 'active', kin = D.officers[tid].r.some(([, id]) => kinHere(id)) || kinHere(husbandOf(st, tid)) || wivesOf(st, tid).some(kinHere);")
rep("const kin = f && (D.officers[x.id].r.some(([, id]) => id === f.ruler) || (D.officers[f.ruler]?.r || []).some(([, id]) => id === x.id));", "const kin = f && isKinR(D, x.id, f.ruler);")
rep("|| (D.officers[o.id].r || []).some(r => r[1] === x.id));", "|| (D.officers[o.id].r || []).some(r => r[1] === x.id) || wedLink(st, x.id, o.id));")
rep("const isKin = isChild || old.r.some(([, id]) => id === o.id) || me.r.some(([, id]) => id === old.id);", "const isKin = isChild || isKinR(D, old.id, o.id);")
rep("* (1 - (CUR_ST?.items ? itemFx(CUR_ST, x.id).esc : 0)); }", "* (1 - (CUR_ST?.items ? itemFx(CUR_ST, x.id).esc : 0)) * (1 - luckEsc(D, CUR_ST, x.id)); }")
rep("if (rand(st) < P.escapeChance) {", "if (rand(st) < P.escapeChance * (1 + luckEsc(D, st, x.id))) {")
rep("const r = rand(st), pool = Object.keys(st.items).filter(k => !st.items[k] && (r < 0.01 ?", "const r = rand(st) / treasureMul(D, st, oid), pool = Object.keys(st.items).filter(k => !st.items[k] && (r < 0.01 ?")
rep("  itemsInit(st);\n  CUR_ST = st; CUR_D = D;\n  return st;", "  itemsInit(st);\n  wedInit(D, st);\n  CUR_ST = st; CUR_D = D;\n  return st;")
rep("function startGame(st) {\n", "function startGame(st) {\n  wedInit(A.D, st);\n")
# computer commanders
rep("const by = o => stat(D, o.id, 'CMD') * 0.6 + stat(D, o.id, 'STR') * 0.4;", "const by = o => stat(D, o.id, 'CMD') * 0.6 + stat(D, o.id, 'STR') * 0.4 + eager(D, o.id);")
rep(".sort((a, b) => stat(D, b.id, 'CMD') + stat(D, b.id, 'STR') - stat(D, a.id, 'CMD') - stat(D, a.id, 'STR'))\n          .slice(0, Math.min(B.combat.maxOfficers - 1, idle.length - 2));",
    ".sort((a, b) => stat(D, b.id, 'CMD') + stat(D, b.id, 'STR') + 2 * eager(D, b.id) - stat(D, a.id, 'CMD') - stat(D, a.id, 'STR') - 2 * eager(D, a.id))\n          .slice(0, Math.min(B.combat.maxOfficers - 1, idle.length - 2));")
rep("      const DA = duelAdj(st, o.fac, tc.key, ids, defIds);\n", "      const hero = heroineDuel(D, st, o.fac, t.from, tc.key, ids, defIds);   // v1.45\n      const DA = duelAdj(st, o.fac, tc.key, ids, defIds);\n")
rep(", địch mất ${res.defLost.toLocaleString('vi')}` : '';", ", địch mất ${res.defLost.toLocaleString('vi')}` + hero : hero;")
rep("// ---- js/data.js\n", part('engine.js') + "// ---- js/data.js\n")

# ---------- screens ----------
rep("function officersPage() {\n", part('ui.js') + "function officersPage() {\n")
rep("k === 'cities' || k === 'world' ? ntPage(k)", "k === 'cities' || k === 'world' || k === 'harem' ? ntPage(k)")
rep("    if (k === 'equip') return ntHead('TRANG BỊ')", "    if (k === 'harem') { const tab = t || 'harem'; return ntHead('HÔN NHÂN') + ntTabs([['harem', 'Hậu cung'], ['grant', 'Ban hôn'], ['oath', 'Kết nghĩa']], tab) + '<div class=\"nt-body\">' + haremPage(tab) + '</div>'; }\n    if (k === 'equip') return ntHead('TRANG BỊ')")
rep("data-a=\"of-f\" data-v=\"${k}\">${l}</button>`).join('')}</div>\n    <div class=\"sort2\">${STATS_VI", "data-a=\"of-f\" data-v=\"${k}\">${l}</button>`).join('')}<button data-a=\"page\" data-v=\"harem\">Hôn nhân</button></div>\n    <div class=\"sort2\">${STATS_VI")
rep("<b>Ủy nhiệm</b><small>Đô đốc và tự động quản lý thành</small></button>` : ''}", "<b>Ủy nhiệm</b><small>Đô đốc và tự động quản lý thành</small></button>` : ''}\n      <button class=\"tbtn\" data-a=\"page\" data-v=\"harem\"><b>Hôn nhân</b><small>Hậu cung, ban hôn cho tướng, kết nghĩa</small></button>")
rep("    case 'ocard': openOff(v); break;", "    case 'ocard': openOff(v); break;\n    case 'wed-pick': openWedPick(v); break;\n    case 'wed-ask': openWedAsk(v, b.dataset.w); break;\n    case 'wed-go': wedGo(v, b.dataset.w); break;\n    case 'oath-ask': oathGo(v); break;\n    case 'oath-go': oathGo(v, true); break;")
rep("Thân tộc cùng phe: ${kinHere.join(', ')}", "Người thân cùng phe: ${kinHere.join(', ')}")
rep("${extra.map(t => `<p class=\"oc-fx\">✦ ${esc(t)}</p>`).join('')}</div></div>\n", "${extra.map(t => `<p class=\"oc-fx\">✦ ${esc(t)}</p>`).join('')}</div></div>\n    <div class=\"oc-more\">${bioHtml(oid)}${(r => r ? `<h4 class=\"ro-h\">Quan hệ</h4>${r}` : '')(relHtml(oid, 'ocard'))}${traitHtml(oid)}</div>\n")
rep("    <h4 class=\"ro-h\">Kỹ năng</h4>${sk ?", "    ${bioHtml(id)}${(r => r ? `<h4 class=\"ro-h\">Quan hệ</h4>${r}` : '')(relHtml(id, 'ros-off'))}${traitHtml(id)}\n    <h4 class=\"ro-h\">Kỹ năng</h4>${sk ?")
rep("dễ bị địch mua chuộc hoặc bỏ sang địch.</li></ol>", "dễ bị địch mua chuộc hoặc bỏ sang địch.</li>\n    <li>Mục <b>Hôn nhân</b> (trong ☰ hoặc trang Tướng): quân chủ cưới nhiều phu nhân để hậu cung giúp sức, ban hôn cho tướng để tăng trung thành, kết nghĩa với tướng thân tín. Mỗi tháng một hôn lễ.</li></ol>")
rep("'asg2', 'rosm', 'rodm');", "'asg2', 'rosm', 'rodm', 'ocm');")
i = s.rindex('</style>', 0, s.index('window.__TQ_DATA__='))
s = s[:i] + part('style.css') + s[i:]
s = re.sub(r"const GAME_VER = '[\d.]+';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf-8').write(s)
print('ok', ver, len(s))
