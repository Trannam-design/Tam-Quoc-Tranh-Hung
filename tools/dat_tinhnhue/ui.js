// ---- elite units (Nam 2026-12-30): tab "Đội tinh nhuệ" of the officers page
const EL_SRC = { h: 'Chính sử', n: 'Diễn nghĩa', g: 'Tên theo game' };
const elWords = (st, fid, k, e) => fxWords(e ? eliteFx(st, fid, k, e) : ELITE[k].fx).join(' · ');
const elTag = (st, fid, k) => `${ELITE[k].n} ${ELV[st.elite[fid][k].lv - 1]}`;
// units of ours marching with these officers, for the attack window
const elMine = (st, ids) => ids.map(id => eliteBy(st, id)).filter(Boolean);
function elitePage() {
  const { D, st } = A, me = st.player, f = st.factions[me], E = st.elite?.[me] || {}, own = elKeys(st, me), pay = eliteKeep(st, me);
  const can = factionOfficers(st, me).map(o => ({ id: o.id, k: elKind(st, o.id) })).filter(x => x.k && !E[x.k]).sort((a, b) => (a.k === 'thanve') - (b.k === 'thanve') || stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD'));
  const cost = eliteCost(st, me);
  let h = `<p class="nt-hint">Có đúng tướng mới lập được đội. Lập rồi thì đội thuộc về ta, tướng ấy đi thì giao cho tướng khác dẫn (hiệu quả còn ${ELC.other * 100}%). Đội tự ra trận cùng tướng dẫn. Càng nhiều đội thì lập và nuôi càng đắt.</p>`;
  h += `<div class="sec2"><div class="rib2">Đội của ta <small>${own.length} đội${pay ? ` · quân phí ${fmt(pay)}/tháng` : ''}</small></div>`;
  for (const k of own) {
    const e = E[k], x = ELITE[k], led = elLed(st, me, k), full = led && elOwn(st, me, k, e.c), up = eliteUpCan(st, me, k);
    h += `<div class="elr"><button class="p" data-a="${led ? 'ocard' : 'el-lead'}" data-v="${led ? e.c : k}">${led ? portrait(e.c) : '<i>?</i>'}</button><div class="t"><b data-a="el-info" data-v="${k}">${esc(x.n)}<em>Cấp ${ELV[e.lv - 1]}</em></b>
      <small>${led ? `${esc(D.officers[e.c].n)} dẫn${full ? '' : ` · hiệu quả ${ELC.other * 100}%`} · ${esc(D.cities[st.officers[e.c].city].name.vi)}` : '<span class="warn">Chưa có tướng dẫn, không ra trận được</span>'}${led && e.r > st.turn ? ' · tháng sau mới ra trận' : ''}</small>
      ${led ? `<small class="fx">${esc(elWords(st, me, k, { ...e, r: 0 }))}</small>` : ''}
      <span class="elb"><i style="width:${e.s}%"></i><u>${fmt(Math.round(x.m * e.s / 100))}/${fmt(x.m)} quân</u></span>
      <div class="bt"><button class="mini" data-a="el-lead" data-v="${k}">${led ? 'Đổi tướng' : 'Giao tướng'}</button>${e.lv < 3 ? `<button class="mini red" data-a="el-up" data-v="${k}" ${up.ok ? '' : 'disabled'}>${e.w < ELC.need[e.lv] ? `Lên cấp ${ELV[e.lv]}: ${e.w}/${ELC.need[e.lv]} trận` : `Lên cấp ${ELV[e.lv]} · ${fmt(ELC.up[e.lv])}`}</button>` : '<span class="mx2">Cấp cao nhất</span>'}</div></div></div>`;
  }
  if (!own.length) h += '<p class="nt-hint">Chưa có đội nào.</p>';
  h += `</div><div class="sec2"><div class="rib2">Có thể chiêu mộ <small>${fmt(cost)} lượng · nuôi ${fmt(eliteKeepIf(st, me) - pay)}/tháng</small></div>`;
  const seen = new Set();
  for (const { id, k } of can) {
    if (seen.has(k)) continue; seen.add(k);
    const x = ELITE[k], r = eliteCan(st, id);
    h += `<div class="elr"><button class="p" data-a="ocard" data-v="${id}">${portrait(id)}</button><div class="t"><b data-a="el-info" data-v="${k}">${esc(x.n)}</b><small>${esc(D.officers[id].n)} lập · ${fmt(x.m)} quân</small><small class="fx">${esc(elWords(st, me, k))}</small></div><button class="mini red go" data-a="el-ask" data-v="${id}" ${r.ok ? '' : 'disabled'}>Chiêu mộ</button></div>`;
  }
  if (!can.length) h += '<p class="nt-hint">Không còn tướng nào lập được đội mới.</p>';
  h += `</div><div class="sec2"><div class="rib2">Muốn có phải thu phục tướng</div>`;
  for (const [k, x] of Object.entries(ELITE)) {
    if (E[k] || seen.has(k) || x.lord) continue;
    const L = x.o.map(id => st.officers[id]).filter(o => o && o.st !== 'dead' && o.st !== 'future');
    if (!L.length) continue;
    h += `<button class="elf" data-a="el-info" data-v="${k}"><b>${esc(x.n)}</b><small>${L.map(o => `${esc(D.officers[o.id].n)} (${o.st === 'captive' ? 'tù binh' : o.fac && st.factions[o.fac] ? esc(st.factions[o.fac].name) : 'tại dã'})`).join(', ')}</small></button>`;
  }
  return h + '</div>';
}
function eliteInfo(k) {
  const { D, st } = A, x = ELITE[k], names = x.lord ? 'Chúa công của mỗi thế lực' : x.o.filter(id => D.officers[id]).map(id => esc(D.officers[id].n)).join(', ');
  modal(`<div class="ribbon"><b>${esc(x.n)}</b><span>${EL_SRC[x.src]}</span></div><p class="tls">${esc(x.d)}</p><div class="kvs">${row('', 'Tướng lập đội', names)}${row('', 'Quân số', fmt(x.m))}</div>
    <div class="sec">Hiệu quả khi đủ quân</div>${ELV.map((l, i) => `<p class="elv"><b>Cấp ${l}</b>${esc(fxWords(Object.fromEntries(Object.entries(x.fx).map(([a, v]) => [a, Math.round(v * ELC.mul[i])]))).join(' · '))}<small>nuôi ${fmt(eliteKeep1(i + 1, 1))}/tháng trở lên${i ? ` · cần ${ELC.need[i]} trận và ${fmt(ELC.up[i])} lượng` : ''}</small></p>`).join('')}
    <div class="actions">${st.elite?.[st.player]?.[k] ? `<button class="parch-btn" data-a="el-drop" data-v="${k}">Giải tán</button>` : ''}<button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function eliteAsk(id) {
  const { D, st } = A, r = eliteCan(st, id);
  if (!r.ok) return toast(r.reason);
  const x = ELITE[r.k], me = st.player;
  modal(`<div class="ribbon"><b>Chiêu mộ ${esc(x.n)}</b></div><p class="tls">${esc(D.officers[id].n)} lập đội ${fmt(x.m)} quân. ${esc(elWords(st, me, r.k))}.</p><div class="kvs">${row('', 'Chi phí', `${fmt(r.cost)} lượng`)}${row('', 'Quân phí cả thảy', `${fmt(eliteKeep(st, me))} → ${fmt(eliteKeepIf(st, me))}/tháng`)}${row('', 'Ngân lượng hiện có', fmt(st.factions[me].gold))}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Để sau</button><button class="endturn" data-a="el-raise" data-v="${id}">Chiêu mộ</button></div>`);
}
function eliteLeadPick(k) {
  const { D, st } = A, me = st.player, e = st.elite?.[me]?.[k];
  if (!e) return;
  const L = factionOfficers(st, me).filter(o => o.id !== e.c && !eliteBy(st, o.id)).sort((a, b) => elOwn(st, me, k, b.id) - elOwn(st, me, k, a.id) || stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD'));
  modal(`<div class="ribbon"><b>Giao ${esc(ELITE[k].n)}</b><span>tháng sau ra trận</span></div>${azBar('ellead', 'Thống', L.length, () => eliteLeadPick(k))}<div class="opts">${azSort('ellead', L).map(o => `<button class="opt pick" data-a="el-lead-go" data-v="${o.id}" data-k="${k}">${portrait(o.id)}<div><b>${esc(D.officers[o.id].n)}</b><span><i class="hl">Thống ${stat(D, o.id, 'CMD')}</i> <i>Võ ${stat(D, o.id, 'STR')}</i> <i>${esc(D.cities[o.city].name.vi)}</i></span></div><strong class="gain">${elOwn(st, me, k, o.id) ? '100%' : `${ELC.other * 100}%`}</strong></button>`).join('') || '<p class="muted">Không còn tướng nào rảnh đội.</p>'}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function eliteDone(msg) { closeModal(); if (A.sheet) A.sheet.keepScroll = true; saveGame(A.st, 'auto'); draw(); toast(msg, 3200); }

