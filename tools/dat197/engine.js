// ---------- v1.97 (Nam): the other lords come with gifts, beauties and alliances of their own accord ----------
// An offer of kind 'present' = { from, w: [women], it: [items], gold, ask: null | 'truce' | 'ally', foe, wed, why }.
// Women given away are always unmarried grown-ups (WED.age, checked through ageOf); the wording stays courtly.
const ENVOY = { near: 0.13, far: 0.03, foeP: 0.35, cd: 7, max: 5, ratio: 1.25, att: { gold: 12, item: [0, 12, 20, 32], woman: 8, mi: 0.3, dim: [1, 0.7, 0.5, 0.4, 0.3], kin: 12, cap: 60 },
  wedP: 0.45, wedTurns: 36, refuse: -8, keep: 3, loy: 70, aiGive: 0.3, foeAtt: -40, aidP: 0.12, aidCd: 5 };
const adviser = (D, st, fid) => factionOfficers(st, fid).sort((a, b) => stat(D, b.id, 'INT') - stat(D, a.id, 'INT') || (a.id < b.id ? -1 : 1))[0];
const canGive = (D, st, fid, o) => o && o.st === 'active' && o.fac === fid && isFem(D, o.id) && !D.officers[o.id].sp && o.id !== st.factions[fid].ruler && !husbandOf(st, o.id) && ageOf(D, st, o.id) >= WED.age;
// unmarried women a realm could send; a computer lord also looks among the free women of his cities and the empty ones next door
function giftWomen(D, st, fid) {
  const own = factionOfficers(st, fid).filter(o => canGive(D, st, fid, o));
  if (fid === st.player) return own;
  const mine = new Set(factionCities(st, fid).flatMap(c => [c.key, ...D.adj[c.key]]).filter(k => !st.cities[k].owner || st.cities[k].owner === fid)), asked = new Set((st.offers || []).flatMap(q => [q.oid, ...(q.w || [])]));
  return [...own, ...Object.values(st.officers).filter(o => o.st === 'free' && mine.has(o.city) && isFem(D, o.id) && !D.officers[o.id].sp && !husbandOf(st, o.id) && ageOf(D, st, o.id) >= WED.age)].filter(o => !asked.has(o.id));
}
// how many beauties at once: closer friends and richer realms send more, and so does a small lord before a mighty one
function womenMax(D, st, from, to) {
  const att = rel(st, from, to).att, n = factionCities(st, from).length, ratio = factionPower(st, to) / Math.max(1, factionPower(st, from));
  return Math.min(ENVOY.max, 1 + (att >= 30) + (att >= 60) + (n >= 5) + (n >= 10) + (ratio >= 2.5));
}
function presentAtt(D, st, from, x) {
  const A = ENVOY.att, R = st.factions[from].ruler, dim = i => A.dim[Math.min(i, A.dim.length - 1)];
  let v = x.gold ? A.gold : 0;
  (x.it || []).forEach((k, i) => { v += A.item[ITEM_BY[k].t] * dim(i); });
  [...(x.w || [])].sort((a, b) => miOf(D, b) - miOf(D, a)).forEach((w, i) => { v += ((A.woman + Math.max(0, miOf(D, w) - 50) * A.mi) + (kinMap(D).get(R)?.get(w) === 'blood' ? A.kin : 0)) * dim(i); });
  return Math.min(A.cap, v);
}
// one person goes over to another realm; what she wears stays with the old lord
function sendWoman(D, st, w, from, to, city) {
  const x = st.officers[w], was = x.city, act = x.st === 'active';
  if (x.task) cancelTask(D, st, w);
  for (const k of itemsOf(st, w)) { st.items[k] = 'K:' + from; if (st.itemsF) delete st.itemsF[k]; st.itemsV = (st.itemsV || 0) + 1; }
  Object.assign(x, { st: 'active', fac: to, city, loy: ENVOY.loy, task: null, cd: {}, known: [] });
  delete x.stay; delete x.gr;
  st.wedV = (st.wedV || 0) + 1;
  if (act && st.cities[was]) ensureGovernor(D, st, st.cities[was]);
}
const seatOf = (st, fid) => { const f = st.factions[fid]; return st.cities[f.capital]?.owner === fid ? f.capital : factionCities(st, fid)[0]?.key; };
// what of the present is still there (a woman may have married or left since the envoy set out)
function presentLeft(D, st, x) {
  const all = new Set(giftWomenRaw(D, st, x.from));
  return { ...x, w: (x.w || []).filter(w => all.has(w)), it: (x.it || []).filter(k => itemFac(st, k) === x.from), gold: Math.min(x.gold || 0, Math.max(0, st.factions[x.from].gold)) };
}
const giftWomenRaw = (D, st, fid) => { const q = st.offers; st.offers = []; const L = giftWomen(D, st, fid).map(o => o.id); st.offers = q; return L; };
function presentTake(D, st, x0, to) {
  const x = presentLeft(D, st, x0), a = st.factions[x.from], b = st.factions[to], r = rel(st, x.from, to), P = D.balance.diplomacy, city = seatOf(st, to), n = id => D.officers[id].n, got = [], after = [];
  const att = presentAtt(D, st, x.from, x) * (P.gift.repeat ?? 1) ** (x0.byPlayer ? giftsLately(D.balance, st, x.from, to) : 0);
  if (x.gold) { a.gold -= x.gold; b.gold += x.gold; got.push(`${x.gold.toLocaleString('vi')} lượng`); }
  for (const k of x.it) {
    const h = st.items[k], o = !isVault(h) && st.officers[h];
    if (o && h !== a.ruler && o.loy != null) o.loy = Math.max(0, o.loy - ITEM_LOY[ITEM_BY[k].t]);
    st.items[k] = 'K:' + to; if (st.itemsF) delete st.itemsF[k]; st.itemsV = (st.itemsV || 0) + 1; got.push(ITEM_BY[k].n);
  }
  if (city) x.w.forEach(w => { sendWoman(D, st, w, x.from, to, city); got.push(n(w)); });
  r.att = Math.min(100, r.att + att);
  let turns = 0;
  if (x.wed && x.w.length && wedCheck(D, st, b.ruler, x.w[0]).ok) { doWed(D, st, b.ruler, x.w[0]); turns = ENVOY.wedTurns; after.push(`${n(b.ruler)} thành thân với ${n(x.w[0])}`); }
  if (x.ask) {
    turns = Math.max(turns, P[x.ask].turns); r[x.ask] = Math.max(r[x.ask] || 0, st.turn + turns); if (x.ask === 'ally') r.truce = Math.max(r.truce || 0, r.ally);
    after.push(`${x.ask === 'ally' ? 'kết đồng minh' : 'đình chiến'} ${turns} tháng`);
  }
  if (x.foe && st.factions[x.foe]?.alive) for (const y of [x.from, to]) { const q = rel(st, y, x.foe); q.att = Math.max(-100, q.att + (y === st.player ? ENVOY.foeAtt / 2 : ENVOY.foeAtt)); if (y !== st.player) q.truce = Math.min(q.truce || 0, st.turn); }
  return { got, after, att: Math.round(att) };
}
const PRE_WHY = { fear: 'nghe uy danh Chúa công, xin dâng lễ mọn tỏ lòng thần phục', friend: 'nhớ tình giao hảo, gửi chút quà thâm tạ', foe: 'xin cùng Chúa công chung lưng chống giặc' };
function presentText(D, st, x) {
  const n = id => D.officers[id].n, L = [];
  if (x.w?.length) L.push(`${x.w.length > 1 ? x.w.length + ' mỹ nữ: ' : ''}${x.w.map(n).join(', ')}`);
  if (x.it?.length) L.push(x.it.map(k => ITEM_BY[k].n).join(', '));
  if (x.gold) L.push(`${x.gold.toLocaleString('vi')} lượng`);
  const t = x.wed ? ENVOY.wedTurns : x.ask ? D.balance.diplomacy[x.ask].turns : 0;
  return `${x.wed ? 'xin kết thông gia, ' : ''}${L.length ? 'dâng ' + L.join('; ') : ''}${x.ask ? `${L.length ? ', ' : ''}xin ${x.ask === 'ally' ? 'kết minh' : 'đình chiến'} ${t} tháng` : ''}${x.foe ? `, cùng chống ${st.factions[x.foe]?.name || ''}` : ''}`;
}
// what lord f would send to `to`, or null when he has no reason
function presentMake(D, st, f, to) {
  const B = D.balance, r = rel(st, f.id, to), pf = factionPower(st, f.id), pt = factionPower(st, to), ratio = pt / Math.max(1, pf), near = neighbours(D, st, f.id), peace = atPeace(st, f.id, to);
  const x = { from: f.id, kind: 'present', w: [], it: [], gold: 0, ask: null, turn: st.turn };
  const foe = near.filter(k => k !== to && !atPeace(st, f.id, k) && !atPeace(st, to, k) && factionPower(st, k) > pf * 1.2 && neighbours(D, st, to).includes(k)).sort((a, b) => factionPower(st, b) - factionPower(st, a))[0];
  if (foe && r.att > -30 && rand(st) < ENVOY.foeP) { x.why = 'foe'; x.foe = foe; x.ask = 'ally'; }
  else if (ratio >= ENVOY.ratio && near.includes(to)) { x.why = 'fear'; if (!peace) x.ask = r.att >= B.diplomacy.ally.minAtt && rand(st) < 0.6 ? 'ally' : 'truce'; }
  else if (r.att >= 15) { x.why = 'friend'; if (!(r.ally > st.turn) && r.att >= B.diplomacy.ally.minAtt) x.ask = 'ally'; }
  else if (ratio < 1 || !near.includes(to) || r.att < -40) return null;
  else { x.why = 'friend'; }
  if (x.ask === 'ally' && r.ally > st.turn) x.ask = null;
  // what goes with it
  const fem = giftWomen(D, st, f.id), room = factionOfficers(st, f.id).length - ENVOY.keep, R = f.ruler, RT = st.factions[to].ruler;
  if (fem.length && rand(st) < 0.75) {
    const cnt = 1 + Math.floor(rand(st) * womenMax(D, st, f.id, to)), L = fem.sort((a, b) => (b.st === 'free') - (a.st === 'free') || miOf(D, b.id) * (0.6 + 0.4 * rand(st)) - miOf(D, a.id) * (0.6 + 0.4 * rand(st)));
    let left = room; for (const o of L) { if (x.w.length >= cnt) break; if (o.st === 'active' && --left < 0) continue; x.w.push(o.id); }
    // a marriage between the houses: a kinswoman of the lord for the other lord
    const kin = x.ask && ENVOY.wedP > rand(st) && room > 0 && fem.find(o => o.st === 'active' && kinMap(D).get(R)?.get(o.id) === 'blood' && !isFem(D, RT) && ageOf(D, st, RT) >= WED.age && kinMap(D).get(RT)?.get(o.id) !== 'blood' && !(st.mar?.[o.id] && parentsOf(D, RT).includes(st.mar[o.id])));
    if (kin) { x.wed = 1; x.ask = 'ally'; x.w = [kin.id, ...x.w.filter(w => w !== kin.id)].slice(0, cnt); }
  }
  if (rand(st) < (x.w.length ? 0.3 : 0.75)) {
    const top = ratio >= 2.5 || r.att >= 60 ? 3 : 2, L = Object.keys(st.items || {}).filter(k => itemFac(st, k) === f.id && ITEM_BY[k].t <= top && st.items[k] !== R && (isVault(st.items[k]) || ITEM_BY[k].t < 3)).sort((a, b) => isVault(st.items[b]) - isVault(st.items[a]) || ITEM_BY[b].t - ITEM_BY[a].t || a.localeCompare(b));
    if (L.length) x.it.push(L[Math.floor(rand(st) * Math.min(3, L.length))]);
  }
  if ((!x.w.length && !x.it.length) || rand(st) < 0.25) { const g = tributeOf(B, f, 0.2); if (g >= 300) x.gold = Math.min(g, 3000); }
  if (!x.w.length && !x.it.length && !x.gold && !x.ask) return null;
  return x;
}
function envoyMonth(D, st, say) {
  const pr = st.envT || (st.envT = {}), prot = st.turn <= 2;
  if (prot) return;
  const fs = Object.values(st.factions).filter(f => f.alive && f.id !== st.player);
  let one = false;
  for (const f of fs) {
    if ((pr[f.id] || 0) > st.turn || !st.factions[f.id].alive) continue;
    const near = neighbours(D, st, f.id), p = near.includes(st.player) ? ENVOY.near : ENVOY.far, z = rand(st);
    if (!one && st.factions[st.player]?.alive && z < p && !(st.offers || []).some(q => q.from === f.id)) {
      const x = presentMake(D, st, f, st.player);
      if (x) { one = true; pr[f.id] = st.turn + ENVOY.cd; (st.offers = st.offers || []).push(x); say(st.player, `Sứ giả ${f.name} đến ${presentText(D, st, x)}`); continue; }
    }
    // lords court each other too
    if (near.length && rand(st) < ENVOY.near * ENVOY.aiGive) {
      const to = pickOf(st, near); if (to === st.player) continue;
      const x = presentMake(D, st, f, to); if (!x) continue;
      pr[f.id] = st.turn + ENVOY.cd;
      if (x.ask && !x.wed && !x.foe && rand(st) >= Math.min(0.9, 0.35 + presentAtt(D, st, f.id, x) / 100 + rel(st, f.id, to).att / 150)) continue;
      const txt = presentText(D, st, x); presentTake(D, st, x, to);
      say('world', `${f.name} ${txt} (gửi ${st.factions[to].name})`);
    }
  }
  allyMonth(D, st, say);
}
// an ally helps when we are hungry or outnumbered on the border
function allyMonth(D, st, say) {
  const B = D.balance, me = st.factions[st.player]; if (!me?.alive) return;
  const foesOf = c => Math.max(0, ...D.adj[c.key].map(k => st.cities[k]).filter(n => n.owner && n.owner !== c.owner && !atPeace(st, c.owner, n.owner)).map(n => n.troops));
  for (const f of Object.values(st.factions)) {
    if (!f.alive || f.id === st.player) continue;
    const r = rel(st, f.id, st.player); if (!(r.ally > st.turn) || (r.aid || 0) > st.turn) continue;
    const cs = factionCities(st, f.id), up = upkeep(B, factionCities(st, st.player).reduce((s, c) => s + c.troops, 0)).food;
    if (rand(st) < ENVOY.aidP) {
      if (me.food < up * 2 && f.food > 12000) { const n = Math.min(8000, Math.round(f.food * 0.2 / 100) * 100); f.food -= n; me.food += n; r.aid = st.turn + ENVOY.aidCd; say(st.player, `Đồng minh ${f.name} chở ${n.toLocaleString('vi')} lương sang cứu đói`); continue; }
      const c = factionCities(st, st.player).filter(c => foesOf(c) > c.troops * 1.2).sort((a, b) => foesOf(b) - b.troops - foesOf(a) + a.troops)[0], src = cs.filter(k => k.troops > 6000 && k.troops * 0.8 > foesOf(k)).sort((a, b) => b.troops - a.troops)[0];
      const n = c && src ? Math.floor(Math.min(4000, src.troops * 0.2, troopCap(B, c) - c.troops) / 100) * 100 : 0;
      if (n >= 500) { c.training = Math.round((c.training * c.troops + src.training * n) / (c.troops + n)); src.troops -= n; c.troops += n; r.aid = st.turn + ENVOY.aidCd; say(st.player, `Đồng minh ${f.name} gửi ${n.toLocaleString('vi')} viện binh đến ${cname(D, c.key)}`); continue; }
    }
  }
}
function answerPresent(D, st, x, yes) {
  const them = st.factions[x.from], r = rel(st, x.from, st.player);
  if (!them?.alive) return { ...x, msg: 'Đề nghị không còn hiệu lực' };
  if (!yes) { r.att = Math.max(-100, r.att + ENVOY.refuse); return { ...x, msg: `Đã khước từ lễ vật của ${them.name}` }; }
  const q = presentTake(D, st, x, st.player);
  return { ...x, msg: [q.got.length ? 'Nhận ' + q.got.join(', ') : '', ...q.after, `giao hảo +${q.att}`].filter(Boolean).join('; ') };
}
// ---- the player's own gifts: 'fid:giveItem:item' and 'fid:giveOff:w1+w2'
const GIVE_ONE = new Set(['giveItem', 'giveOff']);
const giveArg = (kind, arg) => { const L = String(arg || '').split('+').filter(Boolean); return { it: kind === 'giveItem' ? L : [], w: kind === 'giveOff' ? L : [] }; };
function giveBar(D, st, from, to, kind, arg) {
  const g = giveArg(kind, arg);
  if (kind === 'giveItem') return !g.it.length ? 'Chọn bảo vật' : g.it.some(k => itemFac(st, k) !== from) ? 'Ta không còn giữ món này' : null;
  const ok = new Set(giftWomen(D, st, from).map(o => o.id));
  if (!g.w.length) return 'Chọn người'; if (g.w.some(w => !ok.has(w))) return 'Người này không đi được';
  if (g.w.length > womenMax(D, st, from, to)) return `Tối đa ${womenMax(D, st, from, to)} người một lần`;
  return factionOfficers(st, from).length - g.w.length < 2 ? 'Ta còn quá ít tướng' : null;
}
// ---------- v1.97 (Nam: "chủ yếu cần game vui hơn"): Kỳ ngộ, small stories where the player chooses ----------
const TALE = { p: 0.15, from: 3, again: 8 };
const inCity = (st, k) => officersIn(st, k, st.player).filter(o => !injLeft(st, o.id));
const topIn = (D, L, s) => [...L].sort((a, b) => stat(D, b.id, s) - stat(D, a.id, s) || (a.id < b.id ? -1 : 1))[0];
const freeItem = (st, ok) => { const L = Object.keys(st.items || {}).filter(k => !st.items[k] && !ITEM_BY[k].set && ITEM_BY[k].t <= 2 && ok(ITEM_BY[k])); return L.length ? pickOf(st, L) : null; };
const loyUp = (o, v) => { if (o && o.loy != null) o.loy = Math.max(0, Math.min(100, o.loy + v)); };
const stabUp = (c, v) => { c.stability = Math.max(0, Math.min(100, c.stability + v)); };
const popUp = (D, c, share) => { const n = Math.round(Math.max(0, Math.min(popCap(D.balance, c) - c.pop, c.pop * share))); c.pop += n; return n; };
const menUp = (D, c, n) => { const v = Math.max(0, Math.min(n, troopCap(D.balance, c) - c.troops)); c.troops += v; return v; };
const devUp = (D, c, k, n) => { const cap = k === 'wall' ? wallCap(D.balance, c) : pointCap(D.balance, c), v = Math.max(0, Math.min(n, Math.round(cap - c[k]))); c[k] += v; return v; };
const tNum = v => Math.round(v).toLocaleString('vi');
// each: t = title; when → the people and places of the story, or null; say = the story; opt = [label, what it costs or risks, effect → result]
// c = city, a / b = officers, k = item. The first choice is what the automatic mode takes.
const TALES = {
  tax: { t: 'Lão nông chặn ngựa', when: (D, st, c) => (c.stability < 90 ? {} : null), say: q => `Một lão nông ở ${q.c} quỳ giữa đường, kể năm nay sưu thuế nặng, dân làng đã bán cả trâu cày.`,
    opt: [['Miễn thuế một mùa', '−600 lượng, trị an +12, dân đông thêm', (D, st, x) => { x.f.gold -= 600; stabUp(x.c, 12); return `Dân ${x.cn} ca tụng nhân đức: trị an +12, dân +${tNum(popUp(D, x.c, 0.02))}`; }, 600],
      ['Phép nước không thể bỏ', '+300 lượng, trị an −5', (D, st, x) => { x.f.gold += 300; stabUp(x.c, -5); return `Thu đủ 300 lượng, dân ${x.cn} oán thán: trị an −5`; }]] },
  merchant: { t: 'Thương nhân Tây Vực', when: (D, st) => { const k = freeItem(st, y => y.c !== 'k'), a = adviser(D, st, st.player); return k && a ? { k, a: a.id } : null; }, say: q => `Đoàn lạc đà vào ${q.c}. Chủ đoàn mở hòm gấm, thề đây là ${q.k}, giá 1.500 lượng.`,
    opt: [['Nhờ quân sư xem kỹ', q => `${q.a} mặc cả; Trí càng cao càng dễ được giá 700 lượng`, (D, st, x) => { if (rand(st) < stat(D, x.a.id, 'INT') / 110) { x.f.gold -= 700; vaultPut(st, x.k, st.player); return `${x.an} bắt bẻ từng vết mờ, mua ${ITEM_BY[x.k].n} chỉ 700 lượng`; } return 'Thương nhân tự ái, thu hòm lên lạc đà đi mất'; }, 700],
      ['Mua ngay', '−1.500 lượng, chắc chắn được', (D, st, x) => { x.f.gold -= 1500; vaultPut(st, x.k, st.player); return `Mua được ${ITEM_BY[x.k].n}, cất vào bảo khố`; }, 1500], ['Không mua', 'Không mất gì', () => 'Đoàn lạc đà đi về phương Đông']] },
  arena: { t: 'Hội tỷ võ', when: (D, st) => (factionOfficers(st, st.player).filter(o => stat(D, o.id, 'STR') >= 60 && !injLeft(st, o.id)).length >= 3 ? {} : null), say: q => `Tướng sĩ ở ${q.c} ngứa tay, xin mở võ đài cho thiên hạ biết ai là đệ nhất dũng sĩ.`,
    opt: [['Mở võ đài', '−500 lượng, người thắng +1 Võ và tăng trung thành, cả thành phấn khởi', (D, st, x) => { x.f.gold -= 500; const L = factionOfficers(st, st.player).filter(o => stat(D, o.id, 'STR') >= 60 && !injLeft(st, o.id)).sort((a, b) => stat(D, b.id, 'STR') - stat(D, a.id, 'STR')).slice(0, 8).map(o => [stat(D, o.id, 'STR') + rand(st) * 22, o]).sort((a, b) => b[0] - a[0]).map(y => y[1]);
      const v = gainStat(D, L[0], 1, 1); loyUp(L[0], 8); stabUp(x.c, 4); return `${D.officers[L[0].id].n} hạ ${D.officers[L[1].id].n} ở trận cuối, đoạt giải đầu${v ? ': Võ +1' : ''}, trung thành +8`; }, 500],
      ['Cấm tư đấu', 'Quân kỷ nghiêm: huấn luyện +5', (D, st, x) => { x.c.training = Math.min(100, x.c.training + 5); return `Quân ${x.cn} dồn sức vào thao luyện: huấn luyện +5`; }]] },
  feud: { t: 'Hai tướng bất hòa', when: (D, st, c, L) => { const M = L.filter(o => o.id !== st.factions[st.player].ruler && o.loy != null && husbandOf(st, o.id) !== st.factions[st.player].ruler); if (M.length < 2) return null; const a = pickOf(st, M), b = pickOf(st, M.filter(o => o !== a)); return kinOf(D, a.id, b.id) ? null : { a: a.id, b: b.id }; },
    say: q => `${q.a} và ${q.b} cãi nhau giữa phủ ${q.c} vì chỗ ngồi trong tiệc, suýt rút gươm.`,
    opt: [['Bày rượu giảng hòa', '−400 lượng; quân chủ Mị cao thì dễ hòa: cả hai +7 trung thành, không thì −3', (D, st, x) => { x.f.gold -= 400; const ok = rand(st) < 0.25 + stat(D, x.f.ruler, 'CHA') / 140; loyUp(x.a, ok ? 7 : -3); loyUp(x.b, ok ? 7 : -3); return ok ? `${x.an} và ${x.bn} cạn chén, coi nhau như huynh đệ: trung thành +7` : 'Rượu vào lời ra, càng giận hơn: trung thành −3'; }, 400],
      [q => `Bênh ${q.a}`, 'Người được bênh +8, người kia −8', (D, st, x) => { loyUp(x.a, 8); loyUp(x.b, -8); return `${x.an} hả hê, ${x.bn} ấm ức`; }], [q => `Bênh ${q.b}`, 'Người được bênh +8, người kia −8', (D, st, x) => { loyUp(x.b, 8); loyUp(x.a, -8); return `${x.bn} hả hê, ${x.an} ấm ức`; }]] },
  refugee: { t: 'Nạn dân kéo đến', when: () => ({}), say: q => `Loạn lạc phương xa, hàng nghìn người dắt díu nhau tới cổng thành ${q.c}, xin một chốn nương thân.`,
    opt: [['Mở kho cứu tế', '−3.000 lương, dân số +4%', (D, st, x) => { x.f.food -= 3000; return `Nạn dân dựng nhà khai ruộng ở ${x.cn}: dân +${tNum(popUp(D, x.c, 0.04))}`; }, 0, 3000],
      ['Chọn trai tráng vào quân', '+1.500 quân chưa luyện, trị an −6', (D, st, x) => { const was = x.c.troops, n = menUp(D, x.c, 1500); if (n) x.c.training = Math.round(x.c.training * was / (was + n)); stabUp(x.c, -6); return `Thu ${tNum(n)} tân binh, trị an ${x.cn} −6`; }], ['Đóng cổng thành', 'Trị an −3', (D, st, x) => { stabUp(x.c, -3); return 'Đoàn người lặng lẽ đi tiếp'; }]] },
  assassin: { t: 'Bóng đen trong phủ', when: (D, st, c, L) => { const a = topIn(D, L, 'STR'); return a && stat(D, a.id, 'STR') >= 60 && c.owner === st.player && L.length > 1 ? { a: a.id } : null; }, say: q => `Canh ba, mái ngói phủ ${q.c} khẽ động. ${q.a} nắm chuôi gươm, chờ lệnh.`,
    opt: [[q => `Để ${q.a} truy bắt`, 'Võ cao dễ bắt được, moi 1.200 lượng và lập công; hỏng thì bị thương', (D, st, x) => { if (rand(st) < stat(D, x.a.id, 'STR') / 105) { x.f.gold += 1200; loyUp(x.a, 6); return `${x.an} bắt sống thích khách, tịch thu 1.200 lượng, trung thành +6`; } wound(st, x.a.id, 1, [1, 3]); return `${x.an} trúng ám khí, bị thương; thích khách trốn mất`; }],
      ['Thắp đuốc, tăng canh phòng', '−300 lượng, bình an', (D, st, x) => { x.f.gold -= 300; stabUp(x.c, 2); return 'Đèn đuốc sáng rực, thích khách rút lui'; }, 300]] },
  horse: { t: 'Tuấn mã bất kham', when: (D, st, c, L) => { const k = freeItem(st, y => y.c === 'm'), a = topIn(D, L, 'STR'); return k && a && stat(D, a.id, 'STR') >= 60 ? { k, a: a.id } : null; }, say: q => `Người chăn ngựa ngoài thành ${q.c} bẫy được ${q.k}, đã quật ngã mười mấy tráng sĩ.`,
    opt: [[q => `${q.a} thử sức`, 'Võ cao dễ thu phục; ngã ngựa thì bị thương', (D, st, x) => { if (rand(st) < stat(D, x.a.id, 'STR') / 120) { vaultPut(st, x.k, st.player); return `${x.an} ghì cương, thu phục ${ITEM_BY[x.k].n}, đưa vào bảo khố`; } wound(st, x.a.id, 1, [1, 2]); return `${x.an} bị hất ngã, bị thương; ngựa phi mất dạng`; }],
      ['Mua lại, để ngựa quen người', '−1.200 lượng, chắc chắn được', (D, st, x) => { x.f.gold -= 1200; vaultPut(st, x.k, st.player); return `${ITEM_BY[x.k].n} về bảo khố`; }, 1200], ['Thả về đồng cỏ', 'Quân sĩ khen quân chủ nhân hậu: huấn luyện +3', (D, st, x) => { x.c.training = Math.min(100, x.c.training + 3); return 'Ngựa hí vang, tung vó về phía núi'; }]] },
  bandits: { t: 'Sơn trại dâng thư', when: (D, st, c, L) => { const a = topIn(D, L, 'STR'); return a && stat(D, a.id, 'STR') >= 60 && c.troops >= 3000 ? { a: a.id } : null; }, say: q => `Trại chủ núi gần ${q.c} sai người đưa thư: hoặc cho họ làm quan quân, hoặc cứ việc đem binh lên núi.`,
    opt: [['Chiêu an', '−800 lượng, +2.000 quân, trị an −3', (D, st, x) => { x.f.gold -= 800; const n = menUp(D, x.c, 2000); stabUp(x.c, -3); return `Sơn trại hạ cờ, ${tNum(n)} người nhập ngũ ở ${x.cn}`; }, 800],
      [q => `Sai ${q.a} dẹp trại`, 'Thắng: +1.500 lượng, trị an +10, mất 300 quân; thua: mất 1.000 quân', (D, st, x) => { const ok = rand(st) < stat(D, x.a.id, 'STR') / 105, n = Math.min(x.c.troops, ok ? 300 : 1000); x.c.troops -= n; if (ok) { x.f.gold += 1500; stabUp(x.c, 10); loyUp(x.a, 4); return `${x.an} phá trại, thu 1.500 lượng, trị an +10`; } return `${x.an} lạc đường núi, mất ${tNum(n)} quân`; }], ['Mặc kệ', 'Trị an −5', (D, st, x) => { stabUp(x.c, -5); return `Cướp quấy nhiễu quanh ${x.cn}`; }]] },
  scholar: { t: 'Hàn sĩ dâng sách', when: () => ({}), say: q => `Một hàn sĩ áo vá đứng trước phủ ${q.c}, trong tay ba cuốn sách tự viết, chỉ xin dùng một cuốn.`,
    opt: [['Sách trị thủy', q => `Nông nghiệp ${q.c} +60`, (D, st, x) => `Kênh mương thông suốt: nông nghiệp ${x.cn} +${devUp(D, x.c, 'farm', 60)}`], ['Sách buôn bán', q => `Thương nghiệp ${q.c} +60`, (D, st, x) => `Chợ búa nhộn nhịp: thương nghiệp ${x.cn} +${devUp(D, x.c, 'commerce', 60)}`],
      ['Sách thành trì', q => `Tường ${q.c} +60`, (D, st, x) => `Lũy cao hào sâu: tường ${x.cn} +${devUp(D, x.c, 'wall', 60)}`]] },
  drunk: { t: 'Rượu say hỏng việc', when: (D, st, c, L) => { const M = L.filter(o => o.id !== st.factions[st.player].ruler && !isFem(D, o.id) && !D.officers[o.id].sp && ageOf(D, st, o.id) >= 20 && stat(D, o.id, 'STR') >= 65 && stat(D, o.id, 'INT') < 72); return M.length ? { a: pickOf(st, M).id } : null; }, say: q => `${q.a} uống cạn ba vò, đánh nhầm lính gác ở ${q.c}, sáng ra quỳ trước phủ chịu tội.`,
    opt: [['Tha, cho lập công chuộc tội', 'Trung thành +7, trị an −4', (D, st, x) => { loyUp(x.a, 7); stabUp(x.c, -4); return `${x.an} thề không đụng tới chén rượu nào nữa (cho tới Tết)`; }], ['Phạt theo quân pháp', 'Trung thành −7, trị an +6, huấn luyện +6', (D, st, x) => { loyUp(x.a, -7); stabUp(x.c, 6); x.c.training = Math.min(100, x.c.training + 6); return `Quân pháp nghiêm minh, ai nấy đều sợ; ${x.an} cúi mặt`; }]] },
  oracle: { t: 'Thầy bói mù', when: () => ({}), say: q => `Ông thầy bói mù ngồi trước cổng ${q.c}, gõ mai rùa: "Muốn biết vận nước, đặt 300 lượng".`,
    opt: [['Đặt 300 lượng', 'Có thể được mùa, trúng kho cổ, gặp người tài, hoặc mất tiền', (D, st, x) => { x.f.gold -= 300; const z = rand(st); if (z < 0.3) { x.c.harvestBonus = 1.3; return `"Trời thương ${x.cn}": thu hoạch kỳ tới +30%`; } if (z < 0.5) { x.f.gold += 1500; return 'Đào dưới gốc hòe theo lời thầy, được 1.500 lượng'; }
      const h = Object.values(st.officers).filter(o => o.st === 'free' && st.cities[o.city]?.owner === st.player && !o.known.includes(st.player)); if (z < 0.75 && h.length) { const o = pickOf(st, h); o.known.push(st.player); return `"Người tài ở ngay dưới chân tường": ${D.officers[o.id].n} đang ẩn ở ${cname(D, o.city)}`; } return 'Quay đi quay lại, thầy bói đã biến mất cùng 300 lượng'; }, 300], ['Ta không tin số mệnh', 'Quân sĩ thêm vững dạ: huấn luyện +4', (D, st, x) => { x.c.training = Math.min(100, x.c.training + 4); return 'Quân sĩ nghe vậy reo hò: huấn luyện +4'; }]] },
  youth: { t: 'Tướng trẻ xin ra trận', when: (D, st, c, L) => { const M = L.filter(o => o.id !== st.factions[st.player].ruler && ageOf(D, st, o.id) >= 18 && ageOf(D, st, o.id) <= 28); return M.length ? { a: pickOf(st, M).id } : null; }, say: q => `${q.a} đứng chờ trước phủ ${q.c} từ sáng sớm, xin một nhiệm vụ khó để tỏ chí.`,
    opt: [['Giao việc hiểm', '55%: chỉ số giỏi nhất +2; 20%: +1; còn lại bị thương', (D, st, x) => { const z = rand(st), s = D.officers[x.a.id].s, i = s.indexOf(Math.max(...s)); if (z < 0.75) { const v = gainStat(D, x.a, i, z < 0.55 ? 2 : 1); loyUp(x.a, 5); return `${x.an} hoàn thành việc lớn${v ? `: ${STATN_VI[i]} +${v}` : ''}, trung thành +5`; } wound(st, x.a.id, 1, [1, 2]); return `${x.an} về trên cáng nhưng vẫn cười, bị thương ít tháng`; }],
      ['Khuyên đọc sách trước đã', 'Trí +1', (D, st, x) => `${x.an} ngậm ngùi mở sách: Trí +${gainStat(D, x.a, 2, 1)}`]] },
};
const vaultPut = (st, k, fid) => { if (st.items[k]) return; st.items[k] = 'K:' + fid; if (st.itemsF) delete st.itemsF[k]; st.itemsV = (st.itemsV || 0) + 1; };
const taleNames = (D, q) => ({ c: cname(D, q.c), a: q.a ? D.officers[q.a].n : '', b: q.b ? D.officers[q.b].n : '', k: q.k ? ITEM_BY[q.k].n : '' });
const taleW = (v, N) => (typeof v === 'function' ? v(N) : v);
function taleMonth(D, st, say) {
  if (st.turn < TALE.from || !st.factions[st.player]?.alive || rand(st) >= TALE.p) return;
  const past = st.tales || (st.tales = []), cs = factionCities(st, st.player), pool = Object.keys(TALES).filter(k => !past.slice(-TALE.again).includes(k));
  for (const k of shuffle(st, pool)) {
    const c = cs.length ? pickOf(st, cs) : null, L = c ? inCity(st, c.key) : []; if (!c || !L.length) return;
    const q = TALES[k].when(D, st, c, L); if (!q) continue;
    past.push(k); if (past.length > 20) past.shift();
    (st.offers = st.offers || []).push({ from: st.player, kind: 'tale', tale: k, c: c.key, ...q, turn: st.turn }); say(st.player, `Kỳ ngộ ở ${cname(D, c.key)}: ${TALES[k].t}`);
    return;
  }
}
// null = this choice can be made, else the reason
const taleBar = (st, q, i) => { const o = TALES[q.tale].opt[i], f = st.factions[st.player]; return o[3] && f.gold < o[3] ? 'Thiếu ngân lượng' : o[4] && f.food < o[4] ? 'Thiếu lương thảo' : null; };
function taleAnswer(D, st, n, i) {
  const q = st.offers?.[n], T = q && TALES[q.tale]; if (!T || !T.opt[i]) return null;
  if (taleBar(st, q, i)) return { ...q, msg: taleBar(st, q, i), keep: true };
  st.offers.splice(n, 1);
  const c = st.cities[q.c], ok = id => !id || (st.officers[id]?.st === 'active' && st.officers[id].fac === st.player), f = st.factions[st.player];
  if (c.owner !== st.player || !ok(q.a) || !ok(q.b) || (q.k && st.items[q.k])) return { ...q, msg: 'Chuyện đã qua, người xưa không còn đó' };
  const N = taleNames(D, q), msg = T.opt[i][2](D, st, { f, c, cn: N.c, a: st.officers[q.a], b: st.officers[q.b], an: N.a, bn: N.b, k: q.k });
  st.wedV = (st.wedV || 0) + 1;
  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: `${T.t}: ${msg}` });
  return { ...q, msg };
}

// ---------- v1.97 (Nam): cầu minh chủ. A free man or an unmarried free woman comes to try our people: fighters in a duel, sages in
// a battle of wits. Whoever of ours wins, he serves us and she marries the ruler himself (so that the loans of his wives work with her).
const SEEK = { p: 0.13, from: 2, min: 70, cd: 12, loy: 92, wound: 0.35 };
const seekMode = (D, st, id) => (stat(D, id, 'STR') >= Math.max(DUEL.minStr, stat(D, id, 'INT')) ? 'duel' : 'wit');
const seekWed = (D, st, id) => { const R = st.factions[st.player].ruler; return isFem(D, id) && !isFem(D, R) && ageOf(D, st, R) >= WED.age && ageOf(D, st, id) >= WED.age && !husbandOf(st, id) && kinMap(D).get(R)?.get(id) !== 'blood'; };
function seekPool(D, st) {
  return Object.values(st.officers).filter(o => o.st === 'free' && D.officers[o.id] && !D.officers[o.id].sp && ageOf(D, st, o.id) >= WED.age && !(o.cdJoin?.[st.player] > st.turn) && !(st.offers || []).some(q => q.oid === o.id || q.w?.includes(o.id))
    && (isFem(D, o.id) ? !husbandOf(st, o.id) : Math.max(stat(D, o.id, 'STR'), stat(D, o.id, 'INT')) >= SEEK.min));
}
// our people who may stand up to the visitor, the best first; the ruler himself is always offered when he can
function seekMen(D, st, q) {
  const pow = id => (q.mode === 'duel' ? duelPow : witPow)(D, st, id), R = st.factions[st.player].ruler;
  const L = factionOfficers(st, st.player).filter(o => (q.mode === 'duel' ? duelOk(D, o.id) : !injLeft(st, o.id))).map(o => o.id).sort((a, b) => pow(b) - pow(a) || (a < b ? -1 : 1)), top = L.slice(0, 5);
  return !top.includes(R) && L.includes(R) ? [...top.slice(0, 4), R] : top;
}
const seekPow = (D, st, q, a, d) => (q.mode === 'duel' ? duelPow(D, st, a) * (1 - skFx(D, d, 'duelG') / 100) : witPow(D, st, a));
function seekP(D, st, q, a) {
  const x = seekPow(D, st, q, a, q.oid), y = seekPow(D, st, q, q.oid, a), l = q.mode === 'duel' ? DUEL.luck : WITS.luck, N = 24, at = i => 1 + ((i + 0.5) / N * 2 - 1) * l;
  let n = 0; for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) if (x * at(i) >= y * at(j)) n++;
  return n / N / N;
}
function seekMonth(D, st, say) {
  if (st.turn < SEEK.from || !st.factions[st.player]?.alive || rand(st) >= SEEK.p || (st.offers || []).some(q => q.kind === 'seek')) return;
  const L = seekPool(D, st), W = L.filter(o => isFem(D, o.id)), M = L.filter(o => !isFem(D, o.id)), P = !W.length ? M : !M.length || rand(st) < 0.5 ? W : M;
  if (!P.length) return;
  const w = P.map(o => (inReach(D, st, st.player, o.city) ? 3 : 1)); let t = rand(st) * w.reduce((a, b) => a + b, 0), k = 0; while (k < P.length - 1 && (t -= w[k]) > 0) k++;
  const q = { from: st.player, kind: 'seek', oid: P[k].id, mode: seekMode(D, st, P[k].id), turn: st.turn };
  if (!seekMen(D, st, q).length) return;
  (st.offers = st.offers || []).push(q); say(st.player, `${D.officers[q.oid].n} đến cầu minh chủ, xin ${q.mode === 'duel' ? 'tỷ võ' : 'đấu trí'}`);
}
function seekGo(D, st, i, a) {
  const q = st.offers?.[i]; if (q?.kind !== 'seek') return null;
  st.offers.splice(i, 1);
  const o = st.officers[q.oid], n = id => D.officers[id].n, R = st.factions[st.player].ruler;
  if (!o || o.st !== 'free' || !seekMen(D, st, q).includes(a)) return { ...q, msg: 'Người ấy đã rời đi' };
  const l = q.mode === 'duel' ? DUEL.luck : WITS.luck, roll = v => v * (1 + (rand(st) * 2 - 1) * l), pa = Math.round(roll(seekPow(D, st, q, a, q.oid))), pd = Math.round(roll(seekPow(D, st, q, q.oid, a))), won = pa >= pd, x = st.officers[a], more = [];
  if (won) {
    x.merit = st.turn; const g = growAdd(D, st, a, q.mode === 'duel' ? 'dw' : 'i'); if (g) more.push(g);
    const wed = seekWed(D, st, q.oid);
    joinCourt(D, st, o, st.player, a); o.loy = SEEK.loy; st.wedV = (st.wedV || 0) + 1;
    if (wed && wedCheck(D, st, R, q.oid).ok) { doWed(D, st, R, q.oid); more.unshift(`${n(q.oid)} thành thân với ${n(R)}`); } else more.unshift(`${n(q.oid)} theo phò tá, trung thành ${SEEK.loy}`);
  } else {
    o.cdJoin = { ...(o.cdJoin || {}), [st.player]: st.turn + SEEK.cd };
    D_N = id => D.officers[id].n; const w = q.mode === 'duel' ? wound(st, a, SEEK.wound, [1, 2]) : ''; more.push(`${n(q.oid)} từ biệt, đi tìm minh chủ khác`); if (w) more.push(w);
  }
  const msg = `${n(a)} ${won ? 'thắng' : 'thua'} ${n(q.oid)} (${pa} – ${pd}); ${more.join('; ')}`;
  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: msg, oid: undefined });
  return { ...q, a, won, pa, pd, msg, more };
}
function seekNo(D, st, i) { const q = st.offers?.[i], o = q && st.officers[q.oid]; if (!q) return null; st.offers.splice(i, 1); if (o) o.cdJoin = { ...(o.cdJoin || {}), [st.player]: st.turn + SEEK.cd }; return { ...q, msg: `${D.officers[q.oid].n} từ biệt ra đi` }; }

