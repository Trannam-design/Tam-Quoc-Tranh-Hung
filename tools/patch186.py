#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-28: more unique treasures: 11 to wear, 13 for the vault, most of them with an effect nothing else has.
data: tools/dat186 (items.json, icons/ made by mkicons.py from icons.html). Runs on top of patch181.
usage: patch186.py <index.html in> <out> <version>"""
import base64
import json
import re
import sys
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
HERE = Path(__file__).parent / 'dat186'


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- data
NEW = json.loads((HERE / 'items.json').read_text(encoding='utf-8'))
for name, make in (('ITEMS', lambda L: L + [{'o': None, **x} for x in NEW]),
                   ('ITEM_IMG', lambda m: {**m, **{x['id']: 'data:image/webp;base64,' + base64.b64encode((HERE / 'icons' / f"{x['id']}.webp").read_bytes()).decode() for x in NEW}})):
    i = s.index(f'const {name} = ') + len(f'const {name} = ')
    v, n = json.JSONDecoder().raw_decode(s[i:])
    s = s[:i] + json.dumps(make(v), ensure_ascii=False) + s[i + n:]

# ---- who has what; new effects of worn items
rep("st.items[x.id] = o && o.st !== 'dead' ? x.o : null; } vaultStart(st); }",
    "st.items[x.id] = o && o.st !== 'dead' ? x.o : null; if (x.own) st.items[x.id] = x.own.find(id => st.officers[id] && st.officers[id].st !== 'dead') || null; } vaultStart(st); }")
rep("  if (st.itemsVer < 3) {\n", "  for (const x of ITEMS) if (!(x.id in st.items)) st.items[x.id] = null;   // items of a newer version: an old save has to find them\n  if (st.itemsVer < 3) {\n")
rep("const ITEM_FXT = {\n", """const ITEM_FXT = {
  pierce: v => `Đấu tướng: giáp và tài đỡ của đối thủ mất ${v}% tác dụng`, taunt: v => `Khiêu chiến: địch dễ nhận lời hơn ${v}%`,
  iron: () => 'Thua đấu tướng cũng không bị thương', aura: v => `Mỗi tháng mọi tướng cùng thành +${v} trung thành`,
  year: v => `Mỗi năm +${v} Thống (tối đa +${GROW.cap})`, ke_raid: v => `Kế tập kích đêm +${v}% cơ hội`,
""")
rep("  dinh: { n: 'Đỉnh',", "  kyvat: { n: 'Kỳ vật', s: {}, f: {} },   // its stats are its own (st)\n  dinh: { n: 'Đỉnh',")
rep("a[i] += K.s[i][x.t - 1]; return a; }", "a[i] += K.s[i][x.t - 1]; (x.st || []).forEach((v, i) => { a[i] += v; }); return a; }")
rep("// one piece or more of each of the three sets on the same officer\n", """// two items made for each other: worn by two officers of one realm, both get the bonus
const ITEM_PAIR = { 'Can Tương Mạc Da': { s: [4, 4, 0, 0, 0], d: 'Hai tướng cùng thế lực mỗi người đeo một thanh: cả hai +4 Thống, +4 Võ' } };
// one piece or more of each of the three sets on the same officer
""")
rep("  for (const f in vt) vt[f].key = vt[f].ids.sort().join(',');\n", """  for (const f in vt) vt[f].key = vt[f].ids.sort().join(',');
  const pr = pairsWorn(st); for (const h in pr) add(h, ITEM_PAIR[pr[h]].s, {});
""")
rep("// the set bonuses an officer gets:", """// officers whose pair is complete: { officer id: name of the pair }
function pairsWorn(st) {
  const out = {};
  for (const n in ITEM_PAIR) {
    const H = ITEMS.filter(x => x.pair === n).map(x => st.items?.[x.id]);
    if (H.every(h => h && !isVault(h) && st.officers[h]?.fac) && new Set(H.map(h => st.officers[h].fac)).size === 1) for (const h of H) out[h] = n;
  }
  return out;
}
// the set bonuses an officer gets:""")
rep("o.loy = Math.min(100, o.loy + f.loyM); }\n", """o.loy = Math.min(100, o.loy + f.loyM);
    if (f.aura && o?.st === 'active' && o.fac) for (const y of Object.values(st.officers)) if (y.st === 'active' && y.fac === o.fac && y.city === o.city && y.loy != null) y.loy = Math.min(100, y.loy + f.aura); }
""")
rep("(1 - skFx(D, d, 'duelG') / 100)", "(1 - skFx(D, d, 'duelG') * (1 - Math.min(100, skFx(D, a, 'pierce')) / 100) / 100)")
rep("(1 - skFx(D, a, 'duelG') / 100)", "(1 - skFx(D, a, 'duelG') * (1 - Math.min(100, skFx(D, d, 'pierce')) / 100) / 100)")
rep("wound(st, l, 0.4 + skFx(D, w, 'maim') / 100, [1, 3])", "wound(st, l, skFx(D, l, 'iron') ? 0 : 0.4 + skFx(D, w, 'maim') / 100, [1, 3])")
rep("  return Math.max(t[2], Math.min(t[3], t[0] + t[1] * (r - 1))) * (f?.ruler === d ? 0.5 : 1);", "  return Math.min(0.95, Math.max(t[2], Math.min(t[3], t[0] + t[1] * (r - 1))) + skFx(D, a, 'taunt') / 100) * (f?.ruler === d ? 0.5 : 1);")

# ---- new effects of vault treasures
rep("function aiEquip(D, st) {", """// every January: Thất Tinh Đăng teaches the sharpest mind of the realm, Thái Công Binh Pháp its reader
function yearGrow(D, st, say) {
  if (!st.items || st.month !== 1) return;
  const up = (o, i, v) => { const g = o.g || (o.g = [0, 0, 0, 0, 0]), n = Math.min(v, GROW.cap - g[i], 100 - D.officers[o.id].s[i] - g[i]); if (n <= 0) return false; g[i] += n; return true; };
  for (const f of Object.values(st.factions)) {
    if (!f.alive) continue;
    const L = factionOfficers(st, f.id).filter(o => o.st === 'active');
    if (facFx(st, f.id, 'lamp')) { const o = [...L].sort((a, b) => D.officers[b.id].s[2] - D.officers[a.id].s[2] || a.id.localeCompare(b.id)).find(o => up(o, 2, facFx(st, f.id, 'lamp'))); if (o) say(f.id, `Thất Tinh Đăng: ${D.officers[o.id].n} Trí +1`); }
    for (const o of L) { const v = itemFx(st, o.id).year; if (v && up(o, 0, v)) say(f.id, `Thái Công Binh Pháp: ${D.officers[o.id].n} Thống +${v}`); }
  }
}
function aiEquip(D, st) {""")
rep("  aiEquip(D, st);\n", "  aiEquip(D, st);\n  yearGrow(D, st, say);\n")
rep("** giftsLately(B, st, from, to);", "** giftsLately(B, st, from, to) * (1 + facFx(st, from, 'gift') / 100);")
rep("Math.round(randInt(st, ...spec.goldRange) * m * sk))) | 0;", "Math.round(randInt(st, ...spec.goldRange) * m * sk))) * (1 + facFx(st, o.fac, 'gold') / 100) | 0;")
rep("    const cut = (field, share) => { const v = Math.round(c[field] * share);", "    const q = 1 - facFx(st, c.owner, 'calm') / 100, eS = Math.round((e.stability || 0) * q), eH = 1 - (1 - e.harvest) * q;   // Địa Động Nghi\n    const cut = (field, share) => { const v = Math.round(c[field] * share * q);")
rep("c.stability = Math.max(0, c.stability - e.stability);", "c.stability = Math.max(0, c.stability - eS);", 2)
rep("trị an −${e.stability}`", "trị an −${eS}`", 2)
rep("'drought') { c.harvestBonus = e.harvest;", "'drought') { c.harvestBonus = eH;")
rep("thu hoạch kỳ tới −${Math.round((1 - e.harvest) * 100)}%", "thu hoạch kỳ tới −${Math.round((1 - eH) * 100)}%")
rep("{ return Math.max(0, c.troops - (c.trIn && c.trIn.t === st.turn ? c.trIn.n : 0)); }", "{ return Math.max(0, c.troops - (c.trIn && c.trIn.t === st.turn && !facFx(st, c.owner, 'march') ? c.trIn.n : 0)); }")
rep("return Math.round(m * Math.min(AS.cap, AS.per * Math.max(0, cs.length - AS.free))); }", "return Math.round(m * Math.min(AS.cap, AS.per * Math.max(0, cs.length - AS.free)) * (1 - facFx(CUR_ST, cs[0]?.owner, 'admin') / 100)); }")
rep("skFx(D, oid, 'bribe') / 100) * (1 - skFx(D, tid, 'firm') / 100)", "(skFx(D, oid, 'bribe') + facFx(st, st.officers[oid]?.fac, 'bribe')) / 100) * (1 - Math.min(95, skFx(D, tid, 'firm')) / 100) * (1 - facFx(st, x.fac, 'firm') / 100)")
rep("kA: (1 - skTop(D, atk.ids, 'save') / 100) * (1 - deadCut(D, pA))", "kA: (1 - skTop(D, atk.ids, 'save') / 100) * (1 - deadCut(D, pA)) * (1 + facFx(CUR_ST, c.owner, 'maze') / 100)")
rep("const atkLost = Math.round(x.aLost * kA)", "const atkLost = Math.min(atk.troops, Math.round(x.aLost * kA))")

# ---- interface: the pair in the item window and on the officer card
rep("  if (x.c !== 'k' && (mineOff || myVault)) {\n", "  if (x.pair) h += `<div class=\"it-set\"><b>Cặp ${esc(x.pair)}</b><p>${esc(ITEM_PAIR[x.pair].d)}</p></div>`;\n  if (x.c !== 'k' && (mineOff || myVault)) {\n")
rep("notes.push(b.trio ? b.n : `${b.n} ${b.c}/4`);\n", "notes.push(b.trio ? b.n : `${b.n} ${b.c}/4`);\n  if (pairsWorn(st)[oid]) notes.push(`Cặp ${pairsWorn(st)[oid]}: +4 Thống, +4 Võ`);\n")
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
