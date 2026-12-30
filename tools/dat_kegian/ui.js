// ---------- Nam 2026-12-30: Tung tin đồn, Ly gián: one window, several officers at once, again as often as wanted ----------
const adjMine = key => A.D.adj[key].filter(k => A.st.cities[k].owner === A.st.player);
const plotFrom = key => adjMine(key).flatMap(k => officersIn(A.st, k, A.st.player)).filter(o => !o.task);
const plotP = (g, oid) => (g.type === 'rumor' ? rumorChance : sowChance)(A.D, A.st, oid, g.target);
const plotKnown = key => officersIn(A.st, key, A.st.cities[key].owner).filter(o => o.id !== A.st.factions[o.fac].ruler && husbandOf(A.st, o.id) !== A.st.factions[o.fac].ruler && knownOff(o.id)).sort((a, b) => a.loy - b.loy);
function plotOpen(type, key, target) { A.plot = { type, key, target: type === 'rumor' ? key : target || null, ids: [], res: [], fresh: true }; openPlot(); }
function openPlot() {
  const { D, st } = A, g = A.plot, c = g && st.cities[g.key]; if (!c?.owner || c.owner === st.player) { closeModal(); return; }
  const f = st.factions[c.owner], cn = esc(D.cities[g.key].name.vi), cost = D.balance.tasks[g.type].cost, rib = `<div class="ribbon"><b>${TASK[g.type][1]}</b><span>${cn} · ${esc(f.name)}</span></div>`;
  const pcl = p => (p >= 0.6 ? 'hi' : p < 0.35 ? 'lo' : 'mid');
  const peace = atPeace(st, st.player, c.owner), free = plotFrom(g.key);
  const tag = id => { const w = sowWhy(D, st, id); return w.length ? ` · <span class="${sowKin(D, st, id) || w.includes('trung nghĩa') ? 'plb' : 'plg'}">${w.join(', ')}</span>` : ''; };
  const tx = g.type === 'sow' && g.target ? st.officers[g.target] : null;
  if (g.type === 'sow' && !(tx && tx.st === 'active' && tx.fac === c.owner && tx.city === g.key)) {
    g.target = null;
    const L = plotKnown(g.key), all = officersIn(st, g.key, c.owner).filter(o => o.id !== f.ruler && husbandOf(st, o.id) !== f.ruler).length;
    const bestP = id => free.reduce((m, o) => Math.max(m, sowChance(D, st, o.id, id)), 0);
    modal(`${rib}${plotRes(g)}<p class="dpn">Chọn tướng địch cần chia rẽ với chúa công. Trí thấp, trung thành thấp thì dễ mắc kế; người thân của chúa công thì khó. Số bên phải là cơ hội của người giỏi nhất bên ta.</p>${azBar('plot', 'Dễ ly gián', L.length, openPlot)}
      <div class="eq-pick dpl">${azSort('plot', L.sort((a, b) => bestP(b.id) - bestP(a.id)), o => o.id).map(o => `<button class="orow dpr" data-a="plot-t" data-v="${o.id}">${portrait(o.id)}<b>${esc(D.officers[o.id].n)}${c.gov === o.id ? ' <small class="plv">Thái thú</small>' : ''}<small>Trí ${stat(D, o.id, 'INT')} · trung thành ${Math.round(o.loy)}${tag(o.id)}</small></b><em class="dpp ${pcl(bestP(o.id))}">${free.length ? Math.round(bestP(o.id) * 100) + '%' : '—'}</em></button>`).join('') || '<p class="nt-hint">Chưa biết tướng nào ngoài quân chủ.</p>'}</div>
      ${all > L.length ? `<p class="nt-hint">Còn ${all - L.length} tướng chưa rõ: giao chiến hoặc Tìm kiếm để biết.</p>` : ''}<div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
    return;
  }
  const L = free.map(o => ({ o, p: plotP(g, o.id) })).sort((a, b) => b.p - a.p || stat(D, b.o.id, 'INT') - stat(D, a.o.id, 'INT'));
  g.ids = g.ids.filter(id => free.some(o => o.id === id));
  if (g.fresh && L.length) g.ids = [L[0].o.id]; g.fresh = false;
  const gold = st.factions[st.player].gold, most = Math.floor(gold / cost); g.ids = g.ids.slice(0, most);
  const why = peace ? 'Đang đình chiến hoặc đồng minh, không dùng kế được.' : !free.length ? 'Không còn tướng rảnh ở thành kề.' : most < 1 ? 'Thiếu ngân lượng.' : '';
  const headH = tx ? `<div class="plh">${portrait(g.target)}<p><b>${esc(D.officers[g.target].n)}</b>Trí ${stat(D, g.target, 'INT')} · trung thành <b class="pln">${Math.round(tx.loy)}</b>${tag(g.target)}<small>Thành công: −${sowLoss(D, st, g.target)} trung thành. Dưới ${D.balance.tasks.bribe.loyFloor} mua chuộc được, thái thú dưới ${REBEL.below} dễ làm phản, dưới ${D.balance.loyalty.leaveBelow} có thể bỏ đi.</small></p></div>`
    : (gd => `<div class="plh"><p>Trị an <b class="pln">${c.stability}</b> · Sĩ khí <b class="pln">${100 + cheerOf(D.balance, st, c)}</b>${gd && knownOff(gd) ? ` · Người dẹp tin: ${esc(D.officers[gd].n)} (Trí ${stat(D, gd, 'INT')})` : ''}<small>Sĩ khí thấp làm quân thành này yếu đi, mỗi tháng hồi ${PLOT.rumor.heal}, tin đồn trừ nhiều nhất ${PLOT.rumor.morMax}. Trị an dưới ${D.balance.stability.leaveBelow} dân bỏ đi, dưới ${D.balance.stability.noRecruit} không tuyển được quân.</small></p></div>`)(rumorGuard(D, st, g.key));
  const row = ({ o, p }) => { const on = g.ids.includes(o.id), h = tx ? null : rumorHit(D, o.id); return `<button class="orow dpr${on ? ' gon' : ''}" data-a="plot-o" data-v="${o.id}" ${!on && g.ids.length >= most ? 'disabled' : ''}>${portrait(o.id)}<b>${on ? '✓ ' : ''}${esc(D.officers[o.id].n)}<small>Trí ${stat(D, o.id, 'INT')} · ${esc(cname(D, o.city))}</small>${h ? `<small>Trị an −${h.stab}, sĩ khí −${h.mor}</small>` : ''}</b><em class="dpp ${pcl(p)}">${Math.round(p * 100)}%</em></button>`; };
  modal(`${rib}${plotRes(g)}${headH}<p class="dpn">${why ? `<b class="bad">${why}</b>` : `Chọn một hoặc nhiều người cùng làm, mỗi người ${fmt(cost)} lượng và hết việc tháng này. Mỗi lần trúng kế, lần sau trong tháng khó hơn.`}</p>${peace ? '' : azBar('plot', 'Giỏi nhất', L.length, openPlot)}
    <div class="eq-pick dpl">${peace ? '' : azSort('plot', L, x => x.o.id).map(row).join('')}</div>
    <div class="actions">${tx ? '<button class="parch-btn" data-a="plot-t" data-v="">Đổi tướng</button>' : '<button class="parch-btn" data-a="close">Đóng</button>'}<button class="endturn" data-a="plot-go" ${g.ids.length && !why ? '' : 'disabled'}>Thi hành${g.ids.length ? ` (${fmt(cost * g.ids.length)} lượng)` : ''}</button></div>`);
  $('#modal').classList.add('plm');
}
const plotRes = g => (g.res.length ? `<div class="plr">${g.res.map(r => `<p class="${r.win ? 'ok' : 'no'}">${esc(r.t)}</p>`).join('')}</div>` : '');
function plotGo() {
  const { D, st } = A, g = A.plot; g.res = [];
  const L = g.ids.map(id => ({ id, p: plotP(g, id) })).sort((a, b) => b.p - a.p);
  for (const { id } of L) {
    const r = assignTask(D, st, id, { type: g.type, target: g.target });
    if (!r.ok) { g.res.push({ t: `${D.officers[id].n}: ${r.reason}` }); break; }
    const t = doTaskNow(D, st, id)?.text || '';
    g.res.push({ t, win: !/thất bại|hoàn ngân/.test(t) });
  }
  g.ids = []; g.fresh = true;
  saveGame(st, 'auto'); if (A.sheet) A.sheet.keepScroll = true; draw(); openPlot();
}
const plotButtons = key => (adjMine(key).length ? `<div class="nt-acts"><button class="nt-btn" data-a="plot" data-v="rumor:${key}"><b>Tung tin đồn</b></button><button class="nt-btn" data-a="plot" data-v="sow:${key}"><b>Ly gián</b></button></div>` : '');
