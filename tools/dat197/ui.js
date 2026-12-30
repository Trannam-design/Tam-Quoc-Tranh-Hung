// ---------- v1.97: envoys with gifts, stories with a choice ----------
const girlCard = (w, extra = '') => { const D = A.D, u = artUrl(w, 'p'); return `<div class="gfc"><span class="gfi">${u ? `<img src="${u}" alt="${esc(D.officers[w].n)}">` : portrait(w)}</span><b>${esc(D.officers[w].n)}</b><small>${ageOf(D, A.st, w)} tuổi · Mị ${miOf(D, w)}</small>${extra}</div>`; };
const cap1 = t => t[0].toUpperCase() + t.slice(1);
function openPresent(i) {
  const { D, st } = A, x = presentLeft(D, st, st.offers[i]), f = st.factions[x.from], R = f.ruler, me = st.factions[st.player].ruler, s = relStatus(st, st.player, x.from), ratio = factionPower(st, st.player) / Math.max(1, factionPower(st, x.from));
  const T = x.wed ? ENVOY.wedTurns : x.ask ? D.balance.diplomacy[x.ask].turns : 0, wed = x.wed && x.w[0] === st.offers[i].w[0] && x.w.length;
  const L = [`Giao hảo +${Math.round(presentAtt(D, st, x.from, x))} (nay ${Math.round(s.att)}), từ chối ${ENVOY.refuse}`];
  if (x.ask) L.push(`${x.ask === 'ally' ? 'Đồng minh' : 'Đình chiến'} ${T} tháng: hai bên không đánh nhau`);
  if (wed) L.push(`${esc(D.officers[x.w[0]].n)}, người thân của ${esc(D.officers[R].n)}, thành thân với ${esc(D.officers[me].n)}`);
  if (x.w.length > (wed ? 1 : 0)) L.push(`${wed ? 'Những người còn lại' : x.w.length > 1 ? 'Các nàng' : 'Nàng'} về dưới trướng ta, trung thành ${ENVOY.loy}`);
  if (x.foe && st.factions[x.foe]?.alive) L.push(`Họ coi ${esc(st.factions[x.foe].name)} là kẻ thù chung; ${esc(st.factions[x.foe].name)} cũng ghét ta hơn`);
  modal(`<div class="ribbon"><b>${wed ? 'Kết thông gia' : x.ask === 'ally' ? 'Xin kết minh' : 'Sứ giả dâng lễ'}</b><span>${esc(f.name)}</span></div>
    <div class="sc-s">${portrait(R)}<p><b>${esc(D.officers[R].n)}</b>${cap1(PRE_WHY[x.why] || PRE_WHY.friend)}.</p></div>
    ${x.w.length ? `<div class="gfr n${Math.min(3, x.w.length)}">${x.w.map(w => girlCard(w)).join('')}</div>` : ''}
    ${x.it.map(k => `<div class="gft"><span class="itc t${ITEM_BY[k].t}"><img src="${ITEM_IMG[k]}" alt=""></span><p><b>${esc(ITEM_BY[k].n)}</b><small>${esc(itemLine(ITEM_BY[k]))} · ${ITEM_TIER[ITEM_BY[k].t]}</small></p></div>`).join('')}
    ${x.gold ? `<div class="gft">${ntIco('gold')}<p><b>${fmt(x.gold)} lượng</b></p></div>` : ''}
    <ul class="wd-e">${L.map(t => `<li>${t}</li>`).join('')}<li>Ta mạnh gấp ${ratio.toFixed(1).replace('.', ',')} lần họ</li></ul>
    <div class="actions"><button class="parch-btn" data-a="offer" data-v="${i}:0">Từ chối</button><button class="endturn" data-a="offer" data-v="${i}:1">Nhận</button></div>`);
}
function openTale(i) {
  const { D, st } = A, q = st.offers[i], T = TALES[q.tale], N = taleNames(D, q), who = [q.a, q.b].filter(Boolean);
  modal(`<div class="ribbon"><b>${esc(T.t)}</b><span>${esc(N.c)}</span></div>
    ${q.k ? `<div class="gft"><span class="itc t${ITEM_BY[q.k].t}"><img src="${ITEM_IMG[q.k]}" alt=""></span><p><b>${esc(N.k)}</b><small>${esc(itemLine(ITEM_BY[q.k]))}</small></p></div>` : ''}
    ${who.length ? `<div class="tlw">${who.map(o => `<span>${portrait(o)}<b>${esc(D.officers[o].n)}</b></span>`).join('')}</div>` : ''}<p class="tls">${esc(T.say(N))}</p>
    <div class="tlo">${T.opt.map((o, n) => { const no = taleBar(st, q, n); return `<button data-a="tale" data-v="${i}:${n}" ${no ? 'disabled' : ''}><b>${esc(taleW(o[0], N))}</b><small>${esc(no || taleW(o[1], N))}</small></button>`; }).join('')}</div>`);
}
// the player's own gifts
function givePick(v) {
  const { D, st } = A, P = D.balance.diplomacy, env = bestEnvoy(), [fid, kind] = v.split(':'), f = st.factions[fid]; if (!f?.alive) return;
  const it = kind === 'giveItem'; if (A.gv?.v !== v) A.gv = { v, w: [] };
  const g = A.gv, max = womenMax(D, st, st.player, fid), n = giftsLately(D.balance, st, st.player, fid), mul = (P.gift.repeat ?? 1) ** n, att = x => Math.round(presentAtt(D, st, st.player, x) * mul);
  const L = it ? Object.keys(st.items || {}).filter(k => st.items[k] === 'K:' + st.player).sort((a, b) => ITEM_BY[a].t - ITEM_BY[b].t || a.localeCompare(b)) : giftWomen(D, st, st.player).filter(o => o.id !== env?.id).sort((a, b) => miOf(D, b.id) - miOf(D, a.id)).map(o => o.id);
  g.w = g.w.filter(w => L.includes(w));
  const full = g.w.length >= max, why = !env ? 'Không còn tướng rảnh.' : '';
  const row = a => it ? `<button class="orow dpr" data-a="dip" data-v="${fid}:giveItem:${a}" ${why ? 'disabled' : ''}><span class="itc t${ITEM_BY[a].t}"><img src="${ITEM_IMG[a]}" alt=""></span><b>${esc(ITEM_BY[a].n)}<small>${esc(itemLine(ITEM_BY[a]))} · ${ITEM_TIER[ITEM_BY[a].t]}</small></b><em class="dpp">+${att({ it: [a] })}</em></button>`
    : `<button class="orow dpr${g.w.includes(a) ? ' gon' : ''}" data-a="give-sel" data-v="${a}" ${!g.w.includes(a) && full ? 'disabled' : ''}>${portrait(a)}<b>${esc(D.officers[a].n)}<small>${D.officers[a].s.map((x, i) => `${['Th', 'Võ', 'Tr', 'Ch', 'Mị'][i]} ${x}`).join(' ')}</small><small>${esc(cname(D, st.officers[a].city))} · trung thành ${Math.round(st.officers[a].loy ?? 0)}</small></b><em class="dpp">${g.w.includes(a) ? '✓' : '+' + att({ w: [a] })}</em></button>`;
  modal(`<div class="ribbon"><b>${esc(P[kind].name)}</b><span>${esc(f.name)}</span></div><p class="dpn">${why ? `<b class="bad">${why}</b> ` : ''}${it ? 'Chọn một món trong bảo khố, trao ngay.' : `Chọn tối đa <b>${max}</b> người một lần. Giao hảo càng cao, thế lực càng lớn thì tặng được càng nhiều. Chỉ người chưa chồng.`} Số bên phải là giao hảo tăng${n ? ', đang giảm vì mới tặng trong năm' : ''}.</p>
    <div class="eq-pick dpl">${L.map(row).join('') || `<p class="nt-hint">${it ? 'Bảo khố đang trống. Cất bớt trang bị vào bảo khố ở mục Trang bị.' : 'Ta không có nữ nhân vật chưa chồng nào.'}</p>`}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button>${it ? '' : `<button class="endturn" data-a="dip" data-v="${fid}:giveOff:${g.w.join('+')}" ${g.w.length && !why ? '' : 'disabled'}>Tặng ${g.w.length || ''} người${g.w.length ? ` (+${att({ w: g.w })})` : ''}</button>`}</div>`);
}
// cầu minh chủ: who of ours stands up, then the duel (or the battle of wits)
function openSeek(i, done) {
  const { D, st } = A, q = done || st.offers[i], n = id => esc(D.officers[id].n), duel = q.mode === 'duel', fem = isFem(D, q.oid), f = st.factions[st.player], men = done ? [] : seekMen(D, st, q);
  if (!done && !men.length) { seekNo(D, st, i); return showOffers(); }
  if (!done && !men.includes(A.sk)) A.sk = men[0];
  const a = done ? done.a : A.sk, wed = !done && seekWed(D, st, q.oid), R = f.ruler;
  const card = (id, side, sub) => { const u = duel ? null : artUrl(id, 'p'); return `<div class="du-c ${side}">${duel ? duelPic(id, side) : `<div class="du-f ${side}">${portrait(id, 'pt du-pt')}${u ? `<img src="${u}" alt="" onerror="this.remove()">` : ''}</div>`}<div class="du-n"><b>${n(id)}</b><small>${sub}</small><span>${duel ? 'Võ ' + sv(id, 1) : 'Trí ' + sv(id, 2)}</span></div></div>`; };
  let h = `<div class="ribbon"><b>Cầu minh chủ</b><span>${duel ? 'Tỷ võ' : 'Đấu trí'}</span></div><div class="duel${duel ? '' : ' wit'}${done ? ' anim r-' + (done.won ? 'won' : 'lost') : ''}">${card(a, 'l', `<i class="fdot" style="background:${f.color}"></i>${esc(f.name)}`)}<div class="du-vs">VS</div>${card(q.oid, 'r', fem ? `${ageOf(D, st, q.oid)} tuổi · Mị ${miOf(D, q.oid)}` : `${ageOf(D, st, q.oid)} tuổi`)}</div>`;
  if (!done) {
    const say = wed ? `Thiếp chỉ gả cho bậc minh chủ. Dưới trướng ${n(R)} có ai thắng được thiếp chăng?` : `Ta tìm minh chủ đã lâu. Quân của ${n(R)} thắng được ta, ta nguyện theo phò tá!`;
    h += `<p class="sk-s">“${say}”</p><div class="du-pick"><span>Người ra ${duel ? 'đấu' : 'đối đáp'}:</span>${men.map(id => `<button class="mini${id === a ? ' on' : ''}" data-a="seek-p" data-v="${i}:${id}">${n(id)} ${Math.round(seekP(D, st, q, id) * 100)}%</button>`).join('')}</div>
      <p class="du-note">Thắng: ${wed ? `${n(q.oid)} thành thân với ${n(R)}, dù ai ra đấu` : `${n(q.oid)} gia nhập, trung thành ${SEEK.loy}`}. Thua: ${fem ? 'nàng' : 'người ấy'} ra đi, ${SEEK.cd} tháng sau mới có thể trở lại${duel ? '; tướng thua có thể bị thương' : ''}.</p>
      <div class="actions"><button class="parch-btn" data-a="seek-no" data-v="${i}">Khước từ</button><button class="endturn" data-a="seek-go" data-v="${i}:${a}">${duel ? '⚔ Tỷ võ' : 'Đối đáp'}</button></div>`;
  } else h += `<div class="du-res ${done.won ? 'won' : 'lost'}"><b>${done.won ? 'Thắng' : 'Thua'}</b><p>${n(a)} ${done.won ? 'thắng' : 'thua'} ${n(q.oid)} (${done.pa} – ${done.pd}). ${esc(done.more.join('. '))}.</p></div><div class="actions"><button class="endturn" data-a="scene-ok">Tiếp tục</button></div>`;
  modal(h); $('#modal').classList.add('dum');
}
