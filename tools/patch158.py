#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-23: diplomacy can demand a treasure or an officer from another faction ("Đòi bảo vật", "Đòi nhân vật").
Two new envoy actions next to Đòi triều cống / Đòi cắt đất, chosen from a list; same idea as the other demands
(we must be clearly stronger, a yes brings a truce). Officers held prisoner there can be demanded back.
usage: patch158.py <index.html in> <out> <version, e.g. 1.58>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- numbers
rep('"terms":{"goldShare"', '"demandItem":{"name":"Đòi bảo vật","cost":300,"turns":12,"base":0.1,"ratioFrom":1.3,"ratioWeight":0.4,"max":0.8,"failAtt":-15,"okAtt":-10,"tier":[0,0,0.1,0.2],'
    '"desc":"Chọn một món họ đang giữ; đổi lại đình chiến. Món càng quý càng khó, cần ta mạnh hơn hẳn"},'
    '"demandOff":{"name":"Đòi nhân vật","cost":300,"turns":12,"base":0.05,"ratioFrom":1.5,"ratioWeight":0.35,"max":0.7,"failAtt":-20,"okAtt":-15,"talentFrom":60,"talentPer":0.008,"kin":0.15,"spouse":0.25,"captive":0.25,"keep":3,"loy":55,'
    '"desc":"Chọn một người của họ về với ta, hoặc đòi thả tướng ta bị giam; đổi lại đình chiến. Người càng tài càng khó, cần ta mạnh gấp rưỡi"},'
    '"terms":{"goldShare"')

# ---- engine
rep("return { fac, kind }; };", "return { fac, kind, arg: String(target).split(':')[2] || null }; };")
rep("// v0.59: what a demand or an offer with terms is worth\n", """// v1.58 (Nam): a demand for one treasure or one person of theirs; arg = item id or officer id. null = may be demanded, else the reason
const DEMAND_ONE = new Set(['demandItem', 'demandOff']);
const itemFac = (st, k) => { const h = st.items?.[k]; return !h ? null : isVault(h) ? h.slice(2) : st.officers[h]?.st === 'active' ? st.officers[h].fac : null; };
const oursHeld = (st, x, from, to) => x?.st === 'captive' && x.heldBy === from && x.fac === to;
function demandBar(D, st, from, to, kind, arg) {   // from = who gives, to = who demands
  if (kind === 'demandItem') return !ITEM_BY[arg] ? 'Chọn bảo vật' : itemFac(st, arg) !== from ? 'Họ không còn giữ món này' : null;
  const x = st.officers[arg], P = D.balance.diplomacy.demandOff;
  if (!x || !D.officers[arg]) return 'Chọn nhân vật';
  if (oursHeld(st, x, from, to)) return null;
  if (x.st !== 'active' || x.fac !== from) return 'Người này không còn ở đó';
  if (st.factions[from].ruler === arg) return 'Không thể đòi quân chủ';
  if (ageOf(D, st, arg) < WED.age) return `Chưa đủ ${WED.age} tuổi`;
  if (factionOfficers(st, from).length <= P.keep) return 'Họ còn quá ít tướng';
  return null;
}
function demandChance(D, st, from, to, kind, arg, cha) {
  const B = D.balance, P = B.diplomacy, k = P[kind], x = st.officers[arg], back = kind === 'demandOff' && oursHeld(st, x, from, to);
  const ratio = factionPower(st, to) / Math.max(1, factionPower(st, from)), need = back ? 1 : k.ratioFrom;
  if (ratio < need) return 0.02;
  let v = k.base + (ratio - need) * k.ratioWeight + rel(st, from, to).att / 250 + cha / P.chaDiv, dear = 0;   // dear: how much they value it
  if (kind === 'demandItem') dear = k.tier[ITEM_BY[arg].t];
  else if (back) v += k.captive;
  else {
    const R = st.factions[from].ruler;
    dear = Math.max(0, Math.max(...D.officers[arg].s) - k.talentFrom) * k.talentPer;
    dear += wedLink(st, arg, R) === 'spouse' ? k.spouse : isKinR(D, arg, R) ? k.kin : 0;
    v += Math.max(0, 60 - (x.loy ?? 60)) / 200;
  }
  return Math.max(0.02, Math.min(Math.max(0.1, k.max - dear), (v - dear) * techPct(D, to, 'diplo', st)));   // even the strongest lord is refused what is dearest
}
// they said yes: hand it over; returns what happened in words
function demandTake(D, st, from, to, kind, arg, city) {
  if (kind === 'demandItem') {
    const h = st.items[arg], o = !isVault(h) && st.officers[h];
    if (o && h !== st.factions[from].ruler && o.loy != null) o.loy = Math.max(0, o.loy - ITEM_LOY[ITEM_BY[arg].t]);
    st.items[arg] = 'K:' + to; if (st.itemsF) delete st.itemsF[arg]; st.itemsV = (st.itemsV || 0) + 1;
    return { got: `giao ${ITEM_BY[arg].n}`, note: ', cất vào bảo khố' };
  }
  const x = st.officers[arg], n = D.officers[arg].n;
  if (oursHeld(st, x, from, to)) { releaseCaptive(D, st, x); st.offers = (st.offers || []).filter(q => q.oid !== arg); return { got: `thả ${n}`, note: ' về với ta' }; }
  if (x.task) cancelTask(D, st, arg);
  // their treasures stay with the old lord
  for (const k of itemsOf(st, arg)) { st.items[k] = 'K:' + from; if (st.itemsF) delete st.itemsF[k]; st.itemsV = (st.itemsV || 0) + 1; }
  const was = x.city;
  x.fac = to; x.city = city; x.loy = D.balance.diplomacy.demandOff.loy;
  st.wedV = (st.wedV || 0) + 1;
  ensureGovernor(D, st, st.cities[was]);
  return { got: `giao ${n}`, note: `, đến ${cname(D, city)}` };
}
// v0.59: what a demand or an offer with terms is worth
""")
rep("const { fac, kind } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf || !tf.alive",
    "const { fac, kind, arg } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf || !tf.alive")
rep("if (['truce', 'truceGold', 'demandGold', 'demandCity'].includes(kind) && atPeace(st, o.fac, fac)) return fail('Đang hòa hoãn');",
    "if ((['truce', 'truceGold', 'demandGold', 'demandCity'].includes(kind) || DEMAND_ONE.has(kind)) && atPeace(st, o.fac, fac)) return fail('Đang hòa hoãn');\n"
    "      if (DEMAND_ONE.has(kind)) { const no = demandBar(D, st, fac, o.fac, kind, arg); if (no) return fail(no); }")
rep("const { fac, kind } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf?.alive)",
    "const { fac, kind, arg } = parseDiplo(t.target), tf = st.factions[fac], P = B.diplomacy[kind];\n      if (!tf?.alive)")
rep("      if (kind === 'demandGold' || kind === 'demandCity') {\n        const p = diploChance(", """      if (DEMAND_ONE.has(kind)) {
        if (demandBar(D, st, fac, o.fac, kind, arg)) { refund(st, o); msg = `${who}: không còn đòi được nữa, hoàn ngân lượng`; break; }
        const p = demandChance(D, st, fac, o.fac, kind, arg, cha), what = kind === 'demandItem' ? ITEM_BY[arg].n : name(D, arg);
        if (rand(st) < p) {
          const q = demandTake(D, st, fac, o.fac, kind, arg, c.key);
          r.truce = Math.max(r.truce, st.turn + P.turns); r.att = Math.max(-100, r.att + P.okAtt);
          msg = `${tf.name} chịu ${q.got}${q.note}; đình chiến ${P.turns} tháng, giao hảo ${P.okAtt} (${Math.round(p * 100)}%)`;
          other = { fac, text: `Phải ${q.got} cho ${f.name} để đình chiến` };
        } else {
          r.att = Math.max(-100, r.att + P.failAtt);
          msg = `${tf.name} không chịu ${st.officers[arg]?.st === 'captive' ? 'thả' : 'giao'} ${what} (${Math.round(p * 100)}%), giao hảo ${P.failAtt}`;
        }
        break;
      }
      if (kind === 'demandGold' || kind === 'demandCity') {
        const p = diploChance(""")

# ---- screens
rep("demand: ['demandGold', 'demandCity'] };", """demand: ['demandGold', 'demandCity'] };
// v1.58: what the player knows they hold (same rule as elsewhere: hidden until we met them; Thần khí are famous)
function demandList(fid, kind) {
  const { D, st } = A, me = st.player;
  const L = kind === 'demandItem' ? Object.keys(st.items || {}).filter(k => itemFac(st, k) === fid && (ITEM_BY[k].set || (!isVault(st.items[k]) && knownItems(st.items[k]))))
    : Object.values(st.officers).filter(x => (x.st === 'active' && x.fac === fid && knownOff(x.id)) || oursHeld(st, x, fid, me)).map(x => x.id);
  return L.filter(a => !demandBar(D, st, fid, me, kind, a));
}
function demandOpts(fid, kind, env) {
  const { D, st } = A, cha = env ? stat(D, env.id, 'CHA') : 50;
  return demandList(fid, kind).map(a => ({ a, p: demandChance(D, st, fid, st.player, kind, a, cha) })).sort((x, y) => y.p - x.p);
}
function dipPick(v) {
  const { D, st } = A, P = D.balance.diplomacy, env = bestEnvoy(), [fid, kind] = v.split(':'), f = st.factions[fid];
  if (!f?.alive) return;
  if (A.dp?.v !== v) A.dp = { v, s: 'p' };
  const g = A.dp, it = kind === 'demandItem', all = demandOpts(fid, kind, env), peace = atPeace(st, st.player, fid);
  let L = all;
  if (!it && g.s === 'f') L = all.filter(x => isFem(D, x.a));
  else if (!it && g.s !== 'p') L = [...all].sort((x, y) => stat(D, y.a, g.s) - stat(D, x.a, g.s));
  const unk = it ? Object.keys(st.items || {}).filter(k => itemFac(st, k) === fid).length - all.length
    : factionOfficers(st, fid).filter(x => !knownOff(x.id)).length;
  const ratio = factionPower(st, st.player) / Math.max(1, factionPower(st, fid));
  const chk = L.length && env ? checkTask(D, st, env.id, { type: 'diplo', target: `${fid}:${kind}:${L[0].a}` }) : { ok: !!env, reason: 'Không còn tướng rảnh' };
  const stop = peace ? 'Đang hòa hoãn với họ, chưa thể đòi.' : !chk.ok ? chk.reason + '.' : '';
  const row = ({ a, p }) => {
    const go = `data-a="dip" data-v="${fid}:${kind}:${a}" ${stop ? 'disabled' : ''}`, pc = `<em class="dpp${p < 0.1 ? ' lo' : ''}">${Math.round(p * 100)}%</em>`;
    if (it) { const x = ITEM_BY[a], h = st.items[a];
      return `<button class="orow dpr" ${go}><span class="itc t${x.t}"><img src="${ITEM_IMG[a]}" alt=""></span><b>${esc(x.n)}<small>+${ITEM_PLUS[x.t]} ${ITEM_STATN[x.k]} · ${ITEM_TIER[x.t]}</small><small>${isVault(h) ? 'Trong bảo khố' : esc(D.officers[h].n) + ' đang giữ'}</small></b>${pc}</button>`; }
    const o = st.officers[a], back = o.st === 'captive', R = f.ruler, tie = back ? 'tướng ta bị giam' : wedLink(st, a, R) === 'spouse' ? 'phu nhân quân chủ' : isKinR(D, a, R) ? 'người thân quân chủ' : `trung thành ${Math.round(o.loy ?? 0)}`;
    return `<button class="orow dpr" ${go}>${portrait(a)}<b>${esc(D.officers[a].n)}<small>${D.officers[a].s.map((n, i) => `<span class="${g.s === ['CMD', 'STR', 'INT', 'GOV', 'CHA'][i] ? 'hl' : ''}">${['Th', 'Võ', 'Tr', 'Ch', 'Mị'][i]} ${n}</span>`).join(' ')}</small><small>${esc(cname(D, o.city))} · ${tie}</small></b>${pc}</button>`;
  };
  const chips = it ? '' : `<div class="sort2 dps">${[['p', 'Dễ được'], ['CMD', 'Thống'], ['STR', 'Võ'], ['INT', 'Trí'], ['GOV', 'Chính'], ['CHA', 'Mị'], ['f', 'Nữ']].map(([k, l]) => `<button class="${g.s === k ? 'on' : ''}" data-a="dip-s" data-v="${k}">${l}</button>`).join('')}</div>`;
  modal(`<div class="ribbon"><b>${esc(P[kind].name)}</b><span>${esc(f.name)}</span></div>
    <p class="dpn">${stop ? `<b class="bad">${esc(stop)}</b> ` : ''}Ta mạnh gấp <b>${ratio.toFixed(1).replace('.', ',')}</b> lần họ (cần từ ${String(P[kind].ratioFrom).replace('.', ',')}). Tốn ${fmt(P[kind].cost)} lượng. Họ chịu: đình chiến ${P[kind].turns} tháng, giao hảo ${P[kind].okAtt}. Không chịu: giao hảo ${P[kind].failAtt}.</p>${chips}
    <div class="eq-pick dpl">${L.map(row).join('') || `<p class="nt-hint">${it ? 'Chưa biết họ giữ món nào.' : g.s === 'f' ? 'Chưa biết nữ nhân vật nào bên họ.' : 'Không có ai để đòi.'}</p>`}</div>
    ${unk > 0 ? `<p class="dpn">Còn ${unk} ${it ? 'món' : 'người'} chưa rõ, giao chiến với họ mới biết.</p>` : ''}
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
}""")
rep("function dipPct(f, k, env, s) {\n  const { D, st } = A, B = D.balance, P = B.diplomacy;\n", """function dipPct(f, k, env, s) {
  const { D, st } = A, B = D.balance, P = B.diplomacy;
  if (DEMAND_ONE.has(k)) {
    const L = demandOpts(f.id, k, env), no = atPeace(st, st.player, f.id) ? 'Đang hòa hoãn' : !env ? 'Không còn tướng rảnh' : L.length ? '' : k === 'demandItem' ? 'Chưa biết họ giữ món nào' : 'Không có ai để đòi';
    return { ok: !no, reason: no, txt: L.length ? `cao nhất ${Math.round(L[0].p * 100)}%` : '—', p: L[0]?.p || 0 };
  }
""")
rep("""<div class="opts">${DIP_GROUPS[grp].map(k => {""", """<div class="opts">${[...DIP_GROUPS[grp], ...(grp === 'demand' ? DEMAND_ONE : [])].map(k => {""")
rep("""<button class="opt" data-a="dip" data-v="${fid}:${k}" ${r.ok""", """<button class="opt" data-a="${DEMAND_ONE.has(k) ? 'dip-pick' : 'dip'}" data-v="${fid}:${k}" ${r.ok""")
rep("<b>${grp === 'truce' ? 'Đình chiến' : 'Đòi cống'}</b>", "<b>${grp === 'truce' ? 'Đình chiến' : 'Đòi hỏi'}</b>")
rep("${btn('Đòi cống', DIP_GROUPS.demand, 'demand')}", "${btn('Đòi hỏi', [...DIP_GROUPS.demand, ...DEMAND_ONE], 'demand')}")
rep("    case 'dip-sub': dipSub(v); break;\n", "    case 'dip-sub': dipSub(v); break;\n    case 'dip-pick': dipPick(v); break;\n    case 'dip-s': A.dp.s = v; dipPick(A.dp.v); { const l = $('#modal .dpl'); if (l) l.scrollTop = 0; } break;\n")
# wide layout: two more small buttons
rep("${DIPLO_ICON[k]}${p}</button>`;\n    }).join('');", """${DIPLO_ICON[k]}${p}</button>`;
    }).join('') + [['demandItem', '📜🗡️'], ['demandOff', '📜👤']].map(([k, i]) => `<button class="mini" data-a="dip-pick" data-v="${f.id}:${k}" title="${esc(P[k].name)}">${i}</button>`).join('');""")
# from a treasure's page and from an officer's card
rep("""  h += `<div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`;
  modal(h);
}
function giveItem(""", """  const hf = itemFac(st, k), ask = hf && hf !== st.player && st.factions[hf]?.alive && demandList(hf, 'demandItem').includes(k);
  h += `<div class="actions"><button class="parch-btn" data-a="close">Đóng</button>${ask ? `<button class="endturn" data-a="dip-pick" data-v="${hf}:demandItem">Đòi bảo vật</button>` : ''}</div>`;
  modal(h);
}
function giveItem(""")
rep("""${traitHtml(oid)}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`;
  modal(h); $('#modal').classList.add('ocm');""", """${traitHtml(oid)}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button>${(hf => hf && hf !== st.player && st.factions[hf]?.alive && demandList(hf, 'demandOff').includes(oid) ? `<button class="endturn" data-a="dip-pick" data-v="${hf}:demandOff">Đòi nhân vật</button>` : '')(o?.st === 'captive' ? o.heldBy : o?.fac)}</div>`;
  modal(h); $('#modal').classList.add('ocm');""")
rep("{ const { fac, kind } = parseDiplo(t.target); s = D.balance.diplomacy[kind].name + ' → ' + A.st.factions[fac].name; }",
    "{ const { fac, kind, arg } = parseDiplo(t.target); s = D.balance.diplomacy[kind].name + (arg ? ' ' + (ITEM_BY[arg]?.n || D.officers[arg]?.n || '') : '') + ' → ' + A.st.factions[fac].name; }")
rep("Ngoại giao (tặng ngân lượng, đình chiến, đồng minh).</li>", "Ngoại giao (tặng ngân lượng, đình chiến, đồng minh, đòi triều cống, đất, bảo vật hoặc nhân vật).</li>")
rep(".eq-pick .orow { display: flex;", """.dpn { margin: 6px 0; font-size: 14px; line-height: 1.35; } .dpn .bad { color: #a3261a; }
.sort2.dps { margin: 4px 0 6px; flex-wrap: nowrap; } .sort2.dps button { flex: 1 1 auto; padding: 6px 2px; white-space: nowrap; }
.orow.dpr { color: #3d2a1b; border: 0; border-bottom: 1px solid #e0cba3; background: none; } .orow.dpr:disabled { opacity: .5; }
.orow.dpr .pt { width: 46px; height: 46px; flex: none; } .orow.dpr b { flex: 1; min-width: 0; font-size: 16px; line-height: 1.2; white-space: normal; } .orow.dpr b small { font-size: 12.5px; font-weight: 500; color: #6c5434; overflow: hidden; text-overflow: ellipsis; }
.orow.dpr .hl { color: #8c1e10; font-weight: 700; } .orow.dpr .dpp { font-style: normal; font-weight: 700; font-size: 17px; color: #2f7d1e; } .orow.dpr .dpp.lo { color: #a3261a; }
.eq-pick .orow { display: flex;""")
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
