# v1.08 on v1.07 (Nam 2026-12-18 22:30): officers page (Tướng ta / Thiên hạ / Tù binh), enemy intel as tiles,
# red status bar, smaller map buttons, Bảo khố without 0, Công trình/Tìm kiếm/Trị an banners, Trị an task
# (200 lượng; under 15 no recruiting, under 35 people leave), Vận binh on Tổng quan, buildings with 5 levels
# (level <= city level, picture per level), stronger gift, duel only once the army has marched.
# Usage: python3 -I patch115.py in.html assets_dir out.html
import sys, os, base64, json, re
s = open(sys.argv[1], encoding='utf8').read(); AD = sys.argv[2]
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:100], c); s = s.replace(a, b)
uri = f = lambda n: 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(AD, n), 'rb').read()).decode()

# ---- status bar: opaque, in the top bar's red (Nam: no blue band)
rep('<meta name="apple-mobile-web-app-status-bar-style" content="black">', '<meta name="apple-mobile-web-app-status-bar-style" content="default">', 2)
rep('<meta name="theme-color" content="#3a0f0a">', '<meta name="theme-color" content="#8b2418">')

# ---- assets
BK = ['market', 'irrigation', 'academy', 'forge', 'barracks']
bimg = {k: [uri(f'{k}{i}.webp') for i in range(1, 6)] for k in BK}
rep("const BLD_P = {", "const BLD_IMG = " + json.dumps(bimg) + ";\nconst BLD_P = {")
rep("const UIP2 = {", "const UIP2 = {" + ''.join(f'"{k}":"{uri(k + ".webp")}",' for k in ['k_congtrinh', 'k_timkiem', 'k_trian']))

# ---- officers page: Tướng ta / Thiên hạ / Tù binh
i = s.index('function officersPage() {'); j = s.index('\n}\n', i) + 3
s = s[:i] + r'''function officersPage() {
  const { D, st } = A;
  const g = A.of || (A.of = { f: 'all', s: 0, city: '' });
  if (g.f === 'busy') g.f = 'all';
  const all = factionOfficers(st, st.player), caps = captivesOf(st, st.player), world = g.f === 'world';
  const others = world ? Object.values(st.officers).filter(o => o.st === 'active' && o.fac && o.fac !== st.player && st.factions[o.fac]?.alive && knownOff(o.id)) : [];
  const keyOf = o => world ? o.fac : o.city, nameOf = k => world ? st.factions[k].name : D.cities[k].name.vi;
  const base = g.f === 'cap' ? caps : world ? others : all;
  const groups = [...new Set(base.map(keyOf))].sort((a, b) => nameOf(a).localeCompare(nameOf(b), 'vi'));
  if (g.city && !groups.includes(g.city)) g.city = '';
  let list = base.filter(o => g.f === 'idle' ? !o.task : true);
  if (g.city) list = list.filter(o => keyOf(o) === g.city);
  list.sort((a, b) => nameOf(keyOf(a)).localeCompare(nameOf(keyOf(b)), 'vi') || D.officers[b.id].s[g.s] - D.officers[a.id].s[g.s]);
  const allL = world ? 'Mọi thế lực' : 'Mọi thành';
  let h = `<div class="flt2">${[['all', `Tướng ta ${all.length}`], ['world', 'Thiên hạ'], ['cap', `Tù binh${caps.length ? ' ' + caps.length : ''}`]].map(([k, l]) => `<button class="${g.f === k || (k === 'all' && g.f === 'idle') ? 'on' : ''}" data-a="of-f" data-v="${k}">${l}</button>`).join('')}</div>
    <div class="sort2">${STATS_VI.map((l, i) => `<button class="${g.s === i ? 'on' : ''}" data-a="of-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}
    <label class="cty">${g.city ? esc(nameOf(g.city)) : allL} ▾<select data-a="of-city" aria-label="Lọc"><option value="">${allL}</option>${groups.map(k => `<option value="${k}" ${g.city === k ? 'selected' : ''}>${esc(nameOf(k))}</option>`).join('')}</select></label></div>`;
  let last = null, open = false;
  for (const o of list) {
    const gk = keyOf(o);
    if (gk !== last) {
      if (open) h += '</div>';
      const n = list.filter(x => keyOf(x) === gk).length;
      const tot = world ? Object.values(st.officers).filter(x => x.st === 'active' && x.fac === gk).length : 0;
      h += `<div class="sec2 ol"><div class="rib2">${world ? `<i class="fdot" style="background:${st.factions[gk].color}"></i>` : ''}${esc(nameOf(gk))} <small>${n} tướng${world && tot > n ? ` · chưa rõ ${tot - n}` : ''}</small></div>`;
      last = gk; open = true;
    }
    const d = D.officers[o.id], sk = skillOf(D.balance, D, o.id);
    const cap = o.st === 'captive';
    const tag = world ? `<span class="tag2 loc">${esc(D.cities[o.city].name.vi)}</span>` : cap ? `<span class="tag2 cap">TT ${Math.round(o.loy ?? 0)}</span>` : o.task ? `<span class="tag2 busy">${esc(o.task.type === 'fought' ? 'Xuất chinh' : TASK[o.task.type][1])}</span>` : '<span class="tag2">Rảnh</span>';
    h += `<button class="or2" data-a="${world ? 'ocard' : cap ? 'city' : 'assign'}" data-v="${world ? o.id : cap ? o.city : o.id}"><span class="p">${portrait(o.id)}</span><span class="t"><span class="n"><span class="nm">${esc(d.n)}</span>${sk ? `<span class="sk2">✦ ${esc(sk.name)}</span>` : ''}</span>
      <span class="sts2">${['Th', 'Võ', 'Tr', 'Ch', 'Uy'].map((l, i) => `<span class="${i === g.s ? 'hl' : ''}"><em class="e${i + 1}">${l}</em>${d.s[i]}</span>`).join('')}</span></span>
      <span class="rt">${tag}</span></button>`;
  }
  if (open) h += '</div>';
  if (!list.length) h += `<p class="nt-hint">${world ? 'Chưa biết tướng nào của thế lực khác. Giao chiến hoặc Tìm kiếm để dò ra.' : 'Không có tướng nào.'}</p>`;
  return h;
}
''' + s[j:]
rep("case 'of-f': A.of.f = v;", "case 'of-f': A.of.f = v; A.of.city = '';")

# ---- enemy city: Tình báo as picture tiles like our own city
rep("ntSec('Tình báo', `<div class=\"nt-rows\">${ntRow('pop', 'Dân số', fmt(c.pop))}${ntRow('troops', 'Quân đội', fmt(c.troops))}${ntRow('wall', 'Tường thành', fmt(c.wall))}${ntRow('train', 'Huấn luyện', c.training)}${ntRow('stab', 'Trị an', c.stability)}${ntRow('castle', 'Cấp thành', `${c.level} / ${lvMax}`)}</div>`)",
    "ntSec('Tình báo', `<div class=\"ci5 c3\">${[['s_pop', 'Dân số', fmt(c.pop)], ['s_army', 'Quân đội', fmt(c.troops)], ['i_wall', 'Tường thành', fmt(c.wall)], ['i_train', 'Huấn luyện', c.training], ['s_stab', 'Trị an', c.stability], ['s_lvl', 'Cấp thành', `${c.level} / ${lvMax}`]].map(([k, l, v]) => `<div class=\"ct\"><img src=\"${UIP2[k]}\" alt=\"\"><span class=\"cl\">${l}</span><b>${v}</b></div>`).join('')}</div>`)")

# ---- Tổng quan: Triệu tập, Di chuyển, Vận binh, Tấn công
rep('''h += `<div class="acts3"><button class="ubtn" data-a="call-open" data-v="${key}" aria-label="Triệu tập">${uB('a_trieutap', 'Triệu tập')}</button><button class="ubtn" data-a="move-open" data-v="${key}" ${first ? '' : 'disabled'} aria-label="Di chuyển">${uB('a_dichuyen', 'Di chuyển')}</button><button class="ubtn atk"''',
    '''h += `<div class="acts3 two four"><button class="ubtn" data-a="call-open" data-v="${key}" aria-label="Triệu tập">${uB('a_trieutap', 'Triệu tập')}</button><button class="ubtn" data-a="move-open" data-v="${key}" ${first ? '' : 'disabled'} aria-label="Di chuyển">${uB('a_dichuyen', 'Di chuyển')}</button><button class="ubtn" data-a="pick" data-v="${key}" data-t="transport" ${first && factionCities(st, st.player).length > 1 ? '' : 'disabled'} aria-label="Vận binh">${uB('a_vanbinh', 'Vận binh')}</button><button class="ubtn atk"''')

# ---- Bảo khố tab: no "0"
rep("['vault', `Bảo khố ${vault.length}`]", "['vault', `Bảo khố${vault.length ? ' ' + vault.length : ''}`]")

# ---- Trị an task
rep("diplo: ['🕊️', 'Ngoại giao'],", "diplo: ['🕊️', 'Ngoại giao'], stab: ['⚖️', 'Trị an'],")
rep("const GROUPS = [['Nội chính', ['farm', 'commerce', 'infra', 'wall', 'build', 'search']]", "const GROUPS = [['Nội chính', ['farm', 'commerce', 'infra', 'wall', 'build', 'search', 'stab']]")
rep("const GROUPS2 = [['Nội chính', ['farm', 'commerce', 'wall', 'infra', 'build', 'search']], ['Quân sự', ['recruit', 'train', 'transport', 'move']], ['Nhân tài và ngoại giao', ['reward', 'bribe', 'diplo', 'persuade']]];",
    "const GROUPS2 = [['Nội chính', ['farm', 'commerce', 'wall', 'infra', 'build', 'stab']], ['Quân sự', ['recruit', 'train', 'transport', 'move']], ['Nhân tài và ngoại giao', ['search', 'persuade', 'reward', 'bribe', 'diplo']]];")
rep("persuade: 'k_chieuhien' };", "persuade: 'k_chieuhien', build: 'k_congtrinh', search: 'k_timkiem', stab: 'k_trian' };")
rep("persuade: 'officers' };", "persuade: 'officers', stab: 'stab' };")
rep('"reward":{"cost":100,', '"stab":{"cost":200,"stat":"CHA","base":6,"ratio":0.1,"_v108":"v1.08 (Nam): nhiệm vụ Trị an 200 lượng, +6 + 0,1 × Uy"},"reward":{"cost":100,')
rep('"stability":{"start":70,', '"stability":{"noRecruit":15,"leaveBelow":35,"leaveRate":0.03,"_v108":"v1.08 (Nam): trị an dưới 15 không tuyển được quân; dưới 35 dân bỏ đi mỗi tháng leaveRate × (35 − trị an)/35","start":70,')
rep("      return OK;\n    case 'recruit': {\n      const room",
    "      return OK;\n    case 'stab': return c.stability >= 100 ? fail('Trị an đã tối đa') : OK;\n    case 'recruit': {\n      if (c.stability < (B.stability.noRecruit ?? 0)) return fail(`Trị an dưới ${B.stability.noRecruit}, dân không chịu tòng quân`);\n      const room")
rep("    case 'wall': {\n      const before = c.wall;",
    "    case 'stab': {\n      const before = c.stability;\n      c.stability = Math.min(100, before + Math.round(gain));\n      msg = `${who} lo trị an ở ${cname(D, c.key)}: +${c.stability - before} (${before} → ${c.stability})`;\n      break;\n    }\n    case 'wall': {\n      const before = c.wall;")
rep("    c.stability = Math.round(c.stability < target ? Math.min(target, c.stability + step) : Math.max(target, c.stability - step));\n  }\n",
    "    c.stability = Math.round(c.stability < target ? Math.min(target, c.stability + step) : Math.max(target, c.stability - step));\n  }\n"
    "  for (const c of Object.values(st.cities)) { // v1.08 (Nam): people leave a city whose order is low\n"
    "    const L = B.stability.leaveBelow; if (!c.owner || !L || c.stability >= L) continue;\n"
    "    const n = Math.round(c.pop * (B.stability.leaveRate || 0) * (L - c.stability) / L / 10) * 10;\n"
    "    if (n > 0) { c.pop = Math.max(0, c.pop - n); say(c.owner, `${D.cities[c.key].name.vi}: trị an thấp, ${n.toLocaleString('vi')} dân bỏ đi`); }\n  }\n")
rep("    case 'wall': return `+${Math.round(g)}`;", "    case 'wall': return `+${Math.round(g)}`;\n    case 'stab': return `+${Math.round(g)}`;")
rep("    case 'wall': return `${f} điểm tường`;", "    case 'wall': return `${f} điểm tường`;\n    case 'stab': return `${f} trị an (dưới ${B.stability.noRecruit} không tuyển được quân, dưới ${B.stability.leaveBelow} dân bỏ đi)`;")
rep("  if (t === 'train') return `${TASK[t][1]}: huấn luyện", "  if (t === 'stab') return `Trị an: ${cn} ${c.stability} → ${Math.min(100, c.stability + g)} / 100.${tail}`;\n  if (t === 'train') return `${TASK[t][1]}: huấn luyện")
rep("      if (room('commerce')) plan.push({ type: 'commerce' });\n      if (room('farm')) plan.push({ type: 'farm' });\n      plan.push({ type: 'infra' });",
    "      if (B.tasks.stab && c.stability < 45 && spare > B.tasks.stab.cost * 2) plan.unshift({ type: 'stab' });\n      if (room('commerce')) plan.push({ type: 'commerce' });\n      if (room('farm')) plan.push({ type: 'farm' });\n      plan.push({ type: 'infra' });")

# ---- buildings with 5 levels
i = s.index('"buildings":{'); j = s.index(',"diplomacy":{', i)
BJ = {"_note": "v1.08 (Nam): công trình 5 cấp; cấp công trình không vượt cấp thành; giá cấp n = cost × n; hiệu quả cộng dồn mỗi cấp.",
      "market": {"name": "Phố chợ", "cost": 1200, "turns": [2, 2, 3, 3, 4], "minLevel": 1, "desc": "Thu nhập chợ +10% mỗi cấp", "eff": {"market": 1.1}},
      "irrigation": {"name": "Thủy lợi", "cost": 1200, "turns": [2, 2, 3, 3, 4], "minLevel": 1, "desc": "Thu hoạch +12% mỗi cấp", "eff": {"harvest": 1.12}},
      "academy": {"name": "Học đường", "cost": 1500, "turns": [2, 3, 3, 4, 4], "minLevel": 1, "rp": 0.2, "desc": "Nội chính +8% và nghiên cứu +20% mỗi cấp; đặt một tướng phụ trách để nghiên cứu quốc sách", "eff": {"dev": 1.08}},
      "forge": {"name": "Lò rèn", "cost": 2000, "turns": [2, 3, 3, 4, 4], "minLevel": 1, "desc": "Quân xuất phát từ hoặc giữ thành mạnh hơn 4% mỗi cấp", "eff": {"power": 1.04}},
      "barracks": {"name": "Doanh trại", "cost": 1500, "turns": [2, 2, 3, 3, 4], "minLevel": 1, "desc": "Tuyển quân và huấn luyện +10% mỗi cấp", "eff": {"recruit": 1.1, "train": 1.1}}}
s = s[:i] + '"buildings":' + json.dumps(BJ, ensure_ascii=False, separators=(',', ':')) + s[j:]
rep("function cityBld(B, c, eff) {\n  let m = 1;\n  for (const k in c.bld || {}) if (c.bld[k] && B.buildings?.[k]?.eff?.[eff]) m *= B.buildings[k].eff[eff];",
    "const bldLv = (c, k) => Math.min(5, +(c?.bld?.[k] || 0));\nconst bldTurns = (bd, lv) => Array.isArray(bd.turns) ? bd.turns[Math.max(1, Math.min(5, lv)) - 1] : bd.turns;\n"
    "function cityBld(B, c, eff) {\n  let m = 1;\n  for (const k in c.bld || {}) if (c.bld[k] && B.buildings?.[k]?.eff?.[eff]) m *= 1 + (B.buildings[k].eff[eff] - 1) * bldLv(c, k);")
rep("  if (t.type === 'build') return Math.round((B.buildings[t.target]?.cost ?? 0) * (L && city ? 1 + L.build * (lv - 1) : 1) / 10) * 10;",
    "  if (t.type === 'build') return Math.round((B.buildings[t.target]?.cost ?? 0) * (bldLv(city, t.target) + 1) / 10) * 10;")
rep("      if (c.bld?.[t.target]) return fail('Thành đã có công trình này');\n      if (c.bq) return fail(`Đang xây ${B.buildings[c.bq.k].name}`);\n      if (c.level < bd.minLevel) return fail(`Cần thành cấp ${bd.minLevel}`);",
    "      if (bldLv(c, t.target) >= 5) return fail('Công trình đã đạt cấp tối đa');\n      if (c.bq) return fail(`Đang xây ${B.buildings[c.bq.k].name}`);\n      if (c.level <= bldLv(c, t.target)) return fail(`Cần thành cấp ${bldLv(c, t.target) + 1}`);")
rep("      if (c.bld?.[t.target] || c.bq) { refund(st, o); msg = `${who}: không khởi công được ${bd.name}, hoàn ngân lượng`; break; }\n      c.bq = { k: t.target, turns: bd.turns };\n      msg = `${who} khởi công ${bd.name} ở ${cname(D, c.key)} (${bd.turns} lượt)`;",
    "      const nl = bldLv(c, t.target) + 1;\n      if (nl > 5 || nl > c.level || c.bq) { refund(st, o); msg = `${who}: không khởi công được ${bd.name}, hoàn ngân lượng`; break; }\n      c.bq = { k: t.target, turns: bldTurns(bd, nl), lv: nl };\n      msg = `${who} khởi công ${bd.name} cấp ${nl} ở ${cname(D, c.key)} (${bldTurns(bd, nl)} lượt)`;")
rep("      c.bld = c.bld || {}; c.bld[c.bq.k] = 1;\n      if (c.owner) say(c.owner, `${D.cities[c.key].name.vi}: xây xong ${B.buildings[c.bq.k].name}`);",
    "      c.bld = c.bld || {}; c.bld[c.bq.k] = Math.min(5, c.bq.lv || bldLv(c, c.bq.k) + 1);\n      if (c.owner) say(c.owner, `${D.cities[c.key].name.vi}: xây xong ${B.buildings[c.bq.k].name} cấp ${c.bld[c.bq.k]}`);")
rep("const bk = ['market', 'irrigation', 'barracks', 'academy', 'forge'].find(k => B.buildings[k] && !c.bld?.[k] && c.level >= B.buildings[k].minLevel && spare > B.buildings[k].cost * 1.5);",
    "const bk = ['market', 'irrigation', 'barracks', 'academy', 'forge'].find(k => B.buildings[k] && bldLv(c, k) < Math.min(5, c.level) && spare > B.buildings[k].cost * (bldLv(c, k) + 1) * 1.5);")
rep("parts.push({ key: c.key, oid: c.sch, rp: scholarRp(D, c.sch) })",
    "parts.push({ key: c.key, oid: c.sch, rp: scholarRp(D, c.sch) * (1 + (D.balance.buildings.academy.rp || 0) * (bldLv(c, 'academy') - 1)) })")
rep('''      const s = c.bld?.[k] ? 'done' : c.bq?.k === k ? 'wip' : c.level >= b.minLevel ? 'can' : 'lock';
      const sub = s === 'done' ? '✓ Đã xây' : s === 'wip' ? `còn ${c.bq.turns} lượt` : s === 'can' ? `${gi('gold', 'cc')}${fmt(taskCost(B, { type: 'build', target: k }, c))}` : `Cần cấp ${b.minLevel}`;
      return `<button class="bl2 ${s}" ${s === 'can' ? `data-a="pick" data-v="${key}" data-t="build"` : 'disabled'} title="${esc(b.desc)}"><span class="bp" style="background-image:url(${UIP[BLD_P[k]] || ''})"></span><span class="bn">${esc(b.name)}</span><small>${sub}</small></button>`;''',
    '''      const lv = bldLv(c, k), wip = c.bq?.k === k;
      const s = wip ? 'wip' : lv >= 5 ? 'done' : lv < c.level ? 'can' : lv ? 'max' : 'lock';
      const sub = s === 'wip' ? `lên cấp ${c.bq.lv || lv + 1}: ${c.bq.turns} lượt` : s === 'done' ? 'Tối đa' : s === 'can' ? `${gi('gold', 'cc')}${fmt(taskCost(B, { type: 'build', target: k }, c))}` : `Cần thành cấp ${lv + 1}`;
      return `<button class="bl2 ${s}${lv ? '' : ' none'}" ${s === 'can' ? `data-a="pick" data-v="${key}" data-t="build"` : 'disabled'} title="${esc(b.desc)}"><span class="bp" style="background-image:url(${BLD_IMG[k]?.[Math.max(1, lv) - 1] || UIP[BLD_P[k]] || ''})"></span><span class="bn">${esc(b.name)}</span><span class="blv">${lv ? 'Cấp ' + lv : 'Chưa xây'}</span><small>${sub}</small></button>`;''')
rep('''      label = `<div><b>${esc(bd.name)}</b> <small>${fmt(bd.cost)} lượng · ${bd.turns} lượt · cần cấp ${bd.minLevel}</small><br><span>${esc(bd.desc)}${c.bld?.[t] ? ' · đã có' : c.bq?.k === t ? ` · đang xây, còn ${c.bq.turns} lượt` : ''}</span>`;''',
    '''      const lv = bldLv(c, t);
      label = `<div><b>${esc(bd.name)} ${lv < 5 ? `→ cấp ${lv + 1}` : '(tối đa)'}</b> <small>${lv < 5 ? `${fmt(taskCost(B, { type: 'build', target: t }, c))} lượng · ${bldTurns(bd, lv + 1)} lượt` : ''}</small><br><span>${esc(bd.desc)} · hiện cấp ${lv}${c.bq?.k === t ? ` · đang xây, còn ${c.bq.turns} lượt` : ''}</span>`;''')

# ---- stronger gift
rep('"gift":{"name":"Tặng lễ","cost":1000,"att":15,"attCha":0.1,"desc":"Tặng ngân lượng: giao hảo +15 (+0,1 × Uy của sứ giả)"}',
    '"gift":{"name":"Tặng lễ","cost":1000,"att":30,"attCha":0.2,"desc":"Tặng ngân lượng: giao hảo +30 (+0,2 × Uy của sứ giả)","_v108":"v1.08 (Nam): cống tiến tăng giao hảo nhiều hơn (15 + 0,1 × Uy → 30 + 0,2 × Uy)"}')

# ---- duel only after the army has marched: no duel button before; pressing Tấn công may lead to the duel first
rep('''${canDuel ? `<button class="parch-btn duelb${dDone ? ' done' : ''}" data-a="duel-open">${dDone ? (dDone.res === 'won' ? '✓ Thắng đấu' : dDone.res === 'lost' ? '✗ Thua đấu' : '✓ Địch từ chối') : '⚔ Đấu tướng'}</button>` : ''}''', '')
rep("case 'atk-now': doAttackNow(); break;",
    "case 'atk-now': { const g = A.atk, tc = g?.target && st.cities[g.target];\n"
    "      const dd = st.duel && st.duel.turn === st.turn && st.duel.target === g?.target && st.duel.fac === st.player;\n"
    "      if (g && tc?.owner && !dd && g.ids.some(id => duelOk(D, id)) && officersIn(st, g.target, tc.owner).length) { g.march = 1; openDuel(); } else doAttackNow(); break; }\n"
    "    case 'duel-fight': doAttackNow(); break;")
rep('<div class="actions"><button class="parch-btn" data-a="duel-back">Quay lại</button>',
    '<div class="actions">${g.march ? \'<button class="parch-btn" data-a="duel-fight">Không đấu, công thành</button>\' : \'<button class="parch-btn" data-a="duel-back">Quay lại</button>\'}')
rep('<div class="actions"><button class="endturn" data-a="duel-back">Về bảng xuất chinh</button></div>',
    '<div class="actions">${g.march ? \'<button class="endturn" data-a="duel-fight">⚔ Vào trận</button>\' : \'<button class="endturn" data-a="duel-back">Về bảng xuất chinh</button>\'}</div>')
rep("  let h = `<div class=\"ribbon\"><b>⚔ Đấu tướng</b><span>${esc(D.cities[g.target].name.vi)}</span></div>",
    "  let h = `<div class=\"ribbon\"><b>⚔ Đấu tướng</b><span>${g.march ? 'Quân ta đã đến ' : ''}${esc(D.cities[g.target].name.vi)}</span></div>")

rep("const GAME_VER = '1.07';", "const GAME_VER = '1.08';")
end = s.index('</style>\n</head>')
s = s[:end] + r'''
/* ===== v1.08 ===== */
.ci5.c3 { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 6px 6px; }
.ci5.c3 .ct img { height: 50px; width: auto; max-width: 64px; object-fit: contain; }
.acts3.four .ubtn.atk { grid-column: auto; width: 100%; justify-self: stretch; }
.blds2.b3 .bl2 .blv { font: 700 11px/1.1 var(--ui); color: #8a5a14; margin-top: 1px; }
.blds2.b3 .bl2.none .bp { filter: grayscale(.85); opacity: .55; }
.blds2.b3 .bl2.max { border-color: #b8925a; }
.blds2.b3 .bl2.max small, .blds2.b3 .bl2.lock small { color: #8a7458; font-weight: 600; font-size: 10px; }
.tag2.loc { background: linear-gradient(#fbf1d6, #ead6a6) !important; color: #5a3a1a !important; border: 1px solid #c9a24f !important; box-shadow: none !important; text-shadow: none !important; }
.flt2 .fdot, .rib2 .fdot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 5px; vertical-align: 1px; border: 1px solid #fff8; }
@media (max-width: 899px) {
  body:not(.wide) #mapwrap .dgbtn, body:not(.wide) #mapwrap .lybtn, body:not(.wide) #mapwrap .mbtn, body:not(.wide) #mapwrap .apbtn2, body:not(.wide) #mapwrap #ntfbtn, body:not(.wide) #mapwrap .zoom { zoom: .8; }
}
''' + s[end:]
open(sys.argv[3], 'w', encoding='utf8').write(s)
print('ok')
