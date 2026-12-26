#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.78 (Nam 2026-12-26: "Giờ ngoài đấu tướng còn có đấu trí nữa. Đấu trí còn gây thiệt hại về quân và giảm sĩ khí. Như vậy nếu
để tự động thì cần tướng có thống lĩnh cao, tướng vũ lực mạnh, và tướng trí tuệ cao đi cùng nhau"): battle of wits beside the
duel (attack and defence, player and computer) and armies made of a commander, a fighter and a sage.
dat_dautri/engine.js = rules, ui.js = windows. usage: patch_dautri.py <in> <out> <ver>"""
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat_dautri')
s = open(src, encoding='utf-8').read()
part = lambda n: open(os.path.join(here, n), encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)


# --- rules
rep("// ---- v1.75 (Nam): when a computer realm attacks", part('engine.js') + "// ---- v1.75 (Nam): when a computer realm attacks")
rep("mD: mor(st.cities[target]?.owner) };\n  if (!d) return out;",
    "mD: mor(st.cities[target]?.owner), kA: 0, kD: 0 };\n"
    "  const w = witOf(st, fac, target);   // v1.78: kA / kD = share of the men lost to the battle of wits\n"
    "  if (w) { if (w.atkWon) { out.mD -= w.mor; out.kD = w.share; } else { out.mA -= w.mor; out.kA = w.share; } }\n  if (!d) return out;")
rep("atk: { troops: sg.troops - sg.kill - (x.kill || 0), training", "atk: { troops: Math.round((sg.troops - sg.kill - (x.kill || 0)) * (1 - DA.kA)), training")
rep("  const c = st.cities[sg.target], S = siegeSides(D, st, sg, x);\n  return 1 - battleOdds(D.balance, D, S.atk, { ...c, troops: c.troops - (x.lost || 0) }, S.defIds).p;",
    "  const c = st.cities[sg.target], S = siegeSides(D, st, sg, x), w = witOf(st, sg.fac, sg.target);\n"
    "  return 1 - battleOdds(D.balance, D, S.atk, { ...c, troops: Math.round((c.troops - (x.lost || 0)) * (1 - (w?.atkWon ? w.share : 0))) }, S.defIds).p;")
rep("  if (!sg.ke) {\n    const now = siegeHold", "  if (!witOf(st, sg.fac, sg.target)) {\n    const x = witChamp(D, st, siegeFit(st, sg)), y = witChamp(D, st, sg.ids);\n    if (witOk(D, x) && y && witPow(D, st, x) >= witPow(D, st, y) * WITS.edge) siegeWits(D, st, sg);\n  }\n  if (!sg.ke) {\n    const now = siegeHold")
rep("      const DA = duelAdj(st, o.fac, tc.key, ids, defIds);\n",
    "      const con = autoContest(D, st, o.fac, t.from, tc.key, ids, defIds, SG, !!t.now), conT = con.map(x => `; ${x}`).join('');   // v1.78\n      if (SG) SG.notes.push(...con);\n"
    "      const DA = duelAdj(st, o.fac, tc.key, ids, defIds);\n")
rep("      if (SS) DA.defIds = SS.defIds;\n      const res = fight(D, st, SS ? SS.atk : { troops, training,",
    "      if (SS) DA.defIds = SS.defIds;\n      const wA = Math.round((troops - (SG?.kill || 0)) * DA.kA), wD = Math.round(tc.troops * DA.kD);\n      tc.troops -= wD;\n"
    "      const res = fight(D, st, SS ? SS.atk : { troops: troops - wA, training,")
rep("      if (SG) { res.atkLost += SG.kill; res.defLost += SG.lost; }", "      if (SG) { res.atkLost += SG.kill; res.defLost += SG.lost; }\n      res.atkLost += wA; res.defLost += wD;")
rep("địch mất ${res.defLost.toLocaleString('vi')}` + hero : hero;", "địch mất ${res.defLost.toLocaleString('vi')}` + hero + conT : hero + conT;")
rep("if (ask) { st.lastBattle = null; yield { sg }; }", "if (ask) { st.lastBattle = null; sg.asked = true; yield { sg }; }")

# --- armies: commander + fighter + sage
rep("  const by = o => stat(D, o.id, 'CMD') * 0.6 + stat(D, o.id, 'STR') * 0.4 + eager(D, o.id);\n  const army = idle.slice().sort((a, b) => by(b) - by(a)).slice(0, Math.min(B.combat.maxOfficers, idle.length - 1));\n",
    "  const army = pickTeam(D, st, idle, Math.min(B.combat.maxOfficers, idle.length - 1));   // v1.78\n  if (!army.length) return;\n")
s, k = re.subn(r"      if \(idle\.length >= 2\) \{\n        const lead = idle\.reduce\([^\n]*\n(        //[^\n]*\n)        const mates = idle\.filter[^\n]*\n[^\n]*\n",
               lambda m: "      // v1.78 (Nam): a commander, a fighter and a sage go together; someone stays behind\n      const squad = idle.length >= 2 ? pickTeam(D, st, idle, Math.min(B.combat.maxOfficers, idle.length - 1)) : [];\n      if (squad.length) {\n        const lead = squad[0], mates = squad.slice(1);\n", s)
assert k == 1
rep("new Set(front(x) ? officersIn(st, x.key, fid).sort((a, b) => field(b) - field(a)).slice(0, slots).map(o => o.id) : []);",
    "new Set(front(x) ? pickTeam(D, st, officersIn(st, x.key, fid), slots).map(o => o.id) : []);\n"
    "    // v1.78: every front city wants a fighter and a sage too (or one on the way)\n"
    "    const NEED = { CMD: 70, STR: 80, INT: 80 }, has = (x, k) => factionOfficers(st, fid).some(o => stat(D, o.id, k) >= NEED[k] && (o.task?.type === 'move' ? o.task.target === x.key : o.city === x.key));")
rep("() => ({ x, by: 'CMD', crowd: 3 })); }),\n    ];", "() => ({ x, by: 'CMD', crowd: 3 })); }),\n      ...['STR', 'INT'].flatMap(k => cities.filter(x => front(x) && (scope.target || S.frontier) && !has(x, k)).map(x => ({ x, by: k }))),\n    ];")
rep(".filter(o => w.by !== 'CMD' || stat(D, o.id, 'CMD') >= 70).sort((a, b) => w.by === 'CMD' ? field(b) - field(a) : inland(b) - inland(a));",
    ".filter(o => !NEED[w.by] || (stat(D, o.id, w.by) >= NEED[w.by] && (w.by === 'CMD' || !stay(st.cities[o.city]).has(o.id)))).sort((a, b) => w.by === 'CMD' ? field(b) - field(a) : NEED[w.by] ? stat(D, b.id, w.by) - stat(D, a.id, w.by) : inland(b) - inland(a));")

# --- screens
SEC_OLD = "<small>chọn một · % thành công</small></div>${si >= 70 ? `<p class=\"sg-w\">Địch có ${esc(D.officers[sage].n)} (Trí ${si}), mưu kế khó thành hơn.</p>` : ''}`;"
SEC_NEW = "<small>${si >= 70 ? `địch có ${esc(D.officers[sage].n)} (Trí ${si}), khó hơn` : 'chọn một · % thành công'}</small></div>`;"
rep("// ---------- v1.75 (Nam): the enemy is at the gates", part('ui.js') + "// ---------- v1.75 (Nam): the enemy is at the gates")
rep("  const c = st.cities[sg.target], fA = st.factions[sg.fac], fD = st.factions[st.player], hold", "  const [mA, mD] = siegeMen(D, st, sg), fA = st.factions[sg.fac], fD = st.factions[st.player], hold")
rep("fA.color, sg.troops - sg.kill, sg.troops)}", "fA.color, mA, sg.troops)}")
rep("fD.color, c.troops, sg.def0)}", "fD.color, mD, sg.def0)}")
rep("  // stratagem\n", "  // battle of wits (v1.78)\n  const W = witOf(st, sg.fac, sg.target), wx = witChamp(D, st, siegeFit(st, sg)), canW = !W && !sg.back && witOk(D, wx);\n"
    "  if (W) h += witDone(W); else if (canW) { const en = sg.ids.filter(id => !sg.outA.includes(id)); h += witRow(wx, witChamp(D, st, en.length ? en : sg.ids)); }\n  // stratagem\n")
rep(SEC_OLD, SEC_NEW)
rep("const more = !sg.back && ((!sg.duel && a) || L.length);", "const more = !sg.back && ((!sg.duel && a) || canW || L.length);")
rep("  const DA = duelAdj(st, st.player, g.target, g.ids, defIds0), defIds = DA.defIds;\n  const AR = atkArmy(g);\n  const F = battleForecast(B, D, { troops: AR.troops,",
    "  const DA = duelAdj(st, st.player, g.target, g.ids, defIds0), defIds = DA.defIds;\n  const AR = atkArmy(g);\n  const F = battleForecast(B, D, { troops: AR.troops - Math.round(AR.troops * DA.kA),")
rep("mA: DA.mA, mD: DA.mD }, c, defIds);\n  g.mA", "mA: DA.mA, mD: DA.mD }, DA.kD ? { ...c, troops: c.troops - Math.round(c.troops * DA.kD) } : c, defIds);\n  g.mA")
rep("""${g.march ? '<button class="parch-btn" data-a="duel-fight">Không đấu, công thành</button>' : '<button class="parch-btn" data-a="duel-back">Quay lại</button>'}""",
    """<button class="parch-btn" data-a="${g.march ? 'march' : 'duel-back'}">Quay lại</button>""")
rep("""${g.march ? '<button class="endturn" data-a="duel-fight">⚔ Vào trận</button>' :""", """${g.march ? '<button class="endturn" data-a="march">Tiếp tục</button>' :""")
s, k = re.subn(r"case 'atk-now': \{ const g = A\.atk, tc = [^\n]*\n[^\n]*\n[^\n]*else doAttackNow\(\); break; \}",
               lambda m: "case 'atk-now': { const m = marchCan(); if (m && (m.duel || m.wit)) openMarch(); else doAttackNow(); break; }\n"
               "    case 'march': openMarch(); break;\n    case 'wit-open': openWits(); break;\n"
               "    case 'wit-back': A.sg ? openSiege() : openMarch(); break;\n"
               "    case 'wit-go': if (A.sg) { if (siegeWits(D, st, A.sg)) openWits(true); } else if (A.atk) { const [x, y, k, w] = witSides(); if (!w && doWits(D, st, st.player, k, x, y, 'a')) { saveGame(st, 'auto'); openWits(true); } } break;\n"
               "    case 'atk-team': if (A.atk) { const g = A.atk; g.ids = pickTeam(D, st, officersIn(st, g.from, st.player).filter(o => !o.task), D.balance.combat.maxOfficers).map(o => o.id); openAttack(g.from); } break;", s)
assert k == 1
rep("|| '<span class=\"muted small\">Chưa chọn tướng</span>'}</div>`;", "|| '<span class=\"muted small\">Chưa chọn tướng</span>'}<button class=\"mini atkteam\" data-a=\"atk-team\">Ghép đội giỏi</button></div>`;")
rep("if (rc && (rc.bw || rc.bl || rc.dw || rc.dl)) extra.push(`", "if (rc && (rc.bw || rc.bl || rc.dw || rc.dl || rc.ww || rc.wl)) extra.push(`")
rep("đấu tướng thắng ${rc.dw || 0}, thua ${rc.dl || 0}`", "đấu tướng thắng ${rc.dw || 0}, thua ${rc.dl || 0}; đấu trí thắng ${rc.ww || 0}, thua ${rc.wl || 0}`")
rep(".sg-w { margin", ".atkteam { margin-left: auto; }\n.duel.wit .du-vs { background: radial-gradient(#3f78b0, #16324f); }\n.sg-w { margin")
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
