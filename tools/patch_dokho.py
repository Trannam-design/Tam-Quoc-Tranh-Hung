#!/usr/bin/env python3
"""Computer levels measured again after v1.63-v1.80 (Nam 2026-12-27: Cao thủ hơi dễ, kiểm tra lại từng mức độ).
Usage: python3 tools/patch_dokho.py <in.html> <out.html> <version, digits only>
Re-runnable on a newer main: every replacement must match exactly once.
1 computer garrisons use a stratagem against the player's attacks (level key ke); 2 numbers of the four levels (dat_dokho/levels.json);
3 difficulty label of each faction (dat_dokho/faction_level.json, 308 games on Cao thủ)."""
import json, re, sys
from pathlib import Path

src, out, ver = sys.argv[1:4]
here = Path(__file__).resolve().parent / 'dat_dokho'
s = Path(src).read_text(encoding='utf-8')


def rep(a, b):
    global s
    n = s.count(a)
    assert n == 1, (n, a[:120])
    s = s.replace(a, b)


rep("\n// Resolve one battle. Changes only the numbers on the defending city;", "\n" + (here / 'engine.js').read_text(encoding='utf-8') + "\n// Resolve one battle. Changes only the numbers on the defending city;")
rep("      const con = autoContest(D, st, o.fac, t.from, tc.key, ids, defIds, SG, !!t.now, t.pos), conT = con.map(x => `; ${x}`).join('');",
    "      const KE = !SG && loser && loser !== st.player && o.fac === st.player ? aiKe(D, st, o.fac, t.from, tc.key, ids, defIds, troops, training, cityBld(B, home, 'power')) : null;\n"
    "      const con = autoContest(D, st, o.fac, t.from, tc.key, ids, defIds, SG, !!t.now, t.pos), conT = [...con, ...(KE ? [KE.say] : [])].map(x => `; ${x}`).join('');")
rep("const SS = SG && siegeSides(D, st, SG);", "const SS = (SG || KE) && siegeSides(D, st, SG || KE);")
rep("      if (SS) DA.defIds = SS.defIds;", "      if (SS) DA.defIds = SS.defIds;\n      if (KE) SS.atk.pos = t.pos;")
rep("const wA = Math.round((troops - (SG?.kill || 0)) * DA.kA)", "const wA = Math.round((troops - (SG?.kill || KE?.kill || 0)) * DA.kA)")
rep("if (SG) { res.atkLost += SG.kill; res.defLost += SG.lost; }", "if (SG || KE) { res.atkLost += (SG || KE).kill; res.defLost += (SG || KE).lost; }")

# the player is told that the forecast leaves this out
rep("${bondPairs(D, AR.ids) ? row('🤝', 'Thân tộc đồng lòng'", "${keP(D, st, c) && defIds.length ? row('🧠', 'Kế sách của địch', `khoảng ${Math.round(keP(D, st, c) * 100)}% sẽ dùng`, 'chưa tính vào dự báo') : ''}${bondPairs(D, AR.ids) ? row('🤝', 'Thân tộc đồng lòng'")

k = 'window.__TQ_DATA__='
i0 = s.index(k) + len(k)
data, end = json.JSONDecoder().raw_decode(s, i0)
L = data['balance']['ai']['levels']
AC = data['balance']['ai']['attackChance']['player']
for lv, x in json.loads((here / 'levels.json').read_text(encoding='utf-8')).items():
    if 'chance' in x:
        AC[lv] = x.pop('chance')
    L[lv].update(x)
DK = json.loads((here / 'faction_level.json').read_text(encoding='utf-8'))
for sc in data['scenarios'].values():
    for f in sc['factions']:
        if f['id'] in DK:
            f['dk'] = DK[f['id']]
s = s[:i0] + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + s[end:]
s, n = re.subn(r"const GAME_VER = '[^']*'", f"const GAME_VER = '{ver}'", s)
assert n == 1
Path(out).write_text(s, encoding='utf-8')
print('ok', len(s))
