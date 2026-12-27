// (Nam: "AI ở mức Cao thủ hơi dễ") computer garrisons answer the player's attacks with a stratagem too, as our own cities do.
// How often = ai.levels[..].ke. The empty city trick stays ours. Returns the siege record for siegeSides, or null.
const keP = (D, st, c) => (c.owner && c.owner !== st.player && D.balance.ai.levels[st.difficulty || D.balance.ai.default]?.ke) || 0;
function aiKe(D, st, fac, from, target, ids, defIds, troops, training, power) {
  const c = st.cities[target], ke = keP(D, st, c);
  if (!ke || !(c.troops > 0) || !defIds.length || rand(st) >= ke) return null;
  const sg = { turn: st.turn, by: null, fac, from, target, ids, defIds: duelAdj(st, fac, target, ids, defIds).defIds, troops, training, power, def0: c.troops,
    kill: 0, lost: 0, mA: 0, mD: 0, def: 1, outA: [], outD: [], duel: null, ke: null, back: false, notes: [] };
  const now = siegeHold(D, st, sg), best = siegeOptions(D, st, sg).filter(x => x.k !== 'empty')
    .map(x => ({ k: x.k, ev: x.p * x.hold + (1 - x.p) * siegeHold(D, st, sg, x.bad) })).sort((a, b) => b.ev - a.ev)[0];
  // a hopeless or a safe garrison still tries: the best stratagem costs little
  if (!best || best.ev < now) return null;
  const m0 = sg.mA, d0 = sg.def, r = siegeKe(D, st, sg, best.k), n = D.officers[r.id].n, vi = x => x.toLocaleString('vi');
  sg.say = !r.ok ? `ta phá được kế ${SIEGE[r.k].n} của ${n}` : `${n} bên địch dùng kế ${SIEGE[r.k].n}: ${[sg.kill ? `ta mất ${vi(sg.kill)} quân` : '', sg.mA < m0 ? `sĩ khí ta −${m0 - sg.mA}` : '', sg.def > d0 ? `sức thủ +${Math.round((sg.def - 1) * 100)}%` : ''].filter(Boolean).join(', ')}`;
  return sg;
}
