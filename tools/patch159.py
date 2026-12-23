#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-23: Đô đốc / automatic mode lend the ruler's wives, rest after a stay, faithful and greedy men, requests of officers
and women, governors below 50 loyalty are bought or break away, a Đô đốc breaks away with all his cities. Grown-ups only (WED.age).
usage: patch159.py <index.html in> <out> <version>   (engine code: tools/dat159/engine.js)"""
import json
import re
import sys
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- ages: year - birth year can be one too many before the birthday, so 19 makes sure of 18; no birth year = not eligible
rep('const WED = { age: 18,', 'const WED = { age: 19,')
rep("(D.officers[id]?.b == null ? 30 : st.year - D.officers[id].b)", "(D.officers[id]?.b == null ? 0 : st.year - D.officers[id].b)")
rep("y - D.officers[w].b >= WED.age && W && W.st !== 'dead' && D.officers[h])", "[h, w].every(x => D.officers[x]?.b != null && y - D.officers[x].b >= WED.age) && W && W.st !== 'dead')")
rep("if (m && st.mar && !st.mar[p.id] && S.start.year - d.b >= WED.age)", "if (m && st.mar && !st.mar[p.id] && [m[0], m[1]].every(x => D.officers[x]?.b != null && S.start.year - D.officers[x].b >= WED.age))")

# ---- engine: replaces the v1.52 block
a = s.index("// v1.52 (Nam): the ruler sends one of his wives to an officer")
b = s.index("function oathCheck(D, st, id) {")
sys.path.insert(0, str(Path(__file__).parent / 'dat159'))
from buffs import B, LABEL, MORE  # noqa: E402
data = json.JSONDecoder().raw_decode(s, s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__='))[0]
women = {o['n']: o['id'] for o in data['officers']['officers'] if o.get('f')}
assert not set(B) - set(women), set(B) - set(women)
print('women without their own gift (they get a spare one):', sorted(set(women) - set(B)))
gifts = {women[n]: [g, t, {k.rstrip('_'): v for k, v in e.items()}] for n, (g, t, e) in B.items()}
for what in (lambda g: g[0], lambda g: tuple(sorted(g[2]))):
    assert len({what(g) for g in gifts.values()}) == len(gifts), 'two women share a gift'
assert all(k in LABEL for g in gifts.values() for k in g[2])
eng = (Path(__file__).parent / 'dat159' / 'engine.js').read_text(encoding='utf-8')
eng += (Path(__file__).parent / 'dat159' / 'lines.js').read_text(encoding='utf-8')
for k, v in (('__GIFTS__', gifts), ('__GIFT_TXT__', LABEL), ('__GIFT_MORE__', MORE)):
    eng = eng.replace(k, json.dumps(v, ensure_ascii=False))
s = s[:a] + eng + s[b:]
# the gifts work through the effects of Quốc sách; 'lead' only for the army she rides with
rep("H = harem(D, st, fid);\n  if (!S.length && !H.key) return E;", "H = harem(D, st, fid), G = giftE(D, st, fid);\n  if (!S.length && !H.key && !G.key) return E;")
rep("const key = S.join(',') + '|' + H.key, hit", "const key = S.join(',') + '|' + H.key + '|' + G.key, hit")
rep("  for (const [k, v] of Object.entries(H.E)) if (v) E2[k] = (E2[k] || 0) + v;\n", "  for (const X of [H.E, G.E]) for (const [k, v] of Object.entries(X)) if (v) E2[k] = (E2[k] || 0) + v;\n")
rep("harem(D, st, st.officers[oid].fac).tre) *", "harem(D, st, st.officers[oid].fac).tre + (giftE(D, st, st.officers[oid].fac).E.tre || 0) / 100) *")
rep("const valorMul = (D, ids) => 1 + Math.min(0.06, 0.03 * (ids || []).filter(id => hasTrait(D, id, 'anh')).length);", "const valorMul = (D, ids) => 1 + Math.min(0.06, 0.03 * (ids || []).filter(id => hasTrait(D, id, 'anh')).length) + Math.min(GIFT_LEAD, (ids || []).reduce((a, id) => a + (giftOf(D, id)?.[2].lead || 0), 0)) / 100;")
rep("const wedTr = id => traitsOf(A.D, id).map(t => FTRAIT[t][0]).join(', ');", "const wedTr = id => giftOf(A.D, id)?.[0] || '';")
rep("...traitsOf(D, w).map(t => `${FTRAIT[t][0]}: ${FTRAIT[t][1].toLowerCase()}`)", "...[giftOf(D, w)].filter(Boolean).map(g => `${g[0]}: ${giftText(g)}`)")
rep("if (husbandOf(st, o.id) === f.ruler) { o.loy = 100; continue; }", "if (husbandOf(st, o.id) === f.ruler) { o.loy = wifeLoy(st, o); continue; }")
rep("  st.mar[w] = h; st.wedV = (st.wedV || 0) + 1; if (!p.ruler)", "  if (p.ex) W.exh = p.ex;\n  H.metT = st.turn;\n  st.mar[w] = h; st.wedV = (st.wedV || 0) + 1; if (!p.ruler)")
rep("  wedMonth(D, st, say);\n  strayFix(D, st, say);", "  wedMonth(D, st, say);\n  lendMonth(D, st, say);\n  rebelMonth(D, st, say);\n  strayFix(D, st, say);")
rep("  st.offers = (st.offers || []).filter(x => x.turn >= st.turn - 1);", "  st.offers = (st.offers || []).filter(x => x.turn >= st.turn - 1 || x.kind === 'lend');")
rep("    planFaction(D, st, P, { ...B.delegation.focus[d.focus] }, {", "    if (st.lendOk !== false) lendAuto(D, st, P, new Set(d.cities), 2, D.officers[d.officer].n);\n    planFaction(D, st, P, { ...B.delegation.focus[d.focus] }, {")
rep("    if (rest.length && B.tech) aiScholars(D, st, P, new Set(rest));", "    if (rest.length && st.lendOk !== false) lendAuto(D, st, P, new Set(rest), 2, 'Tự động');\n    if (rest.length && B.tech) aiScholars(D, st, P, new Set(rest));")
rep("  if (!x) return null;\n  if (x.kind === 'join') {", """  if (!x) return null;
  if (x.kind === 'lend') {
    const a = lendAnswer(D, st, x, yes);
    if (!a.keep) st.offers.splice(i, 1);
    return { ...x, msg: a.msg, said: a.said };
  }
  if (x.kind === 'join') {""")
rep("  if (o.kind === 'join') return `${o.by ?", "  if (o.kind === 'lend') return askText(D, o);\n  if (o.kind === 'join') return `${o.by ?")
rep("      if (o.id === f.ruler || o.loy >= B.loyalty.leaveBelow) continue;", "      if (o.id === f.ruler || o.loy >= B.loyalty.leaveBelow || mayRebel(st, o)) continue;")
rep("  if (o.gr) { if (st.turn < o.gr.t) v -= o.gr.v; else delete o.gr; }", "  if (o.gr) { if (st.turn < o.gr.t) v -= o.gr.v; else delete o.gr; }\n  v -= heartLack(D, st, o);")
rep("if (o.loy > target) o.loy = Math.max(target, o.loy - L.driftStep * (kin ? 0.5 : 1));", "if (o.loy > target) o.loy = Math.max(target, o.loy - (L.driftStep + (o.gr ? 1 : 0)) * (kin ? 0.5 : 1));")
# a bribed governor below 50 brings his city along
rep("""        const from = x.city;
        x.fac = o.fac; x.city = c.key; x.loy = B.loyalty.bribedStart;
        ensureGovernor(D, st, st.cities[from]);
        msg = `${who} mua chuộc được ${name(D, x.id)} của ${st.factions[lf].name} (${Math.round(p * 100)}%)`;
        other = { fac: lf, text: `${name(D, x.id)} bị ${f.name} mua chuộc, bỏ sang địch` };
""", """        const from = x.city, fc = st.cities[from], town = fc.owner === lf && fc.gov === x.id && x.loy < REBEL.below && !rulerIn(st, fc) && factionCities(st, lf).length > 1;
        if (town) turnCity(D, st, fc, x, o.fac);
        else { x.fac = o.fac; x.city = c.key; x.loy = B.loyalty.bribedStart; ensureGovernor(D, st, fc); }
        msg = `${who} mua chuộc được ${name(D, x.id)} của ${st.factions[lf].name} (${Math.round(p * 100)}%)${town ? `, ${cname(D, from)} theo về ta` : ''}`;
        other = { fac: lf, text: `${name(D, x.id)} bị ${f.name} mua chuộc, bỏ sang địch${town ? `, mất ${cname(D, from)}` : ''}` };
""")

# ---- UI
css = '.sc-s{display:flex;gap:10px;align-items:center;margin:8px 0}.sc-s>:first-child{flex:none;width:52px;height:52px}.sc-s p{flex:1;margin:0;padding:8px 10px;border:1px solid #b98d4a;border-radius:4px 12px 12px 12px;background:rgba(255,250,232,.6);line-height:1.45}.sc-s p b{display:block;color:#7a1f12}.sc-n{margin:8px 0;font-style:italic;text-align:center}.sc-r{margin:10px 0;padding-top:8px;border-top:1px solid #b98d4a;font-weight:700;text-align:center}'
k = s.index('</style>', s.index('.wd-p'))
s = s[:k] + css + '\n' + s[k:]
rep("    const yes = o.kind === 'join' ? true :", "    const yes = o.kind === 'lend' ? o.mode !== 'ask' || (st.officers[o.h]?.loy ?? 0) < LEND.keep : o.kind === 'join' ? true :")
rep("  const i = (st.offers || []).findIndex(o => !o.seen && o.turn >= st.turn - 1 && st.factions[o.from]?.alive);\n  if (i < 0) return;\n",
    """  const i = (st.offers || []).findIndex(o => !o.seen && o.turn >= st.turn - 1 && st.factions[o.from]?.alive);
  if (i < 0) return;
  if (st.offers[i].kind === 'lend') { st.offers[i].seen = true; return openLendOffer(i); }
""")
rep("const txt = o.kind === 'join' ? esc(offerText(D, st, o))", "const txt = o.kind === 'join' || o.kind === 'lend' ? esc(offerText(D, st, o))")
rep('<div class="ot"><b>${esc(f.name)}</b> ${txt}</div>', '<div class="ot">${o.kind === \'lend\' ? \'\' : `<b>${esc(f.name)}</b> `}${txt}</div>')
a = s.index("function lendBtn(w) {")
b = s.index("// ---- v1.52 (Nam): Chiêu hiền page")
s = s[:a] + """function lendBtn(w) {
  const { D, st } = A, h = lendOf(st, w), c = lendWifeCheck(D, st, w), left = restLeft(st, w);
  if (h) return '<span class="tag2 busy">Tháng sau về</span>';
  if (left) return `<span class="tag2 busy">Tĩnh dưỡng ${left} tháng</span>`;
  return c.ok ? `<button class="mini red" data-a="lend-pick" data-v="${w}">Cho mượn vợ</button>` : '<span class="tag2 busy">Bận việc</span>';
}
const heartOf = id => { const { D, st } = A, l = lovedBy(D, st, id); return isFaithful(D, id) ? `Chung thủy${l ? ` với ${esc(D.officers[l].n)}` : ''}` : 'Tham lam'; };
function openLendPick(w) {
  const { D, st } = A, n = id => esc(D.officers[id].n), c = lendWifeCheck(D, st, w);
  if (!c.ok) return toast(c.reason);
  const L = factionOfficers(st, st.player).filter(o => lendCheck(D, st, w, o.id).ok).sort((a, b) => (a.loy ?? 0) - (b.loy ?? 0)), left = LEND.per - (st.officers[w].rw || 0) % LEND.per;
  modal(`<div class="ribbon"><b>${n(w)}</b><span>Cho mượn vợ 1 tháng</span></div><p class="nt-hint">${left === 1 ? 'Lần này nàng được cộng điểm' : `Còn ${left} lần nữa nàng được cộng điểm`} một chỉ số ngẫu nhiên, tướng càng giỏi cộng càng nhiều. Tướng Võ từ ${LEND.strong} có thể khiến nàng kiệt sức, phải tĩnh dưỡng ${LEND.rest} tháng, bù lại Võ tăng nhiều.</p>
    <div class="wd-l">${L.map(o => wedRow(o.id, `Trung thành ${Math.round(o.loy ?? 0)} · Võ ${stat(D, o.id, 'STR')}<br>${esc(D.cities[o.city].name.vi)} · ${heartOf(o.id)}${left === 1 ? ` · nàng +${lendPts(D, o.id)}` : ''}`, `<button class="mini red" data-a="lend-go" data-v="${w}" data-h="${o.id}">${(o.loy ?? 0) >= 100 ? 'Cho mượn' : `+${Math.min(lendGain(D, st, w, o.id), Math.ceil(100 - (o.loy ?? 0)))}`}</button>`)).join('') || '<p class="nt-hint">Không có tướng nào phù hợp.</p>'}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function lendGo(w, h) {
  const { D, st } = A, c = lendCheck(D, st, w, h);
  if (!c.ok) return toast(c.reason);
  const q = { mode: 'lend', w, h }, said = yesLines(D, st, q), t = lendText(D, doLend(D, st, w, h), w, h);
  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: t });
  closeModal(); if (A.sheet) A.sheet.keepScroll = true; draw(); saveGame(st, 'auto'); openScene(q, said, t);
}
// what they say to each other, then the result
const sceneSay = (id, t) => (id ? `<div class="sc-s">${portrait(id)}<p><b>${esc(A.D.officers[id].n)}</b>${esc(t)}</p></div>` : `<p class="sc-n">${esc(t)}</p>`);
function openScene(q, said, t) {
  modal(`<div class="ribbon"><b>${{ lend: 'Cho mượn vợ 1 tháng', wed: 'Xin cưới vợ', wish: 'Nữ nhân tỏ lòng', ask: 'Xin mượn vợ' }[q.mode]}</b></div>${said.map(x => sceneSay(...x)).join('')}<p class="sc-r">${esc(t)}</p><div class="actions"><button class="endturn" data-a="scene-ok">Tiếp tục</button></div>`);
}
// an officer or a woman asks; the player decides (no answer = refused)
function openLendOffer(i) {
  const { D, st } = A, q = st.offers[i], n = id => esc(D.officers[id].n), who = q.mode === 'wish' ? q.w : q.h, H = st.officers[q.h], c = askCheck(D, st, q);
  const yes = q.mode === 'wed' ? `Nhận lời: tốn ${fmt(WED.grant)} lượng, hai người thành thân, trung thành ${n(q.h)} tăng.` : `Nhận lời: nàng sang phủ ${n(q.h)} một tháng rồi trở về, trung thành ${n(q.h)} +${Math.max(0, Math.min(lendGain(D, st, q.w, q.h), Math.ceil(100 - (H.loy ?? 0))))}.`;
  modal(`<div class="ribbon"><b>${q.mode === 'wed' ? 'Xin cưới vợ' : q.mode === 'wish' ? 'Nữ nhân tỏ lòng' : 'Xin mượn vợ'}</b><span>${heartOf(q.h)}</span></div>
    <div class="wd-p"><div>${portrait(q.h)}<b>${n(q.h)}</b><small>Trung thành ${Math.round(H.loy ?? 0)} · Võ ${stat(D, q.h, 'STR')}</small></div><i>❀</i><div>${portrait(q.w)}<b>${n(q.w)}</b><small>Mị ${miOf(D, q.w)} · ${wedSt(q.w)}</small></div></div>
    ${sceneSay(who, askLine(D, st, q))}<ul class="wd-e">${c.ok ? `<li>${yes}</li><li>Từ chối hoặc để trôi qua tháng này: trung thành ${n(who)} −${LEND.refuse}.</li>` : `<li>${esc(c.reason)}</li>`}</ul>
    <div class="actions"><button class="parch-btn" data-a="offer" data-v="${i}:0">Từ chối</button><button class="endturn" data-a="offer" data-v="${i}:1">Nhận lời</button></div>`);
}
""" + s[b:]
rep("Cứ ${LEND.per} lần, nàng được +1 một chỉ số ngẫu nhiên.</p>", "Cứ ${LEND.per} lần, nàng được cộng 1 đến 4 điểm một chỉ số ngẫu nhiên, tướng càng giỏi cộng càng nhiều.</p>")
rep("function traitHtml(id) { const L = traitsOf(A.D, id); return L.length ? `<p class=\"ro-tr\">${L.map(t => `<b>❀ ${FTRAIT[t][0]}</b> ${FTRAIT[t][1]}`).join('<br>')}</p>` : ''; }", """function traitHtml(id) {
  const d = A.D.officers[id];
  if (d && !d.f) { const l = A.st && lovedBy(A.D, A.st, id); return `<p class="ro-tr"><b>❀ ${isFaithful(A.D, id) ? 'Chung thủy' : 'Tham lam'}</b> ${isFaithful(A.D, id) ? `Chỉ yêu một người${l ? `: ${esc(A.D.officers[l].n)}` : ''}` : 'Thích nhiều người đẹp khác nhau, chóng chán'}</p>`; }
  const g = giftOf(A.D, id);
  return g ? `<p class="ro-tr"><b>❀ ${g[0]}</b> ${giftText(g)}</p>` : '';
}""")
rep("  h += `<div class=\"sec2\"><div class=\"rib2\">Đô đốc <small>${L.length}/${B.delegation.max}</small></div>`;", """  h += `<div class="sec2"><div class="rib2">Quyết định thay quân chủ</div><div class="dg2"><span class="p">${ntIco('flag')}</span><span class="t"><b>Cho mượn vợ, trả lời thỉnh cầu</b><small>${st.lendOk === false ? 'Quân chủ tự quyết' : 'Đô đốc hoặc Tự động quyết ở thành họ quản'}</small></span><span class="b"><button class="sw2${st.lendOk === false ? '' : ' on'}" data-a="lend-ok" aria-label="Bật tắt cho Đô đốc quyết định"></button></span></div></div>`;
  h += `<div class="sec2"><div class="rib2">Đô đốc <small>${L.length}/${B.delegation.max}</small></div>`;""")
rep("if (document.querySelector('#modal .ribbon')) closeModal(); draw(); showOffers(); break; }", "if (document.querySelector('#modal .ribbon')) closeModal(); draw(); if (x?.said) openScene(x, x.said, x.msg); else showOffers(); break; }\n    case 'scene-ok': closeModal(); draw(); showOffers(); break;")
rep("const x = answerOffer(D, st, +i, y === '1'); if (x) toast(", "const x = answerOffer(D, st, +i, y === '1'); if (x && !x.said) toast(")
rep("    case 'lend-pick': openLendPick(v); break;", "    case 'lend-ok': st.lendOk = st.lendOk === false; draw(); break;\n    case 'lend-pick': openLendPick(v); break;")
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
