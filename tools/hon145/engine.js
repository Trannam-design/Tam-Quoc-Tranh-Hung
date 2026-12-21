// ---- js/engine/wed.js
// v1.45 (Nam): marriages, the ruler's harem, marriages granted to officers, sworn brotherhood and children.
// st.mar {wife: husband}, st.swo [[a, b]], st.kids [officer data], o.gr {v, t} = a grudge until turn t.
const WED = { age: 18, ruler: 1000, grant: 500, oath: 300, oathLoy: 90, oathMax: 3, grudge: 24, kidP: 0.012, kidPer: 3, kidMax: 40, momMax: 42, aiP: 0.02, aiWives: 4 };
const isFem = (D, id) => !!D.officers[id]?.f;
const ageOf = (D, st, id) => (D.officers[id]?.b == null ? 30 : st.year - D.officers[id].b);
const miOf = (D, id) => D.officers[id].s[STAT.CHA];
function wedInit(D, st) {
  if (!st.mar) {
    st.mar = {};
    const y = D.scenarios[st.scenarioId]?.start.year ?? st.year;
    for (const [h, w, y0, y1] of D.marriages || []) {
      const W = st.officers[w];
      if (y >= y0 && y < y1 && y - D.officers[w].b >= WED.age && W && W.st !== 'dead' && D.officers[h]) st.mar[w] = h;   // a husband no longer alive leaves a widow
    }
  }
  st.swo = st.swo || []; st.kids = st.kids || []; st.wedV = st.wedV || 1;
  kidsLoad(D, st);
}
// children born in this game are officers of this save only
function kidsLoad(D, st) {
  let ch = false;
  for (const id of Object.keys(D.officers)) if (D.officers[id].kid) { delete D.officers[id]; ch = true; }
  for (const k of st.kids || []) { D.officers[k.id] = k; ch = true; }
  if (ch) D._kin = null;
}
const aliveIn = (st, id) => !!st.officers[id] && st.officers[id].st !== 'dead';
function husbandOf(st, w) { const h = st?.mar?.[w]; return h && aliveIn(st, h) ? h : null; }
function wivesOf(st, h) { return st?.mar ? Object.keys(st.mar).filter(w => st.mar[w] === h && aliveIn(st, w)) : []; }
// a tie made in this game or valid only in this save: 'spouse', 'sworn' or null
function wedLink(st, a, b) {
  if (!st?.mar) return null;
  if (st.mar[a] === b || st.mar[b] === a) return 'spouse';
  for (const [x, y] of st.swo || []) if ((x === a && y === b) || (x === b && y === a)) return 'sworn';
  return null;
}
// hidden talents of the women: shown to the player in words only, never as numbers
const FTRAIT = {
  anh: ['Anh thư', 'Gan dạ hiếu chiến, thích xông trận và nhận lời đấu tướng'],
  khuynh: ['Khuynh quốc', 'Dung nhan say đắm lòng người, dễ thu phục nhân tâm'],
  tai: ['Tài nữ', 'Thông tuệ tinh tường, hay tìm được của quý'],
  hien: ['Hiền đức', 'Khéo lo toan, giúp chợ búa phồn thịnh'],
  phuc: ['Phúc tinh', 'Mang lại may mắn, gặp nạn hay thoát, mùa màng thuận lợi'],
};
function traitsOf(D, id) {
  const d = D.officers[id];
  if (!d?.f) return [];
  if (d._ft) return d._ft;
  const L = [], s = d.s;
  if (s[1] >= 60) L.push('anh');
  if (s[4] >= 88) L.push('khuynh');
  if (s[2] >= 72) L.push('tai');
  if (s[3] >= 66) L.push('hien');
  if (!L.length || (L.length === 1 && hash01(id + 'phuc') < 0.35)) L.push('phuc');
  Object.defineProperty(d, '_ft', { value: L.slice(0, 2), enumerable: false, configurable: true });
  return d._ft;
}
const hasTrait = (D, id, t) => traitsOf(D, id).includes(t);
// what the ruler's wives at his court give: more wives give more, each one less than the one before, with caps
const HAREM_DIM = [1, 0.8, 0.65, 0.5, 0.4, 0.3, 0.2];
const HAREM_CAP = { atk: 10, market: 12, harvest: 10, persuade: 25, loy: 8 };
let HC = { st: null, turn: -1, v: -1, m: {} };
const HAREM0 = { w: [], key: '', E: {}, s: [0, 0, 0, 0, 0], tre: 0, esc: 0 };
function harem(D, st, fid) {
  if (!st?.mar) return HAREM0;
  if (HC.st !== st || HC.turn !== st.turn || HC.v !== st.wedV) HC = { st, turn: st.turn, v: st.wedV, m: {} };
  const f = st.factions[fid], hit = HC.m[fid];
  if (hit && hit.ruler === f?.ruler) return hit;
  const w = f ? wivesOf(st, f.ruler).filter(id => st.officers[id].st === 'active' && st.officers[id].fac === fid).sort((a, b) => miOf(D, b) - miOf(D, a) || (a < b ? -1 : 1)) : [];
  const E = { atk: 0, market: 0, harvest: 0, persuade: 0, loy: 0 }, s = [0, 0, 0, 0, 0];
  let tre = 0, esc = 0;
  w.forEach((id, i) => {
    const q = (HAREM_DIM[i] ?? 0.12) * miOf(D, id) / 90;
    s[4] += q; E.persuade += 2 * q;
    for (const t of traitsOf(D, id)) {
      if (t === 'anh') { E.atk += 3 * q; s[1] += 2.5 * q; s[0] += 2 * q; }
      if (t === 'khuynh') { E.loy += 3 * q; E.persuade += 6 * q; s[4] += 2 * q; }
      if (t === 'tai') { s[2] += 2.5 * q; tre += 0.5 * q; }
      if (t === 'hien') { E.market += 4 * q; s[3] += 2.5 * q; }
      if (t === 'phuc') { E.harvest += 4 * q; esc += 0.15 * q; tre += 0.2 * q; }
    }
  });
  for (const k in E) E[k] = Math.round(Math.min(HAREM_CAP[k], E[k]) * 10) / 10;
  return (HC.m[fid] = { ruler: f?.ruler, w, key: w.join('.'), E, s: s.map(x => Math.min(6, Math.round(x))), tre: Math.min(1.5, tre), esc: Math.min(0.4, esc) });
}
const rulerPlus = (D, st, oid, i) => { if (!st?.mar) return 0; const f = st.factions[st.officers[oid]?.fac]; return f && f.ruler === oid ? harem(D, st, f.id).s[i] : 0; };
// chance bonus of finding treasures: the ruler's harem and the searcher herself
const treasureMul = (D, st, oid) => (1 + harem(D, st, st.officers[oid].fac).tre) * (hasTrait(D, oid, 'tai') ? 1.6 : 1);
// share of the capture chance that luck takes away
function luckEsc(D, st, oid) {
  if (!st?.mar) return 0;
  const fid = st.officers[oid]?.fac;
  return Math.min(0.5, (hasTrait(D, oid, 'phuc') ? 0.25 : 0) + (fid && st.factions[fid] ? harem(D, st, fid).esc : 0));
}
// v1.45 (Nam): women who fight make the army bolder
const valorMul = (D, ids) => 1 + Math.min(0.06, 0.03 * (ids || []).filter(id => hasTrait(D, id, 'anh')).length);
// computer commanders like to send their women fighters to the front
const eager = (D, id) => (hasTrait(D, id, 'anh') ? 8 : 0);
// monthly loyalty target: married people at the same court are steadier, a spouse taken away is remembered
function wedLoy(D, st, o) {
  if (!st.mar) return 0;
  let v = 0;
  if (isFem(D, o.id)) { const h = husbandOf(st, o.id); if (h) v += st.officers[h].fac === o.fac && st.officers[h].st === 'active' ? 10 : -5; }
  else { const w = wivesOf(st, o.id); if (w.length) v += w.some(x => st.officers[x].fac === o.fac && st.officers[x].st === 'active') ? Math.round(4 + miOf(D, w[0]) / 10) : -5; }
  if (o.gr) { if (st.turn < o.gr.t) v -= o.gr.v; else delete o.gr; }
  return v;
}
// how much a husband resents losing his wife, by her Mị
const sepLoss = (D, w) => Math.round(Math.max(4, Math.min(25, 6 + (miOf(D, w) - 50) * 0.35)));
const fatedPair = (D, h, w) => (D.marriages || []).some(x => x[0] === h && x[1] === w) || (D.fated || []).some(x => x[0] === h && x[1] === w);
function wedCheck(D, st, h, w) {
  const H = st.officers[h], W = st.officers[w], f = st.factions[H?.fac];
  const no = reason => ({ ok: false, reason });
  if (!H || !W || H.st !== 'active' || W.st !== 'active' || !f || W.fac !== H.fac) return no('Hai người phải cùng phục vụ ta');
  if (isFem(D, h) || !isFem(D, w)) return no('Không thể kết hôn');
  if (ageOf(D, st, h) < WED.age || ageOf(D, st, w) < WED.age) return no('Chưa đến tuổi thành thân');
  if (husbandOf(st, w) === h) return no('Đã là phu thê');
  if (husbandOf(st, w) === f.ruler) return no('Nàng là phu nhân của quân chủ');
  if (kinMap(D).get(h)?.get(w) === 'blood' || ancestorsOf(D, w).includes(h) || ancestorsOf(D, h).includes(w)) return no('Hai người là thân tộc');
  const ex = st.mar?.[w];
  if (ex && (parentsOf(D, h).includes(ex) || parentsOf(D, ex).includes(h))) return no('Trái luân thường');
  if (h !== f.ruler && wivesOf(st, h).length) return no('Đã có chính thất');
  return { ok: true };
}
// what a wedding would change, for the confirm box and for doWed
function wedPlan(D, st, h, w) {
  const f = st.factions[st.officers[h].fac], ruler = f.ruler === h, ex = husbandOf(st, w), fate = fatedPair(D, h, w);
  const p = { ruler, ex, fate, groom: ruler ? 0 : Math.round(8 + miOf(D, w) / 10) + (fate ? 5 : 0), bride: ruler ? 100 : fate ? 10 : 5, exLoss: 0, exAtt: 0 };
  if (ex) {
    const x = st.officers[ex], loss = sepLoss(D, w);
    if (!ruler && !fate) p.bride = -Math.max(3, Math.round(loss / 2));
    if (x.fac === f.id && x.st === 'active') p.exLoss = Math.round(loss * (ruler ? 1.3 : 1));
    else if (x.fac && x.fac !== f.id && st.factions[x.fac]?.alive) p.exAtt = st.factions[x.fac].ruler === ex ? 30 : 12;
  }
  return p;
}
function doWed(D, st, h, w) {
  const p = wedPlan(D, st, h, w), H = st.officers[h], W = st.officers[w];
  const add = (o, v) => { if (o.loy != null) o.loy = Math.max(0, Math.min(100, o.loy + v)); };
  if (p.exLoss) { const x = st.officers[p.ex]; add(x, -p.exLoss); x.gr = { v: Math.min(20, Math.round(p.exLoss * 0.7)), t: st.turn + WED.grudge }; }
  if (p.exAtt) { const r = rel(st, H.fac, st.officers[p.ex].fac); r.att = Math.max(-100, r.att - p.exAtt); }
  st.mar[w] = h; st.wedV = (st.wedV || 0) + 1; st.wedT = st.turn;
  if (p.ruler) { W.loy = 100; delete W.gr; } else { add(H, p.groom); add(W, p.bride); if (p.bride < 0) W.gr = { v: Math.min(10, -p.bride), t: st.turn + WED.grudge }; }
  return p;
}
function oathCheck(D, st, id) {
  const o = st.officers[id], f = st.factions[o?.fac];
  const no = reason => ({ ok: false, reason });
  if (!f || o.st !== 'active' || id === f.ruler) return no('Phải là tướng của ta');
  if (husbandOf(st, id) === f.ruler) return no('Nàng là phu nhân của quân chủ');
  if (kinOf(D, id, f.ruler)) return no('Đã là người thân');
  if ((st.swo || []).filter(x => x.includes(f.ruler)).length >= WED.oathMax) return no(`Đã kết nghĩa đủ ${WED.oathMax} người`);
  if ((o.loy ?? 0) < WED.oathLoy) return no(`Cần trung thành ${WED.oathLoy}`);
  return { ok: true };
}
function doOath(D, st, id) { const o = st.officers[id]; st.swo.push([st.factions[o.fac].ruler, id]); st.wedV++; o.loy = 100; }

const KID_M = ['Khải', 'Dực', 'Hoằng', 'Tuấn', 'Kiệt', 'Vinh', 'Duệ', 'Thành', 'Nghị', 'Hạo', 'Cương', 'Viễn', 'Lâm', 'Chính', 'Quân', 'Bình', 'Sùng', 'Diễn'];
const KID_F = ['Uyển', 'Oánh', 'Lan', 'Ngọc', 'Dao', 'Anh', 'Nhu', 'Huệ', 'Vân', 'Tuyết', 'Nghi', 'Chi', 'Liên', 'Yến', 'Cầm', 'Thục'];
const SUR2 = ['Tư Mã', 'Gia Cát', 'Hạ Hầu', 'Công Tôn', 'Hoàng Phủ', 'Thái Sử'];
function bear(D, st, h, w) {
  const H = D.officers[h], W = D.officers[w], f = rand(st) < 0.5 ? 1 : 0;
  const sur = SUR2.find(x => H.n.startsWith(x + ' ')) || H.n.split(' ')[0], used = new Set(Object.values(D.officers).map(o => o.n));
  const pool = (f ? KID_F : KID_M).map(x => `${sur} ${x}`).filter(n => !used.has(n));
  if (!pool.length) return null;
  const s = [0, 1, 2, 3, 4].map(i => {
    const hi = Math.max(H.s[i], W.s[i]), avg = (H.s[i] + W.s[i]) / 2, own = i < 2 && f ? (hasTrait(D, w, 'anh') ? hi : avg) : i === 4 && f ? Math.max(W.s[4], avg) : i < 2 ? H.s[i] : hi;
    return Math.max(10, Math.min(96, Math.round(own * 0.6 + avg * 0.3 + 6 + rand(st) * 16 - 8)));
  });
  const k = { id: `K${st.turn}_${st.kids.length}`, n: pool[Math.floor(rand(st) * pool.length)], zh: '', b: st.year, d: st.year + 60, de: st.year + 15, bg: H.bg, s, r: [['father', h], ['mother', w]], kid: 1, bio: `Con của ${H.n} và ${W.n}, sinh năm ${st.year}.` };
  if (f) k.f = 1;
  st.kids.push(k); D.officers[k.id] = k; D._kin = null;
  st.officers[k.id] = { id: k.id, st: 'future', fac: null, city: st.officers[w].city, loy: null, task: null, known: [], cd: {} };
  return k;
}
function wedMonth(D, st, say) {
  if (!st.mar) return;
  const act = (id, fac) => st.officers[id]?.st === 'active' && (!fac || st.officers[id].fac === fac);
  for (const [w, h] of Object.entries(st.mar)) {
    if (st.kids.length >= WED.kidMax || !act(w) || !st.officers[w].fac || !act(h, st.officers[w].fac)) continue;
    const age = ageOf(D, st, w);
    if (age < WED.age || age > WED.momMax || ageOf(D, st, h) < WED.age) continue;
    const mine = st.kids.filter(k => k.r[1][1] === w);
    if (mine.length >= WED.kidPer || mine.some(k => st.year - k.b < 2) || rand(st) >= WED.kidP) continue;
    const k = bear(D, st, h, w);
    if (k) say(st.officers[w].fac, `${D.officers[w].n} sinh hạ ${k.f ? 'con gái' : 'con trai'} ${k.n} cho ${D.officers[h].n}`);
  }
  // computer rulers marry or give away single women of their court now and then
  for (const f of Object.values(st.factions)) {
    if (!f.alive || f.id === st.player || rand(st) >= WED.aiP) continue;
    const L = factionOfficers(st, f.id), single = L.filter(o => isFem(D, o.id) && !husbandOf(st, o.id) && wedCheckAge(D, st, o.id));
    if (!single.length) continue;
    const w = single[Math.floor(rand(st) * single.length)].id;
    const men = L.filter(o => !isFem(D, o.id) && o.id !== f.ruler && wedCheck(D, st, o.id, w).ok).sort((a, b) => fatedPair(D, b.id, w) - fatedPair(D, a.id, w) || a.loy - b.loy);
    const own = wedCheck(D, st, f.ruler, w).ok && wivesOf(st, f.ruler).length < WED.aiWives;
    const h = own && (!men.length || (rand(st) < 0.4 && !fatedPair(D, men[0].id, w))) ? f.ruler : men[0]?.id;
    if (!h) continue;
    doWed(D, st, h, w);
    say('world', h === f.ruler ? `${D.officers[h].n} cưới ${D.officers[w].n}` : `${f.name} ban hôn ${D.officers[w].n} cho ${D.officers[h].n}`);
  }
}
const wedCheckAge = (D, st, id) => ageOf(D, st, id) >= WED.age;
// v1.45 (Nam): a computer army with a woman fighter often opens with a challenge
function heroineDuel(D, st, fac, from, target, ids, defIds) {
  if (fac === st.player || !defIds.length || duelOf(st, fac, target)) return '';
  const a = duelChamp(D, st, ids.filter(id => hasTrait(D, id, 'anh'))), d = duelChamp(D, st, defIds);
  if (!a || !d || duelPow(D, st, a) < duelPow(D, st, d) * 0.88 || rand(st) >= 0.6) return '';
  const r = doDuel(D, st, fac, from, target, a, d), n = id => D.officers[id].n;
  return r.res === 'refused' ? `; ${n(a)} khiêu chiến, ${n(d)} không dám ra` : `; ${n(a)} đấu tướng ${r.res === 'won' ? 'thắng' : 'thua'} ${n(d)}`;
}

