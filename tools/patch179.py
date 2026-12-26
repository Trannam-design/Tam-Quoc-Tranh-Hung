#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-26: more and changed officer skills; one officer can have several, at most 4.
skills: tools/dat179/skills.json (new) + the old ones in balance.skills; who has what: tools/dat179/officers.txt,
the others by their stats (assign). officers[].k = main skill, .ks = all of them.
usage: patch179.py <index.html in> <out> <version, e.g. 1.79>"""
import json
import re
import sys
import zlib
from pathlib import Path

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
HERE = Path(__file__).parent / 'dat179'


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- data
i = s.index('{', s.index('window.__TQ_DATA__='))
data, n = json.JSONDecoder().raw_decode(s[i:])
SK, OFF = data['balance']['skills'], data['officers']['officers']
for k, g in dict(vuongta='c', dondien='c', thuongtai='c', tructhanh='c', tamhien='n', nhanduc='n', cauhien='n', bienthuyet='n', hieutrieu='n',
                 luyenbinh='b', vosong='b', dungtuong='b', hoake='m', cothu='t', thantoan='m', nhanvong='n', kybinh='b', thuyquan='b',
                 nhanduc_lb='n', vosong_lb='b').items():
    SK[k]['g'] = g
SK['nhanduc_lb']['u'] = SK['vosong_lb']['u'] = 1
SK['vosong_lb']['as'] = 'vosong'
SK['vosong'].update(desc='Sức mạnh đạo quân +20%; đấu tướng +5% sức', fx={'duel': 5})
SK['dungtuong']['desc'] = 'Sức mạnh đạo quân +10%'
SK['thantoan'].update(desc='Mưu kế: sức mạnh đạo quân +10%; đấu trí +5% sức', fx={'wit': 5})   # tacticPower halves the 1.2
SK['hoake']['desc'] = 'Hỏa công: sức mạnh đạo quân +25%; kế Hỏa công +15% cơ hội'
SK['kybinh'].update(desc='Kỵ binh tinh nhuệ: khi tấn công sức mạnh +15%', eff={'atkO': 1.15})
SK['_note'] += ' v1.79: g = nhóm, u = riêng một người, as = tính như kỹ năng kia, fx = phần trăm / điểm cộng (skFx, skTop), atkO = chỉ khi tấn công.'
for k, v in json.loads((HERE / 'skills.json').read_text(encoding='utf-8')).items():
    SK[k] = {**v, 'active': True}
for k, v in SK.items():   # a personal skill: the card says "Độc nhất", no need to repeat the owner's name
    if k != '_note' and v.get('u'):
        d = v['desc'].split(': ', 1)[1]; v['desc'] = d[0].upper() + d[1:]
KEYS = {k for k in SK if k != '_note'}


def assign(o):
    """skills by stats: the stronger the officer the more (0-3), a stat far above its bar first; variety from the id"""
    C, S, I, G, H = o['s']
    h = zlib.crc32(o['id'].encode())
    pick = lambda L, d: L[(h >> d) % len(L)]
    c = []
    if S >= 78: c.append((S - 72, 'dungtuong'))
    if S >= 70: c.append((S - 70, pick(['dondau', 'tienphong', 'thancung', 'datap', 'truykich'], 1)))
    if C >= 70: c.append((C - 69, pick(['luyenbinh', 'cothu', 'aibinh', 'congthanh', 'tuthu', 'tienphong'], 4)))
    if I >= 80: c.append((I - 76, pick(['quymuu', 'nhinthau', 'nghibinh'], 7)))
    if I >= 74: c.append((I - 73, pick(['bachoc', 'nhinthau', 'nghibinh', 'lygian'], 9)))
    if G >= 84: c.append((G - 80, 'vuongta'))
    if G >= 74: c.append((G - 73, pick(['dondien', 'thuongtai', 'tructhanh', 'trithe', 'vanluong', 'andan'], 12)))
    if H >= 80 and o.get('f') and h & 3: c.append((H - 79, 'duyendang'))
    if H >= 74: c.append((H - 74, pick(['nhanvong', 'cauhien', 'sutiet', 'andan', 'tinhmat'], 16)))
    top = max(o['s'])
    n = 0 if top < 70 else 1 if top < 78 else 2 if top < 88 else 3
    out = []
    for _, k in sorted(c, key=lambda x: -x[0]):
        if k not in out: out.append(k)
    return out[:n]


hand, names = {}, {}
for o in OFF: names.setdefault(o['n'], []).append(o['id'])
for ln in (HERE / 'officers.txt').read_text(encoding='utf-8').splitlines():
    if not ln.strip() or ln.startswith('#'): continue
    who, ks = ln.split('|')
    if '#' in who: oid = 'O' + who.split('#')[1]
    else:
        assert len(names.get(who, [])) == 1, ('tên không khớp', who, names.get(who))
        oid = names[who][0]
    assert oid not in hand, who
    hand[oid] = ks.split()
own = {}
for o in OFF:
    ks = hand.get(o['id']) or assign(o)
    old = o.get('k')
    if old and old not in ks and not any(SK[k].get('as') == old for k in ks) and o['id'] not in hand: ks = ([old] + ks)[:4]
    assert len(ks) <= 4 and len(set(ks)) == len(ks) and set(ks) <= KEYS, (o['n'], ks)
    o.pop('k', None); o.pop('ks', None)
    if ks: o['k'], o['ks'] = ks[0], ks
    for k in ks:
        if SK[k].get('u'): assert k not in own, k; own[k] = o['n']
s = s[:i] + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + s[i + n:]
print({m: sum(len(o.get('ks', [])) == m for o in OFF) for m in range(5)})
use = {k: sum(k in o.get('ks', []) for o in OFF) for k in KEYS}

# ---- engine: helpers
a = s.index('function skillOf(B, D, oid) {'); b = s.index('\nfunction eGov(', a)
s = s[:a] + """// v1.79 (Nam): an officer has up to 4 skills: .ks, the first (.k) is the main one. A child born in the game takes after both parents.
const SK_MAX = 4, NO_SK = [];
function skKeys(D, oid) {
  const d = D.officers[oid];
  if (!d) return NO_SK;
  if (d.ks || !d.kid) return d.ks || NO_SK;
  if (d._sk) return d._sk;
  const S = D.balance.skills, P = (d.r || []).filter(([t]) => t === 'father' || t === 'mother').map(([, id]) => skKeys(D, id).filter(k => !S[k].u)), L = [];
  for (let i = 0; i < SK_MAX && L.length < 3; i++) for (const p of P) if (p[i] && !L.includes(p[i]) && L.length < 3) L.push(p[i]);
  Object.defineProperty(d, '_sk', { value: L, enumerable: false, configurable: true });
  return L;
}
const skillsOf = (B, D, oid) => skKeys(D, oid).map(k => B.skills?.[k]).filter(Boolean);
const skillOf = (B, D, oid) => skillsOf(B, D, oid)[0] || null;   // the main skill
// has the skill itself, or a personal one that counts as it (Võ thánh = Vô song)
const hasSk = (D, oid, k) => skKeys(D, oid).some(x => x === k || D.balance.skills[x]?.as === k);
// percent (or points) of one effect: summed over an officer's skills / the best officer of a group
const skFx = (D, oid, key) => oid ? skillsOf(D.balance, D, oid).reduce((a, x) => a + (x.fx?.[key] || 0), 0) : 0;
const skTop = (D, ids, key) => (ids || []).reduce((a, id) => Math.max(a, skFx(D, id, key)), 0);
function skillMult(B, D, oid, type) {
  let m = 1;
  for (const x of skillsOf(B, D, oid)) if (x.active) m += (x.eff[type] ?? 1) * (DEV_TASKS.has(type) ? (x.eff.dev ?? 1) : 1) - 1;
  return m;
}
""" + s[b:]

# ---- engine: battle
rep("  const vals = ids.map(id => skillOf(B, D, id)).filter(s => s && s.active && s.eff[key] != null)", "  const vals = ids.flatMap(id => skillsOf(B, D, id)).filter(s => s.active && s.eff[key] != null)")
rep("  let p = bestEff(B, D, ids, 'atk') * bestEff(B, D, ids, 'fire');", "  let p = Math.max(bestEff(B, D, ids, 'atk'), defending ? 1 : bestEff(B, D, ids, 'atkO')) * bestEff(B, D, ids, 'fire');")
rep("  const ma = moraleOf((atk.mA ?? 100) + cheerArmy(B, CUR_ST, atk.ids)), md = moraleOf((atk.mD ?? 100) + cheerOf(B, CUR_ST, c));",
    "  // v1.79: skills on morale: own side up (mor, dmor when holding a city), the other side down (awe)\n"
    "  const ma = moraleOf((atk.mA ?? 100) + cheerArmy(B, CUR_ST, atk.ids) + skTop(D, atk.ids, 'mor') - skTop(D, defIds, 'awe'));\n"
    "  const md = moraleOf((atk.mD ?? 100) + cheerOf(B, CUR_ST, c) + skTop(D, defIds, 'mor') + skTop(D, defIds, 'dmor') - skTop(D, atk.ids, 'awe'));")
rep("wallFactor(B, c.wall * (1 - techSiege(D, CUR_ST, atk)))", "wallFactor(B, c.wall * (1 - Math.min(0.8, techSiege(D, CUR_ST, atk) + skTop(D, atk.ids, 'siege') / 100)) * (1 + skTop(D, defIds, 'wall') / 100))")
rep("  const atkLost = Math.round(x.aLost), defLost", "  const atkLost = Math.round(x.aLost * (1 - skTop(D, atk.ids, 'save') / 100)), defLost")
rep("T.map(x => Math.round(x.aLost))", "T.map(x => Math.round(x.aLost * (1 - skTop(D, atk.ids, 'save') / 100)))")
rep("atk.ids.some(x => D.officers[x]?.k === k)", "atk.ids.some(x => hasSk(D, x, k))")
food = "Math.round(B.economy.upkeepFoodPer1000 * troops / 1000 * (B.economy.attackFoodMult - 1))"
rep(food, food[:-1] + " * (1 - skTop(D, ids, 'sup') / 100))", 2)
rep("* (1 - luckEsc(D, CUR_ST, x.id)); }", "* (1 - luckEsc(D, CUR_ST, x.id)) * (1 - (CUR_ST?.cities[x.city] ? skTop(D, officersIn(CUR_ST, x.city, x.fac).map(y => y.id), 'guard') : 0) / 100); }")
rep("rand(st) < capChance(D, x, base))", "rand(st) < capChance(D, x, base) * (1 + skTop(D, DA.defIds, 'catch') / 100))")
rep("rand(st) < capChance(D, x, B.prison.capDef))", "rand(st) < capChance(D, x, B.prison.capDef) * (1 + (st.lastBattle?.target === city.key && st.lastBattle.fac === fac ? skTop(D, st.lastBattle.ids, 'catch') : 0) / 100))")
rep("(1 + itemFx(st, oid).duel / 100)", "(1 + (itemFx(st, oid).duel + skFx(D, oid, 'duel')) / 100)")
rep("roll(a) * (1 - itemFx(st, d).guard / 100), pd = roll(d) * (1 - itemFx(st, a).guard / 100)", "roll(a) * (1 - (itemFx(st, d).guard + skFx(D, d, 'duelG')) / 100), pd = roll(d) * (1 - (itemFx(st, a).guard + skFx(D, a, 'duelG')) / 100)")
rep("(K.sk[D.officers[id].k] || 0) - Math.max(0, e - 60) * K.foe", "Math.max(0, ...Object.keys(K.sk).map(x => hasSk(D, id, x) ? K.sk[x] : 0))\n    + (skFx(D, id, 'ke') + skFx(D, id, 'ke_' + k)) / 100 - skTop(D, sg.ids.filter(x => !sg.outA.includes(x)), 'see') / 100 - Math.max(0, e - 60) * K.foe")
rep("stat(D, id, 'STR') * 0.35 + stat(D, id, 'INT') * 0.15;", "stat(D, id, 'STR') * 0.35 + stat(D, id, 'INT') * 0.15 + skillsOf(D.balance, D, id).reduce((a, x) => a + ('bmt'.includes(x.g) ? 1.5 : 0) + (x.u ? 2 : 0), 0);")
# ---- engine: the rest
rep("return i * i / T.rpDiv * (T.skillRp[D.officers[oid].k] || 1);", "return i * i / T.rpDiv * (Math.max(1, ...Object.keys(T.skillRp).map(k => hasSk(D, oid, k) ? T.skillRp[k] : 1)) + skFx(D, oid, 'rp') / 100);")
rep("cityBld(B, city, 'market') * techPct", "cityBld(B, city, 'market') * (1 + skFx(D, city.gov, 'gov') / 100) * techPct")
rep("cityBld(B, city, 'harvest') * (city", "cityBld(B, city, 'harvest') * (1 + skFx(D, city.gov, 'gov') / 100) * (city")
rep("skillMult(B, D, oid, 'persuade') * Math.max(0, sp.loyFloor - x.loy) / 50", "(skillMult(B, D, oid, 'persuade') + skFx(D, oid, 'bribe') / 100) * (1 - skFx(D, tid, 'firm') / 100) * Math.max(0, sp.loyFloor - x.loy) / 50")
rep("(TE.loy || 0) + wedLoy(D, st, o));", "(TE.loy || 0) + wedLoy(D, st, o) + skFx(D, o.id, 'loy'));")
rep("x.xp[k] = (x.xp[k] || 0) + n;", "x.xp[k] = (x.xp[k] || 0) + n * (1 + skFx(D, oid, 'grow') / 100);")
rep("(hasTrait(D, oid, 'tai') ? 1.6 : 1);", "(hasTrait(D, oid, 'tai') ? 1.6 : 1) * (1 + skFx(D, oid, 'tre') / 100);")
rep("cha = stat(D, oid, 'CHA');\n      if (kind === 'gift')", "cha = envoyCha(D, oid);\n      if (kind === 'gift')")
rep("function diploChance(B, st,", "const envoyCha = (D, oid) => stat(D, oid, 'CHA') + skFx(D, oid, 'dip');   // v1.79: Sứ tiết\nfunction diploChance(B, st,")
# the envoy as the screens show it
s, k = re.subn(r"env \? stat\(D, env\.id, 'CHA'\) : 50", "env ? envoyCha(D, env.id) : 50", s)
assert k >= 3, k
rep("fac, stat(D, oid, 'CHA'))", "fac, envoyCha(D, oid))")
rep("kind, stat(D, oid, 'CHA')) * 100", "kind, envoyCha(D, oid)) * 100")

# ---- screens
a = s.index('function skillTag(id, long = false) {'); b = s.index('\n}\n', a) + 3
s = s[:a] + """// v1.79 (Nam): several skills. In lists: the main one and "+n"; long = all of them, a tap tells what one does
const SKG = { b: 'Chiến trận', m: 'Mưu lược', t: 'Giữ thành', c: 'Nội chính', n: 'Nhân sự' };
function skillTag(id, long = false) {
  const D = A.D, L = skillsOf(D.balance, D, id);
  if (!L.length) return '';
  if (!long) return `<span class="skill g-${L[0].g}">✦ ${esc(L[0].name)}${L.length > 1 ? ` <small>+${L.length - 1}</small>` : ''}</span>`;
  return `<span class="skrow">${skKeys(D, id).map(k => `<i class="skill g-${D.balance.skills[k].g}" data-a="sk-tip" data-v="${k}">✦ ${esc(D.balance.skills[k].name)}</i>`).join('')}</span>`;
}
const skMini = (id, cls = 'sk2') => { const L = skillsOf(A.D.balance, A.D, id); return L.length ? `<span class="${cls} g-${L[0].g}">✦ ${esc(L[0].name)}</span>${L.length > 1 ? `<span class="skn">+${L.length - 1}</span>` : ''}` : ''; };
const skillList = id => { const L = skillsOf(A.D.balance, A.D, id); return L.length ? `<div class="skl">${L.map(x => `<p class="g-${x.g}"><b>✦ ${esc(x.name)}<i>${x.u ? 'Độc nhất' : SKG[x.g]}</i></b>${esc(x.desc)}</p>`).join('')}</div>` : '<p class="ro-no">Không có kỹ năng đặc biệt.</p>'; };
""" + s[b:]
rep("""' · Chúa công' : ''}</small>${skillTag(oid, true)}""", """' · Chúa công' : ''}</small>""")
rep("""<div class="oc-more">${bioHtml(oid)}""", """<div class="oc-more"><h4 class="ro-h">Kỹ năng</h4>${skillList(oid)}${bioHtml(oid)}""")
rep("""${sk ? `<p class="ro-sk"><b>✦ ${esc(sk.name)}</b>${esc(sk.desc)}</p>` : '<p class="ro-no">Không có kỹ năng đặc biệt.</p>'}""", "${skillList(id)}")
rep("""${sk ? `<span class="sk2">✦ ${esc(sk.name)}</span>` : ''}</span>\n      <span class="sts2">""", """${skMini(o.id)}</span>\n      <span class="sts2">""")
rep("""${!role && sk ? `<span class="sk2">✦ ${esc(sk.name)}</span>` : ''}""", """${!role && sk ? skMini(o.id) : ''}""")
rep("""${sk ? ` <i class="sk">✦ ${esc(sk.name)}</i>` : ''}</b>""", """</b>""")
rep("""data-n="${esc(fold(d.n))}">${portrait(id)}<span class="t">""", """data-n="${esc(fold(d.n + ' ' + skillsOf(D.balance, D, id).map(x => x.name).join(' ')))}">${portrait(id)}<span class="t">""")
rep("""${d.s[i]}</span>`).join('')}</span></span></div>`;
  }
  h += `</div><div class="actions"><button class="parch-btn" data-a="close">Đóng""", """${d.s[i]}</span>`).join('')}</span>${sk ? `<span class="ros-sk">${skillsOf(D.balance, D, id).map(x => `<i class="g-${x.g}">${esc(x.name)}</i>`).join('')}</span>` : ''}</span></div>`;
  }
  h += `</div><div class="actions"><button class="parch-btn" data-a="close">Đóng""")
rep('placeholder="Tìm tên…" value="${esc(g.q)}"', 'placeholder="Tìm tên, kỹ năng…" value="${esc(g.q)}"')
rep("filter(id => !f || fold(D.officers[id].n).includes(f))", "filter(id => !f || fold(D.officers[id].n + ' ' + skillsOf(D.balance, D, id).map(x => x.name).join(' ')).includes(f))")
rep("    case 'gx': {", "    case 'sk-tip': { const x = A.D.balance.skills[v]; if (x) toast(`${x.name}: ${x.desc}`, 4200); break; }\n    case 'gx': {")
rep("  return k ? stat(D, oid, k) : 0;\n}\nfunction ntBest", "  return k ? stat(D, oid, k) * (['search', 'persuade'].includes(t) ? skillMult(B, D, oid, t) : t === 'bribe' ? skillMult(B, D, oid, 'persuade') + skFx(D, oid, 'bribe') / 100 : 1) + (t === 'diplo' ? skFx(D, oid, 'dip') : 0) : 0;\n}\nfunction ntBest")
i = s.index('</style>')
s = s[:i] + """/* v1.79 several skills */
.g-b { --sg: #a3261a; } .g-m { --sg: #2b4f8f; } .g-t { --sg: #4f5a5e; } .g-c { --sg: #3a6b22; } .g-n { --sg: #8a4a0a; }
.skrow { display: flex; flex-wrap: wrap; gap: 3px 4px; margin: 3px 0; }
.skrow .skill { margin: 0; font-style: normal; cursor: pointer; }
.skill[class*=" g-"], .sk2[class*=" g-"] { color: var(--sg); }
.skn { flex: none; font: 700 11px var(--ui); color: #7a4a00; margin-left: 2px; }
.skl { display: grid; gap: 4px; }
.skl p { margin: 0; padding: 4px 8px; font: 13px/1.35 var(--ui); color: #2e1406; background: #fff6dc99; border-left: 3px solid var(--sg); border-radius: 3px; }
.skl b { display: flex; justify-content: space-between; align-items: baseline; font-size: 14px; color: var(--sg); }
.skl b i { font: 600 11px var(--ui); color: #7d6444; }
.or2 .n .sk2 { flex: 0 1 auto; min-width: 0; }
.ros-gq, .ros-gq .sort2 { flex-wrap: wrap; } .ros-gq #rosq { flex: 1 1 100%; width: 100%; min-width: 0; box-sizing: border-box; }
.ros-sk { display: flex; flex-wrap: wrap; gap: 2px 8px; margin-top: 2px; } .ros-sk i { font: 600 12px var(--ui); color: var(--sg); white-space: nowrap; } .ros-sk i::before { content: '✦ '; font-size: 10px; }
""" + s[i:]
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
