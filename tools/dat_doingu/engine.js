// ---- v1.81 (Nam): five officers on the field, one in each position. Both sides: a city also sends out only its best five.
//   soai  Thống Soái  Thống: leads the whole army          phong Tiên Phong  Võ: the blow of the army, first to a duel
//   su    Quân Sư     Trí: tactics, fights the battle of wits   pho Phó Tướng  Thống: keeps the ranks together
//   luong Đốc Lương   Chính: less food on the march, fewer men lost
// An empty position is covered by the best of the others at C.cover of the stat. pos = { soai: id, ... }.
const POS = [
  { k: 'soai', n: 'Thống Soái', s: 'CMD' }, { k: 'phong', n: 'Tiên Phong', s: 'STR' }, { k: 'su', n: 'Quân Sư', s: 'INT' },
  { k: 'pho', n: 'Phó Tướng', s: 'CMD' }, { k: 'luong', n: 'Đốc Lương', s: 'GOV' },
];
const posIds = pos => POS.map(p => pos[p.k]).filter(Boolean);
const posOf = (pos, id) => POS.find(p => pos?.[p.k] === id) || null;
// the best arrangement of the officers; keep = places already given; n = how many may stand on the field;
// min = least stat for the two supporting places (computer armies leave weaker men at home); star = bonus on Võ by officer
function fieldPos(D, ids, keep, n = POS.length, min = 0, star) {
  const pos = {};
  if (keep) for (const p of POS) if (ids.includes(keep[p.k])) pos[p.k] = keep[p.k];
  const used = new Set(posIds(pos)), L = ids.filter(id => !used.has(id)), C = D.balance.combat;
  let room = n - used.size;
  if (!L.length || room <= 0) return pos;
  const val = (id, s) => stat(D, id, s) + (s === 'STR' && star ? star(id) : 0);
  const main = [['soai', C.cmdRatio], ['phong', C.strRatio], ['su', C.intRatio]], all = Object.fromEntries(main.map(([k], i) => [k, Math.max(...ids.map(id => val(id, POS[i].s)))]));
  // the three best men for each of the main places are enough to find the best arrangement
  const cand = main.map(([k], i) => pos[k] ? [pos[k]] : [null, ...L.map(id => [id, val(id, POS[i].s)]).sort((a, b) => b[1] - a[1]).slice(0, 3).map(x => x[0])]);
  let best = null, bv = -1;
  for (const a of cand[0]) for (const b of cand[1]) { if (b && b === a) continue; for (const c of cand[2]) {
    if (c && (c === a || c === b)) continue;
    const T = [a, b, c], put = T.filter((id, i) => id && !pos[main[i][0]]).length;
    if (put > room || (!a && L.length)) continue;
    const v = T.reduce((s, id, i) => s + main[i][1] * (id ? val(id, POS[i].s) : all[main[i][0]] * C.cover), 0);
    if (v > bv) { bv = v; best = T; }
  } }
  if (best) best.forEach((id, i) => { if (id && !pos[main[i][0]]) { pos[main[i][0]] = id; used.add(id); room--; } });
  for (const k of ['pho', 'luong']) {
    if (pos[k] || room <= 0) continue;
    const s = k === 'pho' ? 'CMD' : 'GOV', id = L.filter(x => !used.has(x)).reduce((a, x) => (a == null || stat(D, x, s) > stat(D, a, s) ? x : a), null);
    if (id && stat(D, id, s) >= min) { pos[k] = id; used.add(id); room--; }
  }
  return pos;
}
// what a position is worth: its holder, or the best other officer standing in
function posVal(D, pos, k) {
  const s = POS.find(p => p.k === k).s, on = posIds(pos);
  if (pos[k]) return stat(D, pos[k], s);
  return on.length ? Math.max(...on.map(id => stat(D, id, s))) * D.balance.combat.cover : 0;
}
// Đốc Lương: share of the food of the march / of the dead that is saved (only a real holder)
const foodCut = (D, pos) => (pos.luong ? stat(D, pos.luong, 'GOV') / 100 * D.balance.combat.foodCut : 0);
const deadCut = (D, pos) => (pos.luong ? stat(D, pos.luong, 'GOV') / 100 * D.balance.combat.deadCut : 0);

