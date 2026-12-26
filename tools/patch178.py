#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-26: lending a wife no longer takes her turn (work, harem bonus and gift go on); under a Đô đốc / Tự động the
loans are made by themselves: wavering officers first (within 15 points of loyalty the abler one), then every free wife
goes to an able officer whose strength is her own; the officer is stronger for 3 months.
usage: patch178.py <index.html in> <out> <version, e.g. 1.78>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    if s.count(old) != count:
        sys.exit(f'expected {count}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- 1. a loan costs her nothing
rep("  if (W.task) return no('Tháng này đã có việc');\n  return { ok: true };\n}\nfunction lendCheck(", "  return { ok: true };\n}\nfunction lendCheck(")
rep("  W.task = { type: 'lend', target: h, from: W.city, done: true };\n", "")
rep(" && st.officers[id].fac === fid && !lendOf(st, id)).sort(", " && st.officers[id].fac === fid).sort(")
rep(" && D.officers[o.id]?.f && !lendOf(st, o.id)) (all[o.fac]", " && D.officers[o.id]?.f) (all[o.fac]")
rep("st.kids.length >= WED.kidMax || lendOf(st, w) || !act(w)", "st.kids.length >= WED.kidMax || !act(w)")
# saves made before this version may hold a wife who is "busy" with a loan
rep("function wedInit(D, st) {\n  womenFill(D, st);\n", "function wedInit(D, st) {\n  womenFill(D, st);\n  for (const o of Object.values(st.officers)) if (o.task?.type === 'lend') o.task = null;\n")

# ---- 2. the officer is stronger for LEND.bfT months: o.bf = { i: stat, v: points, t: turn it ends }
rep("(CUR_ST?.officers?.[oid]?.g?.[STAT[name]] || 0) + (CUR_ST?.mar", "(CUR_ST?.officers?.[oid]?.g?.[STAT[name]] || 0) + stayPlus(CUR_ST, oid, STAT[name]) + (CUR_ST?.mar")
rep("const stat = (D, oid, name) =>", """// v1.78 (Nam): an officer who was lent a wife of the ruler has a better stat for a few months
const stayPlus = (st, oid, i) => { const b = st?.officers?.[oid]?.bf; return b && b.i === i && st.turn < b.t ? b.v : 0; };
const stat = (D, oid, name) =>""")
rep("grudge: 15, need: 24, long: 18 };", "grudge: 15, need: 24, long: 18, near: 15, able: 75, bfT: 3, bfV: 3, bfSame: 2, bfTop: 1, bfTopAt: 85 };")
rep("aiLendP: 0.25,", "aiLendP: 0.5,")
rep("function doLend(D, st, w, h) {", """// best of Thống, Võ, Trí, Chính without what others lend him; Mị is left out, else nearly every woman would have the same one
const bestOf = (D, st, id) => [0, 1, 2, 3].reduce((m, i) => (rawStat(D, st, id, i) > rawStat(D, st, id, m) ? i : m), 0);
const rawStat = (D, st, id, i) => D.officers[id].s[i] + (st.officers[id]?.g?.[i] || 0);
// her best stat rubs off on him, more when it is his best as well; a new stay replaces the old gift
const stayGift = (D, st, w, h) => { const i = bestOf(D, st, w); return { i, v: LEND.bfV + (bestOf(D, st, h) === i ? LEND.bfSame : 0) + (rawStat(D, st, w, i) >= LEND.bfTopAt ? LEND.bfTop : 0) }; };
const stayLeft = (st, id) => (st ? Math.max(0, (st.officers?.[id]?.bf?.t || 0) - st.turn) : 0);   // no game is open on the title screen
function doLend(D, st, w, h) {""")
rep("  W.rw = (W.rw || 0) + 1;\n", "  H.bf = { ...stayGift(D, st, w, h), t: st.turn + LEND.bfT }; r.bf = H.bf;\n  W.rw = (W.rw || 0) + 1;\n")
rep("+${r.loy}` : ''}` + (r.pts ?", "+${r.loy}` : ''}, ${STATN_VI[r.bf.i]} +${r.bf.v} trong ${LEND.bfT} tháng` + (r.pts ?")

# ---- 3. who goes where, all by itself
a = s.index("// a ruler, a Đô đốc or the automatic mode keeps wavering officers")
b = s.index("// ---- v1.59 (Nam): a governor below 50 loyalty")
s = s[:a] + """// v1.78 (Nam): a ruler, a Đô đốc or the automatic mode lends the wives by itself. keys = the cities whose officers count (null = all);
// the wives may live anywhere. judge(city) = who decides, for the player's report.
function lendAuto(D, st, fid, keys, max, judge) {
  const R = st.factions[fid].ruler, all = factionOfficers(st, fid);
  const free = all.filter(o => lendWifeCheck(D, st, o.id).ok).map(o => o.id);
  let men = all.filter(o => (!keys || keys.has(o.city)) && o.id !== R && !isFem(D, o.id)), n = 0;
  if (!free.length || !men.length) return;
  const go = (w, o) => {
    const r = doLend(D, st, w, o.id); n++;
    free.splice(free.indexOf(w), 1); men = men.filter(x => x !== o);
    if (judge && !lendQuiet(st)) (st.nowLog = st.nowLog || []).push({ fac: fid, text: `${judge(o.city)} quyết định: ${lendText(D, r, w, o.id)}` });
  };
  // first the officers whose loyalty is alarming: the lowest, but among those within LEND.near points of him the ablest
  let low = men.filter(o => (o.loy ?? 100) < LEND.low);
  while (low.length && free.length && n < max) {
    const min = Math.min(...low.map(o => o.loy));
    const o = low.filter(x => x.loy <= min + LEND.near).sort((a, b) => topStat(D, b.id) - topStat(D, a.id) || a.loy - b.loy)[0];
    const w = free.filter(x => lendCheck(D, st, x, o.id).ok).sort((a, b) => lendGain(D, st, b, o.id) - lendGain(D, st, a, o.id) || stayGift(D, st, b, o.id).v - stayGift(D, st, a, o.id).v || (st.officers[a].rw || 0) - (st.officers[b].rw || 0))[0];
    low = low.filter(x => x !== o);
    if (w) go(w, o);
  }
  // then each wife still at home goes to an able officer who shines where she does. Someone whose strength still lasts is passed over
  // unless his loyalty can use it, so that the wives help as many officers as possible
  if (n >= max || !free.length) return;
  const pairs = [];
  for (const w of free) {
    const i = bestOf(D, st, w);
    for (const o of men) {
      const v = rawStat(D, st, o.id, i);
      if (v < LEND.able || (stayLeft(st, o.id) && (o.loy ?? 100) >= LEND.keep)) continue;
      pairs.push([v + (bestOf(D, st, o.id) === i ? 10 : 0) + Math.max(0, LEND.keep - (o.loy ?? 100)) / 2 + 4 * lendGain(D, st, w, o.id) - (stayLeft(st, o.id) ? 20 : 0), w, o]);
    }
  }
  pairs.sort((a, b) => b[0] - a[0] || (a[1] < b[1] ? -1 : 1));
  for (const [, w, o] of pairs) if (n < max && free.includes(w) && men.includes(o) && lendCheck(D, st, w, o.id).ok) go(w, o);
}

""" + s[b:]
rep("lendAuto(D, st, f.id, null, 1);", "lendAuto(D, st, f.id, null, 2);")
rep("    if (st.lendOk !== false) lendAuto(D, st, P, new Set(d.cities), 2, D.officers[d.officer].n);\n", "")
rep("    if (rest.length && st.lendOk !== false) lendAuto(D, st, P, new Set(rest), 2, 'Tự động');\n", "")
rep("  const gold0 = f.gold;\n  const taken = new Set();\n", """  // one round for all managed cities together, so that the most wavering officer comes first wherever he is
  const managed = mine.map(c => c.key).filter(k => lendJudge(D, st, k));
  if (managed.length) lendAuto(D, st, P, new Set(managed), Infinity, k => lendJudge(D, st, k));
  const gold0 = f.gold;
  const taken = new Set();
""")

# ---- 4. on screen
rep("(A.st?.officers?.[oid]?.g?.[i] || 0), v = A.D.officers[oid].s[i] + b;", "(A.st?.officers?.[oid]?.g?.[i] || 0) + stayPlus(A.st, oid, i), v = A.D.officers[oid].s[i] + b;")
rep("function traitHtml(id) {", """// v1.78 (Nam): the strength an officer has from a stay of the ruler's wife
const stayShort = id => { const l = stayLeft(A.st, id), b = A.st?.officers?.[id]?.bf; return l ? `${STATN_VI[b.i]} +${b.v}, còn ${l} tháng` : ''; };
function traitHtml(id) {""")
rep("'Thích nhiều người đẹp khác nhau, chóng chán'}</p>`; }", "'Thích nhiều người đẹp khác nhau, chóng chán'}</p>${stayShort(id) ? `<p class=\"ro-tr\"><b>❀ Hồng nhan tương trợ</b> ${stayShort(id)}</p>` : ''}`; }")
rep("${lendOf(st, w) ? `Ở phủ ${esc(D.officers[lendOf(st, w)].n)}` : esc(D.cities[o.city].name.vi)}${o.rw ? ` · cho mượn ${o.rw} lần` : ''}`",
    "${esc(D.cities[o.city].name.vi)}${o.rw ? ` · cho mượn ${o.rw} lần` : ''}${(h => h && st.officers[h]?.fac === st.player && stayLeft(st, h) ? `<br>${lendOf(st, w) ? 'Đang ở' : 'Vừa ở'} phủ ${esc(D.officers[h].n)} (${stayShort(h)})` : '')(lendOf(st, w) || o.was?.[0])}`")
rep("nàng sang phủ tướng một tháng rồi trở về, tướng ấy trung thành +${LEND.loy}.", "tướng ấy trung thành +${LEND.loy} và mạnh hơn trong ${LEND.bfT} tháng ở chỉ số giỏi nhất của nàng, hợp sở trường thì cộng nhiều hơn. Nàng vẫn làm việc và ra trận như thường.")
rep(": '<span class=\"tag2 busy\">Bận việc</span>';\n}\nconst heartOf", ": `<span class=\"tag2 busy\">${c.reason}</span>`;\n}\nconst heartOf")
rep("${left === 1 ? ` · nàng +${lendPts(D, o.id)}` : ''}`, `<button class=\"mini red\" data-a=\"lend-go\"", "${left === 1 ? ` · nàng +${lendPts(D, o.id)}` : ''}<br><b class=\"stg\">${(g => `${STATN_VI[g.i]} +${g.v} trong ${LEND.bfT} tháng`)(stayGift(D, st, w, o.id))}</b>${stayLeft(st, o.id) ? ` · thay ${stayShort(o.id)}` : ''}`, `<button class=\"mini red\" data-a=\"lend-go\"")
rep("'Đô đốc hoặc Tự động quyết ở thành họ quản'", "'Đô đốc và Tự động tự cho mượn mỗi tháng: tướng dễ phản trước, rồi tướng giỏi hợp sở trường của nàng'")
rep(".ro-tr { margin:", ".stg { color: #2f6b2f; } .ro-tr { margin:")
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
