#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-27: (1) a Trị an button in Nội thành > Phát triển (the task itself exists since v1.08);
(2) Triệu tập also lists officers who already worked this month (governors, who usually work first, and scholars too).
An officer who already worked keeps the rule of one task a month: officer.call = city key, the engine turns it into a
normal 'move' order at the start of next month. Button picture: tools/dat181/a_trian.webp.
usage: patch_trian.py <index.html in> <out> <version, plain digits>"""
import base64
import re
import sys
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- 1. Trị an in Phát triển
img = base64.b64encode((Path(__file__).parent / 'dat181' / 'a_trian.webp').read_bytes()).decode()
rep("const uB = (k, l) =>", f"UIP2.a_trian = 'data:image/webp;base64,{img}';   // Nam 2026-12-27\nconst uB = (k, l) =>")
rep("wall: 'suatuong', infra: 'xaydung' };", "wall: 'suatuong', infra: 'xaydung', stab: 'trian' };")
rep("go('wall', 'Đắp tường', c.wall, wallCap(B, c)))\n",
    "go('wall', 'Đắp tường', c.wall, wallCap(B, c)))\n"
    "      + dv('stab', `Trị an <small>${stabD >= 0 ? '+' : ''}${stabD}/th</small>`, c.stability, 100, c.stability < B.stability.leaveBelow ? 'r' : 'g', dl(key, 'stability'), go('stab', 'Trị an', c.stability, 100))\n")
rep("dl(key, 'wall'), ntDo(key, 'wall', 'Đắp tường'))\n",
    "dl(key, 'wall'), ntDo(key, 'wall', 'Đắp tường'))\n"
    "      + ntBar('stab', 'Trị an', c.stability, 100, 'green', dl(key, 'stability'), ntDo(key, 'stab', 'Trị an'))\n")

# ---- 2. Triệu tập: engine
rep("function markScholars(st) {", """// Nam 2026-12-27: officers called while they had already worked set out at the start of the next month
function startCalls(D, st, say) {
  for (const o of Object.values(st.officers)) {
    if (!o.call) continue;
    const to = o.call; delete o.call;
    if (o.st !== 'active' || o.fac !== st.player || o.task) continue;
    const from = st.cities[o.city];
    if (!assignTask(D, st, o.id, { type: 'move', target: to }).ok) continue;
    if (from.sch === o.id) from.sch = null;
    say(o.fac, `${name(D, o.id)} lên đường về ${cname(D, to)}, đến nơi khi hết tháng tới`);
  }
}
function markScholars(st) {""")
rep("  markScholars(st);   // v0.53", "  startCalls(D, st, say);\n  markScholars(st);   // v0.53")

# ---- 2. Triệu tập: window
rep("  const pool = cities.flatMap(c => officersIn(st, c.key, st.player)).filter(o => !o.task && checkTask(D, st, o.id, { type: 'move', target: to }).ok);\n",
    """  const pool = cities.flatMap(c => officersIn(st, c.key, st.player)).filter(o => clBusy(o) || checkTask(D, st, o.id, { type: 'move', target: to }).ok);
  if (!g.init) { g.init = true; g.ids = [...new Set([...g.ids, ...pool.filter(o => o.call === to).map(o => o.id)])]; }
  const nIdle = pool.filter(o => !clBusy(o)).length, queued = pool.some(o => o.call === to);
""")
rep("function openCall(to) {", """const clBusy = o => !!o.task?.done;   // already worked this month: can be called, sets out next month
const clWork = o => { const t = o.task.type; return t === 'fought' ? 'Đã xuất chinh' : t === 'study' ? 'Coi Học đường' : `Đã xong: ${TASK[t][1]}`; };
const clFree = L => { const f = L.filter(x => !x.dataset.b); return f.length ? f : L; };   // "all" buttons take the free ones first
function openCall(to) {""")
rep("(đang có ${here} tướng) · đến khi hết lượt</span>", "(đang có ${here} tướng) · đến khi hết lượt; đã xong việc thì tháng sau mới đi</span>")
rep("${pool.length} tướng rảnh ở các thành khác có thể gọi về", "${nIdle} tướng rảnh, ${pool.length - nIdle} tướng đã xong việc có thể gọi về")
rep("</b> · ${list.length} tướng rảnh</span>", "</b> · ${list.length} tướng</span>")
rep("""    h += `<label class="orow crow${on ? ' on' : ''}" data-n="${esc(fold(d.n))}"><input type="checkbox" data-a="cl-off" value""",
    """    const bz = clBusy(o), tg = (st.cities[o.city].gov === o.id ? '<em class="clgv">Thái thú</em>' : '') + (bz ? `<em class="clbz">${o.call ? `Tháng sau về ${esc(D.cities[o.call].name.vi)}` : clWork(o)}</em>` : '');
    h += `<label class="orow crow${on ? ' on' : ''}${bz ? ' clb' : ''}" data-n="${esc(fold(d.n))}"><input type="checkbox" ${bz ? 'data-b="1" ' : ''}data-a="cl-off" value""")
rep("· ${n} tướng</small></b>${SK.map(", "· ${n} tướng</small>${tg ? `<small>${tg}</small>` : ''}</b>${SK.map(")
rep("Không còn tướng rảnh ở thành khác.", "Không có tướng nào ở thành khác gọi về được.")
rep("""data-a="cl-go" ${g.ids.length ? '' : 'disabled'}>Gọi ${g.ids.length || ''} tướng""", """data-a="cl-go" ${g.ids.length || queued ? '' : 'disabled'}>${g.ids.length || !queued ? `Gọi ${g.ids.length || ''} tướng` : 'Thôi gọi'}""")
rep(".filter(x => !x.closest('[hidden]')).map(x => x.value); A.cl.ids", ".filter(x => !x.closest('[hidden]')); const ids = clFree(L).map(x => x.value); A.cl.ids")
rep("case 'cl-all': if (A.cl) { const ids = [", "case 'cl-all': if (A.cl) { const L = [")
rep("""const vis = [...document.querySelectorAll('.cllist .orow:not([hidden]) input[data-a="cl-off"]')].map(x => x.value);""",
    """const vis = clFree([...document.querySelectorAll('.cllist .orow:not([hidden]) input[data-a="cl-off"]')]).map(x => x.value);""")
rep("""      let n = 0; const to = A.cl.to;
      for (const id of A.cl.ids) if (assignTask(D, st, id, { type: 'move', target: to }).ok) n++;
      toast(`${n} tướng sẽ đến ${D.cities[to].name.vi} khi hết lượt`);""",
    """      let n = 0, m = 0; const to = A.cl.to, ids = A.cl.ids, cn = D.cities[to].name.vi;
      for (const o of factionOfficers(st, st.player)) if (o.call === to && !ids.includes(o.id)) delete o.call;
      for (const id of ids) { const o = st.officers[id]; if (clBusy(o)) { o.call = to; m++; } else if (assignTask(D, st, id, { type: 'move', target: to }).ok) { delete o.call; n++; } }
      toast([n ? `${n} tướng sẽ đến ${cn} khi hết lượt` : '', m ? `${m} tướng đã xong việc: tháng sau lên đường về ${cn}` : ''].filter(Boolean).join('. ') || 'Đã thôi gọi', m ? 4200 : undefined);""")
rep("officersIn(st, c.key, st.player).some(o => !o.task)).map(c => c.key);\n  return g.kind", "officersIn(st, c.key, st.player).some(o => !o.task || clBusy(o))).map(c => c.key);\n  return g.kind")
rep("Chọn thành của ta còn tướng rảnh (đang nhấp nháy)", "Chọn thành của ta có tướng gọi về được (đang nhấp nháy)")
rep("  if (t.troops) s += ` (${fmt(t.troops)})`;\n  return s;", "  if (t.troops) s += ` (${fmt(t.troops)})`;\n  if (o.call) s += ` · tháng sau về ${D.cities[o.call].name.vi}`;\n  return s;")

i = s.index('</style>')
s = s[:i] + """/* Nam 2026-12-27: Triệu tập shows officers who already worked, and governors */
.cllist .orow.clb { background: #e9dabb99; } .cllist .orow.clb .pt, .cllist .orow.clb .pw { opacity: .75; }
.cllist .clgv, .cllist .clbz { font-style: normal; font-weight: 700; margin-right: 5px; } .cllist .clgv { color: #8c1e10; } .cllist .clbz { color: #2b5a7a; }
""" + s[i:]
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
