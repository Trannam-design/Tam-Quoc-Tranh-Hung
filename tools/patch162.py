#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-23 ("Sửa cả 6 đề xuất", balance review of v1.57):
1 officers and training of the garrison shield the city; 2 computer / delegated officers no longer pile onto one job;
3 peace costs more (size of the realm, repeated gifts, strong realms); 4 new gold sinks (Đốc công, Khao quân) and thinner
repeated searches; 5 computer levels differ in skill, coalition against a player who holds half the map;
6 difficulty of each faction on the campaign screen (tools/dat162/faction_level.json, from simulated games).
usage: patch162.py <index.html in> <out> <version>"""
import json
import re
import sys
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- 1. the garrison's officers and training shield it (an average officer, 70, and training 70 = as before)
rep("  const w = wallFactor(B, c.wall * (1 - techSiege(D, CUR_ST, atk)));",
    "  // v1.62 (Nam): good officers and drilled men hold a city better, a city without officers falls sooner\n"
    "  const w = wallFactor(B, c.wall * (1 - techSiege(D, CUR_ST, atk))) * garrisonShield(B, D, c, defIds);")
rep("  const ma = moraleOf(atk.mA), md = moraleOf(atk.mD);",
    "  const ma = moraleOf((atk.mA ?? 100) + cheerArmy(B, CUR_ST, atk.ids)), md = moraleOf((atk.mD ?? 100) + cheerOf(B, CUR_ST, c));")
rep("function battleSides(B, D, atk, c, defIds) {", """function garrisonShield(B, D, c, defIds) {
  const C = B.combat, K = C.shield;
  if (!K) return 1;
  const off = officerFactor(B, D, defIds) / (C.cmdBase + (C.cmdRatio + C.strRatio + C.intRatio) * K.ref / 100);
  const tr = (C.trainBase + C.trainRatio * c.training / 100) / (C.trainBase + C.trainRatio * K.ref / 100);
  return ((1 - K.off + K.off * off) * (1 - K.train + K.train * tr)) ** 2;
}
// v1.62 (Nam): Khao quân: a feast for the garrison, morale up for some months, in attack and in defence
const cheerLeft = (st, c) => (st && c?.ch && c.ch.f === c.owner ? Math.max(0, c.ch.t - st.turn) : 0);
const cheerOf = (B, st, c) => (cheerLeft(st, c) ? B.sinks.cheer.morale : 0);
// an army gathered from several cities: the average of the cities it comes from
function cheerArmy(B, st, ids) {
  if (!st || !ids?.length) return 0;
  const ks = [...new Set(ids.map(id => st.officers[id]?.city).filter(Boolean))];
  return ks.length ? ks.reduce((a, k) => a + cheerOf(B, st, st.cities[k]), 0) / ks.length : 0;
}
const cheerCost = (B, c) => Math.max(B.sinks.cheer.min, Math.round(B.sinks.cheer.per1000 * c.troops / 1000 / 10) * 10);
function cheerTroops(D, st, key) {
  const B = D.balance, c = st.cities[key], f = st.factions[c?.owner];
  if (!f || c.troops < 1000) return fail('Cần ít nhất 1.000 quân');
  if (cheerLeft(st, c)) return fail(`Đã khao quân, còn ${cheerLeft(st, c)} tháng`);
  const cost = cheerCost(B, c);
  if (f.gold < cost) return fail(`Thiếu ngân lượng (cần ${cost.toLocaleString('vi')})`);
  f.gold -= cost; c.ch = { t: st.turn + B.sinks.cheer.months, f: c.owner };
  return { ok: true, cost };
}
// v1.62 (Nam): Đốc công: pay more and the work (a building, or the next city level) is ready next month
function rushCost(B, c, what) {
  const K = B.sinks.rush;
  if (what === 'level') return c.build > 1 ? K.level * c.level : 0;
  return c.bq && c.bq.turns > 1 ? Math.round(B.buildings[c.bq.k].cost * (c.bq.lv || bldLv(c, c.bq.k) + 1) * K.share / 10) * 10 : 0;
}
function rushWork(D, st, key, what) {
  const c = st.cities[key], f = st.factions[c?.owner], cost = f ? rushCost(D.balance, c, what) : 0;
  if (!cost) return fail('Không có việc nào cần đốc công');
  if (f.gold < cost) return fail(`Thiếu ngân lượng (cần ${cost.toLocaleString('vi')})`);
  f.gold -= cost;
  if (what === 'level') c.build = 1; else c.bq.turns = 1;
  return { ok: true, cost };
}
function battleSides(B, D, atk, c, defIds) {""")

# ---- 2. one builder per city, recruits only while there is room, no extra hands once the next level is assured
rep("    const room = k => c[k] + pend[k] <", """    // v1.62: jobs one officer already has here: the others do something else
    const mine = officersIn(st, c.key, fid).filter(x => x.task && !x.task.done);
    let building = mine.some(x => x.task.type === 'build'), ipPend = mine.filter(x => x.task.type === 'infra').reduce((a, x) => a + taskGain(B, D, x.id, B.tasks.infra, 'infra'), 0);
    let recPend = mine.filter(x => x.task.type === 'recruit').length * 1000;
    const recRoom = () => Math.min(troopCap(B, c) - c.troops, c.pop - Math.ceil(B.tasks.recruit.popFloorShare * popCap(B, c))) - recPend;
    const infraOpen = () => !(c.build > 0) && c.level < maxLevel(B, D, c.key) && c.ip + ipPend < B.infra.ipToNext[c.level];
    const room = k => c[k] + pend[k] <""")
rep("if (!foodLow && spare > B.tasks.recruit.cost) plan.push({ type: 'recruit' });",
    "if (!foodLow && spare > B.tasks.recruit.cost && recRoom() >= 300) plan.push({ type: 'recruit' });")
rep("      if (!foodLow && troops + (B.tasks.recruit.base", "      if (recRoom() >= 300 && !foodLow && troops + (B.tasks.recruit.base")
rep("      plan.push({ type: 'infra' });\n", "      if (infraOpen()) plan.push({ type: 'infra' });\n")
rep("      if (B.tech && !c.bq && !c.bld?.academy", "      if (B.tech && !c.bq && !building && !c.bld?.academy")
rep("      if (B.buildings && !c.bq && !room('commerce')", "      if (B.buildings && !c.bq && !building && !room('commerce')")
rep("          if (t.type === 'recruit') troops += 1500;\n",
    "          if (t.type === 'recruit') { troops += 1500; recPend += 1000; }\n"
    "          if (t.type === 'build') building = true;\n"
    "          if (t.type === 'infra') ipPend += taskGain(B, D, o.id, B.tasks.infra, 'infra');\n")

# ---- 3. diplomacy
rep("  if (t.type === 'diplo') return B.diplomacy[String(t.target).split(':')[1]]?.cost ?? 0;",
    "  if (t.type === 'diplo') { const [to, k] = String(t.target).split(':'); return dipCost(B, CUR_ST, to, k); }")
rep("function diploChance(B, st, from, to, kind, cha) {", """// v1.62 (Nam): peace is dearer: gifts, truces and alliances cost more with a big realm; each further gift within a year
// is worth half the one before; a realm twice as strong as we are has little reason to tie its hands
function dipCost(B, st, to, kind) {
  const P = B.diplomacy, c = P[kind]?.cost ?? 0, Z = P.size;
  if (!Z || !st || !Z.kinds.includes(kind)) return c;
  return Math.round(c * Math.min(Z.max, 1 + Z.per * Math.max(0, factionCities(st, to).length - 1)) / 50) * 50;
}
const giftsLately = (B, st, from, to) => { const g = st.dip?.[relKey(from, to)]?.gf?.[from]; return g && st.turn - g.t < (B.diplomacy.gift.months || 0) ? g.n : 0; };
const giftAtt = (B, st, from, to, cha) => (B.diplomacy.gift.att + B.diplomacy.gift.attCha * cha) * (B.diplomacy.gift.repeat ?? 1) ** giftsLately(B, st, from, to);
function diploChance(B, st, from, to, kind, cha) {""")
rep("""  const p = (k.base + r.att / 100 + Math.max(-0.3,""", """  const weak = P.strongFrom && (kind === 'ally' || kind === 'truce') && ratio < 1 / P.strongFrom ? Math.max(P.strongMin, ratio * P.strongFrom) : 1;
  const p = weak * (k.base + r.att / 100 + Math.max(-0.3,""")
rep("        r.att = Math.min(100, r.att + P.att + P.attCha * cha);\n",
    "        const n = giftsLately(B, st, o.fac, fac);\n"
    "        r.att = Math.min(100, r.att + giftAtt(B, st, o.fac, fac, cha));\n"
    "        r.gf = { ...(r.gf || {}), [o.fac]: { t: st.turn, n: n + 1 } };\n")
rep("txt: '+' + Math.round(P.gift.att + P.gift.attCha * (env ? stat(D, env.id, 'CHA') : 50)), p: 1 };",
    "txt: '+' + Math.round(giftAtt(B, st, st.player, f.id, env ? stat(D, env.id, 'CHA') : 50)) + ' · ' + short(dipCost(B, st, f.id, 'gift')), p: 1 };")
rep("Tặng tốn ${fmt(P.gift.cost)} Ngân lượng. Ngân lượng hiện có:", "Thế lực càng lớn, lễ vật càng đắt; tặng lại trong vòng một năm thì hiệu quả giảm một nửa. Ngân lượng hiện có:")
rep("<b>${esc(P[k].name)}</b> <small class=\"gain\">${r.txt}</small>", "<b>${esc(P[k].name)}</b> <small class=\"gain\">${r.txt} · ${fmt(dipCost(A.D.balance, st, fid, k))} lượng</small>")
rep("🎁 Tặng ${P.gift.cost.toLocaleString('vi')} lượng · 🤝 Đình chiến · 🤝💰 Đình chiến kèm nộp ${P.truceGold.cost.toLocaleString('vi')} lượng",
    "🎁 Tặng từ ${P.gift.cost.toLocaleString('vi')} lượng · 🤝 Đình chiến · 🤝💰 Đình chiến kèm nộp từ ${P.truceGold.cost.toLocaleString('vi')} lượng")
rep("`giao hảo +${Math.round(P.att + P.attCha * stat(D, oid, 'CHA'))}`", "`giao hảo +${Math.round(giftAtt(B, st, st.player, fac, stat(D, oid, 'CHA')))}`")
rep("<small>${fmt(P.cost)} lượng</small><span>Giao hảo", "<small>${fmt(dipCost(B, st, fac, kind))} lượng</small><span>Giao hảo")

# ---- 4. searches: the third and later search of a city in one month brings less gold and food
rep("      } else if (rand(st) < pGold) {\n        const g = Math.max(", """      } else if (rand(st) < pGold) {
        const g = searchThin(B, st, c.key, o.fac) * Math.max(""")
s = s.replace("randInt(st, ...spec.goldRange) * m * sk)));\n        f.gold += g; msg = `${who} tìm được ${g} lượng`;",
              "randInt(st, ...spec.goldRange) * m * sk))) | 0;\n        f.gold += g; msg = `${who} tìm được ${g} lượng`;")
assert "* m * sk))) | 0;" in s
rep("        const g = Math.round(randInt(st, ...spec.foodRange) * m * sk / 10) * 10;",
    "        const g = Math.round(searchThin(B, st, c.key, o.fac) * randInt(st, ...spec.foodRange) * m * sk / 10) * 10;")
rep("function resolveTask(D, st, oid) {", """// v1.62 (Nam): how much a city still yields to the n-th searcher of the month (only gold and food, never talent)
function searchThin(B, st, key, fac) {
  const K = B.tasks.search.thin; if (!K) return 1;
  const all = st.srch && st.srch.t === st.turn ? st.srch : (st.srch = { t: st.turn, n: {} }), k = key + '|' + fac;
  const n = (all.n[k] = (all.n[k] || 0) + 1);
  return n <= K.free ? 1 : Math.max(K.min, K.free / n);
}
function resolveTask(D, st, oid) {""")

# ---- 5. computer levels
rep("function homeGuard(D, st, fid, c, skip) {", "function homeGuard(D, st, fid, c, skip, gd) {")
rep(": B.ai.guard ?? 0;", ": gd ?? B.ai.guard ?? 0;")
rep("homeGuard(D, st, fid, c)) / 100) * 100 }; })", "homeGuard(D, st, fid, c, null, S.guard)) / 100) * 100 }; })")
rep("Math.floor((c.troops - homeGuard(D, st, fid, c, k)) / 100) * 100);", "Math.floor((c.troops - homeGuard(D, st, fid, c, k, S.guard)) / 100) * 100);")
rep("Math.floor((c.troops - homeGuard(D, st, fid, c, k)) / 100) * 100;", "Math.floor((c.troops - homeGuard(D, st, fid, c, k, S.guard)) / 100) * 100;")
rep("round < (J.maxPerTurn || 2)", "round < (S.joint || J.maxPerTurn || 2)")
rep("    if (tc.owner === fid || (scope.target && tc.owner !== scope.target) || atPeace(st, fid, tc.owner)) continue;\n    const avail",
    "    if (tc.owner === fid || (scope.target && tc.owner !== scope.target) || atPeace(st, fid, tc.owner)) continue;\n"
    "    // v1.62: the clever computer levels think like this too, with their own odds and the player's early protection\n"
    "    const ai = fid !== st.player, vsP = ai && tc.owner && tc.owner === st.player;\n"
    "    if (vsP && st.turn <= protTurns(st, fid, S)) continue;\n"
    "    const need = !ai ? S.attackOdds : vsP ? S.attackOdds - S.playerBias : tc.owner && S.aiOdds != null ? Math.min(S.attackOdds, S.aiOdds) : S.attackOdds;\n"
    "    const avail")
rep("      if (p >= S.attackOdds) { pick = { send, p }; if (p >= Math.min(0.95, S.attackOdds + 0.15)) break; }",
    "      if (p >= need) { pick = { send, p }; if (p >= Math.min(0.95, need + 0.15)) break; }")
rep("    const score = pick.p * cityWorth(D, st, tc);\n", "    const score = pick.p * cityWorth(D, st, tc) * (vsP ? 1 + S.playerBias : 1);\n")
rep("  if (best && try_(army[0].id, { type: 'attack', target: best.k, troops: best.send }))\n",
    "  if (best && fid !== st.player && rand(st) >= attackChance(B, st, fid, st.cities[best.k].owner)) best = null;\n"
    "  if (best && try_(army[0].id, { type: 'attack', target: best.k, troops: best.send }))\n")
rep("    if (scope.cities && S.expand && !foodLow && c.troops >= S.attackMinTroops) smartAttack",
    "    if ((scope.cities || S.smart) && S.expand && !foodLow && c.troops >= S.attackMinTroops) smartAttack")
rep("    if (!scope.cities && S.expand && !foodLow && c.troops >= S.attackMinTroops) {", "    if (!scope.cities && !S.smart && S.expand && !foodLow && c.troops >= S.attackMinTroops) {")
# a clever computer realm runs all its cities the way Tự chơi does: reinforces the weak border, sends commanders to the front,
# spreads officers over the cities, keeps a guard, takes the best target with the smallest sufficient army
rep("  const cities = scope.cities ? all.filter(c => scope.cities.has(c.key)) : all;",
    "  if (S.smart && !scope.cities) scope = { ...scope, cities: new Set(all.map(c => c.key)), ai: 1 };\n"
    "  const cities = scope.cities ? all.filter(c => scope.cities.has(c.key)) : all;")
rep("      if (!scope.cities && !bribed", "      if ((!scope.cities || scope.ai) && !bribed")
# spending of a rich realm: feast the border garrisons, hurry the works
rep("  let bribed = false;\n", """  // v1.62: a rich realm feasts its border garrisons before the fighting and hurries its works
  const rich = fid === st.player && scope.cities ? B.sinks.richManaged : S.rich ?? B.sinks.rich;
  for (const c of cities) {
    if (f.gold < rich) break;
    const foe = D.adj[c.key].some(k => { const o = st.cities[k].owner; return o && o !== fid && !atPeace(st, fid, o); });
    if (foe && c.troops >= 5000 && !cheerLeft(st, c) && cheerCost(B, c) < Math.min(f.gold * 0.25, budget)) { const r = cheerTroops(D, st, c.key); if (r.ok) budget -= r.cost; }
    for (const w of ['level', 'bld']) { const n = rushCost(B, c, w); if (n && n < Math.min(f.gold * 0.15, budget)) { const r = rushWork(D, st, c.key, w); if (r.ok) budget -= r.cost; } }
  }
  let bribed = false;
""")
rep("  aiDiplomacy(D, st, say);\n", "  aiDiplomacy(D, st, say);\n  coalition(D, st, say);\n")
rep("function aiDiplomacy(D, st, say) {", """// v1.62 (Nam): on the higher levels the other lords stop fighting each other when the player holds a large part of the map
function coalition(D, st, say) {
  const L = D.balance.ai.levels[st.difficulty || D.balance.ai.default], share = L?.coalition;
  if (!share) return;
  const own = factionCities(st, st.player).length / Object.keys(st.cities).length, on = own >= (st.coal ? share - 0.1 : share);
  const fs = Object.values(st.factions).filter(f => f.alive && f.id !== st.player);
  if (!on || fs.length < 2) { if (st.coal) { delete st.coal; say('world', 'Liên minh các chư hầu tan rã'); } return; }
  for (let i = 0; i < fs.length; i++) for (let j = i + 1; j < fs.length; j++) { const r = rel(st, fs[i].id, fs[j].id); r.truce = Math.max(r.truce || 0, st.turn + 3); r.att = Math.max(r.att, 0); }
  if (!st.coal) {
    st.coal = 1;
    for (const f of fs) { const r = rel(st, f.id, st.player); r.att = Math.max(-100, r.att - 40); }
    say(st.player, `Chư hầu lập liên minh chống ${st.factions[st.player].name}: ${fs.map(f => f.name).join(', ')} ngừng đánh nhau`);
  }
}
function aiDiplomacy(D, st, say) {""")

# ---- numbers
k = 'window.__TQ_DATA__='
i0 = s.index(k) + len(k)
data, end = json.JSONDecoder().raw_decode(s, i0)
B = data['balance']
B['combat']['shield'] = {'ref': 70, 'off': 0.4, 'train': 0.35, '_v162': 'v1.62 (Nam): tướng và huấn luyện của quân thủ che chắn thành; tướng 70, huấn luyện 70 = như trước'}
B['sinks'] = {'_note': 'v1.62 (Nam): chỗ tiêu ngân lượng. Khao quân: sĩ khí + morale trong months tháng, giá per1000 mỗi 1.000 quân. Đốc công: công trình xong tháng sau, giá = share × giá xây; nâng cấp thành: level × cấp hiện tại. rich = máy có trên mức này mới tiêu; richManaged = Ủy nhiệm/Tự chơi.',
              'cheer': {'morale': 12, 'months': 3, 'per1000': 200, 'min': 500}, 'rush': {'share': 0.6, 'level': 1500}, 'rich': 20000, 'richManaged': 20000}
P = B['diplomacy']
P['size'] = {'per': 0.25, 'max': 4, 'kinds': ['gift', 'truce', 'truceGold', 'ally']}
P['gift'].update(repeat=0.5, months=12)
P['strongFrom'] = 2
P['strongMin'] = 0.25
P['truceGold']['desc'] = 'Xin đình chiến và nộp lễ (hoàn lại nếu bị từ chối)'
B['tasks']['search']['thin'] = {'free': 2, 'min': 0.25}
L = B['ai']['levels']
B['ai']['attackChance']['player'].update(hard=0.78, veryhard=0.9)
for lv, v in json.loads((Path(__file__).parent / 'dat162' / 'levels.json').read_text(encoding='utf-8')).items():
    L[lv].update(v)
fl = Path(__file__).parent / 'dat162' / 'faction_level.json'
if fl.exists():
    T = json.loads(fl.read_text())
    for sc in data['scenarios'].values():
        for f in sc['factions']:
            if f['id'] in T:
                f['dk'] = T[f['id']]
s = s[:i0] + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + s[end:]

# ---- 4 + 6. screens
rep("      return `<button class=\"bl2 ${s}${lv ? '' : ' none'}\" ${s === 'can' || s === 'busy' ? `data-a=\"bld-go\" data-v=\"${key}\" data-t=\"${k}\"` : 'disabled'}",
    "      return `<button class=\"bl2 ${s}${lv ? '' : ' none'}\" ${s === 'can' || s === 'busy' ? `data-a=\"bld-go\" data-v=\"${key}\" data-t=\"${k}\"` : rush ? `data-a=\"rush\" data-v=\"${key}\" data-t=\"bld\"` : 'disabled'}")
rep("      const l3 = s === 'wip' ? `còn ${c.bq.turns} tháng`", "      const l3 = s === 'wip' ? (rush ? 'Đốc công' : 'còn 1 tháng')")
rep("const l2 = wip ? `Cấp ${lv} → ${c.bq.lv || nl}`", "const rush = wip && c.bq.turns > 1;\n      const l2 = wip ? `Cấp ${c.bq.lv || nl} · ${c.bq.turns} th`")
rep("c.build > 0 ? go3('infra', 'Xây dựng', false, `còn ${c.build} lượt`, true)",
    "c.build > 1 ? go3('infra', 'Đốc công', true, `Đốc công ${c.build} th`, true).replace(`data-a=\"pick\" data-v=\"${key}\" data-t=\"infra\"`, `data-a=\"rush\" data-v=\"${key}\" data-t=\"level\"`) : c.build > 0 ? go3('infra', 'Xây dựng', false, `còn ${c.build} lượt`, true)")
rep("    h += `<div class=\"acts3 two\"><button class=\"ubtn\" data-a=\"pick\" data-v=\"${key}\" data-t=\"transport\"", """    h += `<div class="cheer1">${cheerBtn(key)}</div>`;
    h += `<div class="acts3 two"><button class="ubtn" data-a="pick" data-v="${key}" data-t="transport\"""")
rep("  if (g.target && jc.length) {\n    h += `<div class=\"sec\">4. Hợp binh", "  h += `<div class=\"cheer1\">${cheerBtn(from, 1)}</div>`;\n  if (g.target && jc.length) {\n    h += `<div class=\"sec\">4. Hợp binh")
rep("function buildNow(key, k) {", """// v1.62 (Nam): Khao quân button (Quân sự tab and attack window), Đốc công question
function cheerBtn(key, atk) {
  const { D, st } = A, B = D.balance, c = st.cities[key], n = cheerLeft(st, c), cost = cheerCost(B, c), K = B.sinks.cheer;
  if (n) return `<div class="cheer on"><b>Đã khao quân</b><small>Sĩ khí +${K.morale}, còn ${n} tháng</small></div>`;
  return `<button class="cheer" data-a="cheer" data-v="${key}:${atk ? 1 : 0}" ${st.factions[st.player].gold >= cost && c.troops >= 1000 ? '' : 'disabled'}><b>Khao quân</b><small>Sĩ khí +${K.morale} trong ${K.months} tháng, cả công lẫn thủ · ${fmt(cost)} lượng</small></button>`;
}
function askRush(key, what) {
  const { D, st } = A, B = D.balance, c = st.cities[key], cost = rushCost(B, c, what);
  if (!cost) return;
  const nm = what === 'level' ? `nâng cấp thành lên cấp ${c.level + 1}` : `${B.buildings[c.bq.k].name} cấp ${c.bq.lv || bldLv(c, c.bq.k) + 1}`, left = what === 'level' ? c.build : c.bq.turns;
  modal(`<div class="ribbon"><b>Đốc công</b><span>${esc(cname(D, key))}</span></div><p>Thêm ${fmt(cost)} lượng để ${esc(nm)} xong ngay tháng sau (đang còn ${left} tháng). Ngân lượng hiện có: ${fmt(st.factions[st.player].gold)}.</p>
    <div class="actions"><button class="parch-btn" data-a="close">Thôi</button><button class="endturn" data-a="rush-go" data-v="${key}" data-t="${what}" ${st.factions[st.player].gold >= cost ? '' : 'disabled'}>Đốc công</button></div>`);
}
function buildNow(key, k) {""")
rep("    case 'bld-go': buildNow(v, b.dataset.t); break;\n", """    case 'bld-go': buildNow(v, b.dataset.t); break;
    case 'rush': askRush(v, b.dataset.t); break;
    case 'rush-go': { const r = rushWork(D, st, v, b.dataset.t); closeModal(); toast(r.ok ? `Đốc công: xong vào tháng sau, −${fmt(r.cost)} lượng` : r.reason); if (A.sheet) A.sheet.keepScroll = true; draw(); break; }
    case 'cheer': { const [ck, inAtk] = v.split(':'), r = cheerTroops(D, st, ck); toast(r.ok ? `Khao quân ${cname(D, ck)}: sĩ khí tăng, −${fmt(r.cost)} lượng` : r.reason);
      if (A.sheet) A.sheet.keepScroll = true; draw(); if (+inAtk && A.atk) openAttack(A.atk.from); break; }
""")
rep("[['Quân số', fmt(AR.troops)], ['Sĩ khí', g.mA],", "[['Quân số', fmt(AR.troops)], ['Sĩ khí', Math.round(g.mA + cheerArmy(B, st, AR.ids))],")
rep("[['Quân số', fmt(c.troops)], ['Sĩ khí', g.mD],", "[['Quân số', fmt(c.troops)], ['Sĩ khí', g.mD + cheerOf(B, st, c)],")
rep("<small>${f.cities.length} thành · ${n} tướng</small></span>", "<small>${f.cities.length} thành · ${n} tướng${f.dk ? ` · <em class=\"dk d${f.dk}\">${FAC_DK[f.dk]}</em>` : ''}</small></span>")
rep("function showMenu() {\n  if (!A.st)", "// v1.62 (Nam): how hard each lord is to play (from simulated games at Cao thủ)\nconst FAC_DK = ['', 'Dễ', 'Vừa', 'Khó', 'Rất khó'];\nfunction showMenu() {\n  if (!A.st)")
rep(".cc-fi small { font: 500 13px/1.3 var(--ui); color: #5a3a1e; }", """.cc-fi small { font: 500 13px/1.3 var(--ui); color: #5a3a1e; }
.cc-fi .dk { font-style: normal; font-weight: 700; } .cc-fi .d1 { color: #2f6b12; } .cc-fi .d2 { color: #7a5200; } .cc-fi .d3 { color: #a83a00; } .cc-fi .d4 { color: #9c1414; }
.cheer1 { margin: 6px 0; } .cheer { display: block; width: 100%; box-sizing: border-box; padding: 7px 10px; border: 1.5px solid #c9a24f; border-radius: 7px; background: linear-gradient(#fffaf0, #f1e0b4); color: #3d2a1b; text-align: center; font: inherit; }
.cheer b { display: block; font-size: 15px; } .cheer small { display: block; font-size: 12.5px; color: #6b5236; } .cheer:disabled { opacity: .55; } .cheer.on { border-color: #3f8a1c; background: linear-gradient(#f2ffe0, #d6ecb0); }""")
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s)
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
