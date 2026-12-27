// v1.81 (Nam): every kind of weapon, armour, mount and treasure has its own stats and its own effect. By tier (Trung, Thượng,
// Thần thoại). s = stats [Thống, Võ, Trí, Chính, Mị] by index; f = effects, the same keys as the officer skills (skFx, skTop).
const ITEM_KIND = {
  kiem: { n: 'Kiếm', s: { 1: [2, 3, 5], 0: [2, 3, 5] }, f: { mor: [2, 3, 5] } },
  songbinh: { n: 'Song kiếm, song đao', s: { 1: [3, 4, 7], 4: [1, 2, 3] }, f: { duelG: [4, 6, 9] } },
  daidao: { n: 'Đại đao', s: { 1: [3, 5, 8] }, f: { duel: [4, 7, 10] } },
  dao: { n: 'Đao', s: { 1: [2, 4, 6], 0: [1, 2, 3] }, f: { save: [3, 5, 8] } },
  thuong: { n: 'Trường thương', s: { 1: [3, 5, 8] }, f: { atkp: [2, 3, 5] } },
  mau: { n: 'Mâu', s: { 1: [3, 5, 8] }, f: { awe: [2, 4, 6] } },
  kich: { n: 'Kích', s: { 1: [3, 5, 8] }, f: { duel: [2, 4, 6], duelG: [2, 3, 5] } },
  phu: { n: 'Phủ, chùy, tiên', s: { 1: [3, 5, 8] }, f: { siege: [6, 10, 15] } },
  cung: { n: 'Cung, nỏ', s: { 1: [2, 4, 6], 2: [1, 2, 3] }, f: { hold: [2, 4, 6] } },
  amkhi: { n: 'Ám khí', s: { 1: [2, 4, 6], 2: [1, 2, 3] }, f: { maim: [20, 30, 45] } },
  cau: { n: 'Câu', s: { 1: [3, 5, 8] }, f: { catch: [15, 25, 40] } },
  quat: { n: 'Quạt', s: { 2: [3, 5, 8], 1: [1, 2, 3] }, f: { wit: [4, 7, 10] } },
  trong: { n: 'Trọng giáp', s: { 0: [3, 5, 8] }, f: { duelG: [4, 6, 9] } },
  nhe: { n: 'Khinh giáp', s: { 0: [2, 4, 6], 1: [1, 2, 3] }, f: { save: [3, 5, 8] } },
  thanh: { n: 'Giáp thủ thành', s: { 0: [3, 5, 8] }, f: { dmor: [3, 5, 8] } },
  hotam: { n: 'Giáp hộ thân', s: { 0: [3, 5, 8] }, f: { esc: [10, 20, 30] } },
  bao: { n: 'Chiến bào', s: { 0: [2, 3, 5], 4: [2, 3, 5] }, f: { awe: [2, 3, 5] } },
  ma: { n: 'Chiến mã', s: { 1: [3, 5, 8] }, f: { esc: [20, 35, 50] } },
  voi: { n: 'Voi chiến', s: { 1: [3, 5, 8] }, f: { awe: [3, 5, 8], esc: [10, 15, 20] } },
  nguu: { n: 'Ngưu', s: { 1: [2, 4, 6], 0: [1, 2, 3] }, f: { sup: [20, 30, 40] } },
  xe: { n: 'Xe', s: { 0: [2, 3, 5], 2: [2, 3, 5] }, f: { witGuard: [15, 25, 35] } },
  binhthu: { n: 'Binh thư', s: { 2: [3, 5, 8] }, f: { ke: [3, 5, 8] } },
  matthu: { n: 'Mật thư', s: { 2: [3, 5, 8] }, f: { wit: [4, 7, 10] } },
  bando: { n: 'Bản đồ', s: { 2: [2, 4, 6], 0: [1, 2, 3] }, f: { see: [5, 8, 12] } },
  nhakhi: { n: 'Nhã khí', s: { 2: [2, 4, 6], 4: [1, 2, 3] }, f: { witHit: [10, 15, 20] } },
  sutiet: { n: 'Sứ tiết', s: { 4: [3, 5, 8] }, f: { dip: [4, 8, 12] } },
  an: { n: 'Ấn tín', s: { 3: [2, 3, 5], 4: [2, 3, 5] }, f: { gov: [3, 5, 8] } },
  lenh: { n: 'Quân lệnh', s: { 0: [2, 4, 6], 4: [1, 2, 3] }, f: { mor: [2, 4, 6] } },
  ngoc: { n: 'Ngọc bội', s: { 4: [3, 5, 8] }, f: { loyM: [1, 1, 2] } },
  dinh: { n: 'Đỉnh', s: { 0: [3, 5, 8] }, f: { wall: [8, 14, 20] } },
};
// what an effect does, in words (v = the number)
const ITEM_FXT = {
  duel: v => `Đấu tướng: sức +${v}%`, duelG: v => `Đấu tướng: đối thủ −${v}% sức`, maim: v => `Thắng đấu tướng: dễ làm địch bị thương hơn +${v}%`,
  atkp: v => `Khi tấn công: sức mạnh +${v}%`, hold: v => `Khi giữ thành: sức thủ +${v}%`, siege: v => `Khi tấn công: bỏ qua ${v}% tường thành`,
  wall: v => `Khi giữ thành: tường vững thêm ${v}%`, mor: v => `Sĩ khí quân ta +${v}`, dmor: v => `Khi giữ thành: sĩ khí +${v}`, awe: v => `Sĩ khí địch −${v}`,
  save: v => `Khi tấn công: tổn thất ít hơn ${v}%`, sup: v => `Lương hành quân ăn thêm giảm ${v}%`, catch: v => `Thắng trận: dễ bắt tướng địch hơn ${v}%`,
  guard: v => `Tướng ta cùng thành khó bị bắt (−${v}%)`, esc: v => `Bại trận: ${v}% không bị bắt`, wit: v => `Đấu trí: sức +${v}%`,
  witGuard: v => `Thua đấu trí: thiệt hại ít hơn ${v}%`, witHit: v => `Thắng đấu trí: gây thêm ${v}% thiệt hại`, ke: v => `Mọi kế sách +${v}% cơ hội`,
  ke_fire: v => `Kế hỏa công +${v}% cơ hội`,
  see: v => `Kế của địch −${v}% cơ hội`, dip: v => `Đi sứ: tính như Mị +${v}`, gov: v => `Làm thái thú: thu chợ và thu hoạch +${v}%`,
  loyM: v => `Mỗi tháng +${v} trung thành`, grow: v => `Chỉ số tăng nhanh hơn ${v}%`,
};
// Thiên Địa Nhân: counted on the officer who wears them. at[n] = bonus with n pieces (not added to the smaller steps)
const ITEM_SETS = {
  'Bộ Thiên': { n: 'Thiên thời', w: 'mưu lược', at: { 2: { s: [2, 0, 4, 0, 0], f: { wit: 5 } }, 3: { s: [4, 0, 6, 0, 0], f: { wit: 8, ke: 5 } }, 4: { s: [6, 4, 10, 0, 0], f: { wit: 12, ke: 10, witHit: 20 } } } },
  'Bộ Địa': { n: 'Địa lợi', w: 'chinh chiến, giữ thành', at: { 2: { s: [4, 2, 0, 0, 0], f: { hold: 3 } }, 3: { s: [6, 4, 0, 0, 0], f: { hold: 5, duelG: 4 } }, 4: { s: [10, 6, 0, 0, 0], f: { hold: 8, duelG: 6, dmor: 6 } } } },
  'Bộ Nhân': { n: 'Nhân hòa', w: 'đức trị, thu phục lòng người', at: { 2: { s: [0, 0, 0, 2, 4], f: { mor: 3 } }, 3: { s: [0, 0, 0, 4, 6], f: { mor: 5, gov: 5 } }, 4: { s: [4, 0, 0, 6, 10], f: { mor: 8, gov: 10, loyM: 2 } } } },
};
// one piece or more of each of the three sets on the same officer
const ITEM_TRIO = { n: 'Tam tài hợp nhất', s: [3, 3, 3, 3, 3], f: {} };
const fxWords = f => Object.entries(f).map(([k, v]) => ITEM_FXT[k](v));
const stWords = s => s.map((v, i) => (v ? `+${v} ${['Thống', 'Võ', 'Trí', 'Chính', 'Mị'][i]}` : '')).filter(Boolean).join(', ');
const setWords = b => [stWords(b.s), ...fxWords(b.f)].join(' · ');
// stats and effects of one worn item
function itemStats(x) { const a = [0, 0, 0, 0, 0], K = ITEM_KIND[x.kd]; if (K) for (const i in K.s) a[i] += K.s[i][x.t - 1]; return a; }
function itemFxs(x) { const f = {}, K = ITEM_KIND[x.kd]; if (K) for (const k in K.f) f[k] = K.f[k][x.t - 1]; for (const k in x.fx || {}) f[k] = (f[k] || 0) + x.fx[k]; return f; }
const itemMain = x => { const a = itemStats(x); return a.indexOf(Math.max(...a)); };
