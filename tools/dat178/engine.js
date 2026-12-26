// ---- v1.78 (Nam): đấu trí, the battle of wits, beside the duel: the best Trí of each side plot against each other before
// the battle. No refusal; the losing army loses men and heart. st.wits is kept from the attacker's side for the battle.
const WITS = { min: 60, mor: 12, base: 0.04, per: 0.4, max: 0.1, luck: 0.18, edge: 1.06, aiP: 0.5 };   // min = least Trí to start one
const skEx = (D, id, k) => (typeof skFx === 'function' ? skFx(D, id, k) : 0);   // skills of the several-skills version, in %
function witPow(D, st, id) { return stat(D, id, 'INT') * (1 + (typeof skFx === 'function' ? skFx(D, id, 'wit') : D.officers[id].k === 'thantoan' ? 5 : 0) / 100); }
const witChamp = (D, st, ids) => ids.reduce((a, id) => (!a || witPow(D, st, id) > witPow(D, st, a) ? id : a), null);
const witOk = (D, id) => !!id && stat(D, id, 'INT') >= WITS.min;
function witOf(st, fac, target) { const w = st.wits; return w && w.turn === st.turn && w.fac === fac && w.target === target ? w : null; }
// chance that x beats y (both rolls even within ± luck)
function witP(D, st, x, y) {
  const a = witPow(D, st, x), b = witPow(D, st, y), N = 24, at = i => 1 + ((i + 0.5) / N * 2 - 1) * WITS.luck;
  let n = 0;
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) if (a * at(i) >= b * at(j)) n++;
  return n / N / N;
}
// a = the attackers' sage, d = the defenders'; by = the side that starts it ('a' / 'd')
function doWits(D, st, fac, target, a, d, by) {
  if (!a || !d || witOf(st, fac, target)) return null;
  const roll = id => witPow(D, st, id) * (1 + (rand(st) * 2 - 1) * WITS.luck), pa = roll(a), pd = roll(d), won = pa >= pd, w = won ? a : d, l = won ? d : a;
  const guard = 1 - Math.min(80, skEx(D, l, 'witGuard')) / 100;
  const share = Math.min(WITS.max, WITS.base + WITS.per * Math.abs(pa - pd) / Math.max(pa, pd)) * (1 + skEx(D, w, 'witHit') / 100) * guard;
  const res = { turn: st.turn, fac, target, a, d, by, atkWon: won, w, l, pa: Math.round(pa), pd: Math.round(pd), share: Math.round(share * 1000) / 1000, mor: Math.round(WITS.mor * guard) };
  for (const [id, k] of [[w, 'ww'], [l, 'wl']]) { const x = st.officers[id]; x.rec = x.rec || {}; x.rec[k] = (x.rec[k] || 0) + 1; if (k === 'ww') x.merit = st.turn; }
  const m = growAdd(D, st, w, 'i'); if (m) res.note = m;
  return (st.wits = res);
}
const witText = (D, w) => `${D.officers[w.w].n} đấu trí thắng ${D.officers[w.l].n} (bên thua mất ${Math.round(w.share * 100)}% quân, sĩ khí −${w.mor})`;
// contests the officers start themselves. The attackers of a computer realm or of a managed city open with a duel when theirs
// is clearly the better fighter; then the side with the clearly better mind starts a battle of wits. A side the player leads
// himself never starts one by itself. Returns the lines for the report.
function autoContest(D, st, fac, from, target, ids, defIds, SG, manual) {
  const me = st.player, out = [], n = id => D.officers[id].n, own = st.cities[target].owner;
  if (!own || !defIds.length || !ids.length) return out;
  const go = f => (f === me ? 1 : WITS.aiP);
  if (!manual && !SG && !duelOf(st, fac, target)) {
    const a = duelChamp(D, st, ids), d = duelChamp(D, st, defIds);
    if (a && d && duelPow(D, st, a) >= duelPow(D, st, d) * 1.1 && rand(st) < go(fac)) {
      const r = doDuel(D, st, fac, from, target, a, d);
      out.push(r.res === 'refused' ? `${n(a)} khiêu chiến, ${n(d)} không dám ra` : `${n(a)} đấu tướng ${r.res === 'won' ? 'thắng' : 'thua'} ${n(d)}`);
    }
  }
  if (!witOf(st, fac, target)) {
    const a = witChamp(D, st, ids), d = witChamp(D, st, defIds), r = witPow(D, st, a) / Math.max(1, witPow(D, st, d));
    const by = r >= WITS.edge ? 'a' : r <= 1 / WITS.edge ? 'd' : null, f = by === 'a' ? fac : own, x = by === 'a' ? a : d;
    // SG.asked: the player has just seen the window for this city and chose for himself
    if (by && witOk(D, x) && !(f === me && (manual || SG?.asked)) && rand(st) < go(f)) out.push(witText(D, doWits(D, st, fac, target, a, d, by)));
  }
  return out;
}
// an army chosen by the computer or by a manager: a good commander, a strong fighter and a clever mind side by side.
// ids[0] leads and carries the men; n = how many may go
function pickTeam(D, st, offs, n) {
  const L = offs.filter(o => !injLeft(st, o.id)).map(o => ({ o, c: stat(D, o.id, 'CMD'), s: stat(D, o.id, 'STR'), i: stat(D, o.id, 'INT'), e: eager(D, o.id) }));
  if (n <= 0 || !L.length) return [];
  const top = k => L.slice().sort((a, b) => k(b) - k(a)).slice(0, 4);
  const P = [...new Set([...top(x => x.c), ...top(x => x.s + x.e), ...top(x => x.i), ...top(x => x.c + x.s)])];
  const val = T => { const lead = Math.max(...T.map(x => x.c)); return lead * 0.4 + Math.max(...T.map(x => x.s + x.e)) * 0.36 + Math.max(...T.map(x => x.i)) * 0.36 + (T.reduce((a, x) => a + x.c, 0) - lead) * 0.05; };
  let best = null, bv = -1;
  const walk = (i, T) => {
    if (T.length) { const v = val(T); if (v > bv) { bv = v; best = T; } }
    if (T.length < n) for (let j = i; j < P.length; j++) walk(j + 1, [...T, P[j]]);
  };
  walk(0, []);
  return best.slice().sort((a, b) => b.c - a.c).map(x => x.o);
}
// how many of our men and theirs are left after the battle of wits, before the fight itself
function siegeMen(D, st, sg) { const w = witOf(st, sg.fac, sg.target), a = sg.troops - sg.kill, d = st.cities[sg.target].troops; return [w && !w.atkWon ? a - Math.round(a * w.share) : a, w && w.atkWon ? d - Math.round(d * w.share) : d]; }
function siegeWits(D, st, sg) {
  if (sg.back || witOf(st, sg.fac, sg.target)) return null;
  const w = doWits(D, st, sg.fac, sg.target, witChamp(D, st, sg.ids.filter(id => !sg.outA.includes(id))) || witChamp(D, st, sg.ids), witChamp(D, st, siegeFit(st, sg)), 'd');
  if (w) sg.notes.push(witText(D, w));
  return w;
}

