// ---- elite units (Nam 2026-12-30): part of the army, opened from the Quân sự tab of a city
const EL_SRC = { h: 'Chính sử', n: 'Diễn nghĩa', g: 'Tên theo game' };
const elWords = (st, k, e) => fxWords(e ? eliteFx(st, k, e) : ELITE[k].fx).join(' · ');
const elTag = (st, fid, k) => `${ELITE[k].n} ${ELV[st.elite[fid][k].lv - 1]}`;
const elWhen = (st, e) => (e.r > st.turn ? 'tháng sau mới sẵn sàng' : e.f === st.turn ? 'đã xuất trận tháng này' : 'sẵn sàng');
const elCity = key => esc(A.D.cities[key]?.name.vi || '');
// Quân sự tab: the units standing in this city
function eliteBox(key) {
  const { st } = A, me = st.player, L = elHere(st, key);
  return ntSec('Tinh nhuệ', `<div class="elbox"><div class="t">${L.map(k => { const e = st.elite[me][k]; return `<span><b>${esc(elTag(st, me, k))}</b> <small>${fmt(Math.round(ELITE[k].m * e.s / 100))} quân · ${elWhen(st, e)}</small></span>`; }).join('') || `<small>Chưa có đội nào đóng ở đây.<br>${elKeys(st, me).length ? 'Có thể chuyển đội từ thành khác tới.' : 'Đội tinh nhuệ giúp đạo quân đánh và giữ thành tốt hơn.'}</small>`}</div><button class="nt-btn red lq" data-a="el-page" data-v="${key}"><b>Tinh nhuệ</b></button></div>`);
}
function elitePage(key) {
  const { D, st } = A, me = st.player, E = st.elite?.[me] || {}, own = elKeys(st, me), pay = eliteKeep(st, me), cost = eliteCost(st, me);
  if (st.cities[key]?.owner !== me) key = st.factions[me].capital;
  const cs = factionCities(st, me).length;
  let h = `<p class="nt-hint">Đội đóng ở thành nào thì tự ra trận cùng đạo quân thành đó, tướng nào cầm quân cũng được. Mỗi tháng đi đánh một trận. Càng nhiều đội thì lập và nuôi càng đắt.</p>`;
  h += `<div class="sec2"><div class="rib2">Đội của ta <small>${own.length} đội${pay ? ` · quân phí ${fmt(pay)}/tháng` : ''}</small></div>`;
  for (const k of own) {
    const e = E[k], x = ELITE[k], up = eliteUpCan(st, me, k);
    h += `<div class="elr"><div class="t"><b data-a="el-info" data-v="${k}">${esc(x.n)}<em>Cấp ${ELV[e.lv - 1]}</em></b>
      <small>Đóng ở ${elCity(elAt(st, me, k))} · ${elWhen(st, e)}</small><small class="fx">${esc(elWords(st, k, { ...e, r: 0 }))}</small>
      <span class="elb"><i style="width:${e.s}%"></i><u>${fmt(Math.round(x.m * e.s / 100))}/${fmt(x.m)} quân</u></span>
      <div class="bt"><button class="mini" data-a="el-move" data-v="${k}" ${cs > 1 ? '' : 'disabled'}>Chuyển thành</button>${e.lv < 3 ? `<button class="mini red" data-a="el-up" data-v="${k}" ${up.ok ? '' : 'disabled'}>${e.w < ELC.need[e.lv] ? `Lên cấp ${ELV[e.lv]}: ${e.w}/${ELC.need[e.lv]} trận` : `Lên cấp ${ELV[e.lv]} · ${fmt(ELC.up[e.lv])}`}</button>` : '<span class="mx2">Cấp cao nhất</span>'}</div></div></div>`;
  }
  if (!own.length) h += '<p class="nt-hint">Chưa có đội nào.</p>';
  const open = elOpen(st, me), can = open.filter(k => !E[k]);
  h += `</div><div class="sec2"><div class="rib2">Lập đội ở ${elCity(key)} <small>${fmt(cost)} lượng · nuôi ${fmt(eliteKeepIf(st, me) - pay)}/tháng</small></div>`;
  for (const k of can) h += `<div class="elr"><div class="t"><b data-a="el-info" data-v="${k}">${esc(ELITE[k].n)}</b><small>${fmt(ELITE[k].m)} quân</small><small class="fx">${esc(elWords(st, k))}</small></div><button class="mini red go" data-a="el-ask" data-v="${k}" data-k="${key}" ${eliteCan(st, me, k).ok ? '' : 'disabled'}>Chiêu mộ</button></div>`;
  if (!can.length) h += '<p class="nt-hint">Đã lập đủ các binh chủng đang có.</p>';
  h += `</div><div class="sec2"><div class="rib2">Mở thêm khi chinh phục</div>`;
  const alive = Object.values(st.factions).filter(f => f.alive && f.id !== me), lords = Object.fromEntries(alive.map(f => [f.id, elLord(st, f.id)])), mine = elLord(st, me);
  const how = new Map(), put = (t, k) => how.set(t, [...(how.get(t) || []), k]);
  for (const [k, x] of Object.entries(ELITE)) {
    if (E[k] || open.includes(k)) continue;
    if (mine.includes(k)) { put(`Của ta từ năm ${x.y}`, k); continue; }
    const c = x.c && st.cities[x.c], fs = alive.filter(f => lords[f.id].includes(k)).map(f => esc(f.name)).join(' hoặc ');
    const w = [c ? `chiếm ${elCity(x.c)}${c.owner ? ` của ${esc(st.factions[c.owner].name)}` : ''}` : '', fs ? `diệt ${fs}` : ''].filter(Boolean).join(', hoặc ');
    if (w) put(w[0].toUpperCase() + w.slice(1), k);
  }
  for (const [t, L] of how) h += `<div class="elf"><small>${t}</small><div>${L.map(k => `<button data-a="el-info" data-v="${k}">${esc(ELITE[k].n)}${!mine.includes(k) && ELITE[k].y > st.year ? ` (từ ${ELITE[k].y})` : ''}</button>`).join('')}</div></div>`;
  return h + '</div>';
}
function eliteInfo(k) {
  const { st } = A, x = ELITE[k];
  modal(`<div class="ribbon"><b>${esc(x.n)}</b><span>${EL_SRC[x.src]}</span></div><p class="tls">${esc(x.d)}</p><div class="kvs">${row('', 'Quân số', fmt(x.m))}</div>
    <div class="sec">Hiệu quả khi đủ quân</div>${ELV.map((l, i) => `<p class="elv"><b>Cấp ${l}</b>${esc(fxWords(Object.fromEntries(Object.entries(x.fx).map(([a, v]) => [a, Math.round(v * ELC.mul[i])]))).join(' · '))}<small>nuôi ${fmt(eliteKeep1(i + 1, 1))}/tháng trở lên${i ? ` · cần ${ELC.need[i]} trận và ${fmt(ELC.up[i])} lượng` : ''}</small></p>`).join('')}
    <div class="actions">${st.elite?.[st.player]?.[k] ? `<button class="parch-btn" data-a="el-drop" data-v="${k}">Giải tán</button>` : ''}<button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function eliteAsk(k, key) {
  const { st } = A, me = st.player, r = eliteCan(st, me, k), x = ELITE[k];
  if (!r.ok) return toast(r.reason);
  modal(`<div class="ribbon"><b>Chiêu mộ ${esc(x.n)}</b><span>${elCity(key)}</span></div><p class="tls">Lập đội ${fmt(x.m)} quân đóng ở ${elCity(key)}, tháng sau sẵn sàng. ${esc(elWords(st, k))}.</p><div class="kvs">${row('', 'Chi phí', `${fmt(r.cost)} lượng`)}${row('', 'Quân phí cả thảy', `${fmt(eliteKeep(st, me))} → ${fmt(eliteKeepIf(st, me))}/tháng`)}${row('', 'Ngân lượng hiện có', fmt(st.factions[me].gold))}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Để sau</button><button class="endturn" data-a="el-raise" data-v="${k}" data-k="${key}">Chiêu mộ</button></div>`);
}
function eliteMovePick(k) {
  const { D, st } = A, me = st.player, at = elAt(st, me, k), edge = c => D.adj[c.key].some(x => st.cities[x].owner !== me);
  const L = factionCities(st, me).filter(c => c.key !== at).sort((a, b) => edge(b) - edge(a) || b.troops - a.troops);
  modal(`<div class="ribbon"><b>Chuyển ${esc(ELITE[k].n)}</b><span>tháng sau tới nơi</span></div><div class="opts">${L.map(c => `<button class="opt pick" data-a="el-move-go" data-v="${c.key}" data-k="${k}"><div><b>${elCity(c.key)}</b><span><i>${fmt(c.troops)} quân</i>${edge(c) ? ' <i class="hl">Tiền tuyến</i>' : ''}</span></div></button>`).join('')}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function eliteDone(msg) { closeModal(); if (A.sheet) A.sheet.keepScroll = true; saveGame(A.st, 'auto'); draw(); toast(msg, 3200); }

