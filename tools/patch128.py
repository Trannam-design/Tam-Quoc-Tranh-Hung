# v1.25 (Nam 2026-12-19 20:27): UI requests
# - Công trình đặc biệt: tap = build at once (no officer), 3 lines (name / level + months / cost),
#   "Tối đa" when the building reached the city's highest possible level.
# - Trang bị > Tướng ta: sort by attribute (Thống/Võ/Trí/Chính/Uy), stats shown.
# - Tướng page: "Mọi thành" = one list of all officers (no city groups); Thiên hạ includes our officers.
# - Di chuyển: straight to map picking, no city chips; ticking officers keeps the list position.
# - Triệu tập: "Chọn trên bản đồ" picks a city, the list shows that city, "Chọn cả thành" ticks all.
# - Pages keep their scroll position when redrawn (after viewing / assigning an officer).
# - women art re-cut (tools/women128.py) -> ART_REV bump.
import sys, re, json
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)

# ---------- buildings ----------
old_b = s[s.index("    h += sec('Công trình đặc biệt', `<div class=\"blds2 b3\">"):]
old_b = old_b[:old_b.index("}).join('')}</div>${academyRow(c)}`);") + len("}).join('')}</div>${academyRow(c)}`);")]
new_b = """    h += sec('Công trình đặc biệt', `<div class="blds2 b3">${Object.entries(B.buildings).filter(([, b]) => b.name).map(([k, b]) => {
      const lv = bldLv(c, k), wip = c.bq?.k === k, top = Math.min(5, lvMax), nl = lv + 1;
      const s = wip ? 'wip' : lv >= top ? 'done' : lv < c.level ? (c.bq ? 'busy' : 'can') : 'lock';
      const l2 = wip ? `Cấp ${lv} → ${c.bq.lv || nl}` : s === 'done' ? `Cấp ${lv}` : `Cấp ${lv} · ${bldTurns(b, nl)} th`;
      const l3 = s === 'wip' ? `còn ${c.bq.turns} tháng` : s === 'done' ? 'Tối đa' : s === 'lock' ? `Cần thành cấp ${nl}` : `${gi('gold', 'cc')}${fmt(taskCost(B, { type: 'build', target: k }, c))}`;
      return `<button class="bl2 ${s}${lv ? '' : ' none'}" ${s === 'can' || s === 'busy' ? `data-a="bld-go" data-v="${key}" data-t="${k}"` : 'disabled'} title="${esc(b.desc)}"><span class="bp" style="background-image:url(${BLD_IMG[k]?.[Math.max(1, lv) - 1] || UIP[BLD_P[k]] || ''})"></span><span class="bn">${esc(b.name)}</span><span class="blv">${l2}</span><small>${l3}</small></button>`;
    }).join('')}</div>${academyRow(c)}`);"""
s = s.replace(old_b, new_b, 1)
# build now (Nam: not an officer task any more)
fn_bld = """// v1.25 (Nam): special buildings are built straight from the city page, no officer needed
function buildNow(key, k) {
  const { D, st } = A, B = D.balance, c = st.cities[key], bd = B.buildings[k], f = st.factions[st.player];
  if (!c || c.owner !== st.player || !bd) return;
  const lv = bldLv(c, k), nl = lv + 1;
  if (c.bq) return toast(`Đang xây ${B.buildings[c.bq.k].name}, còn ${c.bq.turns} tháng`);
  if (nl > 5 || nl > maxLevel(B, D, key)) return toast(`${bd.name} đã tối đa`);
  if (nl > c.level) return toast(`Cần thành cấp ${nl}`);
  const cost = taskCost(B, { type: 'build', target: k }, c);
  if (f.gold < cost) return toast(`Không đủ ngân lượng (cần ${fmt(cost)})`);
  f.gold -= cost;
  c.bq = { k, turns: bldTurns(bd, nl), lv: nl };
  st.nowLog = st.nowLog || []; st.nowLog.push({ fac: st.player, text: `Khởi công ${bd.name} cấp ${nl} ở ${D.cities[key].name.vi} (${c.bq.turns} tháng)` });
  toast(`Khởi công ${bd.name} cấp ${nl}: ${c.bq.turns} tháng, −${fmt(cost)} lượng`, 3000);
  if (A.sheet) A.sheet.keepScroll = true;
  draw();
}
"""
rep("// v0.92 (Nam): phone city sheet with no idle officer left → back to the main map\n", fn_bld + "// v0.92 (Nam): phone city sheet with no idle officer left → back to the main map\n")
rep("    case 'move-open': A.mv = null; openMove(v); break;",
    "    case 'bld-go': buildNow(v, b.dataset.t); break;\n"
    "    case 'move-open': A.mv = { from: v, to: null, ids: [] }; A.mvPick = { kind: 'mv', from: v }; closeModal(); if (!WIDE()) { A.sheetBack2 = A.sheet; A.sheet = null; } draw(); if (PHONE()) A.map.centerOn(D, v, 0.5, 0.42); break;")

# ---------- Di chuyển: no city chips ----------
old_mv = s[s.index("  h += `<div class=\"sec\">Đến thành${dests.length ?"):]
old_mv = old_mv[:old_mv.index("\n") + 1]
new_mv = ("  h += `<div class=\"sec\">Đến thành</div><div class=\"mvto\">${g.to ? `<b>${esc(D.cities[g.to].name.vi)}</b><small>${officersIn(st, g.to, st.player).length} tướng · ⚔ ${short(st.cities[g.to].troops)}</small>` : '<span class=\"muted\">Chưa chọn</span>'}"
          "${dests.length ? `<button class=\"mini mpk\" data-a=\"mvp\" data-v=\"mv\">${gi('world', 'ii')} ${g.to ? 'Chọn lại' : 'Chọn trên bản đồ'}</button>` : ''}</div>`;\n")
s = s.replace(old_mv, new_mv, 1)

# map picking: also for Triệu tập ('cl')
rep("  return g.kind === 'qm' ? D.adj[g.from].filter(k => st.cities[k].owner === st.player) : factionCities(st, st.player).filter(c => c.key !== g.from).map(c => c.key);",
    "  if (g.kind === 'cl') return factionCities(st, st.player).filter(c => c.key !== g.from && officersIn(st, c.key, st.player).some(o => !o.task)).map(c => c.key);\n"
    "  return g.kind === 'qm' ? D.adj[g.from].filter(k => st.cities[k].owner === st.player) : factionCities(st, st.player).filter(c => c.key !== g.from).map(c => c.key);")
rep("  if (!mvDests(g).includes(key)) { toast(g.kind === 'qm' ?",
    "  if (!mvDests(g).includes(key)) { toast(g.kind === 'cl' ? 'Chọn thành của ta còn tướng rảnh (đang nhấp nháy)' : g.kind === 'qm' ?")
rep("  if (g.kind === 'qm') openQuickMove(g.from, key);\n  else {",
    "  if (g.kind === 'cl') { if (!A.cl || A.cl.to !== g.from) A.cl = { to: g.from, ids: [], sort: 'CMD', q: '', scroll: 0 }; A.cl.city = key; A.cl.scroll = 0; openCall(g.from); }\n"
    "  else if (g.kind === 'qm') openQuickMove(g.from, key);\n  else {")
rep("    bar.innerHTML = `<div class=\"pb-t\">${tIc(g.kind === 'qm' ? 'transport' : 'move')} Chạm vào thành muốn ${g.kind === 'qm' ? 'chuyển quân tới, kề' : 'đưa tướng tới, từ'} <b>${fn}</b></div>",
    "    bar.innerHTML = `${g.kind === 'cl' ? `<div class=\"pb-t\">${gi('call', 'ii')} Chạm vào thành muốn gọi tướng về <b>${fn}</b></div>` : `<div class=\"pb-t\">${tIc(g.kind === 'qm' ? 'transport' : 'move')} Chạm vào thành muốn ${g.kind === 'qm' ? 'chuyển quân tới, kề' : 'đưa tướng tới, từ'} <b>${fn}</b></div>`}")
rep("    case 'mvp': { const from = v === 'qm' ? A.qm?.from : A.mv?.from;",
    "    case 'mvp': { const from = v === 'qm' ? A.qm?.from : v === 'cl' ? A.cl?.to : A.mv?.from;")
rep("    case 'mvp-cancel': { const g = A.mvPick; A.mvPick = null; draw(); if (g) g.kind === 'qm' ? openQuickMove(g.from, A.qm?.to) : openMove(g.from); break; }",
    "    case 'mvp-cancel': { const g = A.mvPick; A.mvPick = null; if (g && g.kind === 'mv' && !A.mv?.to && A.sheetBack2) { A.sheet = A.sheetBack2; A.sheetBack2 = null; draw(); break; } draw(); if (g) g.kind === 'cl' ? openCall(g.from) : g.kind === 'qm' ? openQuickMove(g.from, A.qm?.to) : openMove(g.from); break; }\n"
    "    case 'cl-city': if (A.cl) { A.cl.city = v || null; A.cl.scroll = 0; openCall(A.cl.to); } break;\n"
    "    case 'cl-all': if (A.cl) { const ids = [...document.querySelectorAll('.cllist input[data-a=cl-off]')].filter(x => !x.closest('[hidden]')).map(x => x.value); A.cl.ids = [...new Set([...A.cl.ids, ...ids])]; openCall(A.cl.to); } break;")

# ---------- Triệu tập: city from map ----------
rep("  const pool = cities.flatMap(c => officersIn(st, c.key, st.player)).filter(o => !o.task && checkTask(D, st, o.id, { type: 'move', target: to }).ok);",
    "  if (g.city && !cities.some(c => c.key === g.city)) g.city = null;\n"
    "  const pool = cities.flatMap(c => officersIn(st, c.key, st.player)).filter(o => !o.task && checkTask(D, st, o.id, { type: 'move', target: to }).ok);")
rep("  const list = pool.slice().sort((a, b) => sk === 'city'",
    "  const list = pool.filter(o => !g.city || o.city === g.city).sort((a, b) => sk === 'city'")
rep("  h += `<div class=\"atktools\"><input id=\"clq\" type=\"search\" placeholder=\"Tìm tên tướng…\" value=\"${esc(g.q || '')}\" autocomplete=\"off\"><button class=\"mini${sk === 'city' ? ' on' : ''}\" data-a=\"cl-sort\" data-v=\"city\">Thành ▾</button></div>`;",
    "  h += `<div class=\"atktools\"><input id=\"clq\" type=\"search\" placeholder=\"Tìm tên tướng…\" value=\"${esc(g.q || '')}\" autocomplete=\"off\"><button class=\"mini mpk\" data-a=\"mvp\" data-v=\"cl\">${gi('world', 'ii')} Chọn trên bản đồ</button></div>`;\n"
    "  if (g.city) h += `<div class=\"clcity\"><span>📍 <b>${esc(D.cities[g.city].name.vi)}</b> · ${list.length} tướng rảnh</span><button class=\"mini\" data-a=\"cl-all\">Chọn cả thành</button><button class=\"mini\" data-a=\"cl-city\" data-v=\"\">Mọi thành ✕</button></div>`;")

# ---------- Tướng page ----------
rep("  const others = world ? Object.values(st.officers).filter(o => o.st === 'active' && o.fac && o.fac !== st.player && st.factions[o.fac]?.alive && knownOff(o.id)) : [];",
    "  const others = world ? Object.values(st.officers).filter(o => o.st === 'active' && o.fac && st.factions[o.fac]?.alive && (o.fac === st.player || knownOff(o.id))) : [];")
rep("  const groups = [...new Set(base.map(keyOf))].sort((a, b) => nameOf(a).localeCompare(nameOf(b), 'vi'));",
    "  const groups = [...new Set(base.map(keyOf))].sort((a, b) => world ? (b === st.player) - (a === st.player) || nameOf(a).localeCompare(nameOf(b), 'vi') : nameOf(a).localeCompare(nameOf(b), 'vi'));")
rep("  list.sort((a, b) => nameOf(keyOf(a)).localeCompare(nameOf(keyOf(b)), 'vi') || D.officers[b.id].s[g.s] - D.officers[a.id].s[g.s]);",
    "  list.sort((a, b) => D.officers[b.id].s[g.s] - D.officers[a.id].s[g.s] || D.officers[a.id].n.localeCompare(D.officers[b.id].n, 'vi'));\n"
    "  const one = !g.city;   // v1.25 (Nam): \"Mọi thành\" / \"Mọi thế lực\" = one list, not split by city")
rep("  for (const o of list) {\n    const gk = keyOf(o);\n    if (gk !== last) {",
    "  if (one && list.length) { h += `<div class=\"sec2 ol\"><div class=\"rib2\">${world ? 'Mọi thế lực' : 'Mọi thành'} <small>${list.length} tướng</small></div>`; open = true; last = '*'; }\n"
    "  for (const o of list) {\n    const gk = keyOf(o);\n    if (!one && gk !== last) {")
rep("    const tag = world ? `<span class=\"tag2 loc\">${esc(D.cities[o.city].name.vi)}</span>`",
    "    const tag = (world ? `<span class=\"tag2 loc fc\" style=\"--fc:${st.factions[o.fac].color}\">${esc(st.factions[o.fac].name)}</span>` : '')\n"
    "      + (one || world ? `<small class=\"ocity\">${esc(D.cities[o.city].name.vi)}</small>` : '') + (world ? '' : cap ? `<span class=\"tag2 cap\">TT ${Math.round(o.loy ?? 0)}</span>` : o.task ? `<span class=\"tag2 busy\">${esc(o.task.type === 'fought' ? 'Xuất chinh' : TASK[o.task.type][1])}</span>` : '<span class=\"tag2\">Rảnh</span>');\n"
    "    const tagOld = world ? ''")
rep("    h += `<button class=\"or2\" data-a=\"${world ? 'ocard' : cap ? 'city' : 'assign'}\"",
    "    h += `<button class=\"or2${one || world ? ' w1' : ''}\" data-a=\"${world ? 'ocard' : cap ? 'city' : 'assign'}\"")
rep("    case 'of-s': A.of.s = +v; draw(); break;",
    "    case 'of-s': A.of.s = +v; draw(); $('#sheetbody .nt-body') && ($('#sheetbody .nt-body').scrollTop = 0); break;")

# ---------- Trang bị > Tướng ta: sort by attribute ----------
rep("  const rows = offs.map(o => ({ o, n: itemsOf(st, o.id).length })).sort((a, b) => b.n - a.n || D.officers[a.o.id].n.localeCompare(D.officers[b.o.id].n, 'vi'));",
    "  const si = g.s == null ? -1 : g.s;\n"
    "  h = h.replace('<div class=\"eq-list\">', `<div class=\"sort2 eqs\"><button class=\"${si < 0 ? 'on' : ''}\" data-a=\"eq-s\" data-v=\"-1\">Đồ${si < 0 ? ' ▾' : ''}</button>${STATS_VI.map((l, i) => `<button class=\"${si === i ? 'on' : ''}\" data-a=\"eq-s\" data-v=\"${i}\">${l}${si === i ? ' ▾' : ''}</button>`).join('')}</div><div class=\"eq-list\">`);\n"
    "  const SKS = ['CMD', 'STR', 'INT', 'GOV', 'CHA'];\n"
    "  const rows = offs.map(o => ({ o, n: itemsOf(st, o.id).length })).sort((a, b) => (si >= 0 ? stat(D, b.o.id, SKS[si]) - stat(D, a.o.id, SKS[si]) : b.n - a.n) || D.officers[a.o.id].n.localeCompare(D.officers[b.o.id].n, 'vi'));")
rep("<small>${ruler ? 'Chúa công' : `Trung thành ${Math.round(o.loy ?? 0)}`} · ${esc(D.cities[o.city]?.name.vi || '')}</small><div class=\"its slots\">",
    "<small>${ruler ? 'Chúa công' : `Trung thành ${Math.round(o.loy ?? 0)}`} · ${esc(D.cities[o.city]?.name.vi || '')}</small><span class=\"sts2 eqst\">${['Th', 'Võ', 'Tr', 'Ch', 'Uy'].map((l, i) => `<span class=\"${i === si ? 'hl' : ''}\"><em class=\"e${i + 1}\">${l}</em>${stat(D, o.id, SKS[i])}</span>`).join('')}</span><div class=\"its slots\">")
rep("    case 'eq-f': A.eq.f = v; draw(); break;",
    "    case 'eq-f': A.eq.f = v; draw(); break;\n    case 'eq-s': A.eq.s = +v < 0 ? null : +v; draw(); $('#sheetbody .nt-body') && ($('#sheetbody .nt-body').scrollTop = 0); break;")

# ---------- keep scroll on redraw of the same page ----------
rep("  if (A.sheet.keepScroll) { $('#sheetbody').scrollTop = keepScroll;",
    "  const sig = [k, A.sheet.tab, A.sheet.key, k === 'officers' ? A.of?.f + A.of?.city : '', k === 'equip' ? A.eq?.f : ''].join('|');\n"
    "  if (A._sig === sig) A.sheet.keepScroll = true;\n  A._sig = sig;\n"
    "  if (A.sheet.keepScroll) { $('#sheetbody').scrollTop = keepScroll;")
rep("  if (!A.sheet) { sh.hidden = true; return; }", "  if (!A.sheet) { sh.hidden = true; A._sig = null; return; }")
# modal re-render of the same dialog keeps its lists where they were
rep("  m.innerHTML = `<div class=\"box paper\">${html}</div>`; m.hidden = false;",
    "  const rb = !fresh && m.querySelector('.box > .ribbon b')?.textContent, kp = rb ? [...m.querySelectorAll('.box, .box *')].filter(e => e.scrollTop > 0).map(e => [e.tagName + '.' + [...e.classList].filter(c => c !== 'on').join('.'), e.scrollTop]) : [];\n"
    "  m.innerHTML = `<div class=\"box paper\">${html}</div>`; m.hidden = false;\n"
    "  if (kp.length && m.querySelector('.box > .ribbon b')?.textContent === rb) for (const [sel, y] of kp) { const e = [...m.querySelectorAll('.box, .box *')].find(x => x.tagName + '.' + [...x.classList].filter(c => c !== 'on').join('.') === sel); if (e) e.scrollTop = y; }")

# ---------- CSS ----------
css = """
/* ===== v1.25 ===== */
.blds2.b3 .bl2 .blv { display: block; width: 100%; height: 13px; font: 700 10.5px/13px var(--ui); color: #8a5a14; margin-top: 1px; white-space: nowrap; overflow: hidden; letter-spacing: -.4px; text-align: center; }
.blds2.b3 .bl2.busy { opacity: .75; }
.blds2.b3 .bl2.done small { color: #2f6b12; font-weight: 700; }
.or2.w1 .rt { align-items: flex-end; }
.or2 .rt .ocity { font: 600 11.5px/1.1 var(--ui); color: #7d6444; max-width: 92px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tag2.loc.fc { border-left: 5px solid var(--fc) !important; font-size: 12.5px; }
.sort2.eqs { margin: 2px 0 6px; }
.eq-row .sts2.eqst { display: flex; flex-wrap: wrap; gap: 3px; margin: 2px 0 3px; font: 700 12px var(--ui); }
.eq-row .sts2.eqst > span { display: inline-flex; align-items: center; gap: 1px; }
.eq-row .sts2.eqst em { font-style: normal; font-size: 10px; color: #fff; padding: 0 2px; border-radius: 3px; }
.eq-row .sts2.eqst em.e1 { background: #2f6fd0; } .eq-row .sts2.eqst em.e2 { background: #c0321e; } .eq-row .sts2.eqst em.e3 { background: #6a3cb0; } .eq-row .sts2.eqst em.e4 { background: #2f7d3a; } .eq-row .sts2.eqst em.e5 { background: #c98a1a; }
.eq-row .sts2.eqst .hl { background: #fde9a8; border-radius: 3px; }
.mvto { display: flex; align-items: center; gap: 8px; padding: 4px 2px 8px; }
.mvto b { font: 700 16px var(--serif); color: #7a1408; } .mvto small { color: #7d6444; font-size: 12px; } .mvto .mpk { margin-left: auto; }
.clcity { display: flex; align-items: center; gap: 6px; padding: 2px 2px 6px; font-size: 13px; flex-wrap: wrap; }
.clcity span { margin-right: auto; }
"""
anchor = '</style>'
i = s.index(anchor, s.index('/* ===== v1.02 ===== */'))
s = s[:i] + css + s[i:]

# ---------- art rev ----------
ids = 'O1135 O0963 O0711 O0193 O0847 O1018 O1113 O0688 O0042 O0802 O0051 O0897 O0323'.split()
m = re.search(r'const ART_REV = (\{[^}]*\})', s)
rv = json.loads(m.group(1))
for o in ids: rv[o] = rv.get(o, 1) + 1
s = s[:m.start(1)] + json.dumps(rv) + s[m.end(1):]

assert s.count("const GAME_VER = '1.25'") == 1
s = s.replace("const GAME_VER = '1.25'", "const GAME_VER = '1.26'")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
