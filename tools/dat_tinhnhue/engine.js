// ---------- elite units (Nam 2026-12-30: raised and improved with gold, every realm has one or more, dear to raise and to
// keep so that nobody has many, conquest opens more kinds; "Bỏ giao quân tinh nhuệ cho 1 tướng cố định đi": they are part of
// the army and not tied to an officer) ----------
// k: { n name, m men, who may raise it: L lords (kept by their realm, taken over by whoever destroys it) / c city (whoever
//      holds it) / all, y first year; fx level I (same keys as skills), src h = history, n = novel, g = named by games, d }
const ELITE = {
  hobao: { n: 'Hổ Báo kỵ', m: 1000, L: ['O0037', 'O0046', 'O0048'], fx: { atkp: 6, catch: 12 }, src: 'h', d: 'Kỵ binh tinh nhuệ nhất của Tào Tháo, lính bù vào phải chọn trong trăm người. Tào Thuần, Tào Hưu, Tào Chân từng thống lĩnh.' },
  hove: { n: 'Hổ Vệ quân', m: 800, L: ['O0037', 'O0046', 'O0048'], fx: { hold: 6, guard: 15 }, src: 'h', d: 'Hổ sĩ hộ vệ bên mình Tào Tháo, theo Hứa Chử; Điển Vi trước đó cũng dẫn mấy trăm thân binh canh trướng.' },
  thanhchau: { n: 'Thanh Châu binh', m: 5000, L: ['O0037', 'O0046', 'O0048'], y: 192, fx: { atkp: 4, save: 8 }, src: 'h', d: 'Năm 192 Tào Tháo thu hàng quân Khăn Vàng Thanh Châu, chọn người tinh nhuệ lập thành.' },
  bachnhi: { n: 'Bạch Nhĩ binh', m: 800, L: ['O0413', 'O0415'], fx: { hold: 6, mor: 4 }, src: 'h', d: 'Quân hộ vệ của Lưu Bị do Trần Đáo thống lĩnh, Gia Cát Lượng khen là tinh binh bậc nhất phía tây.' },
  hieudao: { n: 'Hiệu Đao thủ', m: 500, L: ['O0413', 'O0415'], fx: { atkp: 5, awe: 4 }, src: 'n', d: 'Năm trăm đao thủ theo Quan Vũ trong Tam Quốc diễn nghĩa.' },
  liennu: { n: 'Liên Nỗ quân', m: 1000, L: ['O0413', 'O0415'], y: 227, fx: { hold: 6, awe: 3 }, src: 'h', d: 'Quân dùng nỏ liên châu "Nguyên nhung" do Gia Cát Lượng cải tiến, một lần bắn mười mũi.' },
  vodang: { n: 'Vô Đương phi quân', m: 3000, L: ['O0413', 'O0415'], y: 225, fx: { hold: 4, siege: 10 }, src: 'h', d: 'Lính khỏe vùng Nam Trung dời về Thục sau năm 225, chia năm bộ; Vương Bình thống lĩnh năm bộ từ năm 228.' },
  hobo: { n: 'Hổ Bộ quân', m: 5000, L: ['O0413', 'O0415'], y: 228, fx: { atkp: 5, save: 5 }, src: 'h', d: 'Bộ binh tinh nhuệ của Thục Hán, Gia Cát Lượng giao cho Khương Duy huấn luyện năm, sáu nghìn người.' },
  giaiphien: { n: 'Giải Phiền binh', m: 2000, L: ['O0678', 'O0669', 'O0691'], fx: { atkp: 5, mor: 3 }, src: 'h', d: 'Quân tinh nhuệ của Đông Ngô, Hàn Đương từng dẫn cùng quân cảm tử đi dẹp giặc Đan Dương.' },
  camphaam: { n: 'Cẩm Phàm quân', m: 800, L: ['O0678', 'O0669', 'O0691'], y: 208, fx: { atkp: 5, awe: 4 }, src: 'h', d: 'Đám thủ hạ đeo chuông, treo buồm gấm của Cam Ninh; ông từng dẫn trăm người cướp trại Tào Tháo.' },
  camtu: { n: 'Cảm Tử quân', m: 200, L: ['O0678', 'O0669', 'O0691'], y: 208, fx: { siege: 8, awe: 4 }, src: 'h', d: 'Năm 208 Đổng Tập và Lăng Thống mỗi người dẫn trăm lính cảm tử mặc hai lớp giáp phá cửa sông của Hoàng Tổ.' },
  danduong: { n: 'Đan Dương binh', m: 4000, c: 'jianye', fx: { atkp: 4, save: 6 }, src: 'h', d: 'Đất Đan Dương nổi tiếng nhiều lính giỏi, Đào Khiêm từng cấp cho Lưu Bị bốn nghìn người.' },
  tiendang: { n: 'Tiên Đăng tử sĩ', m: 800, L: ['O0968'], fx: { atkp: 4, siege: 10 }, src: 'h', d: 'Tám trăm lính của Khúc Nghĩa nấp sau khiên, dùng nỏ phá kỵ binh Công Tôn Toản ở Giới Kiều.' },
  daikich: { n: 'Đại Kích sĩ', m: 1000, L: ['O0968'], fx: { hold: 6, wall: 6 }, src: 'g', d: 'Lính cầm kích lớn hộ vệ Viên Thiệu ở Giới Kiều; việc giao cho Trương Cáp thống lĩnh là theo các game Tam Quốc.' },
  bachma: { n: 'Bạch Mã Nghĩa Tòng', m: 3000, L: ['O0218'], fx: { atkp: 6, awe: 3 }, src: 'h', d: 'Kỵ binh cưỡi ngựa trắng, giỏi bắn cung của Công Tôn Toản. Triệu Vân từng làm kỵ tướng dưới quyền ông.' },
  uchau: { n: 'U Châu đột kỵ', m: 3000, c: 'ji', fx: { atkp: 5, catch: 10 }, src: 'h', d: 'Kỵ binh xung trận đất U Châu, nổi danh từ thời Quang Vũ dựng nghiệp.' },
  ohoan: { n: 'Ô Hoàn đột kỵ', m: 3000, c: 'beiping', fx: { atkp: 6, save: 4 }, src: 'h', d: 'Kỵ binh ba quận Ô Hoàn, về sau theo Tào Tháo và được gọi là danh kỵ thiên hạ.' },
  lieudong: { n: 'Liêu Đông thiết kỵ', m: 2000, c: 'xiangping', fx: { atkp: 4, hold: 4 }, src: 'g', d: 'Kỵ binh của họ Công Tôn ở Liêu Đông; tên gọi đặt cho game.' },
  phihung: { n: 'Phi Hùng quân', m: 3000, L: ['O0156', 'O0383'], fx: { atkp: 5, mor: 4 }, src: 'n', d: 'Ba nghìn quân tâm phúc của Đổng Trác giữ My Ổ trong Tam Quốc diễn nghĩa, Lý Thôi là một tướng coi giữ.' },
  tayluong: { n: 'Tây Lương thiết kỵ', m: 5000, c: 'wuwei', L: ['O0156', 'O0523', 'O0512'], fx: { atkp: 7 }, src: 'h', d: 'Kỵ binh Lương Châu quen trận mạc, dùng trường mâu, khiến Tào Tháo khốn đốn ở Đồng Quan năm 211.' },
  nghiatong: { n: 'Nghĩa Tòng Hồ kỵ', m: 3000, c: 'jincheng', L: ['O0268'], fx: { atkp: 4, save: 7 }, src: 'h', d: 'Kỵ binh Hồ vùng Hoàng Trung ở Lương Châu, nổi dậy năm 184 rồi theo Hàn Toại.' },
  hamtran: { n: 'Hãm Trận Doanh', m: 700, L: ['O0494'], fx: { siege: 12, atkp: 4 }, src: 'h', d: 'Hơn bảy trăm quân của Cao Thuận, giáp trụ tinh nhuệ chỉnh tề, đánh đâu cũng vỡ nên có tên này.' },
  tinhchau: { n: 'Tịnh Châu lang kỵ', m: 2000, c: 'jinyang', L: ['O0140', 'O0494'], fx: { atkp: 6, awe: 3 }, src: 'g', d: 'Kỵ binh Tịnh Châu của Đinh Nguyên, sau theo Lữ Bố; chữ "lang kỵ" do đời sau đặt.' },
  hoainam: { n: 'Hoài Nam tinh giáp', m: 2000, c: 'shouchun', fx: { hold: 4, mor: 4 }, src: 'g', d: 'Bộ binh của Kỷ Linh, đại tướng dưới trướng Viên Thuật; tên gọi đặt cho game.' },
  quytot: { n: 'Quỷ tốt', m: 2000, c: 'hanzhong', fx: { hold: 4, dmor: 6 }, src: 'h', d: 'Tín đồ Ngũ Đấu Mễ đạo mới nhập môn được gọi là quỷ tốt, là lực lượng của Trương Lỗ ở Hán Trung.' },
  dongchau: { n: 'Đông Châu binh', m: 3000, c: 'chengdu', fx: { hold: 5, save: 5 }, src: 'h', d: 'Dân Nam Dương, Tam Phụ chạy vào Ích Châu được Lưu Yên thu làm lính, về sau liều chết cứu Lưu Chương.' },
  thuyquan: { n: 'Kinh Châu thủy quân', m: 5000, c: 'xiangyang', fx: { hold: 5, awe: 3 }, src: 'h', d: 'Thủy quân của Lưu Biểu, đến năm 208 có hàng nghìn chiến thuyền, Thái Mạo coi giữ.' },
  ngukhe: { n: 'Ngũ Khê Man binh', m: 3000, c: 'wuling', fx: { atkp: 5, siege: 5 }, src: 'h', d: 'Quân Man ở năm khe đất Vũ Lăng, theo Sa Ma Kha giúp Lưu Bị đánh Ngô năm 222.' },
  ngohieu: { n: 'Bắc quân Ngũ hiệu', m: 3500, c: 'luoyang', fx: { hold: 4, mor: 5 }, src: 'h', d: 'Năm doanh cấm quân giữ kinh thành Lạc Dương, dưới quyền Đại tướng quân Hà Tiến.' },
  hoangcan: { n: 'Hoàng Cân lực sĩ', m: 3000, L: ['O1008'], fx: { atkp: 3, mor: 6 }, src: 'n', d: 'Lực sĩ khăn vàng của Trương Giác, tên gọi theo Diễn nghĩa.' },
  danggiap: { n: 'Đằng Giáp binh', m: 3000, c: 'yongchang', L: ['O0537'], fx: { hold: 8 }, src: 'n', d: 'Quân Ô Qua mặc giáp mây tẩm dầu, đao tên không thủng, trong Tam Quốc diễn nghĩa.' },
  tuongbinh: { n: 'Tượng binh', m: 1000, c: 'yunnan', L: ['O0537'], fx: { siege: 8, awe: 4 }, src: 'n', d: 'Voi trận và thú dữ của Mộc Lộc Đại Vương giúp Mạnh Hoạch, trong Tam Quốc diễn nghĩa.' },
  // every lord has at least his own guard
  thanve: { n: 'Thân Vệ quân', m: 1000, all: 1, fx: { hold: 4, mor: 3 }, src: 'h', d: 'Thân binh theo hộ vệ chúa công, thế lực nào cũng có.' },
};
// numbers Nam may tune
const ELC = { raise: 2500, more: 0.8, up: [0, 3000, 6000], need: [0, 2, 5], keep: [150, 250, 400], keepMore: 0.35,
  mul: [1, 1.5, 2], heal: 12, hungry: 25, min: 10, aiShare: 0.1, aiKeep: 1500 };
const ELV = ['I', 'II', 'III'], EL_DEF = ['hold', 'wall', 'dmor', 'guard', 'catch'];
// st.elite[realm][k] = { at city where it stands, lv 1-3, s strength 0-100, w battles, r first turn it can fight, f turn of its last attack }
// st.elK[realm] = L kinds open to the realm: its own lord's and those of the realms it destroyed
const elAll = st => st.elite || (st.elite = {});
const elKeys = (st, fid) => Object.keys(st.elite?.[fid] || {});
const elLord = (st, fid) => { const r = st.factions[fid]?.ruler, own = st.elK?.[fid] || []; return Object.keys(ELITE).filter(k => ELITE[k].L && (own.includes(k) || ELITE[k].L.includes(r))); };
// kinds the realm may raise now
function elOpen(st, fid) {
  const own = elLord(st, fid);
  return Object.keys(ELITE).filter(k => { const x = ELITE[k]; return st.year >= (x.y || 0) && (x.all || own.includes(k) || (x.c && st.cities[x.c]?.owner === fid)); });
}
// where the unit stands; when the city is lost it falls back to a neighbour, else to the capital (saves of v2.03: its officer's city)
function elAt(st, fid, k) {
  const e = st.elite[fid][k], mine = c => !!c && st.cities[c]?.owner === fid;
  if (mine(e.at)) return e.at;
  const o = st.officers[e.c], cap = st.factions[fid].capital;
  if (!e.at && o?.fac === fid && mine(o.city)) return o.city;
  return (CUR_D?.adj[e.at] || []).find(mine) || (mine(cap) ? cap : factionCities(st, fid)[0]?.key || null);
}
const elHere = (st, key) => { const f = st.cities[key]?.owner; return f ? elKeys(st, f).filter(k => elAt(st, f, k) === key) : []; };
const elitePct = (st, e) => (e.r > st.turn ? 0 : ELC.mul[e.lv - 1] * (0.4 + 0.6 * e.s / 100));
const eliteFx = (st, k, e) => Object.fromEntries(Object.entries(ELITE[k].fx).map(([x, v]) => [x, Math.round(v * elitePct(st, e))]).filter(x => x[1]));
// what the units standing in the cities of these officers add: two units with the same effect do not add up, the better one
// counts. A unit attacks once a month; after that it still helps to defend.
function eliteTop(st, ids, key) {
  const fid = st?.officers?.[ids[0]]?.fac, E = fid && st.elite?.[fid];
  let v = 0;
  if (E) for (const k in E) {
    const x = ELITE[k].fx[key], e = E[k];
    if (!x || (e.f === st.turn && !EL_DEF.includes(key))) continue;
    const at = elAt(st, fid, k);
    if (ids.some(id => st.officers[id]?.city === at)) v = Math.max(v, Math.round(x * elitePct(st, e)));
  }
  return v;
}
// units going along with an army of these officers
const elWith = (st, ids) => { const f = st.officers[ids[0]]?.fac, at = new Set(ids.map(id => st.officers[id]?.city)); return f ? elKeys(st, f).filter(k => at.has(elAt(st, f, k))) : []; };
const eliteCost = (st, fid) => Math.round(ELC.raise * (1 + ELC.more * elKeys(st, fid).length) / 100) * 100;
const eliteKeep1 = (lv, n) => Math.round(ELC.keep[lv - 1] * (1 + ELC.keepMore * Math.max(0, n - 1)) / 10) * 10;
const eliteKeep = (st, fid) => { const L = elKeys(st, fid); return L.reduce((a, k) => a + eliteKeep1(st.elite[fid][k].lv, L.length), 0); };
// monthly cost if one more is raised (no k) or unit k goes up a level
function eliteKeepIf(st, fid, k) { const L = elKeys(st, fid), n = L.length + (k ? 0 : 1); return L.reduce((a, x) => a + eliteKeep1(st.elite[fid][x].lv + (x === k ? 1 : 0), n), k ? 0 : eliteKeep1(1, n)); }
function eliteCan(st, fid, k) {
  if (st.elite?.[fid]?.[k]) return fail('Ta đã có đội này');
  if (!elOpen(st, fid).includes(k)) return fail('Ta chưa có binh chủng này');
  const cost = eliteCost(st, fid);
  return st.factions[fid].gold < cost ? fail(`Thiếu ngân lượng (cần ${cost.toLocaleString('vi')})`) : { ok: true, cost };
}
function eliteRaise(st, fid, k, key) {
  const r = eliteCan(st, fid, k);
  if (!r.ok) return r;
  if (st.cities[key]?.owner !== fid) return fail('Thành này không phải của ta');
  st.factions[fid].gold -= r.cost;
  const E = elAll(st);
  (E[fid] = E[fid] || {})[k] = { at: key, lv: 1, s: 100, w: 0, r: st.turn + 1 };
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
// to another city of ours: ready there next month
function eliteMove(st, fid, k, key) {
  const e = st.elite?.[fid]?.[k];
  if (!e || st.cities[key]?.owner !== fid) return fail('Thành này không phải của ta');
  if (elAt(st, fid, k) === key) return fail('Đội đang đóng ở thành này');
  e.at = key; e.r = Math.max(e.r, st.turn + 1);
  return OK;
}
function eliteDrop(st, fid, k) { if (st.elite?.[fid]) delete st.elite[fid][k]; }
// after a battle: the units that fought gain a battle and lose men like the army they fought in; returns their keys
function eliteFought(D, st, ids, pos, share, atk) {
  const fid = st.officers[ids[0]]?.fac, E = fid && st.elite?.[fid];
  if (!E) return [];
  const L = elWith(st, posIds(fieldPos(D, ids, pos))).filter(k => E[k].r <= st.turn && !(atk && E[k].f === st.turn));
  for (const k of L) { const e = E[k]; e.at = elAt(st, fid, k); e.w++; e.s = Math.max(ELC.min, Math.round(e.s * (1 - Math.min(0.9, share)))); if (atk) e.f = st.turn; }
  return L;
}
// a won city: the units that attacked stay there with the army
function eliteEnter(st, fid, L, key) { for (const k of L) if (st.elite?.[fid]?.[k]) st.elite[fid][k].at = key; }
// a destroyed realm: the winner may raise its lord's units from now on
function eliteSpoil(st, loser, fac) {
  const K = st.elK || (st.elK = {}), had = elLord(st, fac), got = elLord(st, loser).filter(k => !had.includes(k));
  K[fac] = [...had, ...got];
  return got.length ? ` · ta có thể lập ${got.map(k => ELITE[k].n).join(', ')}` : '';
}
// each month: pay, fill up the ranks; computer realms (and the player on Tự chơi) raise, improve and place theirs
function eliteMonth(D, st, say, opts = {}) {
  const B = D.balance, all = elAll(st), vi = x => x.toLocaleString('vi'), K = st.elK || (st.elK = {});
  for (const f of Object.values(st.factions)) {
    if (!f.alive) { delete all[f.id]; delete K[f.id]; continue; }
    K[f.id] = elLord(st, f.id);   // stays with the realm when a new lord takes over
    const E = all[f.id] || {}, own = elKeys(st, f.id), keep = eliteKeep(st, f.id);
    if (own.length) {
      const paid = f.gold >= keep;
      f.gold = Math.max(0, f.gold - keep);
      for (const k of own) {
        const e = E[k];
        e.at = elAt(st, f.id, k); delete e.c;
        if (paid) { e.s = Math.min(100, e.s + ELC.heal); continue; }
        e.s -= ELC.hungry;
        if (e.s <= 0) { delete E[k]; say(f.id, `${ELITE[k].n} tan rã vì không được cấp quân phí`); }
      }
      if (!paid) say(f.id, `Thiếu ${vi(keep)} lượng quân phí: các đội tinh nhuệ hao quân`);
    }
    if (f.id === st.player && !st.auto?.on && !opts.autoPlayer) continue;
    const cs = factionCities(st, f.id), front = cs.filter(c => D.adj[c.key].some(x => st.cities[x].owner !== f.id)).sort((a, b) => b.troops - a.troops);
    if (!cs.length) continue;
    elKeys(st, f.id).forEach((k, i) => { if (front.length && !front.some(c => c.key === E[k].at)) eliteMove(st, f.id, k, front[(i >> 1) % front.length].key); });
    const room = cs.reduce((a, c) => a + marketIncome(B, D, c), 0) * ELC.aiShare;
    const up = elKeys(st, f.id).filter(k => eliteUpCan(st, f.id, k).ok && f.gold >= ELC.up[E[k].lv] + ELC.aiKeep && eliteKeepIf(st, f.id, k) <= room).sort((a, b) => E[a].lv - E[b].lv)[0];
    if (up) { eliteUp(st, f.id, up); say(f.id, `${ELITE[up].n} lên cấp ${ELV[E[up].lv - 1]}`); continue; }
    if (f.gold < eliteCost(st, f.id) + ELC.aiKeep || eliteKeepIf(st, f.id) > room) continue;
    const k = elOpen(st, f.id).find(k => !E[k]);   // the common guard is last in the table
    if (k) { const key = (front[(elKeys(st, f.id).length >> 1) % front.length] || cs[0]).key; eliteRaise(st, f.id, k, key); say(f.id, `${f.name} chiêu mộ ${ELITE[k].n}`); }
  }
}

