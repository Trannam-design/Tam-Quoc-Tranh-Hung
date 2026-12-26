#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-26: every officer list (women's lists too) can be put in ABC order.
Order = surname, then the following syllables, by the Vietnamese alphabet. The old order stays the default.
usage: patch177.py <index.html in> <out> <version, e.g. 1.77>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- helpers. Stat lists use sort index 5 = ABC; other lists have a two-button bar (default order / ABC), kept per list in A.az
rep("const SEASON = m =>", """// v1.77 (Nam): ABC order in the officer lists; syllable by syllable so that people of one surname stay together
const AZ = 5, abcCol = new Intl.Collator('vi'), abcKey = new Map();
const abcCmp = (a, b) => {
  const k = id => { const n = A.D.officers[id].n; let x = abcKey.get(n); if (!x) abcKey.set(n, x = n.trim().split(/\\s+/)); return x; }, x = k(a), y = k(b);
  for (let i = 0; i < Math.min(x.length, y.length); i++) { const c = abcCol.compare(x[i], y[i]); if (c) return c; }
  return x.length - y.length || (a < b ? -1 : a > b ? 1 : 0);
};
const statCmp = i => (a, b) => i === AZ ? abcCmp(a, b) : A.D.officers[b].s[i] - A.D.officers[a].s[i] || abcCmp(a, b);
const azBtn = (on, act, v) => `<button class="${on ? 'on' : ''}" data-a="${act}" data-v="${v}">ABC</button>`;
const azSort = (k, L, id = x => x.id) => A.az?.[k] ? [...L].sort((a, b) => abcCmp(id(a), id(b))) : L;
// again = opens the same window again; left out on pages, which are redrawn
const azBar = (k, label, n, again) => { (A.azRe = A.azRe || {})[k] = again; return n < 2 ? '' : `<div class="sort2 azb">${[['', label], ['1', 'ABC']].map(([v, l]) => `<button class="${(A.az?.[k] ? '1' : '') === v ? 'on' : ''}" data-a="az" data-v="${v}" data-t="${k}">${l}</button>`).join('')}</div>`; };
const SEASON = m =>""")
rep("    case 'gx': { A.gx = A.gx === v ? '' : v;", """    case 'az': { const k = b.dataset.t; (A.az = A.az || {})[k] = !!v;
      if (A.azRe?.[k]) { A.azRe[k](); for (const e of document.querySelectorAll('#modal .box, #modal .wd-l, #modal .opts, #modal .list, #modal .atklist')) e.scrollTop = 0; }
      else { if (A.sheet) A.sheet.keepScroll = true; draw(); }
      break; }
    case 'gx': { A.gx = A.gx === v ? '' : v;""")

# ---- Tướng page, title-screen roster, Trang bị
rep("list.sort((a, b) => D.officers[b.id].s[g.s] - D.officers[a.id].s[g.s] || D.officers[a.id].n.localeCompare(D.officers[b.id].n, 'vi'));", "list.sort((a, b) => statCmp(g.s)(a.id, b.id));")
rep("""data-a="of-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}${gxChips('of')}""", """data-a="of-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}${azBtn(g.s === AZ, 'of-s', AZ)}${gxChips('of')}""")
rep("ids.sort((a, b) => D.officers[b].s[g.s] - D.officers[a].s[g.s] || D.officers[a].n.localeCompare(D.officers[b].n, 'vi'));", "ids.sort(statCmp(g.s));")
rep("""data-a="ros-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}""", """data-a="ros-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}${azBtn(g.s === AZ, 'ros-s', AZ)}""")
rep("(si >= 0 ? stat(D, b.o.id, SKS[si]) - stat(D, a.o.id, SKS[si]) : b.n - a.n) || D.officers[a.o.id].n.localeCompare(D.officers[b.o.id].n, 'vi'));", "(si === AZ ? 0 : si >= 0 ? stat(D, b.o.id, SKS[si]) - stat(D, a.o.id, SKS[si]) : b.n - a.n) || abcCmp(a.o.id, b.o.id));")
rep("""data-a="eq-s" data-v="${i}">${l}${si === i ? ' ▾' : ''}</button>`).join('')}""", """data-a="eq-s" data-v="${i}">${l}${si === i ? ' ▾' : ''}</button>`).join('')}${azBtn(si === AZ, 'eq-s', AZ)}""")

# ---- Tấn công, Triệu tập
rep(".sort((a, b) => stat(D, b.id, sk) - stat(D, a.id, sk));\n  h += `<div class=\"sec\">2. Tướng xuất chinh", ".sort((a, b) => (sk === 'AZ' ? 0 : stat(D, b.id, sk) - stat(D, a.id, sk)) || abcCmp(a.id, b.id));\n  h += `<div class=\"sec\">2. Tướng xuất chinh")
rep("""data-a="atk-sort" data-v="${k}">${l} ▾</button>`).join('')}""", """data-a="atk-sort" data-v="${k}">${l} ▾</button>`).join('')}<button class="mini${sk === 'AZ' ? ' on' : ''}" data-a="atk-sort" data-v="AZ">ABC</button>""")
rep("stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD') : stat(D, b.id, sk) - stat(D, a.id, sk));", "stat(D, b.id, 'CMD') - stat(D, a.id, 'CMD') : (sk === 'AZ' ? 0 : stat(D, b.id, sk) - stat(D, a.id, sk)) || abcCmp(a.id, b.id));")
rep("""<div class="atkhead crow"><span></span><span></span><span></span>${SK.map""", """<div class="atkhead crow"><span></span><span></span><i class="srt saz${sk === 'AZ' ? ' on' : ''}" data-a="cl-sort" data-v="AZ">Tên ABC</i>${SK.map""")

# ---- Đòi nhân vật: ABC, and Nữ is now a filter that goes with any order
rep("if (!it && g.s === 'f') L = all.filter(x => isFem(D, x.a));\n  else if (!it && g.s !== 'p') L = [...all].sort(", "if (!it && g.f) L = L.filter(x => isFem(D, x.a));\n  if (!it && g.s === 'az') L = [...L].sort((x, y) => abcCmp(x.a, y.a));\n  else if (!it && g.s !== 'p') L = [...L].sort(")
rep("['CHA', 'Mị'], ['f', 'Nữ']].map(([k, l]) => `<button class=\"${g.s === k ? 'on' : ''}\"", "['CHA', 'Mị'], ['az', 'ABC'], ['f', 'Nữ']].map(([k, l]) => `<button class=\"${(k === 'f' ? g.f : g.s === k) ? 'on' : ''}\"")
rep("it ? 'Chưa biết họ giữ món nào.' : g.s === 'f' ?", "it ? 'Chưa biết họ giữ món nào.' : g.f ?")
rep("case 'dip-s': A.dp.s = v;", "case 'dip-s': if (v === 'f') A.dp.f = !A.dp.f; else A.dp.s = v;")

# ---- Kết bái, Hậu cung, Ban hôn, Cho mượn vợ
rep("""${wait}
      <div class="sec2"><div class="rib2">Tướng chưa có vợ""", """${wait}${azBar('grant', 'Trung thành', Math.max(men.length, cp.length))}
      <div class="sec2"><div class="rib2">Tướng chưa có vợ""")
rep("</small></div>${men.map(", "</small></div>${azSort('grant', men).map(")
rep("đôi</small></div>${cp.map(", "đôi</small></div>${azSort('grant', cp).map(")
rep("mỗi lần ${fmt(WED.oath)} lượng.</p>\n", "mỗi lần ${fmt(WED.oath)} lượng.</p>${azBar('oath', 'Trung thành', Math.max(sw.length, ok.length))}\n")
rep("Huynh đệ kết nghĩa</div>${sw.map(", "Huynh đệ kết nghĩa</div>${azSort('oath', sw).map(")
rep("người</small></div>${ok.map(", "người</small></div>${azSort('oath', ok).map(")
rep("""cho quân chủ và cả thế lực.</small>'}</div></div>
""", """cho quân chủ và cả thế lực.</small>'}</div></div>${azBar('harem', 'Mị', Math.max(W.length, can.length))}
""")
rep("""Hậu cung</div>${W.map(""", """Hậu cung</div>${azSort('harem', W, x => x).map(""")
rep("lượng</small></div>${can.map(", "lượng</small></div>${azSort('harem', can).map(")
rep("""<div class="wd-l">${L.map(o => wedRow(""", """${azBar('lend', 'Trung thành', L.length, () => openLendPick(w))}<div class="wd-l">${azSort('lend', L).map(o => wedRow(""")
rep("""<div class="wd-l">${L.map(({ o }) => wedRow(""", """${azBar('wed', 'Hợp nhất', L.length, () => openWedPick(h))}<div class="wd-l">${azSort('wed', L, x => x.o.id).map(({ o }) => wedRow(""")

# ---- Chiêu hiền, picking an officer for a task or as a target, Quốc sách, Học đường
rep("return `<div class=\"sec2\"><div class=\"rib2\">Nhân tài tại dã", "return `${azBar('talent', 'Giỏi nhất', Math.max(free.length, cap.length))}<div class=\"sec2\"><div class=\"rib2\">Nhân tài tại dã")
rep("${free.map(html)", "${azSort('talent', free, x => x.o.id).map(html)")
rep("${cap.map(html)", "${azSort('talent', cap, x => x.o.id).map(html)")
rep("chọn tướng (giỏi nhất ở đầu)</span>", "chọn tướng</span>")
rep("""${costLabel(type)}</p><div class="opts">`;
  for (const o of idle) {""", """${costLabel(type)}</p>${azBar('pick', 'Giỏi nhất', idle.length, () => openPicker(key, type))}<div class="opts">`;
  for (const o of azSort('pick', idle)) {""")
rep("""  h += '<div class="opts">';
  for (const t of list) {
    let label, r;""", """  const ppl = ['persuade', 'bribe', 'reward'].includes(type);
  if (ppl) h += azBar('tgt_' + type, type === 'persuade' ? 'Gần nhất' : type === 'bribe' ? 'Dễ lôi kéo' : 'Mặc định', list.length, () => openTargets(oid, type));
  h += '<div class="opts">';
  for (const t of ppl ? azSort('tgt_' + type, list, x => x) : list) {
    let label, r;""")
rep("""không tốn lượt</span></div><div class="atklist tdlist">`;""", """không tốn lượt</span></div>${azBar('tdir', 'Trí', offs.length, openTechDir)}<div class="atklist tdlist">`;""")
rep("""for (const o of offs) h += `<button class="orow crow tdrow""", """for (const o of azSort('tdir', offs)) h += `<button class="orow crow tdrow""")
rep("""Tầm hiền ×1,25.</p>
    <div class="list">${offs.map(""", """Tầm hiền ×1,25.</p>${azBar('sch', 'Trí', offs.length, () => openScholar(key))}
    <div class="list">${azSort('sch', offs).map(""")

# ---- style
rep(".atkhead.crow i.srt.on {", """.atkhead.crow i.srt.saz { justify-self: start; padding: 3px 8px; font-size: 11px; letter-spacing: 0; }
.sort2.azb, .nt-body > .sort2.azb { position: static; box-shadow: none; background: none; padding: 0; } .sort2.azb { display: flex; gap: 6px; margin: 4px 0 6px; } .sort2.azb button { padding: 5px 12px; border-radius: 5px; border: 1px solid #c9a24f; background: #fff6dc; font-weight: 700; color: #4a2c10; font-size: 14px; } .sort2.azb .on { background: #5a2a12; color: #ffeec4; }
#modal .atktools:has(#atkq) { flex-wrap: wrap; gap: 6px 4px; } #atkq { flex: 1 1 100%; }
.atkhead.crow i.srt.on {""")
rep(".sort2.dps { margin: 4px 0 6px; flex-wrap: nowrap; } .sort2.dps button { flex: 1 1 auto; padding: 6px 2px;", ".sort2.dps { margin: 4px 0 6px; flex-wrap: nowrap; gap: 3px; } .sort2.dps button { flex: 1 1 auto; padding: 6px 0; font-size: 13px;")
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
