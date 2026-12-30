// ---- Nam 2026-12-30: Tung tin đồn (an enemy city next door loses order and morale) and Ly gián (an enemy officer next
// door loses loyalty). Both as often as we have officers; each further success on the same target in a month is harder.
const PLOT = {
  again: 0.8, min: 0.03, max: 0.95,
  rumor: { base: 0.5, per: 0.008, calm: 70, order: 0.003, noOne: 30, stab: [6, 0.08], mor: [3, 0.045], morMax: 25, heal: 5, fail: 5 },
  sow: { base: 0.45, per: 0.008, loy: 75, loyPer: 0.01, kin: 0.4, loss: [5, 0.06], sour: 70, sourLoss: 2, fail: 8, dull: 50 },
  ai: { p: 0.4, vsAi: 0.25, minP: 0.4, talk: 0.15, gold: 4, loy: 95 },   // computer realms: at most one try a month each; × level.ke against the player
};
const PLOTS = new Set(['rumor', 'sow']);
const rumorOf = (st, c) => (c?.rm && c.rm.f === c.owner ? c.rm.v : 0);   // morale the rumours have cost this city, heals month by month
const plotN = (st, x) => (x?.pl && x.pl.t === st.turn ? x.pl.n : 0);
const plotHit = (st, x) => { x.pl = { t: st.turn, n: plotN(st, x) + 1 }; };
const plotCap = p => Math.max(PLOT.min, Math.min(PLOT.max, p));
// the clearest head among the officers of the city sees through the rumours
function rumorGuard(D, st, key) { const c = st.cities[key]; return c.owner ? witChamp(D, st, officersIn(st, key, c.owner).map(o => o.id)) : null; }
function rumorChance(D, st, oid, key) {
  const K = PLOT.rumor, c = st.cities[key], g = rumorGuard(D, st, key);
  const p = K.base + K.per * (witPow(D, st, oid) - (g ? witPow(D, st, g) : K.noOne)) + K.order * (K.calm - c.stability) + (skFx(D, oid, 'ke') - (g ? skFx(D, g, 'see') : 0)) / 100;
  return plotCap(p * PLOT.again ** plotN(st, c));
}
const rumorHit = (D, oid) => { const K = PLOT.rumor, i = stat(D, oid, 'INT'); return { stab: Math.round(K.stab[0] + K.stab[1] * i), mor: Math.round(K.mor[0] + K.mor[1] * i) }; };
const sowKin = (D, st, tid) => { const R = st.factions[st.officers[tid].fac]?.ruler; return !!R && (isKinR(D, tid, R) || !!wedLink(st, tid, R) || husbandOf(st, tid) === R); };
const sowSour = (st, x) => !!(x.gr && x.gr.t > st.turn);
function sowChance(D, st, oid, tid) {
  const K = PLOT.sow, x = st.officers[tid];
  if (!x || x.st !== 'active' || !x.fac) return 0;
  const p = K.base + K.per * (witPow(D, st, oid) - witPow(D, st, tid)) + K.loyPer * (K.loy - x.loy) + (sowSour(st, x) ? 0.1 : 0) + (skFx(D, oid, 'ke') - skFx(D, tid, 'see')) / 100;
  return plotCap(p * (1 + (skFx(D, oid, 'bribe') + facFx(st, st.officers[oid]?.fac, 'bribe')) / 100) * (1 - Math.min(95, skFx(D, tid, 'firm')) / 100) * (1 - facFx(st, x.fac, 'firm') / 100) * (sowKin(D, st, tid) ? K.kin : 1) * PLOT.again ** plotN(st, x));
}
const sowLoss = (D, st, tid) => { const K = PLOT.sow, x = st.officers[tid]; return Math.max(1, Math.round((K.loss[0] + K.loss[1] * Math.max(0, 100 - stat(D, tid, 'INT')) + (x.loy < K.sour ? K.sourLoss : 0)) * (sowKin(D, st, tid) ? 0.5 : 1))); };
// why he is easy or hard to turn against his lord, in words
function sowWhy(D, st, tid) {
  const x = st.officers[tid], w = [];
  if (stat(D, tid, 'INT') < PLOT.sow.dull) w.push('Trí thấp');
  if (sowSour(st, x)) w.push('đang oán chúa'); else if (x.loy < PLOT.sow.sour) w.push('bất mãn');
  if (sowKin(D, st, tid)) w.push('thân với chúa');
  if (skFx(D, tid, 'firm') >= 30) w.push('trung nghĩa');
  return w;
}
function plotCheck(D, st, o, t) {
  if (t.type === 'rumor') {
    const c = st.cities[t.target];
    if (!c || !c.owner || c.owner === o.fac) return fail('Chọn thành địch');
    if (!D.adj[o.city].includes(c.key)) return fail('Chỉ tung tin sang thành kề');
    if (atPeace(st, o.fac, c.owner)) return fail('Đang đình chiến hoặc đồng minh');
    if (c.stability <= 0 && rumorOf(st, c) >= PLOT.rumor.morMax) return fail('Lòng dân và quân đã loạn hết mức');
    return OK;
  }
  const x = st.officers[t.target];
  if (!x || x.st !== 'active' || !x.fac || x.fac === o.fac) return fail('Chọn tướng địch');
  if (!D.adj[o.city].includes(x.city)) return fail('Chỉ ly gián tướng ở thành kề');
  if (x.id === st.factions[x.fac].ruler) return fail('Không ly gián được quân chủ');
  if (husbandOf(st, x.id) === st.factions[x.fac].ruler) return fail('Phu nhân của quân chủ, không ly gián được');
  if (atPeace(st, o.fac, x.fac)) return fail('Đang đình chiến hoặc đồng minh');
  if (x.loy <= 0) return fail('Đã hết lòng trung');
  return OK;
}
function plotResolve(D, st, o, t) {
  const who = name(D, o.id), f = st.factions[o.fac], bad = (lf, n) => { const r = rel(st, o.fac, lf); r.att = Math.max(-100, r.att - n); };
  if (!plotCheck(D, st, o, t).ok) { refund(st, o); return { msg: `${who}: mục tiêu không còn, hoàn ngân lượng` }; }
  if (t.type === 'rumor') {
    const c = st.cities[t.target], cn = cname(D, c.key), p = rumorChance(D, st, o.id, c.key), pc = Math.round(p * 100);
    if (rand(st) >= p) {
      bad(c.owner, PLOT.rumor.fail);
      return { msg: `${who} tung tin đồn ở ${cn} thất bại (${pc}%)`, other: { fac: c.owner, text: `${cn}: dẹp được tin đồn do ${who} của ${f.name} tung ra` } };
    }
    const h = rumorHit(D, o.id), s = Math.min(c.stability, h.stab), m = Math.min(PLOT.rumor.morMax - rumorOf(st, c), h.mor), v = rumorOf(st, c) + m;
    c.stability -= s; c.rm = { f: c.owner, v }; plotHit(st, c);
    return { win: 1, msg: `${who} tung tin đồn ở ${cn}: trị an −${s} (còn ${c.stability}), sĩ khí −${m}`, other: { fac: c.owner, text: `${cn}: tin đồn của ${f.name} lan khắp thành, trị an −${s} (còn ${c.stability}), sĩ khí −${m}` } };
  }
  const x = st.officers[t.target], xn = name(D, x.id), p = sowChance(D, st, o.id, x.id), pc = Math.round(p * 100);
  if (rand(st) >= p) {
    bad(x.fac, PLOT.sow.fail);
    return { msg: `${who} ly gián ${xn} thất bại (${pc}%)`, other: { fac: x.fac, text: `${xn} không mắc kế ly gián của ${f.name}` } };
  }
  const n = Math.min(x.loy, sowLoss(D, st, x.id));
  x.loy -= n; plotHit(st, x);
  return { win: 1, msg: `${who} ly gián ${xn}: trung thành −${Math.round(n)} (còn ${Math.round(x.loy)})`, other: { fac: x.fac, text: `${xn} (${cname(D, x.city)}) trúng kế ly gián của ${f.name}: trung thành −${Math.round(n)} (còn ${Math.round(x.loy)})` } };
}
// a computer realm plots now and then: rumours where it means to fight, discord where a heart already wavers
// roll: { me, ai } = whether this realm plots this month against the player / against the others
function plotAi(D, st, fid, S, o, c, spare, roll) {
  const K = PLOT.ai, B = D.balance;
  let best = null;
  for (const k of D.adj[c.key]) {
    const n = st.cities[k], me = n.owner === st.player;
    if (!n.owner || n.owner === fid || !(me ? roll.me : roll.ai) || atPeace(st, fid, n.owner) || (me && st.turn <= protTurns(st, fid, S))) continue;
    if (spare > B.tasks.rumor.cost * K.gold && n.stability > 25) { const p = rumorChance(D, st, o.id, k); if (p >= K.minP && (!best || p + K.talk > best.p)) best = { p: p + K.talk, t: { type: 'rumor', target: k } }; }
    if (spare > B.tasks.sow.cost * K.gold) for (const x of officersIn(st, k, n.owner)) {
      if (x.id === st.factions[n.owner].ruler || husbandOf(st, x.id) === st.factions[n.owner].ruler || x.loy >= K.loy) continue;
      const p = sowChance(D, st, o.id, x.id), v = p + (n.gov === x.id ? 0.1 : 0);
      if (p >= K.minP && (!best || v > best.p)) best = { p: v, t: { type: 'sow', target: x.id } };
    }
  }
  return best?.t || null;
}
const plotRoll = (st, S) => ({ me: rand(st) < PLOT.ai.p * (S.ke ?? 0.4), ai: rand(st) < PLOT.ai.vsAi });

