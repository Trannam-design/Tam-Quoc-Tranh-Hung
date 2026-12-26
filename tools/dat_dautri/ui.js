// ---------- v1.78 (Nam): đấu trí: the window of the battle of wits, before our attack and when a city of ours is attacked ----------
const witSides = () => {   // [ours, theirs, target, contest already held]
  const { D, st } = A, sg = A.sg, g = A.atk;
  if (sg) { const w = witOf(st, sg.fac, sg.target), en = sg.ids.filter(id => !sg.outA.includes(id)); return [w ? w.d : witChamp(D, st, siegeFit(st, sg)), w ? w.a : witChamp(D, st, en.length ? en : sg.ids), sg.target, w, sg.fac]; }
  const c = st.cities[g.target], w = witOf(st, st.player, g.target);
  return [w ? w.a : witChamp(D, st, atkArmy(g).ids), w ? w.d : witChamp(D, st, officersIn(st, g.target, c.owner).map(x => x.id)), g.target, w, c.owner];
};
const witWon = w => (w.w === (w.fac === A.st.player ? w.a : w.d));
const pcCls = p => (p >= 0.6 ? 'hi' : p >= 0.4 ? 'mid' : 'lo');
function witDone(w) {
  const { D } = A, ok = witWon(w);
  return `<div class="sg-done ${ok ? 'ok' : 'bad'}"><b>Đấu trí: ${ok ? 'thắng' : 'thua'}</b><span>${esc(D.officers[w.w].n)} cao tay hơn ${esc(D.officers[w.l].n)}. ${ok ? 'Quân địch' : 'Quân ta'} mất ${Math.round(w.share * 100)}%, sĩ khí −${w.mor}.</span></div>`;
}
function witRow(x, y) {
  const { D, st } = A, p = witP(D, st, x, y);
  return `<button class="sg-o" data-a="wit-open">${portrait(x, 'pt')}<span><b>Đấu trí</b><small>${esc(D.officers[x].n)} (Trí ${stat(D, x, 'INT')}) đấu ${esc(D.officers[y].n)} (Trí ${stat(D, y, 'INT')})</small></span><em class="${pcCls(p)}">${Math.round(p * 100)}%<small>thắng</small></em></button>`;
}
function openWits(anim) {
  const { D, st } = A, [x, y, target, w, foe] = witSides();
  if (!x || !y) return;
  const card = (id, side, f) => { const u = artUrl(id, 'p'); return `<div class="du-c ${side}"><div class="du-f ${side}">${portrait(id, 'pt du-pt')}${u ? `<img src="${u}" alt="" onerror="this.remove()">` : ''}</div><div class="du-n"><b>${esc(D.officers[id].n)}</b><small><i class="fdot" style="background:${f.color}"></i>${esc(f.name)}</small><span>Trí ${sv(id, 2)}</span></div></div>`; };
  let h = `<div class="ribbon"><b>Đấu trí</b><span>${esc(D.cities[target].name.vi)}</span></div><div class="duel wit${anim ? ' anim' : ''}${w ? (witWon(w) ? ' r-won' : ' r-lost') : ''}">${card(x, 'l', st.factions[st.player])}<div class="du-vs">VS</div>${card(y, 'r', st.factions[foe])}</div>`;
  if (!w) h += `<p class="du-note">Cơ hội thắng ≈ <b>${Math.round(witP(D, st, x, y) * 100)}%</b>. Hai bên bày mưu, so Trí ±${Math.round(WITS.luck * 100)}% may rủi. Bên thua mất ${Math.round(WITS.base * 100)}–${Math.round(WITS.max * 100)}% quân (chênh càng nhiều mất càng nhiều) và ${WITS.mor} sĩ khí.</p>
    <div class="actions"><button class="parch-btn" data-a="wit-back">Quay lại</button><button class="endturn" data-a="wit-go">Bày mưu</button></div>`;
  else { const ok = witWon(w), [p, q] = w.fac === st.player ? [w.pa, w.pd] : [w.pd, w.pa]; h += `<div class="du-res ${ok ? 'won' : 'lost'}"><b>${ok ? 'Thắng' : 'Thua'}</b><p>${esc(D.officers[x].n)} ${ok ? 'phá được mưu của' : 'trúng kế của'} ${esc(D.officers[y].n)} (${p} – ${q}). ${ok ? 'Quân địch' : 'Quân ta'} mất ${Math.round(w.share * 100)}%, sĩ khí −${w.mor}${w.note ? `, ${esc(w.note)}` : ''}.</p></div>
    <div class="actions"><button class="endturn" data-a="wit-back">Tiếp tục</button></div>`; }
  modal(h); $('#modal').classList.add('dum');
}
// our army is before the city: duel, battle of wits, or straight to the assault
function marchCan() {
  const { D, st } = A, g = A.atk, tc = g?.target && st.cities[g.target];
  if (!tc?.owner || !g.ids.length || !(tc.troops > 0)) return null;
  const def = officersIn(st, g.target, tc.owner).map(x => x.id);
  if (!def.length) return null;
  const x = witChamp(D, st, atkArmy(g).ids);
  return { def, duel: !duelOf(st, st.player, g.target) && g.ids.some(id => duelOk(D, id)), wit: !witOf(st, st.player, g.target) && witOk(D, x) };
}
function openMarch() {
  const { D, st } = A, g = A.atk, m = marchCan();
  if (!m) { doAttackNow(); return; }
  g.march = 1;
  intelAdd(st, m.def, 2);
  forecastHtml2(g);
  const AR = atkArmy(g), c = st.cities[g.target], DA = duelAdj(st, st.player, g.target, g.ids, m.def), fA = st.factions[st.player], fD = st.factions[c.owner], pc = Math.round(A.lastF.p * 100);
  const top = ids => ids.slice().sort((a, b) => stat(D, b, 'CMD') - stat(D, a, 'CMD'));
  let h = `<div class="ribbon"><b>⚔ Quân đã đến</b><span>${esc(D.cities[g.target].name.vi)}</span></div>
    <div class="sg-t">${siegeSide(top(AR.ids), fA.name, fA.color, AR.troops - Math.round(AR.troops * DA.kA), AR.troops)}<i class="sg-vs">VS</i>${siegeSide(top(m.def), fD.name, fD.color, c.troops - Math.round(c.troops * DA.kD), c.troops)}</div>
    <div class="sg-h ${pcCls(pc / 100)}"><span>Khả năng chiếm thành</span><i><u style="width:${pc}%"></u></i><b>≈ ${pc}%</b></div>`;
  const du = duelOf(st, st.player, g.target), w = witOf(st, st.player, g.target);
  if (du) h += `<div class="sg-done ${du.res === 'lost' ? 'bad' : 'ok'}"><b>Đấu tướng: ${du.res === 'won' ? 'thắng' : du.res === 'lost' ? 'thua' : 'địch từ chối'}</b><span>${du.res === 'lost' ? `Sĩ khí ta −${DUEL.lose}.` : `Sĩ khí địch −${du.res === 'won' ? DUEL.lose : DUEL.refuse}.`}</span></div>`;
  else if (m.duel) { const a = duelChamp(D, st, g.ids.filter(id => duelOk(D, id))), d = duelChamp(D, st, m.def); h += `<button class="sg-o" data-a="duel-open">${portrait(a, 'pt')}<span><b>Đấu tướng</b><small>${esc(D.officers[a].n)} (Võ ${stat(D, a, 'STR')}) ${d ? `thách ${esc(D.officers[d].n)} (Võ ${stat(D, d, 'STR')}), ${duelAcceptHint(D, st, a, d)}` : 'khiêu chiến, địch không có võ tướng'}</small></span><em>›</em></button>`; }
  const x = witChamp(D, st, AR.ids), y = witChamp(D, st, m.def);
  if (w) h += witDone(w);
  else if (m.wit) h += witRow(x, y);
  if (!w && witOk(D, y) && witPow(D, st, y) >= witPow(D, st, x) * WITS.edge) h += `<p class="sg-w">${esc(D.officers[y].n)} (Trí ${stat(D, y, 'INT')}) mưu trí hơn ta, có thể tự bày mưu khi ta công thành.</p>`;
  h += `<div class="actions"><button class="parch-btn" data-a="duel-back">Quay lại</button><button class="endturn" data-a="duel-fight">⚔ Công thành</button></div>`;
  modal(h); $('#modal').classList.add('sgm');
}
