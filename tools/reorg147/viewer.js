// v1.46 (Nam): tap a woman's portrait / battle picture = full screen view; tap again to close
// v1.47 (Nam): several pictures per woman (ART_VAR {id:[portraits, battles]}); swipe left/right (or ‹ ›) for the others, no number = default
const artN = (id, k) => Math.max((ART_VAR[id] || [])[k === 'p' ? 0 : 1] || 0, (ART_HAS[id] || '').includes(k) ? 1 : 0);
const artVarUrl = (id, k, n) => { const v = ART_REV[id] ? '?v=' + ART_REV[id] : '';
  return n ? `${ART_BASE}f${k}/${id}_${n + 1}.webp${v}` : `${ART_BASE}${(ART_FULL[id] || '').includes(k) ? 'f' : ''}${k}/${id}.webp${v}`; };
function showArtFull(id, k, n = 0) {
  const d = A.D?.officers[id]; if (!d) return;
  const cnt = artN(id, k) || 1; n = ((n % cnt) + cnt) % cnt;
  let el = document.getElementById('artfull'); if (el) el.remove();
  el = document.createElement('div'); el.id = 'artfull';
  const tabs = artN(id, 'p') && artN(id, 'b') ? `<div class="af-t">${[['p', 'Chân dung'], ['b', 'Chiến đấu']].map(([x, l]) => `<button data-k="${x}" class="${x === k ? 'on' : ''}">${l}${artN(id, x) > 1 ? ` (${artN(id, x)})` : ''}</button>`).join('')}</div>` : '';
  const nav = cnt > 1 ? `<button class="af-a l" data-n="${n - 1}">‹</button><button class="af-a r" data-n="${n + 1}">›</button><div class="af-c">${n + 1} / ${cnt}</div>` : '';
  el.innerHTML = `<img src="${artVarUrl(id, k, n)}" alt=""><div class="af-n">${esc(d.n)}</div>${nav}${tabs}`;
  let x0 = null, y0 = 0, swiped = false;
  el.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; swiped = false; }, { passive: true });
  el.addEventListener('touchend', e => { if (x0 == null) return; const t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0; x0 = null;
    if (cnt > 1 && Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) { swiped = true; e.preventDefault(); showArtFull(id, k, n + (dx < 0 ? 1 : -1)); } });
  el.addEventListener('click', e => { if (swiped) { swiped = false; return; }
    const b = e.target.closest('button'); if (b) { e.stopPropagation(); if (b.dataset.k) showArtFull(id, b.dataset.k); else showArtFull(id, k, +b.dataset.n); return; }
    el.remove(); });
  document.body.appendChild(el);
}
// v1.47 (Nam): in battle a woman shows one of her battle pictures at random (kept for the whole duel)
const duelArt = {};
function battleArt(oid, key) {
  const u = artUrl(oid, 'b'), cnt = artN(oid, 'b'); if (!u || cnt < 2) return u;
  const c = duelArt[oid], n = c && c.key === key ? c.n : (duelArt[oid] = { key, n: Math.floor(Math.random() * cnt) }).n;
  return n ? `${ART_BASE}b/${oid}_${n + 1}.webp${ART_REV[oid] ? '?v=' + ART_REV[oid] : ''}` : u;
}
