// ---- v1.45 (Nam): biographies and family ties on the officer cards
const REL_VI = { father: 'Cha', mother: 'Mẹ', child: 'Con', sibling: 'Anh chị em', sworn: 'Kết nghĩa', kin: 'Họ hàng' };
// groups of [id, dn]; marriages come from the running game, or from history on the title screen
function relGroups(id) {
  const { D, st } = A, G = {}, d = D.officers[id], put = (k, x, dn) => { if (!D.officers[x] || x === id) return; const g = G[k] || (G[k] = new Map()); if (!g.has(x)) g.set(x, !!dn); };
  const rows = st?.mar ? Object.entries(st.mar).map(([w, h]) => [h, w, 0, 0, (D.marriages.find(m => m[0] === h && m[1] === w) || [])[4]]) : D.marriages || [];
  for (const [h, w, , , dn] of rows) { if (h === id) put(d.f ? 'Chồng' : 'Vợ', w, dn); if (w === id) put('Chồng', h, dn); }
  for (const [t, x, dn] of d.r || []) put(t === 'sworn_brother' ? REL_VI.sworn : REL_VI[t] || REL_VI.kin, x, dn);
  for (const o of Object.values(D.officers)) for (const [t, x, dn] of o.r || []) {
    if (x !== id || Object.values(G).some(m => m.has(o.id))) continue;
    put(t === 'father' || t === 'mother' ? 'Con' : t === 'child' ? (o.f ? 'Mẹ' : 'Cha') : t === 'sibling' ? REL_VI.sibling : t === 'sworn_brother' ? REL_VI.sworn : REL_VI.kin, o.id, dn);
  }
  for (const [a, b] of st?.swo || []) { if (a === id) put(REL_VI.sworn, b); if (b === id) put(REL_VI.sworn, a); }
  return ['Cha', 'Mẹ', 'Chồng', 'Vợ', 'Con', 'Anh chị em', 'Kết nghĩa', 'Họ hàng'].filter(k => G[k]).map(k => [k, [...G[k]]]);
}
function relHtml(id, act) {
  const D = A.D, G = relGroups(id);
  if (!G.length) return '';
  return `<div class="ro-rel">${G.map(([k, L]) => `<div><span class="k">${k}</span><p>${L.map(([x, dn]) => `<span class="rb"><button data-a="${act}" data-v="${x}">${esc(D.officers[x].n)}</button>${dn ? '<i>(diễn nghĩa)</i>' : ''}</span>`).join(' ')}</p></div>`).join('')}</div>`;
}
function traitHtml(id) { const L = traitsOf(A.D, id); return L.length ? `<p class="ro-tr">${L.map(t => `<b>❀ ${FTRAIT[t][0]}</b> ${FTRAIT[t][1]}`).join('<br>')}</p>` : ''; }
function bioHtml(id) { const d = A.D.officers[id]; return d.bio ? `<h4 class="ro-h">Tiểu sử</h4><p class="ro-bio">${esc(d.bio)}</p>` : ''; }

// ---- v1.45 (Nam): Hậu cung, Ban hôn, Kết nghĩa
const wedRow = (id, sub, right, act = 'ocard') => `<div class="or2 wd"><button class="p" data-a="ocard" data-v="${id}">${portrait(id)}</button><span class="t"><span class="n"><span class="nm">${esc(A.D.officers[id].n)}</span></span><small>${sub}</small></span><span class="rt">${right}</span></div>`;
const wedSt = id => { const st = A.st, h = husbandOf(st, id); return h ? (h === st.factions[st.player].ruler ? 'Phu nhân của quân chủ' : `Vợ ${esc(A.D.officers[h].n)}`) : st.mar?.[id] ? (!st.officers[st.mar[id]] && (A.D.officers[st.mar[id]].d ?? 0) >= st.year ? `Vợ ${esc(A.D.officers[st.mar[id]].n)}` : 'Góa phụ') : 'Độc thân'; };
const wedTr = id => traitsOf(A.D, id).map(t => FTRAIT[t][0]).join(', ');
function haremBless() {
  const { D, st } = A, H = harem(D, st, st.player), L = [];
  if (H.E.atk > 0) L.push('Quân sĩ hăng hái'); if (H.E.loy > 0 || H.E.persuade > 3) L.push('Nhân tâm quy phục'); if (H.E.market > 0) L.push('Chợ búa phồn thịnh');
  if (H.E.harvest > 0) L.push('Mùa màng thuận lợi'); if (H.tre > 0) L.push('Dễ gặp bảo vật'); if (H.esc > 0) L.push('Gặp nạn hay thoát'); if (H.s.some(x => x > 0)) L.push('Quân chủ thêm tài đức');
  return L;
}
function haremPage(tab) {
  const { D, st } = A, f = st.factions[st.player], R = f.ruler, mine = factionOfficers(st, st.player);
  const by = (a, b) => miOf(D, b.id) - miOf(D, a.id), women = mine.filter(o => isFem(D, o.id)).sort(by);
  const wait = st.wedT === st.turn ? '<p class="nt-hint">Tháng này đã có hôn lễ, sang tháng mới tổ chức tiếp được.</p>' : '';
  if (tab === 'grant') {
    const men = mine.filter(o => !isFem(D, o.id) && o.id !== R && !wivesOf(st, o.id).length && ageOf(D, st, o.id) >= WED.age).sort((a, b) => (a.loy ?? 0) - (b.loy ?? 0));
    const cp = mine.filter(o => !isFem(D, o.id) && o.id !== R && wivesOf(st, o.id).length);
    return `<p class="nt-hint">Tướng được ban hôn thêm trung thành, nàng Mị càng cao càng cảm kích. Gả người đã có chồng thì hai vợ chồng cũ đều oán.</p>${wait}
      <div class="sec2"><div class="rib2">Tướng chưa có vợ <small>${men.length} người</small></div>${men.map(o => wedRow(o.id, `Trung thành ${Math.round(o.loy ?? 0)} · ${esc(D.cities[o.city].name.vi)}`, `<button class="mini red" data-a="wed-pick" data-v="${o.id}">Ban hôn</button>`)).join('') || '<p class="nt-hint">Mọi tướng đều đã có gia thất.</p>'}</div>
      ${cp.length ? `<div class="sec2"><div class="rib2">Đã thành gia thất <small>${cp.length} đôi</small></div>${cp.map(o => wedRow(o.id, `Vợ: ${wivesOf(st, o.id).map(w => esc(D.officers[w].n)).join(', ')}`, `<small class="ocity">TT ${Math.round(o.loy ?? 0)}</small>`)).join('')}</div>` : ''}`;
  }
  if (tab === 'oath') {
    const sw = mine.filter(o => o.id !== R && kinOf(D, R, o.id) === 'sworn'), n = (st.swo || []).filter(x => x.includes(R)).length;
    const L = mine.filter(o => o.id !== R && !kinOf(D, R, o.id) && husbandOf(st, o.id) !== R).sort((a, b) => (b.loy ?? 0) - (a.loy ?? 0));
    const ok = L.filter(o => oathCheck(D, st, o.id).ok);
    return `<p class="nt-hint">Kết nghĩa với tướng có trung thành từ ${WED.oathLoy}: người ấy một lòng theo ta, cùng xuất chinh thì đánh hăng hơn. Còn kết nghĩa được ${Math.max(0, WED.oathMax - n)} người, mỗi lần ${fmt(WED.oath)} lượng.</p>
      ${sw.length ? `<div class="sec2"><div class="rib2">Huynh đệ kết nghĩa</div>${sw.map(o => wedRow(o.id, `Trung thành ${Math.round(o.loy ?? 0)} · ${esc(D.cities[o.city].name.vi)}`, '')).join('')}</div>` : ''}
      <div class="sec2"><div class="rib2">Có thể kết nghĩa <small>${ok.length} người</small></div>${ok.map(o => wedRow(o.id, `Trung thành ${Math.round(o.loy)} · ${esc(D.cities[o.city].name.vi)}`, `<button class="mini red" data-a="oath-ask" data-v="${o.id}">Kết nghĩa</button>`)).join('') || `<p class="nt-hint">${n >= WED.oathMax ? 'Đã kết nghĩa đủ người.' : `Chưa có tướng nào trung thành từ ${WED.oathLoy}.${L[0] ? ` Cao nhất: ${esc(D.officers[L[0].id].n)} (${Math.round(L[0].loy ?? 0)}).` : ''}`}</p>`}</div>`;
  }
  if (isFem(D, R)) return '<p class="nt-hint">Quân chủ là nữ nên không lập hậu cung. Vẫn có thể ban hôn và kết nghĩa.</p>';
  const W = wivesOf(st, R).sort((a, b) => miOf(D, b) - miOf(D, a)), B = haremBless(), can = women.filter(o => wedCheck(D, st, R, o.id).ok);
  return `<div class="hr-top">${portrait(R)}<div><b>${esc(D.officers[R].n)}</b><small>${W.length} phu nhân</small>${B.length ? `<p>${B.map(x => `<i>${x}</i>`).join('')}</p>` : '<small>Cưới phu nhân để hậu cung giúp sức cho quân chủ và cả thế lực.</small>'}</div></div>${wait}
    ${W.length ? `<div class="sec2"><div class="rib2">Hậu cung</div>${W.map(w => { const o = st.officers[w], here = o.fac === st.player && o.st === 'active'; return wedRow(w, `Mị ${miOf(D, w)} · ${wedTr(w)}`, here ? `<small class="ocity">${esc(D.cities[o.city].name.vi)}</small>` : '<span class="tag2 busy">Xa cách</span>'); }).join('')}</div>` : ''}
    <div class="sec2"><div class="rib2">Có thể cưới <small>${can.length} người · ${fmt(WED.ruler)} lượng</small></div>${can.map(o => wedRow(o.id, `Mị ${miOf(D, o.id)} · ${wedSt(o.id)}<br>${wedTr(o.id)}`, `<button class="mini red" data-a="wed-ask" data-v="${R}" data-w="${o.id}">Cưới</button>`)).join('') || '<p class="nt-hint">Trong triều chưa có nữ nhân phù hợp. Hãy chiêu mộ nữ tướng tại dã, hoặc thuyết phục nữ tù binh.</p>'}</div>`;
}
const wedReady = cost => { const st = A.st; if (st.wedT === st.turn) { toast('Tháng này đã có hôn lễ'); return false; } if (st.factions[st.player].gold < cost) { toast(`Không đủ ngân lượng (cần ${fmt(cost)})`); return false; } return true; };
function openWedPick(h) {
  const { D, st } = A, L = factionOfficers(st, st.player).filter(o => isFem(D, o.id)).map(o => ({ o, c: wedCheck(D, st, h, o.id) })).filter(x => x.c.ok)
    .sort((a, b) => fatedPair(D, h, b.o.id) - fatedPair(D, h, a.o.id) || !!husbandOf(st, a.o.id) - !!husbandOf(st, b.o.id) || miOf(D, b.o.id) - miOf(D, a.o.id));
  modal(`<div class="ribbon"><b>Ban hôn cho ${esc(D.officers[h].n)}</b><span>${fmt(WED.grant)} lượng</span></div><div class="wd-l">${L.map(({ o }) => wedRow(o.id, `Mị ${miOf(D, o.id)} · ${wedSt(o.id)}${fatedPair(D, h, o.id) ? ' · <b class="fate">Hữu duyên</b>' : ''}`, `<button class="mini red" data-a="wed-ask" data-v="${h}" data-w="${o.id}">Chọn</button>`)).join('') || '<p class="nt-hint">Trong triều không có nữ nhân nào ban hôn được.</p>'}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function openWedAsk(h, w) {
  const { D, st } = A, c = wedCheck(D, st, h, w), n = id => esc(D.officers[id].n);
  if (!c.ok) return toast(c.reason);
  const p = wedPlan(D, st, h, w), cost = p.ruler ? WED.ruler : WED.grant, L = [];
  if (p.ruler) L.push(`${n(w)} trung thành tuyệt đối với quân chủ`, ...traitsOf(D, w).map(t => `${FTRAIT[t][0]}: ${FTRAIT[t][1].toLowerCase()}`));
  else L.push(`${n(h)}: trung thành +${p.groom}`, `${n(w)}: trung thành ${p.bride > 0 ? '+' : '−'}${Math.abs(p.bride)}`);
  if (p.fate && !p.ruler) L.push('Hai người vốn hữu duyên trong sử sách');
  if (p.exLoss) L.push(`<em>${n(p.ex)} mất vợ: trung thành −${p.exLoss}, còn oán lâu dài</em>`);
  if (p.exAtt) L.push(`<em>${esc(st.factions[st.officers[p.ex].fac].name)} nổi giận vì ${n(p.ex)} mất vợ: giao hảo −${p.exAtt}</em>`);
  modal(`<div class="ribbon"><b>${p.ruler ? 'Lập phu nhân' : 'Ban hôn'}</b><span>${fmt(cost)} lượng</span></div>
    <div class="wd-p"><div>${portrait(h)}<b>${n(h)}</b></div><i>❀</i><div>${portrait(w)}<b>${n(w)}</b><small>Mị ${miOf(D, w)} · ${wedSt(w)}</small></div></div>
    <ul class="wd-e">${L.map(x => `<li>${x}</li>`).join('')}</ul>
    <div class="actions"><button class="parch-btn" data-a="close">Thôi</button><button class="endturn" data-a="wed-go" data-v="${h}" data-w="${w}">Cử hành hôn lễ</button></div>`);
}
function wedGo(h, w) {
  const { D, st } = A, f = st.factions[st.player], c = wedCheck(D, st, h, w), cost = f.ruler === h ? WED.ruler : WED.grant;
  if (!c.ok) return toast(c.reason);
  if (!wedReady(cost)) return;
  f.gold -= cost;
  const p = doWed(D, st, h, w), H = D.officers[h].n, W = D.officers[w].n, x = p.ex && D.officers[p.ex].n;
  const t = (p.ruler ? `${H} cưới ${W} làm phu nhân` : `Ban hôn ${W} cho ${H}, trung thành ${H} +${p.groom}`) + (p.exLoss ? `; ${x} oán giận, trung thành −${p.exLoss}` : p.exAtt ? `; ${x} oán giận` : '');
  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: t });
  closeModal(); if (A.sheet) A.sheet.keepScroll = true; draw(); saveGame(st, 'auto'); toast(t, 3500);
}
function oathGo(id, sure) {
  const { D, st } = A, f = st.factions[st.player], c = oathCheck(D, st, id), n = esc(D.officers[id].n), R = f.ruler;
  if (!c.ok) return toast(c.reason);
  if (f.gold < WED.oath) return toast(`Không đủ ngân lượng (cần ${fmt(WED.oath)})`);
  if (!sure) return modal(`<div class="ribbon"><b>Kết nghĩa</b><span>${fmt(WED.oath)} lượng</span></div><div class="wd-p"><div>${portrait(R)}<b>${esc(D.officers[R].n)}</b></div><i>✦</i><div>${portrait(id)}<b>${n}</b></div></div>
    <ul class="wd-e"><li>${n} một lòng theo quân chủ, trung thành 100</li><li>Cùng quân chủ ra trận thì đánh hăng hơn</li></ul><div class="actions"><button class="parch-btn" data-a="close">Thôi</button><button class="endturn" data-a="oath-go" data-v="${id}">Uống rượu thề</button></div>`);
  f.gold -= WED.oath; doOath(D, st, id);
  const t = `${D.officers[R].n} kết nghĩa với ${D.officers[id].n}`;
  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: t });
  closeModal(); if (A.sheet) A.sheet.keepScroll = true; draw(); saveGame(st, 'auto'); toast(t, 3000);
}
