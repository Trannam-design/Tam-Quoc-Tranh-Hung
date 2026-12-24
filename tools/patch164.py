#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.64 (Nam 2026-12-24): requests were hardly ever seen. They now come more often, most of all from officers who have just won
or earned merit, and are shown even when a Đô đốc / Tự động answers them; states "Toàn thân rạo rực" / "Dục hỏa công tâm" with a random
portrait of the woman; the lending list shows all five stats; an officer is lent a wife at most once a month.
Everyone involved still has to pass lendCheck / wedCheck (18 or over at the game date).
usage: patch164.py <in> <out> <ver>"""
import re
import sys
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# ---- merit: a battle or duel won, a talent / treasure / defector brought in
rep("x.rec.bw = (x.rec.bw || 0) + 1;", "x.rec.bw = (x.rec.bw || 0) + 1; x.merit = st.turn;")
rep("x.rec[k] = (x.rec[k] || 0) + 1; const m = growAdd(D, st, id, k);", "x.rec[k] = (x.rec[k] || 0) + 1; if (k === 'dw') x.merit = st.turn; const m = growAdd(D, st, id, k);")
rep("    let gm = '';\n    if (DEV_TASKS.has(t.type) || t.type === 'stab') gm =", """    let gm = '';
    if ((t.type === 'persuade' && /được/.test(msg)) || (t.type === 'bribe' && other) || (t.type === 'search' && /nhân tài/.test(msg))) o.merit = st.turn;
    if (DEV_TASKS.has(t.type) || t.type === 'stab') gm =""")

# ---- engine
rep("cd: 4, askP: 0.3, wishP: 0.2,", "cd: 4, askP: 0.45, wishP: 0.35, meritP: 0.35, meritT: 2, tries: 12,")
rep("const lendOf = (st, w) =>", "const hasMerit = (st, o) => o.merit != null && st.turn - o.merit <= LEND.meritT;\nconst lendOf = (st, w) =>")
rep("  const R = st.factions[st.officers[w].fac].ruler;\n  if (!H ||", "  const R = st.factions[st.officers[w].fac].ruler;\n  if ((st.lend || []).some(x => x[1] === h)) return no('Mỗi tướng chỉ được mượn 1 lần mỗi tháng');\n  if (!H ||")
rep("+ (o.gr ? 4 : 0)).fill(o)), wives", "+ (o.gr ? 4 : 0) + (hasMerit(st, o) ? 8 : 0)).fill(o)), wives")
rep("+ hash01(w.id + o.id) * 20;", "+ (hasMerit(st, o) ? 25 : 0) + hash01(w.id + o.id) * 20;")
rep("""      if (rand(st) >= p) continue;
      const q = find(D, st, f); if (!q) continue;""", """      const merit = me && find === findAsk && factionOfficers(st, f.id).some(o => hasMerit(st, o) && !isFem(D, o.id) && o.id !== f.ruler);
      if (rand(st) >= p + (merit ? LEND.meritP : 0)) continue;
      let q = null; for (let i = 0; !q && i < (me ? LEND.tries : 1); i++) q = find(D, st, f);
      if (!q) continue;""")
rep("  // a request left without an answer counts as refused\n", "  st.scenes = [];\n  // a request left without an answer counts as refused, unless the player never got to see it\n")
rep("x.kind === 'lend' && x.turn < st.turn)) {", "x.kind === 'lend' && x.turn < st.turn && x.seen)) {")
rep("      if (a.ok && me) say(f.id, `${judge} quyết định: ${a.msg}`);", """      if (a.ok && me) { say(f.id, `${judge} quyết định: ${a.msg}`); st.scenes.push({ ...q, judge, ask, said: a.said, msg: a.msg }); }   // the player still sees what happened""")
rep("      const yes = me ? q.mode !== 'ask' || (by.loy ?? 0) < LEND.keep", "      const ask = me ? askLine(D, st, q) : '', yes = me ? q.mode !== 'ask' || (by.loy ?? 0) < LEND.keep")
rep("  return lineOf(D, st, (H.loy ?? 100) < 55 ? 'askLow'", "  if (hasMerit(st, H) && (H.loy ?? 100) >= 55 && hash01(q.h + st.turn) < 0.7) return lineOf(D, st, 'askMerit', q);\n  return lineOf(D, st, (H.loy ?? 100) < 55 ? 'askLow'")
rep("  // ---- a faithful bachelor asks to marry\n", """  // ---- he has just won a battle or earned merit
  askMerit: [
    'Trận này mạt tướng thắng rồi! Máu còn đang nóng, chúa công thưởng cho mạt tướng {w} một tháng đi!',
    'Công lao mạt tướng không cần ghi sổ. Chỉ cần đêm nay về phủ, thấy {w} đứng đợi ở cửa.',
    'Lúc xông trận, mạt tướng chỉ nghĩ: thắng về sẽ xin chúa công cho gặp {w}. Nay mạt tướng thắng rồi!',
    'Chúa công từng nói có công ắt thưởng. Mạt tướng xin thưởng một người: {w}!',
    'Giáp chưa kịp cởi, mạt tướng đã chạy đến đây. Vì {w}, mạt tướng không chờ thêm được nữa.',
    'Rượu mừng công uống mãi không say, chỉ nhìn {w} một cái là say. Xin chúa công thành toàn!',
    'Ba quân đều có thưởng, riêng mạt tướng chưa nhận gì. Mạt tướng để dành công để xin {w} đấy.',
  ],
  // ---- the state each request opens with
  heatAsk: [
    '{h} dục hỏa công tâm, đi đi lại lại trước cung, mắt cứ nhìn về phía {w}.', '{h} dục hỏa công tâm, dội ba gáo nước lạnh vẫn không quên được bóng {w}.',
    '{h} dục hỏa công tâm, mặt đỏ bừng, vừa quỳ xuống đã gọi tên {w}.', '{h} dục hỏa công tâm, bỏ cả tiệc rượu chạy đến gặp chúa công.',
  ],
  heatWish: [
    '{w} toàn thân rạo rực, má ửng hồng, cứ nhắc đến {h} là cúi đầu cười.', '{w} toàn thân rạo rực, trằn trọc suốt đêm, sáng sớm đã đến xin gặp chúa công.',
    '{w} toàn thân rạo rực, tay vò khăn lụa, ngập ngừng mãi mới nói ra tên {h}.', '{w} toàn thân rạo rực, nghe tiếng {h} ngoài sân mà tim đập liên hồi.',
  ],
  // ---- a faithful bachelor asks to marry
""")

# ---- UI
css = """.hq{display:flex;gap:12px;margin:8px 0}.hq-p{position:relative;flex:none;width:46%;aspect-ratio:1;align-self:center;border:2px solid #b4893d;border-radius:10px;overflow:hidden;background:#3b1c10}.hq-p>img{position:absolute;max-width:none}.or2 .fv{white-space:nowrap;font-size:11px;letter-spacing:-.1px}.hq-p>.pw{position:absolute;left:50%;top:50%;width:92px;height:92px;transform:translate(-50%,-50%)}
.hq-r{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px;justify-content:center;text-align:center;align-items:center}.hq-r b{font:700 17px/1.2 var(--serif);color:#8c1e10}.hq-r small{font-size:12px;line-height:1.35;color:#5a3a1e}.hq-r .pt{display:block;width:52px;height:52px;border:2px solid #b4893d;border-radius:10px;overflow:hidden}
"""
k = s.index('.sc-s{display:flex')
s = s[:k] + css + s[k:]
rep("const m = /art\\/([pb])\\/(O\\d{4})", "const m = /art\\/f?([pb])\\/(O\\d{4})")
rep("<br>${esc(D.cities[o.city].name.vi)} · ${heartOf(o.id)}${left === 1", "<br>${esc(D.cities[o.city].name.vi)} · ${heartOf(o.id)}${hasMerit(st, o) ? ' · vừa lập công' : ''}${left === 1")
rep("wedRow(o.id, `Trung thành ${Math.round(o.loy ?? 0)} · Võ ${stat(D, o.id, 'STR')}<br>", "wedRow(o.id, `<span class='fv'>${five(o.id)}</span><br>Trung thành ${Math.round(o.loy ?? 0)} · ")
rep("${esc(D.cities[o.city].name.vi)} · ${heartOf(o.id)}${hasMerit", "${esc(D.cities[o.city].name.vi)}<br>${heartOf(o.id)}${hasMerit")
rep("bù lại Võ tăng nhiều.</p>\n", "bù lại Võ tăng nhiều. Mỗi tướng chỉ được mượn 1 lần mỗi tháng.</p>\n")
rep("function openLendPick(w) {", """const five = id => ['CMD', 'STR', 'INT', 'GOV', 'CHA'].map((k, i) => `${['Th', 'Võ', 'Tr', 'Ch', 'Mị'][i]} ${stat(A.D, id, k)}`).join('  ');
function openLendPick(w) {""")
a = s.index("function openScene(q, said, t) {")
b = s.index("// ---- v1.52 (Nam): Chiêu hiền page")
s = s[:a] + """const HEAT = { lend: 'Cho mượn vợ 1 tháng', wed: 'Xin cưới vợ', wish: 'Toàn thân rạo rực', ask: 'Dục hỏa công tâm' };
function openScene(q, said, t) {
  modal(`<div class="ribbon"><b>${HEAT[q.mode]}</b></div>${said.map(x => sceneSay(...x)).join('')}<p class="sc-r">${esc(t)}</p><div class="actions"><button class="endturn" data-a="scene-ok">Tiếp tục</button></div>`);
}
// where her face is in each portrait: [picture, x, y, height of the face (all as shares), width / height of the picture]; made by tools/faces164.cjs
const FACE_POS = __FACES__;
function faceCss([, x, y, h, w]) {
  const side = Math.min(w, 1, h * 2.2), clamp = (v, hi) => Math.max(0, Math.min(hi, v)), l = clamp(x * w - side / 2, w - side), t = clamp(y + h * 0.1 - side / 2, 1 - side), pc = v => `${(v / side * 100).toFixed(1)}%`;
  return `width:${pc(w)};height:${pc(1)};left:-${pc(l)};top:-${pc(t)}`;
}
// one of her portraits at random (face and shoulders, a tap opens the picture), next to the officer
function heatHead(q) {
  const { D, st } = A, n = id => esc(D.officers[id].n), H = st.officers[q.h], F = (FACE_POS[q.w] || []).filter(x => x[0] < artN(q.w, 'p')), f = F[Math.floor(Math.random() * F.length)];
  return `<div class="hq"><div class="hq-p">${portrait(q.w)}${f ? `<img src="${artVarUrl(q.w, 'p', f[0])}" alt="${n(q.w)}" style="${faceCss(f)}" onerror="this.remove()">` : ''}</div>
    <div class="hq-r"><b>${n(q.w)}</b><small>Mị ${miOf(D, q.w)} · ${wedSt(q.w)}</small>${portrait(q.h)}<b>${n(q.h)}</b><small>Trung thành ${Math.round(H.loy ?? 0)} · Võ ${stat(D, q.h, 'STR')}<br>${heartOf(q.h)}${hasMerit(st, H) ? ' · vừa lập công' : ''}</small></div></div>`;
}
const heatLine = q => (q.mode === 'wed' ? '' : sceneSay(null, lineOf(A.D, A.st, q.mode === 'wish' ? 'heatWish' : 'heatAsk', q)));
// an officer or a woman asks; the player decides (no answer = refused)
function openLendOffer(i) {
  const { D, st } = A, q = st.offers[i], n = id => esc(D.officers[id].n), who = q.mode === 'wish' ? q.w : q.h, H = st.officers[q.h], c = askCheck(D, st, q);
  const yes = q.mode === 'wed' ? `Nhận lời: tốn ${fmt(WED.grant)} lượng, hai người thành thân, trung thành ${n(q.h)} tăng.` : `Nhận lời: ${n(q.h)} trung thành +${Math.max(0, Math.min(lendGain(D, st, q.w, q.h), Math.ceil(100 - (H.loy ?? 0))))}.`;
  modal(`<div class="ribbon"><b>${HEAT[q.mode]}</b></div>${heatHead(q)}${heatLine(q)}
    ${sceneSay(who, askLine(D, st, q))}<ul class="wd-e">${c.ok ? `<li>${yes}</li><li>Từ chối, bỏ qua: ${n(who)} −${LEND.refuse}.</li>` : `<li>${esc(c.reason)}</li>`}</ul>
    <div class="actions"><button class="parch-btn" data-a="offer" data-v="${i}:0">Từ chối</button><button class="endturn" data-a="offer" data-v="${i}:1">Nhận lời</button></div>`);
}
// a Đô đốc or the automatic mode has already answered: only show it
function openJudged(q) {
  modal(`<div class="ribbon"><b>${HEAT[q.mode]}</b><span>${esc(q.judge)} quyết định thay quân chủ</span></div>${heatHead(q)}${heatLine(q)}${sceneSay(q.mode === 'wish' ? q.w : q.h, q.ask)}<p class="sc-r">${esc(q.msg)}</p><div class="actions"><button class="endturn" data-a="scene-ok">Tiếp tục</button></div>`);
}
""" + s[b:]
rep("  const { D, st } = A, P = D.balance.diplomacy;\n  const i = (st.offers || []).findIndex(", "  const { D, st } = A, P = D.balance.diplomacy;\n  if (st.scenes?.length) return openJudged(st.scenes.shift());\n  const i = (st.offers || []).findIndex(")
rep("  A.dg = null; closeModal(); toast('Đã lưu ủy nhiệm'); draw();\n  askTargets();\n", "  A.dg = null; closeModal(); toast('Đã lưu ủy nhiệm'); draw();\n  if (!askTargets()) showOffers();\n")
rep("A.pick = null; A.atkSel = null; A.dg = null; closeModal(); draw(); if (wasReport) askTargets(); break; }", "const wasDg = !!A.dg; A.pick = null; A.atkSel = null; A.dg = null; closeModal(); draw(); if (!(wasReport || wasDg) || !askTargets()) if (wasReport || wasDg) showOffers(); break; }")
s = s.replace('__FACES__', (Path(__file__).parent / 'dat164' / 'faces.json').read_text())
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
