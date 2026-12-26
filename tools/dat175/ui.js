// ---------- v1.75 (Nam): the enemy is at the gates: choose a duel and a stratagem before the battle ----------
const KE_TXT = {
  fire: x => `địch mất ≈ ${fmt(x.win.kill)} quân, sĩ khí −8`,
  raid: x => `địch mất ≈ ${fmt(x.win.kill)} quân; hỏng: ta mất ${fmt(x.bad.lost)}`,
  bluff: () => 'sĩ khí địch −18',
  hold: x => `sức thủ +${Math.round((x.win.def - 1) * 100)}% trong trận này`,
  empty: () => 'địch rút quân; hỏng: sĩ khí ta −20',
};
const siegeSide = (ids, name, color, troops, was) => `<div class="sg-s"><div class="sg-p">${ids.slice(0, 3).map(id => portrait(id, 'pt')).join('')}</div><b><i class="fdot" style="background:${color}"></i>${esc(name)}</b><small>${ids.slice(0, ids.length > 2 ? 1 : 2).map(id => esc(A.D.officers[id].n)).join(', ')}${ids.length > 2 ? ` và ${ids.length - 1} tướng` : ''}</small><em>${fmt(troops)} quân${was > troops ? ` <i>−${fmt(was - troops)}</i>` : ''}</em></div>`;
function openSiege() {
  const { D, st } = A, sg = A.sg;
  if (!sg) return;
  const c = st.cities[sg.target], fA = st.factions[sg.fac], fD = st.factions[st.player], hold = Math.round(siegeHold(D, st, sg) * 100);
  const top = ids => ids.slice().sort((a, b) => stat(D, b, 'CMD') - stat(D, a, 'CMD'));
  let h = `<div class="ribbon"><b>⚔ Địch công thành</b><span>${esc(D.cities[sg.target].name.vi)}</span></div>
    <div class="sg-t">${siegeSide(top(sg.ids), fA.name, fA.color, sg.troops - sg.kill, sg.troops)}<i class="sg-vs">VS</i>${siegeSide(top(sg.defIds), fD.name, fD.color, c.troops, sg.def0)}</div>
    <div class="sg-h ${hold >= 60 ? 'hi' : hold >= 40 ? 'mid' : 'lo'}"><span>Khả năng giữ thành</span><i><u style="width:${hold}%"></u></i><b>≈ ${hold}%</b></div>`;
  // duel
  const F = siegeFighters(D, st, sg), a = duelChamp(D, st, F), d = duelChamp(D, st, sg.ids);
  if (sg.duel) h += `<div class="sg-done ${sg.duel.res === 'lost' ? 'bad' : 'ok'}"><b>Đấu tướng</b><span>${esc(sg.notes.find(x => /khiêu chiến|đấu tướng/.test(x)) || '')}. ${sg.duel.res === 'lost' ? `Sĩ khí ta −${DUEL.lose}` : `Sĩ khí địch −${sg.duel.res === 'won' ? DUEL.lose : DUEL.refuse}`}.</span></div>`;
  else if (a && !sg.back) h += `<button class="sg-o" data-a="sg-duel">${portrait(a, 'pt')}<span><b>Đấu tướng</b><small>${esc(D.officers[a].n)} (Võ ${stat(D, a, 'STR')}) ${d ? `thách ${esc(D.officers[d].n)} (Võ ${stat(D, d, 'STR')}), ${duelAcceptHint(D, st, a, d)}` : 'khiêu chiến, địch không có võ tướng'}</small></span><em>›</em></button>`;
  // stratagem
  const L = siegeOptions(D, st, sg), sage = siegeSage(D, sg), si = sage ? stat(D, sage, 'INT') : 0;
  if (sg.ke) h += `<div class="sg-done ${sg.ke.ok ? 'ok' : 'bad'}"><b>${SIEGE[sg.ke.k].n}: ${sg.ke.ok ? 'thành công' : 'thất bại'}</b><span>${esc(sg.ke.text)}.</span></div>`;
  else if (L.length) {
    h += `<div class="sec">Kế sách <small>chọn một · % thành công</small></div>${si >= 70 ? `<p class="sg-w">Địch có ${esc(D.officers[sage].n)} (Trí ${si}), mưu kế khó thành hơn.</p>` : ''}`;
    h += L.map(x => `<button class="sg-o" data-a="sg-ke" data-v="${x.k}">${portrait(x.id, 'pt')}<span><b>${SIEGE[x.k].n}</b><small>${esc(D.officers[x.id].n)} (${{ INT: 'Trí', STR: 'Võ', CMD: 'Thống' }[SIEGE[x.k].stat]} ${stat(D, x.id, SIEGE[x.k].stat)}) · ${KE_TXT[x.k](x)}</small></span><em class="${x.p >= 0.6 ? 'hi' : x.p >= 0.4 ? 'mid' : 'lo'}">${Math.round(x.p * 100)}%<small>giữ ${Math.round(x.hold * 100)}%</small></em></button>`).join('');
  } else if (!sg.back) h += '<p class="sg-w">Trong thành không có tướng đủ tài để bày kế (Trí từ 65, Thống từ 70 hoặc Võ từ 75).</p>';
  const more = !sg.back && ((!sg.duel && a) || L.length);
  h += `<div class="actions">${more ? '<button class="parch-btn" data-a="sg-auto">Tướng tự liệu</button>' : ''}<button class="endturn" data-a="sg-go">${sg.back ? 'Tiếp tục' : '⚔ Nghênh chiến'}</button></div>`;
  modal(h); $('#modal').classList.add('sgm');
}
function openSiegeDuel(anim) {
  const { D, st } = A, sg = A.sg, r = sg?.duel;
  if (!sg) return;
  const F = siegeFighters(D, st, sg), a = r ? r.a : F.includes(A.sgA) ? A.sgA : duelChamp(D, st, F), d = r ? r.d : duelChamp(D, st, sg.ids);
  const card = (id, side) => { const f = st.factions[side === 'l' ? st.player : sg.fac]; return `<div class="du-c ${side}">${id ? duelPic(id, side) : `<div class="du-f ${side}"></div>`}<div class="du-n"><b>${id ? esc(D.officers[id].n) : 'Không ai ra đấu'}</b><small><i class="fdot" style="background:${f.color}"></i>${esc(f.name)}</small>${id ? `<span>Võ ${sv(id, 1)}</span>` : ''}</div></div>`; };
  let h = `<div class="ribbon"><b>⚔ Đấu tướng</b><span>trước thành ${esc(D.cities[sg.target].name.vi)}</span></div><div class="duel${anim ? ' anim' : ''}${r ? ' r-' + r.res : ''}">${card(a, 'l')}<div class="du-vs">VS</div>${card(d, 'r')}</div>`;
  if (!r) {
    if (F.length > 1) h += `<div class="du-pick"><span>Tướng ra đấu:</span>${F.map(id => `<button class="mini${id === a ? ' on' : ''}" data-a="sg-a" data-v="${id}">${esc(D.officers[id].n)}</button>`).join('')}</div>`;
    h += `<p class="du-note">${d ? `${esc(D.officers[d].n)} ${duelAcceptHint(D, st, a, d)}.` : 'Địch không có võ tướng nào ra đấu.'} Địch từ chối: sĩ khí địch −${DUEL.refuse}. Nhận lời: đấu theo Võ ±10% may rủi, bên thua mất ${DUEL.lose} sĩ khí và tướng thua không ra trận.</p>
      <div class="actions"><button class="parch-btn" data-a="sg-back">Quay lại</button><button class="endturn" data-a="sg-dgo" data-v="${a}">⚔ Thách đấu</button></div>`;
  } else {
    const an = esc(D.officers[a].n), dn = d ? esc(D.officers[d].n) : 'Địch', nt = (r.notes || []).map(x => `, ${esc(x)}`).join('');
    h += `<div class="du-res ${r.res}"><b>${r.res === 'won' ? 'Thắng' : r.res === 'lost' ? 'Thua' : 'Từ chối'}</b><p>${r.res === 'refused' ? `${dn} không dám ra. Sĩ khí địch −${DUEL.refuse}.` : r.res === 'won' ? `${an} đánh bại ${dn} (${r.pa} – ${r.pd})! Sĩ khí địch −${DUEL.lose}${sg.ids.length > 1 ? `, ${dn} không thể ra trận` : ''}${nt}.` : `${an} thua ${dn} (${r.pa} – ${r.pd}). Sĩ khí ta −${DUEL.lose}, ${an} không thể ra trận${nt}.`}</p></div>
      <div class="actions"><button class="endturn" data-a="sg-back">Về bảng kế sách</button></div>`;
  }
  modal(h); $('#modal').classList.add('dum');
}
function openSiegeEnd(x) {
  const { D, st } = A, sg = x.sg, L = x.battle, fA = st.factions[sg.fac], held = st.cities[sg.target].owner === st.player, lead = ids => leaderOf(D, ids);
  modal(`<div class="ribbon"><b>${sg.back ? 'Địch rút quân' : held ? '🏯 Giữ được thành' : '🩸 Mất thành'}</b><span>${esc(D.cities[sg.target].name.vi)}</span></div>
    <div class="battle ${held ? 'won' : 'lost'}"><div class="bside">${portrait(lead(sg.defIds), 'pt mid')}<b>${esc(st.factions[st.player].name)}</b><small>${fmt(sg.def0)} quân</small><em>−${fmt(sg.back ? 0 : L?.defLost || 0)}</em></div>
      <div class="vsmark">${held ? '✓' : '✗'}</div>
      <div class="bside">${portrait(lead(sg.ids), 'pt mid')}<b>${esc(fA.name)}</b><small>${fmt(sg.troops)} quân</small><em>−${fmt(sg.back ? 0 : L?.atkLost || 0)}</em></div></div>
    <p class="bres">${esc(x.text || '')}</p>
    <div class="actions"><button class="endturn" data-a="sg-next">Tiếp tục</button></div>`);
}
// runs the month until the next attack on the player, or to its end
function stepTurn() {
  const r = A.eg.next();
  if (!r.done) {
    if (r.value.end) { A.sg = null; openSiegeEnd(r.value); }
    else { A.sg = r.value.sg; A.sgA = null; intelAdd(A.st, r.value.sg.ids, 2); openSiege(); }
    return;
  }
  A.eg = null; A.sg = null;
  closeModal();
  turnDone(r.value);
}
