#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.81 (Nam 2026-12-27: "Từ bây giờ có thể mang tối đa 5 người lên chiến trường. Chia ra các vị trí như Thống Soái, Tiên Phong,
Quân Sư, …"): armies of five with positions (dat_doingu/engine.js), arranged by hand in Xuất chinh, automatically elsewhere.
usage: patch_doingu.py <in> <out> <ver>"""
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat_doingu')
s = open(src, encoding='utf-8').read()
part = lambda n: open(os.path.join(here, n), encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120])
    s = s.replace(a, b)


def cut(a, z, b):
    """replace from a up to (not including) z"""
    global s
    assert s.count(a) == 1, (s.count(a), a[:120])
    i = s.index(a)
    j = s.index(z, i)
    s = s[:i] + b + s[j:]


# --- numbers
rep('"maxOfficers":3,', '"maxOfficers":5,"cover":0.75,"foodCut":0.5,"deadCut":0.15,"_v181":"v1.81 (Nam): 5 vị trí: Thống Soái 0,40×Thống, Tiên Phong 0,30×Võ, Quân Sư 0,12×Trí, Phó Tướng 0,08×Thống; vị trí trống: người giỏi nhất kiêm nhiệm 75% (cover); Đốc Lương: giảm đến 50% lương hành quân, 15% quân chết theo Chính",')
rep('"intRatio":0.1,', '"intRatio":0.12,')
rep('"deputyRatio":0.05,', '"deputyRatio":0.08,')

# --- strength from positions
rep("function officerFactor(B, D, ids) {\n", part('engine.js') + "function officerFactor(B, D, ids, pos) {\n")
cut("  const best = k => Math.max(...ids.map(id => stat(D, id, k)));\n  const deps", "  return Math.max(f, C.cmdBase + (C.cmdRatio",
    "  const P = pos || fieldPos(D, ids), v = k => posVal(D, P, k);\n"
    "  const f = C.cmdBase + (C.cmdRatio * v('soai') + C.strRatio * v('phong') + C.intRatio * v('su') + C.deputyRatio * v('pho')) / 100;\n")
rep("function strength(B, D, troops, training, ids, defending) {", "function strength(B, D, troops, training, ids, defending, pos) {")
rep("return troops * officerFactor(B, D, ids) *", "return troops * officerFactor(B, D, ids, pos) *")
rep("function garrisonShield(B, D, c, defIds) {", "function garrisonShield(B, D, c, defIds, pos) {")
rep("const off = officerFactor(B, D, defIds) /", "const off = officerFactor(B, D, defIds, pos) /")
rep("function battleSides(B, D, atk, c, defIds) {\n",
    "function battleSides(B, D, atk0, c, defIds0) {\n"
    "  // v1.81: only the officers with a position count (all of an army of up to five, the best five of a city)\n"
    "  const pA = fieldPos(D, atk0.ids, atk0.pos), pD = fieldPos(D, defIds0), atk = { ...atk0, ids: posIds(pA) }, defIds = posIds(pD);\n")
rep("cheerArmy(B, CUR_ST, atk.ids) + skTop(D, atk.ids, 'mor')", "cheerArmy(B, CUR_ST, atk0.ids) + skTop(D, atk.ids, 'mor')")
rep("strength(B, D, 1, atk.training, atk.ids, false)", "strength(B, D, 1, atk.training, atk.ids, false, pA)")
rep("strength(B, D, 1, c.training, defIds, true)", "strength(B, D, 1, c.training, defIds, true, pD)")
rep("* garrisonShield(B, D, c, defIds);", "* garrisonShield(B, D, c, defIds, pD);")
rep("side = (ids, tr, m) => officerFactor(B, D, ids) *", "side = (ids, tr, m, pos) => officerFactor(B, D, ids, pos) *")
rep("(side(defIds, c.training, md) / side(atk.ids, atk.training, ma)) ** 2);\n  return { qa, qd, S: { fl, ba: ma, bd: md, w } };",
    "(side(defIds, c.training, md, pD) / side(atk.ids, atk.training, ma, pA)) ** 2);\n"
    "  return { qa, qd, S: { fl, ba: ma, bd: md, w }, kA: (1 - skTop(D, atk.ids, 'save') / 100) * (1 - deadCut(D, pA)), kD: 1 - deadCut(D, pD) };")
rep("  const { qa, qd, S } = battleSides(B, D, atk, c, defIds);\n", "  const { qa, qd, S, kA, kD } = battleSides(B, D, atk, c, defIds);\n", 2)
rep("Math.round(x.aLost * (1 - skTop(D, atk.ids, 'save') / 100)), defLost = Math.round(x.dLost);", "Math.round(x.aLost * kA), defLost = Math.round(x.win ? x.dLost : x.dLost * kD);")
rep("Math.round(x.aLost * (1 - skTop(D, atk.ids, 'save') / 100))), dL = (held.length ? held : T).map(x => Math.round(x.dLost));", "Math.round(x.aLost * kA)), dL = (held.length ? held : T).map(x => Math.round(x.dLost * (held.length ? kD : 1)));")

# --- teams of the computer and of managers
cut("function pickTeam(D, st, offs, n) {", "// how many of our men and theirs are left after",
    """function pickTeam(D, st, offs, n) {
  const L = offs.filter(o => !injLeft(st, o.id));
  if (n <= 0 || !L.length) return [];
  const by = new Map(L.map(o => [o.id, o]));
  return posIds(fieldPos(D, L.map(o => o.id), null, n, 60, id => eager(D, id))).map(id => by.get(id));
}
// v1.81: how many of a city's idle officers a computer army takes: three as before, up to five from a crowded city
const squadSize = (B, idle) => Math.min(B.combat.maxOfficers, idle - 1, Math.max(3, Math.ceil(idle * 0.6)));
""")
rep("pickTeam(D, st, idle, Math.min(B.combat.maxOfficers, idle.length - 1));   // v1.78", "pickTeam(D, st, idle, squadSize(B, idle.length));   // v1.78, v1.81")
rep("pickTeam(D, st, idle, Math.min(B.combat.maxOfficers, idle.length - 1)) : [];", "pickTeam(D, st, idle, squadSize(B, idle.length)) : [];")

# --- the player's own arrangement goes with the order
rep("function attackNow(D, st, ids, target, troops, joins) {", "function attackNow(D, st, ids, target, troops, joins, pos) {")
rep("  st.officers[ids[0]].task.now = true; st.lastBattle = null;", "  st.officers[ids[0]].task.now = true; st.officers[ids[0]].task.pos = pos || null; st.lastBattle = null;")
rep("      f.food -= Math.round(B.economy.upkeepFoodPer1000 * troops / 1000 * (B.economy.attackFoodMult - 1) * (1 - skTop(D, ids, 'sup') / 100));",
    "      const pos = fieldPos(D, ids, t.pos), marchFood = Math.round(B.economy.upkeepFoodPer1000 * troops / 1000 * (B.economy.attackFoodMult - 1) * (1 - skTop(D, posIds(pos), 'sup') / 100) * (1 - foodCut(D, pos)));   // v1.81\n      f.food -= marchFood;")
rep("f.food += Math.round(B.economy.upkeepFoodPer1000 * troops / 1000 * (B.economy.attackFoodMult - 1) * (1 - skTop(D, ids, 'sup') / 100)); goHome(troops);", "f.food += marchFood; goHome(troops);")
rep("{ troops: troops - wA, training, ids: DA.ids,", "{ troops: troops - wA, training, ids: DA.ids, pos: t.pos,")
rep("autoContest(D, st, o.fac, t.from, tc.key, ids, defIds, SG, !!t.now)", "autoContest(D, st, o.fac, t.from, tc.key, ids, defIds, SG, !!t.now, t.pos)")
rep("function autoContest(D, st, fac, from, target, ids, defIds, SG, manual) {", "function autoContest(D, st, fac, from, target, ids, defIds, SG, manual, pos) {")
rep("    const a = witChamp(D, st, ids), d = witChamp(D, st, defIds), r = witPow", "    const a = ids.includes(pos?.su) ? pos.su : witChamp(D, st, ids), d = witChamp(D, st, defIds), r = witPow")

# --- Xuất chinh
rep("// v1.24 (Nam): our cities (other than the one attacking)", """// v1.81: the five places of the army being formed. A.atk.pos is the arrangement, A.atk.slot the place the next officer gets
const SLOT_EFF = { soai: 'cầm toàn quân', phong: 'sức đánh, đấu tướng', su: 'mưu lược, đấu trí', pho: 'giữ đội hình', luong: 'đỡ tốn lương, đỡ chết quân' };
const SLOT_SORT = Object.fromEntries(POS.map(p => [p.k, p.s]));
function atkSync(g) {
  const P = g.pos = g.pos || {};
  for (const p of POS) if (P[p.k] && !g.ids.includes(P[p.k])) delete P[p.k];
  for (const id of g.ids) if (!posOf(P, id)) { const p = POS.find(q => !P[q.k]); if (p) P[p.k] = id; }
  g.ids = posIds(P);
  if (!g.slot) atkNext(g);
}
function atkNext(g) { const p = POS.find(q => !g.pos[q.k]); if (p) { g.slot = p.k; g.sort = p.s; g.scroll = 0; } }
function atkPut(g, id) {
  const old = posOf(g.pos, id);
  if (old) { delete g.pos[old.k]; g.slot = old.k; g.sort = old.s; }
  else { g.pos[g.slot || 'soai'] = id; g.ids = posIds(g.pos); atkNext(g); }
  g.ids = posIds(g.pos);
}
function atkBoard(g) {
  const { D } = A;
  return `<div class="posb">${POS.map(p => { const id = g.pos[p.k]; return `<button class="${id ? 'on' : ''}${g.slot === p.k ? ' cur' : ''}" data-a="atk-slot" data-v="${p.k}"><b>${p.n}</b>${id ? portrait(id, 'pt') : '<i>+</i>'}<span>${id ? esc(D.officers[id].n) : 'Trống'}</span><small>${STAT_OF[p.s]} ${id ? stat(D, id, p.s) : ''}</small></button>`; }).join('')}</div>
    <p class="posn">${(p => `<b>${p.n}</b> (${STAT_OF[p.s]}): ${SLOT_EFF[p.k]}. ${g.pos[p.k] ? 'Bấm lại để bỏ.' : p.k === 'luong' ? 'Chọn tướng bên dưới.' : `Trống: tướng khác kiêm, còn ${Math.round(D.balance.combat.cover * 100)}%.`}`)(POS.find(x => x.k === g.slot) || POS[0])}</p>`;
}
// v1.24 (Nam): our cities (other than the one attacking)""")
rep("  const min = B.tasks.attack.minTroops;\n  if (g.troops == null)", "  atkSync(g);\n  const min = B.tasks.attack.minTroops;\n  if (g.troops == null)")
rep("  const SK = { CMD: 'Thống', STR: 'Võ', INT: 'Trí' }, sk = g.sort || 'CMD';", "  const SK = { CMD: 'Thống', STR: 'Võ', INT: 'Trí', GOV: 'Chính' }, sk = g.sort || 'CMD';")
cut("  h += `<div class=\"atkpicked\">${g.ids.map(", "  h += `<div class=\"atktools\">", "  h += atkBoard(g);\n")
rep("· ${idle.length} tướng rảnh)</small></div>`;\n  h += atkBoard", "· ${idle.length} rảnh)</small><button class=\"mini mpk\" data-a=\"atk-team\">Tự xếp</button></div>`;\n  h += atkBoard")
rep("<i>Thống</i><i>Võ</i><i>Trí</i></div><div class=\"atklist\">", "<i>Thống</i><i>Võ</i><i>Trí</i><i>Chính</i></div><div class=\"atklist\">")
rep("lead = g.ids[0] === o.id, full = !on && g.ids.length >= B.combat.maxOfficers;", "at = posOf(g.pos, o.id), full = false;")
rep("${lead ? ' <small class=\"lead\">chủ tướng</small>' : ''}${injLeft(st, o.id)", "${at ? `<small class=\"lead\">${at.n}</small>` : ''}${injLeft(st, o.id)")
rep("${['CMD', 'STR', 'INT'].map(k => `<i class=\"${sk === k ? 'hl' : ''}\">${stat(D, o.id, k)}</i>`).join('')}</label>`;", "${['CMD', 'STR', 'INT', 'GOV'].map(k => `<i class=\"${sk === k ? 'hl' : ''}\">${stat(D, o.id, k)}</i>`).join('')}</label>`;")
cut("    g.ids = e.target.checked ? [...g.ids, id].slice(0, A.D.balance.combat.maxOfficers)", "    openAttack(g.from);", "    atkPut(g, id);\n")
rep("    case 'atk-unoff': A.atk.ids = A.atk.ids.filter(x => x !== v); openAttack(A.atk.from); break;",
    "    case 'atk-slot': { const g = A.atk; if (g.slot === v && g.pos[v]) { delete g.pos[v]; g.ids = posIds(g.pos); g.empty = !g.ids.length; } g.slot = v; g.sort = SLOT_SORT[v]; g.scroll = 0; openAttack(g.from); break; }")
rep("  if (!g.ids.length && idle.length) g.ids = [idle[0].id];", "  if (!g.ids.length && idle.length && !g.empty) g.ids = [idle[0].id];\n  g.empty = false;")
rep("g.ids = pickTeam(D, st, officersIn(st, g.from, st.player).filter(o => !o.task), D.balance.combat.maxOfficers).map(o => o.id); openAttack(g.from);",
    "g.pos = fieldPos(D, officersIn(st, g.from, st.player).filter(o => !o.task && !injLeft(st, o.id)).map(o => o.id)); g.ids = posIds(g.pos); g.slot = null; openAttack(g.from);")
rep("return { troops, training, joins, ids: [...g.ids, ...joins.map(j => j.id)] };", "const ids = [...g.ids, ...joins.map(j => j.id)];\n  return { troops, training, joins, ids, pos: fieldPos(A.D, ids, g.pos) };   // v1.81: commanders who join fill the empty places")
rep("ids: [...DA.ids, ...AR.joins.map(j => j.id)], power: cityBld(B, here, 'power'), mA: DA.mA", "ids: [...DA.ids, ...AR.joins.map(j => j.id)], pos: g.pos, power: cityBld(B, here, 'power'), mA: DA.mA")
rep("  const la = leaderOf(D, AR.ids), ld = defIds.length ? leaderOf(D, defIds) : null;", "  const la = AR.pos.soai || leaderOf(D, AR.ids), ld = defIds.length ? fieldPos(D, defIds).soai : null;")
rep("${row('🌾', 'Lương hành quân', `×${B.economy.attackFoodMult} trong tháng`)}${bondPairs", "${row('🌾', 'Lương hành quân', `×${(1 + (B.economy.attackFoodMult - 1) * (1 - foodCut(D, AR.pos)) * (1 - skTop(D, posIds(AR.pos), 'sup') / 100)).toFixed(1).replace('.', ',')} trong tháng`)}${bondPairs")
rep("attackNow(D, st, g.ids, g.target, g.troops, atkArmy(g).joins);", "attackNow(D, st, g.ids, g.target, g.troops, atkArmy(g).joins, g.pos);")
rep("  const tname = D.cities[g.target].name.vi;\n  const r = attackNow(", """  const tname = D.cities[g.target].name.vi;
  // whoever was wounded in the duel stays in camp (the attack used to be refused with "Đang bị thương")
  if (duelOf(st, st.player, g.target)?.res === 'lost' && g.ids.length > 1) { g.ids = g.ids.filter(id => !injLeft(st, id)); for (const k in g.pos) if (!g.ids.includes(g.pos[k])) delete g.pos[k]; }
  const r = attackNow(""")
rep('<button class="mini" data-a="atk-map">', '<button class="mini mpk" data-a="atk-map">')
rep("tướng thứ 2, 3 có thể đi cùng mà không mang thêm quân.", "các tướng sau có thể đi cùng mà không mang thêm quân, tự xếp vào vị trí hợp nhất.")

rep('2. Tướng xuất chinh', '2. Đội hình')

# --- before the battle: Tiên Phong duels, Quân Sư plots; both sides shown by position
rep("const witSides = () => {", "// our sage before an attack: the Quân Sư, else the best mind in the army\nconst atkSage = g => (id => id || witChamp(A.D, A.st, atkArmy(g).ids))(atkArmy(g).pos.su);\nconst atkFighter = (g, L) => (L.includes(g.duelA) ? g.duelA : L.includes(g.pos?.phong) ? g.pos.phong : duelChamp(A.D, A.st, L));\nconst witSides = () => {")
rep("w ? w.a : witChamp(D, st, atkArmy(g).ids), w ? w.d", "w ? w.a : atkSage(g), w ? w.d")
rep("  const x = witChamp(D, st, atkArmy(g).ids);\n", "  const x = atkSage(g);\n")
rep("  const x = witChamp(D, st, AR.ids), y = witChamp(D, st, m.def);", "  const x = atkSage(g), y = witChamp(D, st, m.def);")
rep("const a = duelChamp(D, st, g.ids.filter(id => duelOk(D, id))), d = duelChamp(D, st, m.def);", "const a = atkFighter(g, g.ids.filter(id => duelOk(D, id))), d = duelChamp(D, st, m.def);")
rep("prev ? prev.a : (fighters.includes(g.duelA) ? g.duelA : duelChamp(D, st, fighters))", "prev ? prev.a : atkFighter(g, fighters)")
cut("const siegeSide = (ids, name, color, troops, was) =>", "\n",
    """const siegeSide = (pos, name, color, troops, was) => `<div class="sg-s"><div class="sg-p">${posIds(pos).map(id => portrait(id, 'pt')).join('')}</div><b><i class="fdot" style="background:${color}"></i>${esc(name)}</b><small>${[['soai', 'Soái'], ['phong', 'Phong'], ['su', 'Sư']].filter(([k]) => pos[k]).map(([k, l]) => `<span>${l}: ${esc(A.D.officers[pos[k]].n)}</span>`).join('')}</small><em>${fmt(troops)} quân${was > troops ? ` <i>−${fmt(was - troops)}</i>` : ''}</em></div>`;""")
rep("siegeSide(top(AR.ids),", "siegeSide(AR.pos,")
rep("siegeSide(top(m.def),", "siegeSide(fieldPos(D, DA.defIds),")
rep("siegeSide(top(sg.ids),", "siegeSide(fieldPos(D, siegeSides(D, st, sg).atk.ids),")
rep("siegeSide(top(sg.defIds),", "siegeSide(fieldPos(D, siegeSides(D, st, sg).defIds),")
rep("  const top = ids => ids.slice().sort((a, b) => stat(D, b, 'CMD') - stat(D, a, 'CMD'));\n  let h = `<div class=\"ribbon\"><b>⚔ ", "  let h = `<div class=\"ribbon\"><b>⚔ ", 2)
rep(".sg-p .pt { width: 46px; height: 46px; flex: none; }", ".sg-p .pt { width: calc(20% - 2px); max-width: 32px; height: auto; aspect-ratio: 1; flex: none; } .sg-s small span { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }")
rep("/* ===== v1.75 địch công thành", part('style.css') + "/* ===== v1.75 địch công thành")
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
