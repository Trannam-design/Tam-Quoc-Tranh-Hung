#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.66 (Nam 2026-12-24: "AI địch ưu tiên dồn quân ra biên giới, nhưng sẽ ưu tiên dồn đều, và bên nào có thế lực tấn công
nhau thì ưu tiên hơn 1 chút. Ngoài ra AI mình cũng ưu tiên tướng có năng lực cao ra biên giới khi bổ nhiệm"):
- troops from interior cities are shared evenly over the border cities (before: everything to the most threatened one);
  a border city next to a realm we exchanged attacks with in the last 6 months gets 30% more, one that only touches
  empty land or realms at peace gets a quarter. Border cities with clearly too many men also pass some on.
- managed cities (Ủy nhiệm, Tự chơi; the two clever computer levels share this code) keep their best fighters in the
  cities facing an enemy and send good administrators inland.
usage: patch166.py <in> <out> <ver>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---- numbers
rep('"guard":0.2,"_guard"', '"border":{"war":1.3,"quiet":0.25,"months":6,"slack":1.25,"_note":"v1.66 (Nam): quân chia đều cho các thành '
    'biên giới; war = hệ số cho thành giáp thế lực vừa đánh nhau với mình trong months tháng; quiet = thành chỉ giáp đất trống hoặc '
    'thế lực đang hòa; thành biên giới có quân quá slack × phần chia thì san bớt"},"guard":0.2,"_guard"')

# ---- remember who attacked whom
rep("      const loser = tc.owner;\n      // cb1: troops about", "      const loser = tc.owner;\n      if (loser) rel(st, o.fac, loser).hit = st.turn;   // v1.66\n      // cb1: troops about")

# ---- helpers
rep("function planFaction(D, st, fid, strategy, scope = {}) {", """// v1.66 (Nam): how much of the army a border city should hold compared with the other border cities, 0 = not on the border
function borderWeight(D, st, fid, c) {
  const W = D.balance.ai.border;
  let w = 0;
  for (const k of D.adj[c.key]) {
    const n = st.cities[k].owner;
    if (n === fid) continue;
    if (!n || atPeace(st, fid, n)) { w = Math.max(w, W.quiet); continue; }
    const hit = st.dip?.[relKey(fid, n)]?.hit;
    w = Math.max(w, hit != null && st.turn - hit <= W.months ? W.war : 1);
  }
  return w;
}
// v1.66: share the troops out evenly over the border cities that can be reached by our own roads
function spreadTroops(D, st, fid, cities, S, scope, keepT, try_) {
  const B = D.balance, W = B.ai.border, cap = x => Math.floor(troopCap(B, x) * (B.infra.holdMul || 1.3));
  const inside = x => Math.max(1500, troopCap(B, x) * 0.25);   // v1.19: an interior city keeps a quarter of its capacity
  const wt = new Map(cities.map(c => [c.key, borderWeight(D, st, fid, c)]));
  const have = new Map(cities.map(c => [c.key, c.troops]));
  for (const o of factionOfficers(st, fid)) if (o.task?.type === 'transport' && !o.task.done && have.has(o.task.target)) have.set(o.task.target, have.get(o.task.target) + (o.task.troops || 0));
  const left = new Set(cities);
  while (left.size) {
    const first = left.values().next().value, group = [...left].filter(c => c === first || nextHop(D, st, fid, first.key, c.key));
    group.forEach(c => left.delete(c));
    const front = group.filter(c => wt.get(c.key) > 0), inner = group.filter(c => !wt.get(c.key));
    if (!front.length) continue;
    // each front city's fair share: weight x level, at most what it can hold; what a full city cannot take goes to the others
    let pool = front.reduce((a, c) => a + have.get(c.key), 0) + inner.reduce((a, c) => a + Math.max(0, have.get(c.key) - inside(c)), 0);
    const goal = new Map(), open = new Set(front);
    while (open.size) {
      const sum = [...open].reduce((a, c) => a + wt.get(c.key), 0), full = [...open].filter(c => pool * wt.get(c.key) / sum >= cap(c));
      if (!full.length) { for (const c of open) goal.set(c, pool * wt.get(c.key) / sum); break; }
      for (const c of full) { goal.set(c, cap(c)); open.delete(c); pool -= cap(c); }
    }
    const lack = c => goal.get(c) - have.get(c.key);
    const send = (src, most, min) => {
      for (let n = 0; n < 3 && most >= min; n++) {
        const idle = officersIn(st, src.key, fid).filter(x => !x.task);
        if (!idle.length || (n && idle.length < 2)) return;
        const dst = front.filter(c => c !== src && lack(c) >= min).sort((a, b) => lack(b) / goal.get(b) - lack(a) / goal.get(a))[0];
        const hop = dst && nextHop(D, st, fid, src.key, dst.key);
        if (!hop) return;
        const via = st.cities[hop], room = cap(via) - (have.get(hop) ?? via.troops);
        const give = Math.floor(Math.min(most, lack(dst), room, movableTroops(st, src)) / 100) * 100;
        if (give < min) return;
        // managed cities let a good fighter lead the men to the border, the others use whoever is least needed at home
        const fit = scope.cities && wt.get(hop) > W.quiet ? o => -fieldScore(D, st, o.id) : o => stat(D, o.id, 'GOV');
        const o = idle.sort((a, b) => fit(a) - fit(b))[0];
        if (!try_(o.id, { type: 'transport', target: hop, troops: give })) return;
        have.set(src.key, have.get(src.key) - give); have.set(dst.key, have.get(dst.key) + give); most -= give;
      }
    };
    for (const c of inner.sort((a, b) => b.troops - a.troops)) if (c.troops >= 3000) send(c, c.troops - inside(c), 1000);
    // with a target the spearhead (below) gathers the men instead
    if (!scope.target) for (const c of front) if (have.get(c.key) > goal.get(c) * W.slack) send(c, Math.min(-lack(c), c.troops - keepT(c)), 1000);
  }
}
// v1.66: worth in the field (same leaning as officerFactor); a wounded officer cannot march
const fieldScore = (D, st, id) => injLeft(st, id) ? 0 : stat(D, id, 'CMD') * 0.5 + stat(D, id, 'STR') * 0.35 + stat(D, id, 'INT') * 0.15;
function planFaction(D, st, fid, strategy, scope = {}) {""")

# ---- troops
a = s.index("  // hard levels: interior cities send spare troops to the border city facing the most enemies\n")
b = s.index("  // v0.44 (Nam): a manager (delegation or auto mode) keeps each city at least as strong as the strongest\n")
s = s[:a] + s[b:]
rep("  const shortT = x => needT(x) - x.troops;\n", """  const shortT = x => needT(x) - x.troops;
  // v1.66 (Nam): spare troops go to the border, shared evenly; a player's managed city first keeps what its neighbours call for
  if (S.frontier) spreadTroops(D, st, fid, cities, S, scope, scope.cities && !scope.ai ? x => Math.max(needT(x), 1500) : () => 1500, try_);
""")
rep("    for (const dst of cities.filter(x => shortT(x) > 0).sort(", "    if (!scope.ai) for (const dst of cities.filter(x => shortT(x) > 0).sort(")

# ---- officers
rep("    let moves = B.delegation.moves ?? Infinity;   // v0.46 (Nam): no limit\n", """    let moves = B.delegation.moves ?? Infinity;   // v0.46 (Nam): no limit
    // v1.66 (Nam): the best fighters belong on the border: up to an army's worth (maxOfficers) stay in each front city
    const field = o => fieldScore(D, st, o.id), slots = B.combat.maxOfficers;
    const stay = x => new Set(front(x) ? officersIn(st, x.key, fid).sort((a, b) => field(b) - field(a)).slice(0, slots).map(o => o.id) : []);
    const inland = o => stat(D, o.id, 'GOV') - field(o) * 0.5;
""")
rep(".sort((a, b) => stat(D, b.id, w.by) - stat(D, a.id, w.by));", ".sort((a, b) => w.by === 'CMD' ? field(b) - field(a) : inland(b) - inland(a));")
rep("    // v0.50 (Nam): then even out the rest:", """    if (cities.some(front) && !cities.every(front)) {
      const team = new Map(cities.filter(front).map(x => [x, officersIn(st, x.key, fid).filter(o => o.task?.type !== 'move').map(field)]));
      for (const o of factionOfficers(st, fid)) if (o.task?.type === 'move') team.get(st.cities[o.task.target])?.push(field(o));
      // the weakest place in a front city's army; 0 = a place is free
      const weak = x => team.get(x).slice().sort((a, b) => b - a)[slots - 1] ?? 0;
      const best = cities.filter(x => !front(x)).flatMap(idleIn).filter(o => field(o) >= 60).sort((a, b) => field(b) - field(a));
      for (const o of best) {
        if (moves <= 0) break;
        // someone stays behind to govern
        if (officersIn(st, o.city, fid).filter(x => x.task?.type !== 'move' && x.task?.type !== 'transport').length < 2) continue;
        const x = [...team.keys()].sort((a, b) => weak(a) - weak(b))[0];
        if (field(o) < weak(x) + 5) break;
        if (try_(o.id, { type: 'move', target: x.key })) { team.get(x).push(field(o)); moves--; }
      }
    }
    // v0.50 (Nam): then even out the rest:""")
rep("""        const by = front(dst) ? 'CMD' : 'GOV';
        const src = cities.filter(y => y !== dst && cnt.get(y.key) - want(y) >= 1 && cnt.get(y.key) > 1 && idleIn(y).length &&""",
    """        // v1.66: a front city lets its best fighters go only to another front city
        const can = y => { const s = front(dst) ? null : stay(y); return idleIn(y).filter(o => !s?.has(o.id)); };
        const src = cities.filter(y => y !== dst && cnt.get(y.key) - want(y) >= 1 && cnt.get(y.key) > 1 && can(y).length &&""")
rep("        const o = idleIn(src).sort((a, b) => stat(D, b.id, by) - stat(D, a.id, by))[0];", "        const o = can(src).sort((a, b) => front(dst) ? field(b) - field(a) : inland(b) - inland(a))[0];")

# ---- the "AI làm gì" box
rep("', dồn quân từ thành trong ra thành biên giới'", "', dồn quân ra biên giới và chia đều các thành, thành giáp thế lực đang đánh nhau với ta được nhiều hơn một chút'")
rep("      <li>Chỉ tấn công khi cơ hội thắng từ ${pct(f.attackOdds)}", "      <li>Đưa tướng giỏi cầm quân ra các thành giáp địch, tướng giỏi nội chính về thành phía sau.</li>\n      <li>Chỉ tấn công khi cơ hội thắng từ ${pct(f.attackOdds)}")

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
