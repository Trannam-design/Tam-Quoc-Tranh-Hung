// ---- v1.58 (Nam): faithful and greedy men, requests, wishes of the women, rest after a stay.
// Everyone involved must be a grown-up at the current date (WED.age, checked through ageOf in lendCheck / wedCheck).
const FAITHFUL = new Set(['Quan Vũ', 'Triệu Vân', 'Gia Cát Lượng', 'Chu Du', 'Tuân Úc', 'Tuân Du', 'Lỗ Túc', 'Từ Thứ', 'Tôn Sách', 'Lục Tốn', 'Khương Duy', 'Trương Liêu', 'Hoàng Trung', 'Điền Phong', 'Trần Cung', 'Cao Thuận',
  'Quan Bình', 'Từ Hoảng', 'Thái Sử Từ', 'Mãn Sủng', 'Điển Vi', 'Hứa Chử', 'Trương Chiêu', 'Tưởng Uyển', 'Phí Y', 'Đổng Doãn', 'Bàng Đức', 'Mã Siêu', 'Quan Sách', 'Tào Nhân']);
const GREEDY = new Set(['Tào Tháo', 'Lữ Bố', 'Đổng Trác', 'Viên Thuật', 'Viên Thiệu', 'Tào Phi', 'Tào Hồng', 'Lý Thôi', 'Quách Dĩ', 'Trương Tế', 'Trương Phi', 'Cam Ninh', 'Ngụy Diên', 'Chung Hội', 'Hoa Hùng', 'Phan Chương',
  'Lưu Bị', 'Tôn Quyền', 'Mạnh Hoạch', 'Hạ Hầu Đôn', 'Quách Gia', 'Mã Đằng', 'Hàn Toại', 'Nhan Lương', 'Trương Tú', 'Mạnh Đạt', 'Lý Nho', 'Hứa Du']);
const isFaithful = (D, id) => { const d = D.officers[id]; return !!d && !d.f && (FAITHFUL.has(d.n) || (!GREEDY.has(d.n) && hash01(id + 'tinh') < 0.5)); };
// a faithful man has one woman in his heart: his wife, or else the first one he was with
const lovedBy = (D, st, h) => (isFaithful(D, h) ? wivesOf(st, h)[0] || (aliveIn(st, st.officers[h]?.love) ? st.officers[h].love : null) : null);
const LEND = { loy: 3, again: 1, per: 3, strong: 80, rest: 3, low: 70, keep: 85, refuse: 6, sulk: 12, sulkMax: 45, cd: 4, askP: 0.3, wishP: 0.2, aiAskP: 0.25, aiWishP: 0.1, aiLendP: 0.25, aiYes: 0.55, grudge: 15, need: 24, long: 18 };
const lendOf = (st, w) => (st?.lend || []).find(x => x[0] === w)?.[1] || null;
const restLeft = (st, w) => Math.max(0, (st?.officers?.[w]?.rest || 0) - st.turn);
function lendWifeCheck(D, st, w, wish) {
  const W = st.officers[w], f = st.factions[W?.fac], no = reason => ({ ok: false, reason });
  if (!f || W.st !== 'active' || !isFem(D, w)) return no('Nàng không ở trong hậu cung');
  const h = husbandOf(st, w);
  if (wish ? h && h !== f.ruler : h !== f.ruler || st.officers[f.ruler].fac !== f.id) return no('Nàng không ở trong hậu cung');
  if (ageOf(D, st, w) < WED.age) return no('Chưa đến tuổi');
  if (lendOf(st, w)) return no('Tháng sau mới về');
  if (restLeft(st, w)) return no(`Đang tĩnh dưỡng, còn ${restLeft(st, w)} tháng`);
  if (W.task) return no('Tháng này đã có việc');
  return { ok: true };
}
function lendCheck(D, st, w, h, wish) {
  const c = lendWifeCheck(D, st, w, wish), H = st.officers[h], no = reason => ({ ok: false, reason });
  if (!c.ok) return c;
  const R = st.factions[st.officers[w].fac].ruler;
  if (!H || H.st !== 'active' || H.fac !== st.officers[w].fac || h === R || isFem(D, h)) return no('Phải là tướng của ta');
  if (ageOf(D, st, h) < WED.age) return no('Tướng chưa đến tuổi');
  if (kinMap(D).get(h)?.get(w) === 'blood' || ancestorsOf(D, w).includes(h) || ancestorsOf(D, h).includes(w)) return no('Hai người là thân tộc');
  if (husbandOf(st, w) === R && (ancestorsOf(D, h).includes(R) || ancestorsOf(D, R).includes(h))) return no('Trái luân thường');
  const love = lovedBy(D, st, h);
  if (love && love !== w) return no(`Chung thủy, chỉ một lòng với ${D.officers[love].n}`);
  return { ok: true };
}
// a greedy man is less pleased with the same woman twice in a row
const lendGain = (D, st, w, h) => (!isFaithful(D, h) && st.officers[h].was?.[0] === w ? LEND.again : LEND.loy);
const topStat = (D, h) => Math.max(...['CMD', 'STR', 'INT', 'GOV', 'CHA'].map(k => stat(D, h, k)));
// every LEND.per stays: +1 to +4 in a random stat, more after an outstanding officer
const lendPts = (D, h) => { const t = topStat(D, h); return t >= 95 ? 4 : t >= 90 ? 3 : t >= 80 ? 2 : 1; };
const gainStat = (D, W, i, n) => { W.g = W.g || [0, 0, 0, 0, 0]; const v = Math.max(0, Math.min(n, 100 - D.officers[W.id].s[i] - W.g[i])); W.g[i] += v; return v; };
function doLend(D, st, w, h) {
  const W = st.officers[w], H = st.officers[h], r = { loy: 0, si: -1, pts: 0 }, was = H.loy ?? 0;
  H.loy = Math.min(100, was + lendGain(D, st, w, h)); r.loy = Math.round((H.loy - was) * 10) / 10;
  (st.lend = st.lend || []).push([w, h]);
  W.task = { type: 'lend', target: h, from: W.city, done: true };
  W.rw = (W.rw || 0) + 1;
  if (isFaithful(D, h) && !H.love) H.love = w;
  if (H.was?.[0] !== w) H.metT = st.turn;
  H.was = [w, ...(H.was || []).filter(x => x !== w)].slice(0, 6);
  W.was = [h, ...(W.was || []).filter(x => x !== h)].slice(0, 6);
  if (W.rw % LEND.per === 0) {
    const can = [0, 1, 2, 3, 4].filter(i => D.officers[w].s[i] + (W.g?.[i] || 0) < 100);
    if (can.length) { r.si = can[Math.floor(rand(st) * can.length)]; r.pts = gainStat(D, W, r.si, lendPts(D, h)); }
  }
  st.wedV = (st.wedV || 0) + 1;
  return r;
}
const lendText = (D, r, w, h) => `${D.officers[w].n} sang phủ ${D.officers[h].n} một tháng${r.loy > 0 ? `, trung thành ${D.officers[h].n} +${r.loy}` : ''}` + (r.pts ? `; ${D.officers[w].n} ${STATN_VI[r.si]} +${r.pts}` : '');
// back home; after a stay with a very strong officer she may need three months of rest, and is stronger for it
function lendBack(D, st, say) {
  if (!st.lend?.length) return;
  for (const [w, h] of st.lend) {
    const W = st.officers[w]; if (W?.st !== 'active' || !W.fac) continue;
    const n = D.officers[w].n, str = stat(D, h, 'STR');
    let t = husbandOf(st, w) === st.factions[W.fac]?.ruler ? `${n} đã trở về hậu cung` : `${n} đã rời phủ ${D.officers[h].n}`;
    if (str >= LEND.strong && rand(st) < Math.min(0.6, 0.25 + (str - LEND.strong) * 0.0175)) {
      W.rest = st.turn + LEND.rest;
      const v = gainStat(D, W, 1, 3 + Math.floor((Math.min(100, str) - LEND.strong) / 7));
      t += `, kiệt sức nên phải tĩnh dưỡng ${LEND.rest} tháng${v ? `, bù lại Võ +${v}` : ''}`;
    }
    if (W.fac === st.player && (W.rest > st.turn || husbandOf(st, w) === st.factions[W.fac].ruler)) t += `. Nàng nói: ${lineOf(D, st, W.rest > st.turn ? 'tired' : 'back', { w, h })}`;
    say(W.fac, t);
  }
  st.lend = []; st.wedV = (st.wedV || 0) + 1;
}
// an unhappy wife of the ruler: her loyalty is held below 100 for a while
const wifeLoy = (st, o) => { if (o.gr && st.turn >= o.gr.t) delete o.gr; return 100 - (o.gr?.v || 0); };
// ---- requests: mode 'ask' (an officer asks for one of the ruler's wives), 'wed' (a faithful bachelor asks to marry), 'wish' (she asks to be with an officer)
function lendRefuse(D, st, q) {
  const o = st.officers[q.mode === 'wish' ? q.w : q.h]; if (!o || o.st !== 'active') return 0;
  if (husbandOf(st, o.id) === st.factions[o.fac]?.ruler) { o.gr = { v: Math.min(LEND.sulkMax, (o.gr?.v || 0) + LEND.refuse), t: st.turn + LEND.sulk }; o.loy = wifeLoy(st, o); }
  else { o.loy = Math.max(0, (o.loy ?? 0) - LEND.refuse); o.gr = { v: Math.min(LEND.sulkMax, (o.gr?.v || 0) + LEND.grudge), t: st.turn + LEND.long }; }   // and he broods on it: his loyalty keeps sinking for a while
  return LEND.refuse;
}
const askCheck = (D, st, q) => (q.mode === 'wed' ? (husbandOf(st, q.w) ? { ok: false, reason: 'Nàng đã có chồng' } : wedCheck(D, st, q.h, q.w)) : lendCheck(D, st, q.w, q.h, true));
// returns { ok, msg }
function lendAnswer(D, st, q, yes) {
  const n = id => D.officers[id].n, who = q.mode === 'wish' ? q.w : q.h, c = askCheck(D, st, q);
  if (!c.ok) return { ok: false, msg: `Không thành: ${c.reason}` };
  const said = yes ? yesLines(D, st, q) : noLines(D, st, q);
  if (!yes) { const v = lendRefuse(D, st, q); return { ok: true, said, msg: `Từ chối ${n(who)}, trung thành ${n(who)} −${v}` }; }
  if (q.mode === 'wed') {
    const f = st.factions[st.officers[q.h].fac];
    if (f.gold < WED.grant) return { ok: false, keep: true, msg: `Thiếu ngân lượng (cần ${WED.grant})` };
    f.gold -= WED.grant;
    const t = st.wedT, p = doWed(D, st, q.h, q.w); st.wedT = t; st.officers[q.h].love = q.w;
    return { ok: true, said, msg: `${n(q.h)} cưới ${n(q.w)}, trung thành ${n(q.h)} +${p.groom}` };
  }
  const r = doLend(D, st, q.w, q.h);
  if (q.mode === 'wish' && husbandOf(st, q.w) !== st.factions[st.officers[q.w].fac].ruler) { const W = st.officers[q.w]; W.loy = Math.min(100, (W.loy ?? 0) + LEND.loy); }
  return { ok: true, said, msg: lendText(D, r, q.w, q.h) };
}
const askText = (D, q) => { const w = D.officers[q.w].n, h = D.officers[q.h].n; return q.mode === 'wed' ? `${h} một lòng với ${w}, xin được cưới nàng` : q.mode === 'wish' ? `${w} đem lòng mến ${h}, xin sang phủ ${h} một tháng` : `${h} xin mượn ${w} một tháng`; };
// who decides for the player in this city: the Đô đốc, the automatic mode, or null = the player himself
function lendJudge(D, st, key) {
  if (st.lendOk === false) return null;
  const d = (st.delegations || []).find(x => x.cities.includes(key));
  return d ? D.officers[d.officer].n : st.auto?.on ? 'Tự động' : null;
}
// what his heart lacks: a greedy man wants someone new every LEND.need months, a faithful bachelor misses a wife
function heartLack(D, st, o) {
  if (isFem(D, o.id) || ageOf(D, st, o.id) < WED.age) return 0;
  if (isFaithful(D, o.id)) return wivesOf(st, o.id).length || o.love ? 0 : 4;
  return 8 * Math.min(3, Math.floor((st.turn - (o.metT ?? -Math.floor(hash01(o.id + 'need') * LEND.need))) / LEND.need));
}
const pickOf = (st, L) => L[Math.floor(rand(st) * L.length)];
function findAsk(D, st, f) {
  const L = factionOfficers(st, f.id), men = L.filter(o => o.id !== f.ruler && !isFem(D, o.id) && ageOf(D, st, o.id) >= WED.age && (o.askT || 0) <= st.turn && !(o.loy >= 98));
  if (!men.length) return null;
  // governors and men already turned down once speak up more often
  const pool = men.flatMap(o => Array((st.cities[o.city].gov === o.id ? 3 : 1) + (o.gr ? 4 : 0)).fill(o)), wives = L.filter(o => lendWifeCheck(D, st, o.id).ok), o = pickOf(st, pool), byMi = (a, b) => miOf(D, b.id) - miOf(D, a.id);
  if (isFaithful(D, o.id)) {
    if (wivesOf(st, o.id).length) return null;
    const single = L.filter(w => isFem(D, w.id) && !husbandOf(st, w.id) && wedCheck(D, st, o.id, w.id).ok && (!o.love || o.love === w.id)).sort((a, b) => fatedPair(D, o.id, b.id) - fatedPair(D, o.id, a.id) || byMi(a, b));
    if (single.length) return { mode: 'wed', h: o.id, w: single[0].id };
  }
  const can = wives.filter(w => lendCheck(D, st, w.id, o.id).ok).sort((a, b) => (o.was || []).includes(a.id) - (o.was || []).includes(b.id) || byMi(a, b));
  return can.length ? { mode: 'ask', h: o.id, w: can[0].id } : null;
}
// her choice: the strong ones she already knows first; a former husband gets no preference
function findWish(D, st, f) {
  const L = factionOfficers(st, f.id), women = L.filter(o => (o.askT || 0) <= st.turn && lendWifeCheck(D, st, o.id, true).ok);
  if (!women.length) return null;
  const w = pickOf(st, women), score = o => stat(D, o.id, 'STR') + ((w.was || []).includes(o.id) && w.exh !== o.id ? 30 : 0) + hash01(w.id + o.id) * 20;
  const men = L.filter(o => !isFem(D, o.id) && lendCheck(D, st, w.id, o.id, true).ok).sort((a, b) => score(b) - score(a));
  return men.length ? { mode: 'wish', h: men[0].id, w: w.id } : null;
}
function lendMonth(D, st, say) {
  // a request left without an answer counts as refused
  for (const q of (st.offers || []).filter(x => x.kind === 'lend' && x.turn < st.turn)) { const a = lendAnswer(D, st, q, false); if (a.ok) say(st.player, a.msg); }
  st.offers = (st.offers || []).filter(x => x.kind !== 'lend' || x.turn >= st.turn);
  for (const f of Object.values(st.factions)) {
    if (!f.alive) continue;
    const me = f.id === st.player;
    for (const [p, find] of [[me ? LEND.askP : LEND.aiAskP, findAsk], [me ? LEND.wishP : LEND.aiWishP, findWish]]) {
      if (rand(st) >= p) continue;
      const q = find(D, st, f); if (!q) continue;
      const by = st.officers[q.mode === 'wish' ? q.w : q.h]; by.askT = st.turn + LEND.cd;
      const judge = me ? lendJudge(D, st, by.city) : f.name;
      if (!judge) { st.offers.push({ from: f.id, kind: 'lend', ...q, turn: st.turn }); say(f.id, askText(D, q)); continue; }
      const yes = me ? q.mode !== 'ask' || (by.loy ?? 0) < LEND.keep : rand(st) < LEND.aiYes, a = lendAnswer(D, st, q, yes && (q.mode !== 'wed' || f.gold >= WED.grant));
      if (a.ok && me) say(f.id, `${judge} quyết định: ${a.msg}`);
    }
    if (!me && rand(st) < LEND.aiLendP) lendAuto(D, st, f.id, null, 1);
  }
}
// a ruler, a Đô đốc or the automatic mode keeps wavering officers with the help of the ruler's wives; governors first
function lendAuto(D, st, fid, keys, max, judge) {
  const L = factionOfficers(st, fid).filter(o => !keys || keys.has(o.city)), prio = o => (o.loy ?? 0) - (st.cities[o.city].gov === o.id ? 15 : 0);
  const men = L.filter(o => !isFem(D, o.id) && o.id !== st.factions[fid].ruler && (o.loy ?? 100) < LEND.low).sort((a, b) => prio(a) - prio(b));
  let n = 0;
  for (const o of men) {
    if (n >= max) break;
    const w = L.filter(x => lendCheck(D, st, x.id, o.id).ok).sort((a, b) => lendGain(D, st, b.id, o.id) - lendGain(D, st, a.id, o.id) || (a.rw || 0) - (b.rw || 0))[0];
    if (!w) continue;
    const r = doLend(D, st, w.id, o.id); n++;
    if (judge) (st.nowLog = st.nowLog || []).push({ fac: fid, text: `${judge} quyết định: ${lendText(D, r, w.id, o.id)}` });
  }
}

// ---- v1.58 (Nam): a governor below 50 loyalty may be bought by an enemy, with his city, or make himself a lord; a Đô đốc takes all his cities along
const REBEL = { below: 50, p: 0.3, from: 12, cd: 9, price: 1000, solo: 0.5, follow: 55, troops: 0.7, pop: 0.05, share: 0.5, warn: 6, env: 0.03, envCity: 3, envLoy: 38 };
const REB_COL = ['#8e44ad', '#16a085', '#c0392b', '#2c82c9', '#d4a017', '#7f8c1f', '#e67e22', '#5d6d7e', '#ad1457', '#00838f', '#6d4c41', '#558b2f', '#3949ab', '#ef6c91'];
const rgbOf = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
function freeColor(st) {
  const used = Object.values(st.factions).filter(f => f.alive && /^#[0-9a-f]{6}/i.test(f.color)).map(f => rgbOf(f.color));
  const far = c => Math.min(999, ...used.map(u => Math.hypot(...rgbOf(c).map((v, i) => v - u[i]))));
  return [...REB_COL].sort((a, b) => far(b) - far(a))[0];
}
// the city changes sides with its governor; part of the people, troops and officers stay true and leave
function turnCity(D, st, c, lead, to) {
  const B = D.balance, from = c.owner, lf = st.factions[from], tf = st.factions[to], own = factionCities(st, from), others = own.filter(x => x.key !== c.key), g = REBEL.share / own.length;
  const dest = others.find(x => D.adj[c.key].includes(x.key)) || others.find(x => x.key === lf.capital) || others[0], with_ = [];
  for (const x of captivesOf(st, from, c.key)) {
    if (x.fac === to) { delete x.heldBy; delete x.capT; delete x.ransomAt; delete x.escAt; x.st = 'active'; x.loy = Math.max(x.loy ?? 0, B.prison.returnLoyMin); }
    else releaseCaptive(D, st, x);
  }
  for (const x of officersIn(st, c.key, from)) {
    if (x.task) cancelTask(D, st, x.id);
    if (x.id === lead.id || (husbandOf(st, x.id) !== lf.ruler && !isKinR(D, x.id, lf.ruler) && ((x.loy ?? 0) < REBEL.follow || rand(st) < 0.2))) { x.fac = to; x.loy = B.loyalty.bribedStart; x.known = []; x.cd = {}; delete x.gr; if (x.id !== lead.id) with_.push(x.id); }
    else x.city = dest.key;
  }
  const men = Math.round(c.troops * (1 - REBEL.troops)), ppl = Math.round(c.pop * REBEL.pop);
  c.troops -= men; dest.troops += men; c.pop -= ppl; dest.pop += ppl;
  for (const k of ['gold', 'food']) { const v = Math.max(0, Math.round(lf[k] * g)); lf[k] -= v; tf[k] += v; }
  c.owner = to; c.gov = null; if (c.sch) c.sch = null;
  c.stability = Math.min(c.stability, B.stability.afterCapture);
  if (lf.capital === c.key) lf.capital = others.reduce((a, b) => (b.pop > a.pop ? b : a)).key;
  for (const x of others) ensureGovernor(D, st, x);
  ensureGovernor(D, st, c);
  return with_;
}
// such a man acts as a rebel, not as an ordinary deserter
const mayRebel = (st, o) => st.turn >= REBEL.from && factionCities(st, o.fac).length > 1 && (st.cities[o.city]?.gov === o.id || (o.fac === st.player && (st.delegations || []).some(d => d.officer === o.id)));
const rulerIn = (st, c) => st.officers[st.factions[c.owner].ruler]?.city === c.key;
function newLord(D, st, o, keys) {
  const from = o.fac, id = `R${st.turn}_${keys[0]}`, old = techState(st, from), common = new Set((D.balance.tech?.common || []).map(t => t.id));
  if (st.factions[id]) return null;
  st.factions[id] = { id, name: D.officers[o.id].n, ruler: o.id, color: freeColor(st), capital: keys[0], alive: true, gold: 1500, food: 15000 };
  techState(st, id).done = Object.fromEntries(Object.entries(old.done || {}).filter(([k]) => common.has(k)));
  o.city = keys[0];
  const with_ = keys.flatMap(k => turnCity(D, st, st.cities[k], o, id));
  o.fac = id; o.loy = 100; o.city = keys[0]; delete o.gr;
  for (const k of keys) ensureGovernor(D, st, st.cities[k]);
  const r = rel(st, from, id); r.att = -60; r.foe = 1;
  return { id, with_ };
}
const rebelP = (D, st, o, ruler) => (REBEL.below - (o.loy ?? 100)) / REBEL.below * REBEL.p * (isKinR(D, o.id, ruler) ? 0.5 : 1);
function rebelMonth(D, st, say) {
  const nm = id => D.officers[id].n, cn = k => D.cities[k].name.vi, tail = L => (L.length ? `, kéo theo ${L.map(nm).join(', ')}` : '');
  for (const f of Object.values(st.factions)) {
    if (!f.alive || st.turn < REBEL.from || factionCities(st, f.id).length < 2) continue;
    const me = f.id === st.player, tell = t => { say(f.id, t); if (!me) say('world', t); };
    const bad = o => o && o.st === 'active' && o.fac === f.id && o.id !== f.ruler && husbandOf(st, o.id) !== f.ruler && (o.loy ?? 100) < REBEL.below;
    const cs = factionCities(st, f.id);
    if (me) for (const o of new Set([...(st.delegations || []).map(d => d.officer), ...cs.map(c => c.gov)].map(id => st.officers[id]).filter(bad))) if ((o.wnT || 0) <= st.turn) {
      o.wnT = st.turn + REBEL.warn; say(f.id, `${nm(o.id)} (${cn(o.city)}) trung thành chỉ còn ${Math.round(o.loy)}, dễ bị mua chuộc hoặc tự lập`);
    }
    if ((f.rebT || 0) > st.turn) continue;
    // at a computer lord's court a greedy governor may fall out with his ruler (the player's men only sour for reasons he can see)
    if (!me && cs.length >= REBEL.envCity && rand(st) < REBEL.env) {
      const L = cs.filter(c => !rulerIn(st, c)).map(c => st.officers[c.gov]).filter(o => o && o.st === 'active' && o.id !== f.ruler && !isFem(D, o.id) && !isFaithful(D, o.id) && !isKinR(D, o.id, f.ruler) && !wedLink(st, o.id, f.ruler));
      if (L.length) { const o = pickOf(st, L); o.loy = Math.min(o.loy ?? 100, REBEL.envLoy); o.gr = { v: LEND.sulkMax, t: st.turn + LEND.sulk }; }
    }
    let done = false;
    if (me) for (const d of [...(st.delegations || [])]) {
      const o = st.officers[d.officer], keys = d.cities.filter(k => st.cities[k].owner === f.id && !rulerIn(st, st.cities[k]));
      if (!bad(o) || !keys.length || keys.length >= cs.length || rand(st) >= rebelP(D, st, o, f.ruler)) continue;
      keys.sort((a, b) => (b === o.city) - (a === o.city) || st.cities[b].pop - st.cities[a].pop);
      const r = newLord(D, st, o, keys); if (!r) continue;
      tell(`Đô đốc ${nm(o.id)} làm phản, chiếm ${keys.map(cn).join(', ')} tự lập thế lực${tail(r.with_)}`); done = true; break;
    }
    if (!done) for (const c of cs) {
      const o = st.officers[c.gov];
      if (!bad(o) || rulerIn(st, c) || rand(st) >= rebelP(D, st, o, f.ruler)) continue;
      const buyers = [...new Set(D.adj[c.key].map(k => st.cities[k].owner))].filter(x => x && x !== f.id && x !== st.player && st.factions[x].alive && !atPeace(st, f.id, x) && st.factions[x].gold >= 2 * REBEL.price);
      if (buyers.length) {
        const to = st.factions[pickOf(st, buyers)]; to.gold -= REBEL.price;
        const L = turnCity(D, st, c, o, to.id); hostile(D.balance, st, to.id, f.id);
        tell(`Thái thú ${nm(o.id)} bị ${to.name} mua chuộc, dâng ${cn(c.key)}${tail(L)}`); done = true; break;
      }
      if (rand(st) >= REBEL.solo) continue;
      const r = newLord(D, st, o, [c.key]); if (!r) continue;
      tell(`Thái thú ${nm(o.id)} chiếm ${cn(c.key)} tự lập thế lực${tail(r.with_)}`); done = true; break;
    }
    if (done) f.rebT = st.turn + REBEL.cd;
  }
}

// v1.58 (Nam: "mỗi nữ tướng có 1 buff khác biệt, không ai giống ai"): the gift of each woman serves her faction, stronger when she is the ruler's wife
const GIFTS = __GIFTS__;
const GIFT_TXT = __GIFT_TXT__;
const GIFT_MORE = __GIFT_MORE__;
const GIFT_CAP = { atk: 6, def: 10, siege: 15, wall: 20, train: 20, recruit: 15, market: 12, harvest: 12, commerce: 20, farm: 20, popg: 15, stab: 6, loy: 8, persuade: 20, talent: 25, diplo: 15, rp: 18, goldAll: 60, borderT: 40, newLoy: 10, tre: 50 };
const GIFT_DIM = [1, 0.6, 0.4, 0.25], GIFT_WIFE = 1.5, GIFT_LEAD = 12;
// women not in the table (added later, or daughters born in this game): a pair of effects no woman in the table has
let GIFT_FREE = null;
function giftOf(D, id) {
  const d = D.officers[id];
  if (!d?.f) return null;
  if (GIFTS[id]) return GIFTS[id];
  if (d._gf) return d._gf;
  if (!GIFT_FREE) {
    const K = ['lead', ...Object.keys(GIFT_CAP)], pair = L => [...L].sort().join('+'), used = new Set(Object.values(GIFTS).map(g => pair(Object.keys(g[2]))));
    GIFT_FREE = [];
    for (let step = 1; step <= K.length / 2; step++) for (let i = 0; i < K.length; i++) { const L = [K[i], K[(i + step) % K.length]]; if (!used.has(pair(L))) { used.add(pair(L)); GIFT_FREE.push(L); } }
  }
  const kid = /^K\d+_(\d+)$/.exec(id), n = kid ? +kid[1] : GIFT_FREE.length - 1 - Object.keys(D.officers).filter(x => D.officers[x].f && !GIFTS[x] && x[0] !== 'K').sort().indexOf(id);
  const L = GIFT_FREE[((n % GIFT_FREE.length) + GIFT_FREE.length) % GIFT_FREE.length], big = { goldAll: 12, borderT: 10, tre: 12, stab: 2, loy: 3, atk: 2 };
  const g = [GIFT_MORE[n % GIFT_MORE.length] + (n >= GIFT_MORE.length ? ` của ${d.n}` : ''), '', Object.fromEntries(L.map(k => [k, big[k] || 5]))];
  Object.defineProperty(d, '_gf', { value: g, enumerable: false, configurable: true });
  return g;
}
const giftText = g => `${g[1] ? `${g[1]}. ` : ''}${Object.entries(g[2]).map(([k, v], i) => { const t = GIFT_TXT[k].replace('*', v >= (['goldAll', 'borderT', 'tre'].includes(k) ? 15 : ['stab', 'atk'].includes(k) ? 3 : 6) ? 'tăng mạnh' : 'tăng'); return i ? t : t[0].toUpperCase() + t.slice(1); }).join(', ')}`;
let GC = { st: null, turn: -1, v: -1, m: null };
function giftE(D, st, fid) {
  if (GC.st !== st || GC.turn !== st.turn || GC.v !== st.wedV) {
    GC = { st, turn: st.turn, v: st.wedV, m: {} };
    const all = {};
    for (const o of Object.values(st.officers)) if (o.st === 'active' && o.fac && D.officers[o.id]?.f && !lendOf(st, o.id)) (all[o.fac] = all[o.fac] || []).push(o.id);
    for (const f in all) {
      const by = {}, R = st.factions[f]?.ruler;
      for (const id of all[f].sort()) for (const [k, v] of Object.entries(giftOf(D, id)[2])) if (k !== 'lead') (by[k] = by[k] || []).push(v * (husbandOf(st, id) === R ? GIFT_WIFE : 1));
      const E = {};
      for (const k in by) E[k] = Math.round(Math.min(GIFT_CAP[k], by[k].sort((a, b) => b - a).reduce((a, v, i) => a + v * (GIFT_DIM[i] ?? 0.15), 0)) * 10) / 10;
      GC.m[f] = { E, key: JSON.stringify(E) };
    }
  }
  return GC.m[fid] || { E: {}, key: '' };
}
