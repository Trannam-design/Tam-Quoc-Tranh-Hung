// ---- v1.75 (Nam): when a computer realm attacks one of the player's cities the garrison may answer before the battle:
// one duel and one stratagem. Good minds, commanders and fighters weaken the attackers; a clever enemy officer sees through it.
// The turn stops for it (endTurnG); delegated cities, Tự chơi and the simulations let the officers decide (siegeAuto).
const SIEGE = {
  // stat: whose skill counts; need: least value; base chance at 75, + per point above; foe: − per point of the best enemy Trí above 60
  fire: { n: 'Hỏa công', stat: 'INT', need: 70, base: 0.55, foe: 0.01, sk: { hoake: 0.15, thantoan: 0.1 } },
  raid: { n: 'Tập kích đêm', stat: 'STR', need: 75, base: 0.55, foe: 0.007, sk: { vosong: 0.08, vosong_lb: 0.1, dungtuong: 0.05 } },
  bluff: { n: 'Nghi binh', stat: 'INT', need: 65, base: 0.6, foe: 0.012, sk: { thantoan: 0.1 } },
  hold: { n: 'Bày trận cố thủ', stat: 'CMD', need: 70, base: 0.75, foe: 0.004, sk: { cothu: 0.1 } },
  empty: { n: 'Không thành kế', stat: 'INT', need: 88, base: 0, foe: 0.005, sk: { thantoan: 0.05 }, max: 0.4 },
};
const siegeManaged = (st, key) => !!(st.auto?.on || (st.delegations || []).some(d => d.cities.includes(key)));
const siegeVal = (D, k, id) => (k === 'raid' ? stat(D, id, 'STR') * 0.7 + stat(D, id, 'CMD') * 0.3 : stat(D, id, SIEGE[k].stat));
const siegeSage = (D, sg) => sg.ids.filter(id => !sg.outA.includes(id)).reduce((a, id) => (!a || stat(D, id, 'INT') > stat(D, a, 'INT') ? id : a), null);
// the officer's order oid is an attack on a city of the player that is really going to be fought: collect both sides, else null
function siegeOpen(D, st, oid) {
  const B = D.balance, o = st.officers[oid], t = o?.task, tc = t?.type === 'attack' && !t.done ? st.cities[t.target] : null;
  if (!tc || tc.owner !== st.player || o.fac === st.player) return null;
  const army = [o, ...Object.values(st.officers).filter(x => x !== o && x.st === 'active' && x.fac === o.fac && x.task?.type === 'attack' && !x.task.done && x.task.target === t.target)];
  const ids = army.map(x => x.id), troops = army.reduce((s, x) => s + (x.task.troops || 0), 0);
  const training = troops ? Math.round(army.reduce((s, x) => s + (x.task.troops || 0) * x.task.training, 0) / troops) : 0;
  // as in resolveTask: men about to march out stay and defend
  for (const x of Object.values(st.officers)) if (x.fac === tc.owner && x.task && !x.task.done && (x.task.type === 'attack' || x.task.type === 'transport') && x.task.from === tc.key) cancelTask(D, st, x.id);
  const defIds = officersIn(st, tc.key, tc.owner).map(x => x.id), power = cityBld(B, st.cities[t.from], 'power');
  if (!troops || !(tc.troops > 0) || !defIds.length) return null;
  if (B.combat.abortBelow && battleOdds(B, D, { troops, training, ids: ids.slice(0, B.combat.maxOfficers), power }, tc, defIds).p < B.combat.abortBelow) return null;
  return (st.siege = { turn: st.turn, by: oid, fac: o.fac, from: t.from, target: tc.key, ids, defIds, troops, training, power, def0: tc.troops,
    kill: 0, lost: 0, mA: 0, mD: 0, def: 1, outA: [], outD: [], duel: null, ke: null, back: false, notes: [] });
}
// both sides as they will meet, x = what a stratagem would add
function siegeSides(D, st, sg, x = {}) {
  const DA = duelAdj(st, sg.fac, sg.target, sg.ids, sg.defIds), ids = DA.ids.filter(id => !sg.outA.includes(id));
  return { defIds: DA.defIds.filter(id => !sg.outD.includes(id)), atk: { troops: sg.troops - sg.kill - (x.kill || 0), training: sg.training, power: sg.power, ids: ids.length ? ids : DA.ids,
    mA: DA.mA + sg.mA + (x.mA || 0), mD: DA.mD + sg.mD + (x.mD || 0), defMul: sg.def * (x.def || 1) } };
}
function siegeHold(D, st, sg, x = {}) {
  if (sg.back || x.back) return 1;
  const c = st.cities[sg.target], S = siegeSides(D, st, sg, x);
  return 1 - battleOdds(D.balance, D, S.atk, { ...c, troops: c.troops - (x.lost || 0) }, S.defIds).p;
}
const siegeFit = (st, sg) => sg.defIds.filter(id => !sg.outD.includes(id) && !injLeft(st, id));
const siegeFighters = (D, st, sg) => siegeFit(st, sg).filter(id => duelOk(D, id));
function siegeChance(D, st, sg, k, id) {
  const K = SIEGE[k], v = siegeVal(D, k, id), sage = siegeSage(D, sg), e = sage ? stat(D, sage, 'INT') : 0;
  const p = (k === 'empty' ? 0.2 + (v - K.need) * 0.02 : K.base + (v - 75) * 0.012) + (K.sk[D.officers[id].k] || 0) - Math.max(0, e - 60) * K.foe;
  return Math.max(0.05, Math.min(K.max || 0.9, p));
}
// what a stratagem changes when it works / when the enemy sees through it (r: ± luck of the damage)
function siegeEffect(st, sg, k, v, r = 1) {
  const men = sg.troops - sg.kill, g = st.cities[sg.target].troops, hit = b => Math.round(men * Math.min(0.15, b + Math.max(0, v - 70) * 0.002) * r / 10) * 10;
  switch (k) {
    case 'fire': return [{ kill: hit(0.08), mA: -8 }, { mD: -5 }];
    case 'raid': { const n = hit(0.07); return [{ kill: n, mA: -5, lost: Math.min(Math.round(n * 0.25 / 10) * 10, Math.round(g * 0.05)) }, { lost: Math.round(g * 0.04 / 10) * 10, mD: -5 }]; }
    case 'bluff': return [{ mA: -18 }, { mD: -5 }];
    case 'hold': return [{ def: 1.2 + Math.max(0, v - 70) * 0.006 }, {}];
    default: return [{ back: true }, { mD: -20 }];
  }
}
// every stratagem the garrison can use now, with its best officer, chance and the odds of holding the city if it works
function siegeOptions(D, st, sg) {
  if (sg.ke || sg.back) return [];
  const fit = siegeFit(st, sg), out = [];
  for (const k of Object.keys(SIEGE)) {
    // the empty city: only a garrison far weaker than the enemy has a reason to try it
    if (k === 'empty' && sg.troops - sg.kill < st.cities[sg.target].troops * 2) continue;
    const L = fit.filter(id => stat(D, id, SIEGE[k].stat) >= SIEGE[k].need).map(id => ({ k, id, p: siegeChance(D, st, sg, k, id), v: siegeVal(D, k, id) })).sort((a, b) => b.p - a.p || b.v - a.v);
    if (!L.length) continue;
    const [win, bad] = siegeEffect(st, sg, k, L[0].v);
    out.push({ ...L[0], win, bad, hold: siegeHold(D, st, sg, win) });
  }
  return out;
}
function siegeKe(D, st, sg, k) {
  const x = siegeOptions(D, st, sg).find(y => y.k === k);
  if (!x) return null;
  const c = st.cities[sg.target], n = D.officers[x.id].n, ok = rand(st) < x.p, e = siegeEffect(st, sg, k, x.v, 0.85 + rand(st) * 0.3)[ok ? 0 : 1], sage = siegeSage(D, sg);
  sg.kill += e.kill || 0; sg.mA += e.mA || 0; sg.mD += e.mD || 0; sg.def *= e.def || 1; sg.back = !!e.back;
  if (e.lost) { sg.lost += e.lost; c.troops -= e.lost; }
  const vi = m => m.toLocaleString('vi'), by = sage && stat(D, sage, 'INT') >= 70 ? `bị ${D.officers[sage].n} nhìn thấu` : 'không thành';
  let text = ok ? ({
    fire: `${n} dùng hỏa công đốt trại, địch mất ${vi(e.kill || 0)} quân, sĩ khí −8`,
    raid: `${n} tập kích trại địch trong đêm, địch mất ${vi(e.kill || 0)} quân, ta mất ${vi(e.lost || 0)}, sĩ khí địch −5`,
    bluff: `${n} bày nghi binh, quân địch hoang mang, sĩ khí −18`,
    hold: `${n} bày trận cố thủ, sức thủ +${Math.round(((e.def || 1) - 1) * 100)}%`,
    empty: `${n} mở cổng thành gảy đàn, địch ngờ có phục binh, rút quân`,
  })[k] : ({
    fire: `Hỏa công của ${n} ${by}, sĩ khí ta −5`,
    raid: `${n} tập kích đêm ${by}, ta mất ${vi(e.lost || 0)} quân, sĩ khí −5`,
    bluff: `Nghi binh của ${n} ${by}, sĩ khí ta −5`,
    hold: `Trận thế của ${n} ${by}, không thêm sức thủ`,
    empty: `Không thành kế của ${n} ${by}, sĩ khí ta −20`,
  })[k];
  D_N = id => D.officers[id].n;
  const more = [];
  if (ok) { st.officers[x.id].merit = st.turn; if (SIEGE[k].stat === 'INT') more.push(growAdd(D, st, x.id, 'i')); } else if (k === 'raid') more.push(wound(st, x.id, 0.25, [1, 3]));
  text += more.filter(Boolean).map(m => `, ${m}`).join('');
  sg.ke = { k, id: x.id, p: x.p, ok, text }; sg.notes.push(text);
  return sg.ke;
}
// our officer a challenges the attackers' best fighter; same rules and same morale as a duel before our own attacks
function siegeDuel(D, st, sg, a) {
  if (sg.duel || sg.back || !siegeFighters(D, st, sg).includes(a)) return null;
  const keep = st.duel, d = duelChamp(D, st, sg.ids), n = id => D.officers[id].n;
  st.duel = null;
  const r = doDuel(D, st, st.player, sg.target, sg.target, a, d);
  st.duel = keep;
  if (r.res === 'refused') sg.mA -= DUEL.refuse;
  if (r.res === 'won') { sg.mA -= DUEL.lose; sg.outA.push(d); }
  if (r.res === 'lost') { sg.mD -= DUEL.lose; sg.outD.push(a); }
  sg.duel = r;
  sg.notes.push(r.res === 'refused' ? `${n(a)} khiêu chiến, ${d ? n(d) : 'địch'} không dám ra` : `${n(a)} đấu tướng ${r.res === 'won' ? 'thắng' : 'thua'} ${n(d)}`);
  return r;
}
// the officers decide themselves: a duel when ours is clearly better, then the stratagem with the best expected odds
function siegeAuto(D, st, sg) {
  if (!sg.duel) {
    const a = duelChamp(D, st, siegeFighters(D, st, sg)), d = duelChamp(D, st, sg.ids);
    if (a && (!d || duelPow(D, st, a) > duelPow(D, st, d) * 1.05)) siegeDuel(D, st, sg, a);
  }
  if (!sg.ke) {
    const now = siegeHold(D, st, sg), best = siegeOptions(D, st, sg).map(x => ({ k: x.k, ev: x.p * x.hold + (1 - x.p) * siegeHold(D, st, sg, x.bad) })).sort((a, b) => b.ev - a.ev)[0];
    if (best && best.ev > now + 0.01) siegeKe(D, st, sg, best.k);
  }
}

