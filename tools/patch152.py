#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-22: Chiêu hiền and Kết bái as tiles in the bottom bar; the ruler marries without waiting;
a wife of the ruler can be sent as a reward to an officer for one month (+3 loyalty; every third time she gains +1 in a random stat).
usage: patch152.py <index.html in> <out> <version, e.g. v1.52>   (tiles: tools/img152)"""
import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- engine
rep("base = D.officers[oid].s[si], nv = Math.max(-GROW.cap, Math.min(GROW.cap, x.g[si] + dv));",
    "base = D.officers[oid].s[si], nv = dv > 0 ? Math.max(x.g[si], Math.min(GROW.cap, x.g[si] + dv)) : Math.max(-GROW.cap, x.g[si] + dv);")
rep("const miOf = (D, id) => D.officers[id].s[STAT.CHA];",
    "const miOf = (D, id) => D.officers[id].s[STAT.CHA] + (CUR_ST?.officers?.[id]?.g?.[STAT.CHA] || 0);")
rep("wivesOf(st, f.ruler).filter(id => st.officers[id].st === 'active' && st.officers[id].fac === fid)",
    "wivesOf(st, f.ruler).filter(id => st.officers[id].st === 'active' && st.officers[id].fac === fid && !lendOf(st, id))")
rep("  st.mar[w] = h; st.wedV = (st.wedV || 0) + 1; st.wedT = st.turn;\n",
    "  st.mar[w] = h; st.wedV = (st.wedV || 0) + 1; if (!p.ruler) st.wedT = st.turn;   // v1.52 (Nam): the ruler marries as often as he likes\n")
rep("function oathCheck(D, st, id) {", """// v1.52 (Nam): the ruler sends one of his wives to an officer for a month as a reward; she is back the month after.
// st.lend [[wife, officer]] = away this month, o.rw = how many times she was sent
const LEND = { loy: 3, per: 3 };
const lendOf = (st, w) => (st?.lend || []).find(x => x[0] === w)?.[1] || null;
function lendWifeCheck(D, st, w) {
  const W = st.officers[w], f = st.factions[W?.fac], no = reason => ({ ok: false, reason });
  if (!f || W.st !== 'active' || husbandOf(st, w) !== f.ruler || st.officers[f.ruler].fac !== f.id) return no('Nàng không ở trong hậu cung');
  if (ageOf(D, st, w) < WED.age) return no('Chưa đến tuổi');
  if (lendOf(st, w)) return no('Tháng sau mới về');
  if (W.task) return no('Tháng này đã có việc');
  return { ok: true };
}
function lendCheck(D, st, w, h) {
  const c = lendWifeCheck(D, st, w), H = st.officers[h], no = reason => ({ ok: false, reason });
  if (!c.ok) return c;
  const R = st.factions[st.officers[w].fac].ruler;
  if (!H || H.st !== 'active' || H.fac !== st.officers[w].fac || h === R || isFem(D, h)) return no('Phải là tướng của ta');
  if (ageOf(D, st, h) < WED.age) return no('Tướng chưa đến tuổi');
  if (kinMap(D).get(h)?.get(w) === 'blood' || ancestorsOf(D, w).includes(h) || ancestorsOf(D, h).includes(w)) return no('Hai người là thân tộc');
  if (ancestorsOf(D, h).includes(R) || ancestorsOf(D, R).includes(h)) return no('Trái luân thường');
  if ((H.loy ?? 0) >= 100) return no('Trung thành đã tối đa');
  return { ok: true };
}
function doLend(D, st, w, h) {
  const W = st.officers[w], H = st.officers[h], r = { loy: 0, si: -1 }, was = H.loy ?? 0;
  H.loy = Math.min(100, was + LEND.loy); r.loy = Math.round((H.loy - was) * 10) / 10;
  (st.lend = st.lend || []).push([w, h]);
  W.task = { type: 'lend', target: h, from: W.city, done: true };
  W.rw = (W.rw || 0) + 1;
  if (W.rw % LEND.per === 0) {
    W.g = W.g || [0, 0, 0, 0, 0];
    const can = [0, 1, 2, 3, 4].filter(i => D.officers[w].s[i] + W.g[i] < 100);
    if (can.length) { r.si = can[Math.floor(rand(st) * can.length)]; W.g[r.si]++; }
  }
  st.wedV = (st.wedV || 0) + 1;
  return r;
}
function lendBack(D, st, say) {
  if (!st.lend?.length) return;
  for (const [w] of st.lend) { const W = st.officers[w]; if (W?.st === 'active' && W.fac && husbandOf(st, w) === st.factions[W.fac]?.ruler) say(W.fac, `${D.officers[w].n} đã trở về hậu cung`); }
  st.lend = []; st.wedV = (st.wedV || 0) + 1;
}
function oathCheck(D, st, id) {""")
rep("    if (st.kids.length >= WED.kidMax || !act(w)", "    if (st.kids.length >= WED.kidMax || lendOf(st, w) || !act(w)")
rep("  // computer rulers marry or give away single women of their court now and then\n",
    "  lendBack(D, st, say);\n  // computer rulers marry or give away single women of their court now and then\n")

# ---- task labels
rep("  fought: ['⚔️', 'Đã xuất chinh'], study:", "  fought: ['⚔️', 'Đã xuất chinh'], lend: ['🎁', 'Ban thưởng'], study:")
rep("  if (t.done && t.type !== 'fought' && t.type !== 'study') s", "  if (t.done && t.type !== 'fought' && t.type !== 'study' && t.type !== 'lend') s")
rep("fought: 'war', attack: 'war', move: 'go'", "lend: 'off', fought: 'war', attack: 'war', move: 'go'")
rep("  diplo: 'diplo', fought: 'attack', study: 'study',", "  diplo: 'diplo', lend: 'reward', fought: 'attack', study: 'study',")

# ---- pages
rep("k === 'world' || k === 'harem' ? ntPage(k)", "k === 'world' || k === 'harem' || k === 'oath' || k === 'talent' ? ntPage(k)")
rep("ntTabs([['harem', 'Hậu cung'], ['grant', 'Ban hôn'], ['oath', 'Kết nghĩa']], tab) + '<div class=\"nt-body\">' + haremPage(tab) + '</div>'; }",
    """ntTabs([['harem', 'Hậu cung'], ['grant', 'Ban hôn']], tab) + '<div class="nt-body">' + haremPage(tab) + '</div>'; }
    if (k === 'oath') return ntHead('KẾT BÁI') + '<div class="nt-body">' + haremPage('oath') + '</div>';
    if (k === 'talent') return ntHead('CHIÊU HIỀN') + '<div class="nt-body">' + talentPage() + '</div>';""")
rep("const wedReady = cost => { const st = A.st; if (st.wedT === st.turn) { toast('Tháng này đã có hôn lễ'); return false; }",
    "const wedReady = (cost, ruler) => { const st = A.st; if (!ruler && st.wedT === st.turn) { toast('Tháng này đã ban hôn rồi'); return false; }")
rep("  if (!wedReady(cost)) return;", "  if (!wedReady(cost, f.ruler === h)) return;")
rep("Tháng này đã có hôn lễ, sang tháng mới tổ chức tiếp được.", "Tháng này đã ban hôn, sang tháng mới ban hôn tiếp được.")
rep(": '<small>Cưới phu nhân để hậu cung giúp sức cho quân chủ và cả thế lực.</small>'}</div></div>${wait}",
    ": '<small>Cưới phu nhân để hậu cung giúp sức cho quân chủ và cả thế lực.</small>'}</div></div>")
rep("""here ? `<small class="ocity">${esc(D.cities[o.city].name.vi)}</small>` : '<span class="tag2 busy">Xa cách</span>'); }).join('')}</div>` : ''}""",
    """here ? lendBtn(w) : '<span class="tag2 busy">Xa cách</span>'); }).join('')}<p class="nt-hint">Ban thưởng: nàng sang phủ tướng một tháng rồi trở về, tướng ấy trung thành +${LEND.loy}. Cứ ${LEND.per} lần, nàng được +1 một chỉ số ngẫu nhiên.</p></div>` : ''}""")
rep("return wedRow(w, `Mị ${miOf(D, w)} · ${wedTr(w)}`, here", "return wedRow(w, `Mị ${miOf(D, w)} · ${wedTr(w)}<br>${lendOf(st, w) ? `Ở phủ ${esc(D.officers[lendOf(st, w)].n)}` : esc(D.cities[o.city].name.vi)}${o.rw ? ` · ban thưởng ${o.rw} lần` : ''}`, here")
rep("function openWedPick(h) {", """// v1.52 (Nam): a wife of the ruler as a reward for an officer
function lendBtn(w) {
  const { D, st } = A, h = lendOf(st, w), c = lendWifeCheck(D, st, w);
  if (h) return `<span class="tag2 busy">Tháng sau về</span>`;
  return c.ok ? `<button class="mini red" data-a="lend-pick" data-v="${w}">Ban thưởng</button>` : '<span class="tag2 busy">Bận việc</span>';
}
function openLendPick(w) {
  const { D, st } = A, n = id => esc(D.officers[id].n), c = lendWifeCheck(D, st, w);
  if (!c.ok) return toast(c.reason);
  const L = factionOfficers(st, st.player).filter(o => lendCheck(D, st, w, o.id).ok).sort((a, b) => (a.loy ?? 0) - (b.loy ?? 0)), left = LEND.per - (st.officers[w].rw || 0) % LEND.per;
  modal(`<div class="ribbon"><b>${n(w)}</b><span>Ban thưởng 1 tháng</span></div><p class="nt-hint">${left === 1 ? 'Lần này nàng được +1 một chỉ số ngẫu nhiên.' : `Còn ${left} lần nữa nàng được +1 một chỉ số ngẫu nhiên.`}</p>
    <div class="wd-l">${L.map(o => wedRow(o.id, `Trung thành ${Math.round(o.loy ?? 0)} · ${esc(D.cities[o.city].name.vi)}`, `<button class="mini red" data-a="lend-go" data-v="${w}" data-h="${o.id}">+${Math.min(LEND.loy, Math.ceil(100 - (o.loy ?? 0)))}</button>`)).join('') || '<p class="nt-hint">Mọi tướng đều đã trung thành tối đa.</p>'}</div>
    <div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`);
}
function lendGo(w, h) {
  const { D, st } = A, c = lendCheck(D, st, w, h);
  if (!c.ok) return toast(c.reason);
  const r = doLend(D, st, w, h), t = `Ban thưởng ${D.officers[w].n} cho ${D.officers[h].n} một tháng, trung thành ${D.officers[h].n} +${r.loy}` + (r.si >= 0 ? `; ${D.officers[w].n} ${STATN_VI[r.si]} +1` : '');
  (st.nowLog = st.nowLog || []).push({ fac: st.player, text: t });
  closeModal(); if (A.sheet) A.sheet.keepScroll = true; draw(); saveGame(st, 'auto'); toast(t, 3500);
}
// ---- v1.52 (Nam): Chiêu hiền page: everyone we can persuade now, each with our best idle officer for it
function talentBest(t) {
  const { D, st } = A;
  let id = null, p = -1, reason = 'Hết tướng rảnh';
  for (const o of factionOfficers(st, st.player)) {
    if (o.task || st.cities[o.city]?.owner !== st.player) continue;
    const c = checkTask(D, st, o.id, { type: 'persuade', target: t });
    if (!c.ok) { reason = c.reason; continue; }
    const q = persuadeChance(D, st, o.id, t);
    if (q > p) { p = q; id = o.id; }
  }
  return { id, p, reason };
}
function talentPage() {
  const { D, st } = A, all = Object.values(st.officers);
  const row = o => ({ o, b: talentBest(o.id), m: Math.max(...D.officers[o.id].s) }), ord = (a, b) => !!b.b.id - !!a.b.id || b.m - a.m;
  const free = all.filter(o => o.st === 'free' && o.known.includes(st.player) && inReach(D, st, st.player, o.city)).map(row).sort(ord);
  const cap = all.filter(o => o.st === 'captive' && o.heldBy === st.player).map(row).sort(ord);
  const html = ({ o, b }) => {
    const wait = (o.cd[st.player] || 0) - st.turn, n = D.officers[o.id].s;
    return wedRow(o.id, `${n.map((v, i) => `${['Th', 'Võ', 'Tr', 'Ch', 'Mị'][i]} ${v}`).join(' · ')}<br>${esc(D.cities[o.city].name.vi)}${o.st === 'captive' ? ` · trung thành ${Math.round(o.loy ?? 0)}` : ''}${b.id ? `<br>${esc(D.officers[b.id].n)} đi · cơ hội ${Math.round(b.p * 100)}%` : ''}`,
      b.id ? `<button class="mini red" data-a="talent-go" data-v="${o.id}">Chiêu hiền</button>` : `<span class="tag2 busy">${wait > 0 ? `Chờ ${wait} tháng` : esc(b.reason === 'Hết tướng rảnh' ? b.reason : 'Chưa được')}</span>`);
  };
  return `<div class="sec2"><div class="rib2">Nhân tài tại dã <small>${free.length} người</small></div>${free.map(html).join('') || '<p class="nt-hint">Chưa dò ra ai. Giao việc Tìm kiếm trong thành để tìm nhân tài.</p>'}</div>
    <div class="sec2"><div class="rib2">Tù binh <small>${cap.length} người</small></div>${cap.map(html).join('') || '<p class="nt-hint">Không giam giữ ai.</p>'}</div>`;
}
function talentGo(t) {
  const { D, st } = A, b = talentBest(t);
  if (!b.id) return toast(b.reason);
  const r = assignTask(D, st, b.id, { type: 'persuade', target: t });
  if (!r.ok) return toast(r.reason);
  const res = doTaskNow(D, st, b.id);
  if (A.sheet) A.sheet.keepScroll = true;
  checkEnd(D, st); draw(); toast(res?.text || `${D.officers[b.id].n}: Chiêu hiền`, 4200);
}
function openWedPick(h) {""")
rep("    case 'oath-ask': oathGo(v); break;", "    case 'lend-pick': openLendPick(v); break;\n    case 'lend-go': lendGo(v, b.dataset.h); break;\n    case 'talent-go': talentGo(v); break;\n    case 'oath-ask': oathGo(v); break;")
# wording: Kết bái, as Nam calls it
for a, b in [('<p class="nt-hint">Kết nghĩa với tướng có', '<p class="nt-hint">Kết bái với tướng có'), ('Còn kết nghĩa được ${', 'Còn kết bái được ${'),
             ('Có thể kết nghĩa <small>', 'Có thể kết bái <small>'), ('data-v="${o.id}">Kết nghĩa</button>', 'data-v="${o.id}">Kết bái</button>'),
             ("'Đã kết nghĩa đủ người.'", "'Đã kết bái đủ người.'"), ('<div class="ribbon"><b>Kết nghĩa</b>', '<div class="ribbon"><b>Kết bái</b>'),
             ('Vẫn có thể ban hôn và kết nghĩa.', 'Vẫn có thể ban hôn và kết bái.'), ('<small>Hậu cung, ban hôn cho tướng, kết nghĩa</small>', '<small>Hậu cung, ban thưởng, ban hôn cho tướng</small>')]:
    rep(a, b)

# ---- bottom bar
u = {}
for k in ('t_chieuhien', 't_ketbai'):
    b = io.BytesIO()
    Image.open(Path(__file__).parent / 'img152' / f'{k}.png').save(b, 'WEBP', quality=90, method=6)
    u[k] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
i = s.index('const UIP2 = {')
j = s.index('};', i) + 2
s = s[:j] + ''.join(f'\nUIP2.{k} = "{v}";' for k, v in u.items()) + s[j:]
rep('<nav class="bnav2 b3">', '<nav class="bnav2 b3 b5">')
rep('<img class="uipn" src="${UIP2.t_trangbi}" alt=""><span>Trang bị</span></button>\n',
    '<img class="uipn" src="${UIP2.t_trangbi}" alt=""><span>Trang bị</span></button>${nb(\'talent\', \'uip:t_chieuhien\', \'Chiêu hiền\')}${nb(\'oath\', \'uip:t_ketbai\', \'Kết bái\')}\n')
rep("  .bnav2 .nb.w > span { display: none !important; }\n", """  .bnav2 .nb.w > span { display: none !important; }
  .bnav2.b3.b5 { gap: 3px; padding-left: 5px; padding-right: 5px; }
  .bnav2.b5 .nb.w { overflow: visible; } .bnav2.b5 .nb.w img.uipn { width: min(100%, 58px) !important; height: auto !important; }
  .hr-top small { display: block; }
""")
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
