#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-27: the gifts of the women are balanced (one budget for all) and more varied (duels, battles of wits, stratagems, escapes,
supplies ... besides money and rice); what a loan teaches depends on the officer and on the wife, and takes longer the better he is; the ruler learns too.
usage: patch_nutuong.py <index.html in> <out> <version, e.g. 1.81>"""
import json
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    if s.count(old) != count:
        sys.exit(f'expected {count}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# key: (value of a full strong effect, most a realm can have, words). lead / solo = she alone; GIFT_FX = read through skFx by every officer of the realm
KEYS = {
    'lead': (9, 0, 'đạo quân có nàng sức đánh *'), 'solo': (16, 0, 'sức đấu tướng của nàng *'),
    'atk': (3, 6, 'sức đánh toàn quân *'), 'def': (6, 10, 'sức thủ *'), 'siege': (8, 15, 'sức phá tường *'), 'wall': (12, 20, 'đắp tường *'),
    'train': (10, 20, 'huấn luyện *'), 'recruit': (8, 15, 'tuyển quân *'), 'market': (6, 12, 'thu chợ *'), 'harvest': (7, 12, 'thu hoạch *'),
    'commerce': (12, 20, 'mở chợ *'), 'farm': (12, 20, 'khai khẩn *'), 'infra': (12, 20, 'nâng cấp thành *'), 'popg': (8, 15, 'dân số *'),
    'stab': (4, 6, 'trị an *'), 'loy': (5, 8, 'trung thành các tướng *'), 'persuade': (10, 20, 'sức chiêu hiền *'),
    'talent': (12, 25, 'cơ may tìm nhân tài *'), 'diplo': (9, 15, 'ngoại giao *'), 'rp': (8, 18, 'nghiên cứu *'),
    'goldAll': (25, 60, 'tiền các thành nộp về *'), 'goldCapital': (150, 300, 'tiền kinh đô nộp về *'), 'borderT': (20, 40, 'quân giữ biên ải *'),
    'newLoy': (8, 12, 'trung thành của người mới theo *'), 'tre': (25, 50, 'cơ may gặp bảo vật *'), 'reward': (25, 50, 'hiệu quả ban thưởng *'),
    'sell': (50, 100, 'giá bán lương *'),
    'duel': (6, 10, 'sức đấu tướng của các tướng *'), 'wit': (6, 10, 'sức đấu trí của các tướng *'), 'witHit': (18, 30, 'thiệt hại địch khi thua đấu trí *'),
    'witGuard': (25, 45, 'sức chịu đựng khi thua đấu trí *'), 'ke': (6, 10, 'cơ hội của mọi kế sách *'), 'ke_fire': (12, 18, 'cơ hội Hỏa công *'),
    'ke_raid': (12, 18, 'cơ hội Tập kích đêm *'), 'ke_bluff': (12, 18, 'cơ hội Nghi binh *'), 'ke_hold': (12, 18, 'cơ hội Bày trận cố thủ *'),
    'ke_empty': (12, 18, 'cơ hội Không thành kế *'), 'see': (8, 14, 'tài nhìn thấu kế địch *'), 'mor': (4, 6, 'sĩ khí quân ta trong trận *'),
    'dmor': (6, 9, 'sĩ khí quân giữ thành *'), 'awe': (4, 6, 'uy danh làm địch nao núng *'), 'save': (8, 14, 'sức bảo toàn quân khi tấn công *'),
    'guard': (30, 60, 'cơ hội thoát vây của các tướng *'), 'catch': (25, 50, 'cơ hội bắt tướng địch *'), 'sup': (25, 50, 'mức tiết kiệm lương hành quân *'),
    'gov': (5, 9, 'thu nhập thành có thái thú *'), 'grow': (20, 40, 'tốc độ trưởng thành của các tướng *'),
    'firm': (40, 70, 'sức chống mua chuộc *'), 'bribe': (18, 35, 'tài mua chuộc tướng địch *'),
}
FX = 'duel wit witHit witGuard ke ke_fire ke_raid ke_bluff ke_hold ke_empty see mor dmor awe save guard catch sup gov grow firm bribe'.split()

off = json.JSONDecoder().raw_decode(s[s.index('window.__TQ_DATA__=') + 19:])[0]['officers']
off = off.get('officers', off) if isinstance(off, dict) else off
off = list(off.values()) if isinstance(off, dict) else off
stats = {o['n']: o['s'] for o in off if o.get('f')}
m = re.search(r'^const GIFTS = (\{.*\});$', s, re.M)
G, byname = json.loads(m.group(1)), {o['id']: o['n'] for o in off if o.get('f')}
want = {}
for l in open(os.path.join(here, 'dat_nutuong', 'women.txt'), encoding='utf-8'):
    if l.strip() and l[0] != '#':
        n, k = l.split(':')
        want[n.strip()] = k.split()
rnd = lambda k, v: int(round(v)) if KEYS[k][0] >= 12 else round(v * 2) / 2
seen = set()
for oid, g in G.items():
    n = byname[oid]
    ks = want.pop(n)
    assert len(ks) == 2 and frozenset(ks) not in seen, n
    seen.add(frozenset(ks))
    st = stats[n]
    b = min(1.15, max(0.9, 0.9 + ((st[4] + max(st[:4])) / 2 - 65) / 25 * 0.25))    # a little more for the outstanding ones
    g[2] = {k: rnd(k, KEYS[k][0] * b * share) for k, share in zip(ks, (0.75, 0.45))}
assert not want, want
s = s[:m.start(1)] + json.dumps(G, ensure_ascii=False) + s[m.end(1):]
s, n = re.subn(r'^const GIFT_TXT = .*$', lambda _: 'const GIFT_TXT = ' + json.dumps({k: v[2] for k, v in KEYS.items()}, ensure_ascii=False) + ';', s, flags=re.M)
assert n == 1
s, n = re.subn(r'^const GIFT_CAP = .*$', lambda _: '// v1.81 (Nam): one budget for every gift. GIFT_FULL = a full strong effect, GIFT_CAP = the most a realm can have of it,\n// GIFT_FX = effects that every officer of the realm gets as if they were a skill of his own (read through skFx)\nconst GIFT_FULL = '
               + json.dumps({k: v[0] for k, v in KEYS.items()}) + ';\nconst GIFT_CAP = ' + json.dumps({k: v[1] for k, v in KEYS.items() if v[1]}) + ';\nconst GIFT_FX = new Set(' + json.dumps(FX) + ');', s, flags=re.M)
assert n == 1
rep("], big = { goldAll: 12, borderT: 10, tre: 12, stab: 2, loy: 3, atk: 2 };", "];")
rep("Object.fromEntries(L.map(k => [k, big[k] || 5]))", "Object.fromEntries(L.map((k, i) => [k, Math.round(GIFT_FULL[k] * (i ? 0.45 : 0.7) * 2) / 2]))")
rep("const K = ['lead', ...Object.keys(GIFT_CAP)]", "const K = Object.keys(GIFT_FULL)")
rep("v >= (['goldAll', 'borderT', 'tre'].includes(k) ? 15 : ['stab', 'atk'].includes(k) ? 3 : 6) ?", "v >= GIFT_FULL[k] * 0.6 ?")
rep("const giftText = g =>", "const giftFx = g => giftText(['', '', g[2]]);\nconst giftText = g =>")
rep("if (k !== 'lead') (by[k]", "if (GIFT_CAP[k]) (by[k]")
rep("const skFx = (D, oid, key) => oid ? skillsOf(D.balance, D, oid).reduce((a, x) => a + (x.fx?.[key] || 0), 0) : 0;",
    """const skFx = (D, oid, key) => oid ? skillsOf(D.balance, D, oid).reduce((a, x) => a + (x.fx?.[key] || 0), 0) + (GIFT_FX.has(key) ? giftPlus(D, oid, key) : 0) : 0;
// v1.81: what the women of his realm add to it, and her own gift for duels
const giftPlus = (D, oid, key) => { const f = CUR_ST?.officers?.[oid]?.fac; return (f ? giftE(D, CUR_ST, f).E[key] || 0 : 0) + (key === 'duel' && D.officers[oid].f ? giftOf(D, oid)?.[2].solo || 0 : 0); };""")

# ---- what a loan teaches: the officer's best stat; months needed = LEND.per + 1 for each LEND.gap points he is ahead of her, + 1 / 2 for a master of 80 / 90
rep("bfTop: 1, bfTopAt: 85 };", "bfTop: 1, bfTopAt: 85, gap: 12, perMax: 10, quick: 85, kingCap: 10 };")
rep("const gainStat = (D, W, i, n) =>", """// v1.81 (Nam): the points depend on his ability and on hers, and the further he is ahead of her the longer it takes.
// i = the best stat of his that she can still raise, need = loans to fill the bar alone, pts = hers, king = the ruler's
function stayPlan(D, st, w, h) {
  const hs = [0, 1, 2, 3, 4].map(i => rawStat(D, st, h, i)), i = [0, 1, 2, 3, 4].filter(i => rawStat(D, st, w, i) < 100).sort((a, b) => hs[b] - hs[a] || a - b)[0];
  if (i == null) return null;
  const need = Math.min(LEND.perMax, LEND.per + Math.ceil(Math.max(0, hs[i] - rawStat(D, st, w, i)) / LEND.gap) + (hs[i] >= 90 ? 2 : hs[i] >= 80 ? 1 : 0)), top = Math.max(...[0, 1, 2, 3, 4].map(k => rawStat(D, st, w, k)));
  const pts = lendPts(D, h) + (top >= LEND.quick ? 1 : 0);
  return { i, need, pts, king: pts >= 4 ? 2 : 1, left: Math.max(1, Math.ceil((1 - stayBar(st, w)) * need - 1e-6)) };
}
const stayBar = (st, w) => { const W = st.officers[w]; return W.sp ?? ((W.rw || 0) % 3) / 3; };   // saves before v1.81 counted to three
const gainStat = (D, W, i, n) =>""")
rep("""  W.rw = (W.rw || 0) + 1;
""", """  const p = stayPlan(D, st, w, h), bar = stayBar(st, w);
  W.rw = (W.rw || 0) + 1;
""")
a = s.index("  if (W.rw % LEND.per === 0) {")
b = s.index("  st.wedV = (st.wedV || 0) + 1;\n  return r;\n}", a)
s = s[:a] + """  W.sp = p ? bar + 1 / p.need : 0;
  if (W.sp >= 1 - 1e-6) {
    W.sp = 0; r.si = p.i; r.pts = gainStat(D, W, p.i, p.pts);
    const R = st.officers[st.factions[W.fac].ruler];   // the ruler profits by his wife's experience, up to LEND.kingCap points a stat
    if (husbandOf(st, w) === R.id) { R.wg = R.wg || [0, 0, 0, 0, 0]; r.king = gainStat(D, R, p.i, Math.min(p.king, LEND.kingCap - R.wg[p.i])); R.wg[p.i] += r.king; }
  }
""" + s[b:]
rep("(r.pts ? `; ${D.officers[w].n} ${STATN_VI[r.si]} +${r.pts}` : '')", "(r.pts ? `; ${D.officers[w].n} ${STATN_VI[r.si]} +${r.pts}` : '') + (r.king ? `, quân chủ ${STATN_VI[r.si]} +${r.king}` : '')")
rep("4 * lendGain(D, st, w, o.id) - (stayLeft", "4 * lendGain(D, st, w, o.id) + (p => (p ? 4 * p.pts / p.need : 0))(stayPlan(D, st, w, o.id)) - (stayLeft")

# ---- on screen
rep(".filter(o => lendCheck(D, st, w, o.id).ok).sort((a, b) => (a.loy ?? 0) - (b.loy ?? 0)), left = LEND.per - (st.officers[w].rw || 0) % LEND.per;", ".filter(o => lendCheck(D, st, w, o.id).ok).sort((a, b) => (a.loy ?? 0) - (b.loy ?? 0));")
rep("${left === 1 ? 'Lần này nàng được cộng điểm' : `Còn ${left} lần nữa nàng được cộng điểm`} một chỉ số ngẫu nhiên, tướng càng giỏi cộng càng nhiều. Tướng Võ",
    "Sau vài lần, nàng và quân chủ được cộng chỉ số giỏi nhất của tướng ấy (đã được ${Math.round(stayBar(st, w) * 100)}%). Tướng càng hơn nàng thì càng cần nhiều tháng. Tướng Võ")
rep("${left === 1 ? ` · nàng +${lendPts(D, o.id)}` : ''}<br><b", "<br>${(p => (p ? `${p.left === 1 ? 'Lần này' : `Sau ${p.left} lần`}: ${STATN_VI[p.i]} +${p.pts}, chúa +${p.king}` : ''))(stayPlan(D, st, w, o.id))}<br><b")
rep("Cứ ${LEND.per} lần, nàng được cộng 1 đến 4 điểm một chỉ số ngẫu nhiên, tướng càng giỏi cộng càng nhiều.", "Sau vài lần, nàng và quân chủ được cộng điểm vào chỉ số giỏi nhất của tướng ấy: tướng càng giỏi, nàng càng tài thì cộng càng nhiều, nhưng tướng càng hơn nàng thì càng lâu.")
rep("`Mị ${miOf(D, w)} · ${wedTr(w)}<br>${esc(D.cities[o.city].name.vi)}${o.rw ? ` · cho mượn ${o.rw} lần` : ''}", "`Mị ${miOf(D, w)} · ${esc(D.cities[o.city].name.vi)}${o.rw ? ` · mượn ${o.rw} lần` : ''}<br><b class=\"gfx\">${wedTr(w)}</b>: ${giftFx(giftOf(D, w))}")
rep("`Mị ${miOf(D, o.id)} · ${wedSt(o.id)}<br>${wedTr(o.id)}`, `<button class=\"mini red\" data-a=\"wed-ask\" data-v=\"${R}\"", "`Mị ${miOf(D, o.id)} · ${wedSt(o.id)}<br><b class=\"gfx\">${wedTr(o.id)}</b>: ${giftFx(giftOf(D, o.id))}`, `<button class=\"mini red\" data-a=\"wed-ask\" data-v=\"${R}\"")
rep(".stg { color: #2f6b2f; }", ".stg { color: #2f6b2f; } .gfx { color: #a3245a; } .or2.wd .tag2.busy { white-space: normal; max-width: 92px; text-align: center; line-height: 1.2; height: auto; }")
rep('<span class="tag2 busy">Tĩnh dưỡng ${left} tháng</span>', '<span class="tag2 busy">Nghỉ ${left} tháng</span>')
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
