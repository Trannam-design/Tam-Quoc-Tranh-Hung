"""cb2 (Nam 2026-12-18 20:06): battles of 5 rounds (attacker withdraws if the city has not fallen), casualties, walls and
officer bonus rebalanced; smarter delegation / auto mode attacks that keep the home city safe.
- Walls now both strengthen the garrison's blows and shield it: wall factor W = 1 + wall/wallDiv; the defender deals
  x sqrt(W) and takes / sqrt(W) (same overall weight as before, but a walled garrison loses fewer men).
- Officer factor flatter: 0.4 + (0.4 CMD + 0.3 best STR + 0.1 best INT + 0.05 each deputy CMD)/100
  (was 0.2 + 0.55/0.45/0.15/0.1): a great general still wins, but no longer squares into a 3x army.
- Managed cities (Ủy nhiệm / Tự chơi): each attacking city keeps a guard against its other hostile neighbours
  (delegation.guard x their garrison, at least 1,500), sends only the rest, picks the target by odds x worth
  (city level, people, enemy capital, last city of a faction) and sends enough to win clearly when it can.
Usage: python3 -I patch_cb2.py <index.html in> <index.html out>
"""
import json, sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)

# --- walls shield the garrison
sub("  const qd = strength(B, D, 1, c.training, defIds, true) * wallFactor(B, c.wall * (1 - techSiege(D, CUR_ST, atk))) * cityBld(B, c, 'power') * techDefMul(D, CUR_ST, c) * (atk.defMul || 1) * md;",
    "  // cb2: the wall factor is applied inside the battle (half to the garrison's blows, half as a shield)\n"
    "  const w = wallFactor(B, c.wall * (1 - techSiege(D, CUR_ST, atk)));\n"
    "  const qd = strength(B, D, 1, c.training, defIds, true) * cityBld(B, c, 'power') * techDefMul(D, CUR_ST, c) * (atk.defMul || 1) * md;")
sub("  return { qa, qd, S: { fl, ba: ma, bd: md } };", "  return { qa, qd, S: { fl, ba: ma, bd: md, w } };")
sub("  let A = A0, Dd = D0, i = 0;\n  for (; i < C.rounds; i++) {\n    const nA = 1 + (rnd() - 0.5) * C.roundNoise, nD = 1 + (rnd() - 0.5) * C.roundNoise;\n    const dA = C.fire * qd * fd * Dd * nD, dD = C.fire * qa * fa * A * nA;",
    "  let A = A0, Dd = D0, i = 0;\n  const sw = Math.sqrt(S?.w || 1);\n  for (; i < C.rounds; i++) {\n    const nA = 1 + (rnd() - 0.5) * C.roundNoise, nD = 1 + (rnd() - 0.5) * C.roundNoise;\n    const dA = C.fire * qd * sw * fd * Dd * nD, dD = C.fire * qa * fa * A * nA / sw;")
sub("  const C = B.combat, { qa, qd, S } = battleSides(B, D, atk, c, defIds);\n  const r = qa * atk.troops ** 2 / (qd * c.troops ** 2);",
    "  const C = B.combat, { qa, qd, S } = battleSides(B, D, atk, c, defIds);\n  const r = qa * atk.troops ** 2 / (qd * S.w * c.troops ** 2);")
sub("  const { qa, qd, S } = battleSides(B, D, atk, c, defIds);\n  const sa = qa * atk.troops, sd = qd * c.troops;",
    "  const { qa, qd, S } = battleSides(B, D, atk, c, defIds);\n  const sa = qa * atk.troops, sd = qd * S.w * c.troops;")
sub("const T = trialBattles(C, atk.troops, c.troops, qa, qd, S), r = qa * atk.troops ** 2 / (qd * c.troops ** 2);",
    "const T = trialBattles(C, atk.troops, c.troops, qa, qd, S), r = qa * atk.troops ** 2 / (qd * S.w * c.troops ** 2);")
sub("let h = 2166136261 ^ Math.round(A0) ^ (Math.round(D0) << 7) ^ Math.round(qa * 1e4) ^ Math.round(qd * 1e4) * 31;",
    "let h = 2166136261 ^ Math.round(A0) ^ (Math.round(D0) << 7) ^ Math.round(qa * 1e4) ^ Math.round(qd * (S?.w || 1) * 1e4) * 31;")

# --- managed cities: guard the home city, choose the best opportunity
sub("  for (const c of cities) {\n    // war: the best commander leads part of the garrison against the weakest neighbour, if the odds are good\n    if (S.expand && !foodLow && c.troops >= S.attackMinTroops) {",
    "  for (const c of cities) {\n"
    "    // cb2 (Nam): managed cities (Ủy nhiệm / Tự chơi) seize the best opening but keep a guard at home\n"
    "    if (scope.cities && S.expand && !foodLow && c.troops >= S.attackMinTroops) smartAttack(D, st, fid, c, S, scope, q, try_);\n"
    "    // war: the best commander leads part of the garrison against the weakest neighbour, if the odds are good\n"
    "    if (!scope.cities && S.expand && !foodLow && c.troops >= S.attackMinTroops) {")
# joint attacks from managed cities also keep the guard
sub("            return { c, lead, send: Math.round(c.troops * (S.maxAttackShare || S.attackShare) / 100) * 100 }; })",
    "            return { c, lead, send: Math.round((scope.cities ? Math.min(c.troops * (S.maxAttackShare || S.attackShare), c.troops - homeGuard(D, st, fid, c)) : c.troops * (S.maxAttackShare || S.attackShare)) / 100) * 100 }; })")
sub("function planFaction(D, st, fid, strategy, scope = {}) {",
"""// cb2: troops a managed city keeps at home: a share of the strongest hostile neighbour's garrison (it attacks with part
// of it and our walls help), never under 1,500
function homeGuard(D, st, fid, c, skip) {
  const B = D.balance, g = B.delegation.guard ?? 0.6;
  const foes = D.adj[c.key].map(k => st.cities[k]).filter(n => n.key !== skip && n.owner && n.owner !== fid && !atPeace(st, fid, n.owner));
  return Math.max(1500, ...foes.map(n => n.troops * g / Math.sqrt(wallFactor(B, c.wall))));
}
// what a city is worth taking: its level and people, more for an enemy capital or a faction's last city
function cityWorth(D, st, tc) {
  let v = (1 + tc.level) * (1 + tc.pop / 400000);
  if (tc.owner) { const f = st.factions[tc.owner]; if (f.capital === tc.key) v *= 1.3; if (factionCities(st, tc.owner).length === 1) v *= 1.5; }
  return v;
}
function smartAttack(D, st, fid, c, S, scope, q, try_) {
  const B = D.balance, DL = B.delegation;
  const idle = officersIn(st, c.key, fid).filter(o => !o.task);
  if (idle.length < 2) return;
  const by = o => stat(D, o.id, 'CMD') * 0.6 + stat(D, o.id, 'STR') * 0.4;
  const army = idle.slice().sort((a, b) => by(b) - by(a)).slice(0, Math.min(B.combat.maxOfficers, idle.length - 1));
  const ids = army.map(o => o.id);
  let best = null;
  for (const k of D.adj[c.key]) {
    const tc = st.cities[k];
    if (tc.owner === fid || (scope.target && tc.owner !== scope.target) || atPeace(st, fid, tc.owner)) continue;
    const avail = Math.floor((c.troops - homeGuard(D, st, fid, c, k)) / 100) * 100;
    if (avail < B.tasks.attack.minTroops) continue;
    const defIds = tc.owner ? officersIn(st, k, tc.owner).map(x => x.id) : [];
    const noise = q < 1 ? 1 + (2 * rand(st) - 1) * (1 - q) * DL.oddsNoise : 1;
    let pick = null;
    // the smallest army that wins clearly; more men also means fewer dead
    for (const share of [0.4, 0.55, 0.7, 0.85, 1]) {
      const send = Math.round(avail * share / 100) * 100;
      if (send < B.tasks.attack.minTroops) continue;
      const p = battleOdds(B, D, { troops: send, training: c.training, ids, power: cityBld(B, c, 'power') }, tc, defIds).p * noise;
      if (p >= S.attackOdds) { pick = { send, p }; if (p >= Math.min(0.95, S.attackOdds + 0.15)) break; }
    }
    if (!pick) continue;
    const score = pick.p * cityWorth(D, st, tc);
    if (!best || score > best.score) best = { k, score, send: pick.send };
  }
  if (best && try_(army[0].id, { type: 'attack', target: best.k, troops: best.send }))
    for (const m of army.slice(1)) try_(m.id, { type: 'attack', target: best.k, troops: 0 });
}
function planFaction(D, st, fid, strategy, scope = {}) {""")

# --- data
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
D, end = json.JSONDecoder().raw_decode(s[i0:])
B = D['balance']; C = B['combat']
C.update({'cmdBase': 0.4, 'cmdRatio': 0.4, 'strRatio': 0.3, 'intRatio': 0.1, 'deputyRatio': 0.05})
C.update(json.loads(sys.argv[3]) if len(sys.argv) > 3 else {'rounds': 5, 'fire': 0.13, 'atkBreak': 0.45, 'defBreak': 0.55})
C['_cb2'] = ('cb2 (Nam 2026-12-18): giao chiến tối đa 5 hiệp, chưa phá được thành thì bên công rút; tường thành vừa tăng sức '
             'đánh vừa che chắn quân thủ (mỗi bên căn bậc hai hệ số tường); hệ số tướng = 0,4 + (0,4 Thống chủ tướng + 0,3 Võ cao nhất '
             '+ 0,1 Trí cao nhất + 0,05 Thống mỗi phó tướng)/100')
B['delegation']['guard'] = 0.6
B['delegation']['_cb2'] = 'cb2 (Nam): thành do Đô đốc/Tự chơi quản giữ lại ít nhất 0,6 × quân thành địch kề mạnh nhất (chia căn bậc hai hệ số tường của ta), tối thiểu 1.500; chọn mục tiêu theo cơ hội × giá trị thành'
B['version'] = 'v1.05-cb2'
s = s[:i0] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
s = s.replace("GAME_VER = '1.05-cb1'", "GAME_VER = '1.05-cb2'")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
