# v1.02 on v1.01 (Nam 2026-12-18 04:02): iOS home-screen app no longer short at the bottom; gold frame on the 4 screen
# corners; fog on enemy officers (only governors and rulers known; battle or search reveals others, kept for good;
# weapons only after a battle). Territory geometry (GEO) is replaced separately by geo102.py output.
# Usage: python3 -I patch110.py in.html geo.json out.html
import sys, json
s = open(sys.argv[1], encoding='utf8').read(); GEO = open(sys.argv[2], encoding='utf8').read().strip()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)

# ---- iOS: standalone app reports a viewport ~59pt short -> use the screen height
rep('''    const h = Math.round(window.visualViewport ? window.visualViewport.height : window.innerHeight);
    document.documentElement.style.setProperty('--appH', h + 'px');
    const sa = navigator.standalone || matchMedia('(display-mode: standalone)').matches;''',
'''    let h = Math.round(window.visualViewport ? window.visualViewport.height : window.innerHeight);
    const sa = navigator.standalone || matchMedia('(display-mode: standalone)').matches;
    if (sa && PHONE()) { const sh = window.innerWidth < window.innerHeight ? Math.max(screen.width, screen.height) : Math.min(screen.width, screen.height); if (sh > h && sh - h < 140) h = sh; }
    document.documentElement.style.setProperty('--appH', h + 'px');''')
rep('''const sv = !!(sa && PHONE() && Math.max(screen.height, screen.width) - Math.max(h, window.innerWidth) > 40);''', '''const sv = false;''')
# ---- gold frame
rep('<body>\n<header id="top"></header>', '''<body>
<div id="gframe" aria-hidden="true"><i class="gl"></i><svg class="gc tl" viewBox="0 0 90 90"><use href="#gcorner"/></svg><svg class="gc tr" viewBox="0 0 90 90"><use href="#gcorner"/></svg><svg class="gc bl" viewBox="0 0 90 90"><use href="#gcorner"/></svg><svg class="gc br" viewBox="0 0 90 90"><use href="#gcorner"/></svg>
<svg width="0" height="0" style="position:absolute"><defs><linearGradient id="gcg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff1b8"/><stop offset=".35" stop-color="#e7bd5a"/><stop offset=".7" stop-color="#b47a26"/><stop offset="1" stop-color="#f3d27a"/></linearGradient>
<symbol id="gcorner" viewBox="0 0 90 90"><g fill="none" stroke-linecap="round">
<path d="M4 90V50A46 46 0 0 1 50 4H90" stroke="#4a2a0c" stroke-width="5.5"/><path d="M4 90V50A46 46 0 0 1 50 4H90" stroke="url(#gcg)" stroke-width="3"/>
<path d="M10 90V52A42 42 0 0 1 52 10H90" stroke="#4a2a0c" stroke-width="2.2" opacity=".7"/><path d="M10 90V52A42 42 0 0 1 52 10H90" stroke="url(#gcg)" stroke-width="1.1"/>
<path d="M17.5 36c6-13 16-20 27-19-7 3-11 8-12 14 6-6 13-7 19-4-9 0-15 5-17 13" stroke="#4a2a0c" stroke-width="3.6"/><path d="M17.5 36c6-13 16-20 27-19-7 3-11 8-12 14 6-6 13-7 19-4-9 0-15 5-17 13" stroke="url(#gcg)" stroke-width="1.8"/>
<path d="M16 70c-4-8-4-16 1-22M70 16c-8-4-16-4-22 1" stroke="url(#gcg)" stroke-width="1.4"/></g>
<path d="M18.5 18.5l5-9 5 9-5 9z" fill="url(#gcg)" stroke="#4a2a0c" stroke-width="1.2" transform="rotate(-45 23.5 18.5) translate(-1 4)"/>
<circle cx="13" cy="80" r="2.2" fill="url(#gcg)" stroke="#4a2a0c" stroke-width=".8"/><circle cx="80" cy="13" r="2.2" fill="url(#gcg)" stroke="#4a2a0c" stroke-width=".8"/></symbol></defs></svg></div>
<header id="top"></header>''')
# ---- fog on enemy officers
rep('function dl(key, k) {', '''// v1.02 (Nam): enemy officers are hidden until met in battle or found by search; governors and rulers are always known.
// st.intel[id] = 1 (seen: name and stats) or 2 (fought: weapons too); kept for good.
function intelAdd(st, ids, lvl = 1) {
  if (!st || !st.player) return;
  const I = st.intel || (st.intel = {});
  for (const id of ids) { const o = id && st.officers[id]; if (o && o.fac !== st.player) I[id] = Math.max(I[id] || 0, lvl); }
}
function isGovRuler(st, id) {
  if (Object.values(st.factions).some(f => f.ruler === id)) return true;
  return Object.values(st.cities).some(c => c.gov === id);
}
function knownOff(id, st = A.st) {
  const o = st && st.officers[id];
  if (!o || o.fac === st.player || o.heldBy === st.player) return true;
  if (o.st !== 'active' && o.st !== 'captive') return true;
  return !!(st.intel && st.intel[id]) || isGovRuler(st, id);
}
function knownItems(id, st = A.st) {
  const o = st && st.officers[id];
  if (!o || o.fac === st.player || o.heldBy === st.player || (o.st !== 'active' && o.st !== 'captive')) return true;
  return (st.intel && st.intel[id]) >= 2;
}
const unkFace = () => `<span class="pt unk"><b>?</b></span>`;
function dl(key, k) {''')
# battle reveals both sides (with weapons) when the player is in it
rep('''      const DA = duelAdj(st, o.fac, tc.key, ids, defIds);
      const res = fight(D, st,''', '''      const DA = duelAdj(st, o.fac, tc.key, ids, defIds);
      if (o.fac === st.player || loser === st.player) intelAdd(st, [...ids, ...defIds], 2);
      const res = fight(D, st,''')
# search: also scouts enemy officers in this and neighbouring enemy cities
rep('''        f.food += g; msg = `${who} tìm được ${g} lương`;
      }
      break;
    }''', '''        f.food += g; msg = `${who} tìm được ${g} lương`;
      }
      if (o.fac === st.player) {
        const pool = [c.key, ...D.adj[c.key]].filter(k => st.cities[k].owner && st.cities[k].owner !== o.fac)
          .flatMap(k => officersIn(st, k, st.cities[k].owner)).filter(x => !(st.intel && st.intel[x.id]) && !isGovRuler(st, x.id));
        const iq = stat(D, oid, 'INT'), want = 1 + (iq >= 70 ? 1 : 0) + (iq >= 90 ? 1 : 0), got = [];
        while (pool.length && got.length < want) got.push(pool.splice(Math.floor(rand(st) * pool.length), 1)[0]);
        if (got.length) { intelAdd(st, got.map(x => x.id), 1); msg += `; dò ra ${got.map(x => name(D, x.id)).join(', ')} (${cname(D, got[0].city)})`; }
      }
      break;
    }''')
# enemy city sheet (phone)
rep('''    if (offs.length) h += ntSec(`Tướng trấn giữ (${offs.length})`, `<div class="nt-faces">${offs.map(o => `<div class="nt-face">${portrait(o.id)}<span>${esc(D.officers[o.id].n)}</span></div>`).join('')}</div>`);''',
    '''    offs.sort((a, b) => knownOff(b.id) - knownOff(a.id));
    const kn = offs.filter(o => knownOff(o.id)).length;
    if (offs.length) h += ntSec(`Tướng trấn giữ (${offs.length}${kn < offs.length ? ` · chưa rõ ${offs.length - kn}` : ''})`, `<div class="nt-faces">${offs.map(o => knownOff(o.id) ? `<button class="nt-face" data-a="ocard" data-v="${o.id}">${portrait(o.id)}<span>${esc(D.officers[o.id].n)}${st.cities[key].gov === o.id ? '<small>Thái thú</small>' : ''}</span></button>` : `<div class="nt-face unk">${unkFace()}<span>Chưa rõ</span></div>`).join('')}</div>${kn < offs.length ? '<p class="nt-hint">Giao chiến hoặc Tìm kiếm ở thành lân cận để biết thêm tướng địch.</p>' : ''}`);''')
# officer card
rep('''function openOff(oid) {
  const { D, st } = A, d = D.officers[oid], o = st.officers[oid], fac = o?.fac && st.factions[o.fac];''', '''function openOff(oid) {
  if (!knownOff(oid)) { toast('Chưa rõ tướng này: giao chiến hoặc Tìm kiếm để biết'); return; }
  const { D, st } = A, d = D.officers[oid], o = st.officers[oid], fac = o?.fac && st.factions[o.fac];
  const seeIt = knownItems(oid);''')
rep('''    <div class="oc-st">${ITEM_STATN.map((l, i) => `<div><span>${l}</span><b>${sv(oid, i)}</b></div>`).join('')}</div>
    <div class="oc-sl">${ITEM_SLOTS.map(c => slotCell(st, oid, c, mine)).join('')}</div>${notes.length ? `<p class="oc-fx">✦ ${esc(notes.join(' · '))}</p>` : ''}</div></div>''',
    '''    <div class="oc-st">${ITEM_STATN.map((l, i) => `<div><span>${l}</span><b>${seeIt ? sv(oid, i) : d.s[i]}</b></div>`).join('')}</div>
    ${seeIt ? `<div class="oc-sl">${ITEM_SLOTS.map(c => slotCell(st, oid, c, mine)).join('')}</div>${notes.length ? `<p class="oc-fx">✦ ${esc(notes.join(' · '))}</p>` : ''}` : '<p class="oc-fx unk">Trang bị: chưa rõ, phải giao chiến mới biết.</p>'}</div></div>''')
# Trang bị > Thiên hạ: other factions' items only once seen in battle
rep('''    for (const [k, hd] of Object.entries(st.items || {})) { const key = !hd ? '~' : isVault(hd) ? hd.slice(2) : (st.officers[hd]?.fac || ''); (grp[key] || (grp[key] = [])).push(k); }''',
    '''    const hid = {};
    for (const [k, hd] of Object.entries(st.items || {})) { const key = !hd ? '~' : isVault(hd) ? hd.slice(2) : (st.officers[hd]?.fac || '');
      if (key !== '~' && key && key !== st.player && (isVault(hd) || !knownItems(hd))) { hid[key] = (hid[key] || 0) + 1; grp[key] = grp[key] || []; continue; }
      (grp[key] || (grp[key] = [])).push(k); }''')
rep('''<small>${ks.length} món</small><div class="its">${ks.map(k => itemThumb(k)).join('')}</div></div></div>`).join('');
    return h + '</div>';''', '''<small>${ks.length + (hid[f] || 0)} món${hid[f] ? ` · chưa rõ ${hid[f]}` : ''}</small><div class="its">${ks.map(k => itemThumb(k)).join('')}${hid[f] ? `<span class="itc unk2"><i>?</i><small>×${hid[f]}</small></span>` : ''}</div></div></div>`).join('');
    return h + '</div><p class="eq-note">Trang bị của tướng địch chỉ hiện sau khi đã giao chiến với họ.</p>';''')
# attack forecasts: unknown defending leader
for fn in ['battleHtml', 'forecastHtml2']:
    pass
rep('''  const side = (lead, fname, fcol, rows) => `<div class="side">${lead ? portrait(lead, 'pt mid') : '<span class="pt mid pw empty"></span>'}<div><b>${lead ? esc(D.officers[lead].n) : 'Không tướng'}</b>''',
    '''  const side = (lead, fname, fcol, rows) => `<div class="side">${lead && !knownOff(lead) ? '<span class="pt mid unk"><b>?</b></span>' : lead ? portrait(lead, 'pt mid') : '<span class="pt mid pw empty"></span>'}<div><b>${lead && !knownOff(lead) ? 'Chưa rõ' : lead ? esc(D.officers[lead].n) : 'Không tướng'}</b>''', 2)
rep('''['Chỉ huy', ld ? stat(D, ld, 'CMD') : B.combat.noLeaderCmd]''', '''['Chỉ huy', ld ? (knownOff(ld) ? stat(D, ld, 'CMD') : '?') : B.combat.noLeaderCmd]''', 2)
rep('''${defLeader(t) ? ` · chủ tướng ${esc(D.officers[defLeader(t)].n)}` : ''}''', '''${defLeader(t) ? ` · chủ tướng ${knownOff(defLeader(t)) ? esc(D.officers[defLeader(t)].n) : 'chưa rõ'}` : ''}''')
# duel counts as meeting the champion
rep('''  const fA = st.factions[st.player], fD = st.factions[c.owner];
  const wpn = oid =>''', '''  if (d) intelAdd(st, [d], 2);
  const fA = st.factions[st.player], fD = st.factions[c.owner];
  const wpn = oid =>''')
# geometry
i = s.index('const GEO = '); j = s.index('\n', i)
s = s[:i] + 'const GEO = ' + GEO + ';' + s[j:]
rep("const GAME_VER = '1.01';", "const GAME_VER = '1.02';")
CSS = r'''
/* ===== v1.02 ===== */
#gframe { display: none; }
@media (max-width: 899px) {
  #gframe { display: block; position: fixed; inset: 0; z-index: 99990; pointer-events: none; }
  #gframe .gl { position: absolute; inset: 3px; border-radius: 47px; border: 2px solid #dcb45c; box-shadow: 0 0 0 1.3px #4a2a0c, inset 0 0 0 1.3px #4a2a0c, inset 0 0 0 3px #f5dc9640; }
  #gframe .gc { position: absolute; width: 46px; height: 46px; filter: drop-shadow(0 1px 1.5px #0009); }
  #gframe .gc.tl { left: 0; top: 0; } #gframe .gc.tr { right: 0; top: 0; transform: scaleX(-1); }
  #gframe .gc.bl { left: 0; bottom: 0; transform: scaleY(-1); } #gframe .gc.br { right: 0; bottom: 0; transform: scale(-1, -1); }
}
.pt.unk { display: grid; place-items: center; background: radial-gradient(#6b4a2a, #2e1a0c); color: #f0d79a; font: 800 26px var(--serif); }
.nt-face .pt.unk { width: 58px; height: 58px; border-radius: 9px; border: 2px solid #b08a4c; }
.nt-face.unk span { color: #8a6a4a; font-weight: 600; }
.nt-face span small { display: block; font-size: 9.5px; color: #8c1e10; font-weight: 700; }
button.nt-face { cursor: pointer; }
.oc-fx.unk { color: #8a6a4a; font-style: italic; }
.itc.unk2 { position: relative; display: inline-grid; place-items: center; background: #3a2616; color: #f0d79a; border-radius: 6px; font: 800 18px var(--serif); }
.itc.unk2 small { position: absolute; right: 2px; bottom: 0; font: 700 10px var(--ui); color: #fff1cf; }
/* territory: softer fill, faction borders drawn twice (light halo + dark line) */
svg .terrv { opacity: .6 !important; mix-blend-mode: normal !important; }
svg .terrv path { stroke-width: 1.2; stroke-linejoin: round; }
svg .tbord .fb { stroke: #2a170a !important; stroke-width: 2 !important; stroke-opacity: .85 !important; }
svg .tbord .fbh { fill: none; stroke: #fff4d2; stroke-width: 5; stroke-opacity: .45; stroke-linejoin: round; stroke-linecap: round; vector-effect: non-scaling-stroke; }
svg .tbord .cb { display: inline !important; stroke: #3e2a18 !important; stroke-width: .8 !important; stroke-opacity: .28 !important; stroke-dasharray: 3 3; }
'''
k = s.index('window.__TQ_DATA__'); e = s.rindex('</style>', 0, k)
s = s[:e] + CSS + s[e:]
# territory fills get a same-colour hairline so neighbouring areas never show gaps; faction borders get a halo
rep('''if (o && tint[o]) h += `<path d="${d}" fill="${tint[o]}"/>`; }''', '''if (o && tint[o]) h += `<path d="${d}" fill="${tint[o]}" stroke="${tint[o]}"/>`; }''')
rep('''    h += `<path class="${oa !== ob ? 'fb' : 'cb'}" d="${d}"/>`;
  }''', '''    if (oa !== ob) hb += `<path class="fbh" d="${d}"/>`;
    h += `<path class="${oa !== ob ? 'fb' : 'cb'}" d="${d}"/>`;
  }
  h = h.replace('<g class="tbord">', '<g class="tbord">' + hb);''')
rep('''  h += '</g><g class="tbord">';
  for (const [a, b, d] of GEO.e) {''', '''  h += '</g><g class="tbord">';
  let hb = '';
  for (const [a, b, d] of GEO.e) {''')
open(sys.argv[3], 'w', encoding='utf8').write(s); print('ok', len(s))
