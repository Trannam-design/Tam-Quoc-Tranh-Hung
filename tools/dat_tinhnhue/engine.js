// ---------- elite units (Nam 2026-12-30: "chiêu mộ và nâng cấp", every realm has one or more, tied to certain officers:
// only a realm that has the officer can raise the unit; dear to raise and to keep, so that nobody has many) ----------
// k: { n name, m men, o officers who can raise and lead it, fx level I (same keys as skills), src h = history, n = novel, g = named by games, d }
const ELITE = {
  hobao: { n: 'Hổ Báo kỵ', m: 1000, o: ['O0039', 'O0054', 'O0058'], fx: { atkp: 6, catch: 12 }, src: 'h', d: 'Kỵ binh tinh nhuệ nhất của Tào Tháo, lính bù vào phải chọn trong trăm người. Tào Thuần, Tào Hưu, Tào Chân từng thống lĩnh.' },
  hove: { n: 'Hổ Vệ quân', m: 800, o: ['O0863', 'O0132'], fx: { hold: 6, guard: 15 }, src: 'h', d: 'Hổ sĩ hộ vệ bên mình Tào Tháo, theo Hứa Chử; Điển Vi trước đó cũng dẫn mấy trăm thân binh canh trướng.' },
  thanhchau: { n: 'Thanh Châu binh', m: 5000, o: ['O0037'], fx: { atkp: 4, save: 8 }, src: 'h', d: 'Năm 192 Tào Tháo thu hàng quân Khăn Vàng Thanh Châu, chọn người tinh nhuệ lập thành.' },
  bachnhi: { n: 'Bạch Nhĩ binh', m: 800, o: ['O0071'], fx: { hold: 6, mor: 4 }, src: 'h', d: 'Quân hộ vệ của Lưu Bị do Trần Đáo thống lĩnh, Gia Cát Lượng khen là tinh binh bậc nhất phía tây.' },
  hieudao: { n: 'Hiệu Đao thủ', m: 500, o: ['O0232'], fx: { atkp: 5, awe: 4 }, src: 'n', d: 'Năm trăm đao thủ theo Quan Vũ trong Tam Quốc diễn nghĩa.' },
  liennu: { n: 'Liên Nỗ quân', m: 1000, o: ['O1117'], fx: { hold: 6, awe: 3 }, src: 'h', d: 'Quân dùng nỏ liên châu "Nguyên nhung" do Gia Cát Lượng cải tiến, một lần bắn mười mũi.' },
  vodang: { n: 'Vô Đương phi quân', m: 3000, o: ['O0750'], fx: { hold: 4, siege: 10 }, src: 'h', d: 'Lính khỏe vùng Nam Trung dời về Thục sau năm 225, chia năm bộ; Vương Bình thống lĩnh năm bộ từ năm 228.' },
  hobo: { n: 'Hổ Bộ quân', m: 5000, o: ['O0340'], fx: { atkp: 5, save: 5 }, src: 'h', d: 'Bộ binh tinh nhuệ của Thục Hán, Gia Cát Lượng giao cho Khương Duy huấn luyện năm, sáu nghìn người.' },
  giaiphien: { n: 'Giải Phiền binh', m: 2000, o: ['O0257'], fx: { atkp: 5, mor: 3 }, src: 'h', d: 'Quân tinh nhuệ của Đông Ngô, Hàn Đương từng dẫn cùng quân cảm tử đi dẹp giặc Đan Dương.' },
  camphaam: { n: 'Cẩm Phàm quân', m: 800, o: ['O0194'], fx: { atkp: 5, awe: 4 }, src: 'h', d: 'Đám thủ hạ đeo chuông, treo buồm gấm của Cam Ninh; ông từng dẫn trăm người cướp trại Tào Tháo.' },
  camtu: { n: 'Cảm Tử quân', m: 200, o: ['O0152', 'O0409'], fx: { siege: 8, awe: 4 }, src: 'h', d: 'Năm 208 Đổng Tập và Lăng Thống mỗi người dẫn trăm lính cảm tử mặc hai lớp giáp phá cửa sông của Hoàng Tổ.' },
  danduong: { n: 'Đan Dương binh', m: 4000, o: ['O0714', 'O0669', 'O0804'], fx: { atkp: 4, save: 6 }, src: 'h', d: 'Đất Đan Dương nổi tiếng nhiều lính giỏi, Đào Khiêm từng cấp cho Lưu Bị bốn nghìn người.' },
  tiendang: { n: 'Tiên Đăng tử sĩ', m: 800, o: ['O0595'], fx: { atkp: 4, siege: 10 }, src: 'h', d: 'Tám trăm lính của Khúc Nghĩa nấp sau khiên, dùng nỏ phá kỵ binh Công Tôn Toản ở Giới Kiều.' },
  daikich: { n: 'Đại Kích sĩ', m: 1000, o: ['O1027'], fx: { hold: 6, wall: 6 }, src: 'g', d: 'Lính cầm kích lớn hộ vệ Viên Thiệu ở Giới Kiều; việc giao cho Trương Cáp thống lĩnh là theo các game Tam Quốc.' },
  bachma: { n: 'Bạch Mã Nghĩa Tòng', m: 3000, o: ['O0218', 'O1069'], fx: { atkp: 6, awe: 3 }, src: 'h', d: 'Kỵ binh cưỡi ngựa trắng, giỏi bắn cung của Công Tôn Toản. Triệu Vân từng làm kỵ tướng dưới quyền ông.' },
  uchau: { n: 'U Châu đột kỵ', m: 3000, o: ['O0462'], fx: { atkp: 5, catch: 10 }, src: 'h', d: 'Kỵ binh xung trận đất U Châu, nổi danh từ thời Quang Vũ dựng nghiệp.' },
  ohoan: { n: 'Ô Hoàn đột kỵ', m: 3000, o: ['O0706'], fx: { atkp: 6, save: 4 }, src: 'h', d: 'Kỵ binh ba quận Ô Hoàn, về sau theo Tào Tháo và được gọi là danh kỵ thiên hạ.' },
  lieudong: { n: 'Liêu Đông thiết kỵ', m: 2000, o: ['O0206', 'O0211', 'O0208', 'O0215'], fx: { atkp: 4, hold: 4 }, src: 'g', d: 'Kỵ binh của họ Công Tôn ở Liêu Đông; tên gọi đặt cho game.' },
  phihung: { n: 'Phi Hùng quân', m: 3000, o: ['O0383'], fx: { atkp: 5, mor: 4 }, src: 'n', d: 'Ba nghìn quân tâm phúc của Đổng Trác giữ My Ổ trong Tam Quốc diễn nghĩa, Lý Thôi là một tướng coi giữ.' },
  tayluong: { n: 'Tây Lương thiết kỵ', m: 5000, o: ['O0156', 'O0523', 'O0512'], fx: { atkp: 7 }, src: 'h', d: 'Kỵ binh Lương Châu quen trận mạc, dùng trường mâu, khiến Tào Tháo khốn đốn ở Đồng Quan năm 211.' },
  nghiatong: { n: 'Nghĩa Tòng Hồ kỵ', m: 3000, o: ['O0268'], fx: { atkp: 4, save: 7 }, src: 'h', d: 'Kỵ binh Hồ vùng Hoàng Trung ở Lương Châu, nổi dậy năm 184 rồi theo Hàn Toại.' },
  hamtran: { n: 'Hãm Trận Doanh', m: 700, o: ['O0201'], fx: { siege: 12, atkp: 4 }, src: 'h', d: 'Hơn bảy trăm quân của Cao Thuận, giáp trụ tinh nhuệ chỉnh tề, đánh đâu cũng vỡ nên có tên này.' },
  tinhchau: { n: 'Tịnh Châu lang kỵ', m: 2000, o: ['O0494', 'O1012', 'O0140'], fx: { atkp: 6, awe: 3 }, src: 'g', d: 'Kỵ binh Tịnh Châu của Đinh Nguyên, sau theo Lữ Bố; chữ "lang kỵ" do đời sau đặt.' },
  hoainam: { n: 'Hoài Nam tinh giáp', m: 2000, o: ['O0331'], fx: { hold: 4, mor: 4 }, src: 'g', d: 'Bộ binh của Kỷ Linh, đại tướng dưới trướng Viên Thuật; tên gọi đặt cho game.' },
  quytot: { n: 'Quỷ tốt', m: 2000, o: ['O1013', 'O1025'], fx: { hold: 4, dmor: 6 }, src: 'h', d: 'Tín đồ Ngũ Đấu Mễ đạo mới nhập môn được gọi là quỷ tốt, là lực lượng của Trương Lỗ ở Hán Trung.' },
  dongchau: { n: 'Đông Châu binh', m: 3000, o: ['O0454', 'O0464'], fx: { hold: 5, save: 5 }, src: 'h', d: 'Dân Nam Dương, Tam Phụ chạy vào Ích Châu được Lưu Yên thu làm lính, về sau liều chết cứu Lưu Chương.' },
  thuyquan: { n: 'Kinh Châu thủy quân', m: 5000, o: ['O0026'], fx: { hold: 5, awe: 3 }, src: 'h', d: 'Thủy quân của Lưu Biểu, đến năm 208 có hàng nghìn chiến thuyền, Thái Mạo coi giữ.' },
  ngukhe: { n: 'Ngũ Khê Man binh', m: 3000, o: ['O0610'], fx: { atkp: 5, siege: 5 }, src: 'h', d: 'Quân Man ở năm khe đất Vũ Lăng, theo Sa Ma Kha giúp Lưu Bị đánh Ngô năm 222.' },
  ngohieu: { n: 'Bắc quân Ngũ hiệu', m: 3500, o: ['O0279'], fx: { hold: 4, mor: 5 }, src: 'h', d: 'Năm doanh cấm quân giữ kinh thành Lạc Dương, dưới quyền Đại tướng quân Hà Tiến.' },
  hoangcan: { n: 'Hoàng Cân lực sĩ', m: 3000, o: ['O1008', 'O0985', 'O1011'], fx: { atkp: 3, mor: 6 }, src: 'n', d: 'Lực sĩ khăn vàng của Trương Giác, tên gọi theo Diễn nghĩa.' },
  danggiap: { n: 'Đằng Giáp binh', m: 3000, o: ['O0815'], fx: { hold: 8 }, src: 'n', d: 'Quân Ô Qua mặc giáp mây tẩm dầu, đao tên không thủng, trong Tam Quốc diễn nghĩa.' },
  tuongbinh: { n: 'Tượng binh', m: 1000, o: ['O0547', 'O0537'], fx: { siege: 8, awe: 4 }, src: 'n', d: 'Voi trận và thú dữ của Mộc Lộc Đại Vương giúp Mạnh Hoạch, trong Tam Quốc diễn nghĩa.' },
  // every other lord has at least his own guard
  thanve: { n: 'Thân Vệ quân', m: 1000, o: [], lord: 1, fx: { hold: 4, mor: 3 }, src: 'h', d: 'Thân binh theo hộ vệ chúa công, thế lực nào cũng có.' },
};
// numbers Nam may tune
const ELC = { raise: 2500, more: 0.8, up: [0, 3000, 6000], need: [0, 2, 5], keep: [150, 250, 400], keepMore: 0.35,
  mul: [1, 1.5, 2], heal: 12, hungry: 25, other: 0.75, min: 10, aiShare: 0.1, aiKeep: 1500 };
const EL_BY = {}; for (const [k, x] of Object.entries(ELITE)) for (const id of x.o) EL_BY[id] = k;
const ELV = ['I', 'II', 'III'];
// st.elite[realm][k] = { c officer leading it, lv 1-3, s strength 0-100, w battles, r first turn it can fight }
const elAll = st => st.elite || (st.elite = {});
const D_NAME = id => CUR_D?.officers[id]?.n || '';
const elKind = (st, oid) => EL_BY[oid] || (st.factions[st.officers[oid]?.fac]?.ruler === oid ? 'thanve' : null);
const elKeys = (st, fid) => Object.keys(st.elite?.[fid] || {});
// Nam 2026-12-30: the officer is needed to raise the unit; then it belongs to the realm and stays when he leaves.
// Anybody may lead it, but only its own officers bring out its full strength.
const elOwn = (st, fid, k, oid) => ELITE[k].o.includes(oid) || (!!ELITE[k].lord && st.factions[fid]?.ruler === oid);
const elLed = (st, fid, k) => { const e = st.elite?.[fid]?.[k], o = e && st.officers[e.c]; return !!o && o.st === 'active' && o.fac === fid; };
const elitesOf = (st, fid) => elKeys(st, fid).filter(k => elLed(st, fid, k));   // those with a leader
const eliteBy = (st, oid) => { const f = st.officers[oid]?.fac; return f && st.elite?.[f] ? elitesOf(st, f).find(k => st.elite[f][k].c === oid) || null : null; };
const elitePct = (st, fid, k, e) => (e.r > st.turn ? 0 : ELC.mul[e.lv - 1] * (0.4 + 0.6 * e.s / 100) * (elOwn(st, fid, k, e.c) ? 1 : ELC.other));
const eliteFx = (st, fid, k, e) => Object.fromEntries(Object.entries(ELITE[k].fx).map(([x, v]) => [x, Math.round(v * elitePct(st, fid, k, e))]).filter(x => x[1]));
// what the units of the officers on the field add: two units with the same effect do not add up, the better one counts
function eliteTop(st, ids, key) {
  const fid = st?.officers?.[ids[0]]?.fac, E = fid && st.elite?.[fid];
  let v = 0;
  if (E) for (const k in E) if (ELITE[k].fx[key] && ids.includes(E[k].c) && elLed(st, fid, k)) v = Math.max(v, Math.round(ELITE[k].fx[key] * elitePct(st, fid, k, E[k])));
  return v;
}
const eliteCost = (st, fid) => Math.round(ELC.raise * (1 + ELC.more * elKeys(st, fid).length) / 100) * 100;
const eliteKeep1 = (lv, n) => Math.round(ELC.keep[lv - 1] * (1 + ELC.keepMore * Math.max(0, n - 1)) / 10) * 10;
const eliteKeep = (st, fid) => { const L = elKeys(st, fid); return L.reduce((a, k) => a + eliteKeep1(st.elite[fid][k].lv, L.length), 0); };
// monthly cost if one more is raised (no k) or unit k goes up a level
function eliteKeepIf(st, fid, k) { const L = elKeys(st, fid), n = L.length + (k ? 0 : 1); return L.reduce((a, x) => a + eliteKeep1(st.elite[fid][x].lv + (x === k ? 1 : 0), n), k ? 0 : eliteKeep1(1, n)); }
function eliteCan(st, oid) {
  const o = st.officers[oid], f = st.factions[o?.fac], k = o && elKind(st, oid);
  if (!f || o.st !== 'active' || !k) return fail('Tướng này không có đội tinh nhuệ');
  const e = st.elite?.[o.fac]?.[k];
  if (e) return fail('Ta đã có đội này');
  const cost = eliteCost(st, o.fac);
  return f.gold < cost ? fail(`Thiếu ngân lượng (cần ${cost.toLocaleString('vi')})`) : { ok: true, cost, k };
}
function eliteRaise(st, oid) {
  const r = eliteCan(st, oid), fid = st.officers[oid]?.fac;
  if (!r.ok) return r;
  st.factions[fid].gold -= r.cost;
  const E = elAll(st); const busy = eliteBy(st, oid);
  (E[fid] = E[fid] || {})[r.k] = { c: busy ? null : oid, lv: 1, s: 100, w: 0, r: st.turn + 1 };
  return r;
}
function eliteUpCan(st, fid, k) {
  const e = st.elite?.[fid]?.[k];
  if (!e) return fail('Chưa chiêu mộ');
  if (e.lv >= 3) return fail('Đã cấp cao nhất');
  if (e.w < ELC.need[e.lv]) return fail(`Cần dự ${ELC.need[e.lv]} trận (mới ${e.w})`);
  const cost = ELC.up[e.lv];
  return st.factions[fid].gold < cost ? fail(`Thiếu ngân lượng (cần ${cost.toLocaleString('vi')})`) : { ok: true, cost };
}
function eliteUp(st, fid, k) {
  const r = eliteUpCan(st, fid, k);
  if (r.ok) { st.factions[fid].gold -= r.cost; st.elite[fid][k].lv++; }
  return r;
}
// give the unit to another officer: it needs a month to get used to him
function eliteLead(st, fid, k, oid) {
  const e = st.elite?.[fid]?.[k], o = st.officers[oid];
  if (!e || !o || o.st !== 'active' || o.fac !== fid) return fail('Tướng không còn phục vụ');
  if (e.c === oid) return fail('Tướng này đang dẫn đội');
  if (eliteBy(st, oid)) return fail('Tướng này đang dẫn đội khác');
  e.c = oid; e.r = Math.max(e.r, st.turn + 1);
  return OK;
}
function eliteDrop(st, fid, k) { if (st.elite?.[fid]) delete st.elite[fid][k]; }
// after a battle: the units on the field gain a battle and lose men like the army they fought in; returns their names
function eliteFought(D, st, ids, pos, share) {
  const fid = st.officers[ids[0]]?.fac, E = fid && st.elite?.[fid];
  if (!E) return [];
  const on = new Set(posIds(fieldPos(D, ids, pos))), L = elitesOf(st, fid).filter(k => on.has(E[k].c) && E[k].r <= st.turn);
  for (const k of L) { const e = E[k]; e.w++; e.s = Math.max(ELC.min, Math.round(e.s * (1 - Math.min(0.9, share)))); }
  return L.map(k => ELITE[k].n);
}
// each month: pay, fill up the ranks; computer realms (and the player on Tự chơi) raise and improve theirs
function eliteMonth(D, st, say, opts = {}) {
  const B = D.balance, all = elAll(st), vi = x => x.toLocaleString('vi');
  for (const f of Object.values(st.factions)) {
    if (!f.alive) { delete all[f.id]; continue; }
    const E = all[f.id] || {}, own = elKeys(st, f.id), keep = eliteKeep(st, f.id);
    if (own.length) {
      const paid = f.gold >= keep;
      f.gold = Math.max(0, f.gold - keep);
      for (const k of own) {
        const e = E[k];
        if (paid) { e.s = Math.min(100, e.s + ELC.heal); continue; }
        e.s -= ELC.hungry;
        if (e.s <= 0) { delete E[k]; say(f.id, `${ELITE[k].n} tan rã vì không được cấp quân phí`); }
      }
      if (!paid) say(f.id, `Thiếu ${vi(keep)} lượng quân phí: các đội tinh nhuệ hao quân`);
    }
    const auto = f.id !== st.player || st.auto?.on || opts.autoPlayer;
    for (const k of elKeys(st, f.id)) {
      if (elLed(st, f.id, k)) continue;
      const e = E[k], was = e.c;
      e.c = null;
      if (auto) {
        const o = factionOfficers(st, f.id).filter(o => !eliteBy(st, o.id)).sort((a, b) => elOwn(st, f.id, k, b.id) - elOwn(st, f.id, k, a.id) || stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD'))[0];
        if (o) eliteLead(st, f.id, k, o.id);
      } else if (was) say(f.id, `${ELITE[k].n} không còn ${D_NAME(was)} dẫn, cần giao cho tướng khác`);
    }
    if (!auto) continue;
    const room = factionCities(st, f.id).reduce((a, c) => a + marketIncome(B, D, c), 0) * ELC.aiShare;
    const up = elKeys(st, f.id).filter(k => eliteUpCan(st, f.id, k).ok && f.gold >= ELC.up[E[k].lv] + ELC.aiKeep && eliteKeepIf(st, f.id, k) <= room).sort((a, b) => E[a].lv - E[b].lv)[0];
    if (up) { eliteUp(st, f.id, up); say(f.id, `${ELITE[up].n} lên cấp ${ELV[E[up].lv - 1]}`); continue; }
    if (f.gold < eliteCost(st, f.id) + ELC.aiKeep || eliteKeepIf(st, f.id) > room) continue;
    const c = factionOfficers(st, f.id).filter(o => eliteCan(st, o.id).ok)
      .sort((a, b) => (elKind(st, a.id) === 'thanve') - (elKind(st, b.id) === 'thanve') || stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD'))[0];
    if (c) { const r = eliteRaise(st, c.id); say(f.id, `${D_NAME(c.id)} chiêu mộ ${ELITE[r.k].n}`); }
  }
}

