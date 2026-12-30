#!/usr/bin/env python3
"""Nam 2026-12-30: "Thêm một màn chơi Lã Bố là thế lực riêng". New scenario S198 (month 1, 198) and a 44th city, Tiểu Bái,
which Lưu Bị held until Cao Thuận took it later that year. Runs on the v2.00 page; then roads125.py, map108.py, map200.py.
usage: patch201.py <index.html in> <officers.v0.12.json> <out> <version>"""
import copy, hashlib, json, os, re, sys
src, offf, dst, ver = sys.argv[1:5]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat201')
s = open(src, encoding='utf-8').read(); TAG = 'window.__TQ_DATA__='; a = s.index(TAG) + len(TAG)
D, b = json.JSONDecoder().raw_decode(s, a)
offs = D['officers']['officers']; G = {o['id']: o for o in offs}; SK = D['balance']['skills']; SC = D['scenarios']
FL = {}
for o in json.load(open(offf, encoding='utf-8'))['officers']: FL.setdefault(o['source']['rawName'], []).append(o)
MADE = {'秦宜禄': ('O9411', 'Tần Nghi Lộc', 165, 199, 'b', 2, [44, 52, 40, 42, 50]), '薛洪': ('O9412', 'Tiết Hồng', 160, 215, 'bd', 1, [52, 46, 60, 66, 58]),
        '缪尚': ('O9413', 'Mâu Thượng', 162, 215, 'bd', 2, [58, 58, 52, 56, 52])}
NAME = {'许汜': 'Hứa Tĩ', '李暹': 'Lý Tiêm'}
YEARS = {'李暹': 198}
BG = {0: 0, 1: 1, 2: 2, 3: 2, 4: 4}
h01 = lambda x: int(hashlib.md5(x.encode()).hexdigest()[:8], 16) / 0xffffffff
loy = lambda i, sid: int(72 + 22 * h01(i + 'loy' + sid))

# ---- Tiểu Bái (Bái quốc), between Bộc Dương and Hạ Bì
CK = {c['key']: c for c in D['cities']['cities']}; CK['xiapi']['pos'] = [233.0, 79.5]
D['cities']['cities'].append({'key': 'xiaopei', 'name': {'vi': 'Tiểu Bái', 'zh': '小沛', 'en': 'Xiaopei'}, 'class': 'town', 'pos': [211.5, 73.5], 'histPop140': 251393, 'histPopNote': None})
R = [r for r in D['cities']['roads'] if sorted(r) != ['chenliu', 'xiapi']]; assert len(R) == len(D['cities']['roads']) - 1
D['cities']['roads'] = sorted(R + [['puyang', 'xiaopei'], ['xiapi', 'xiaopei'], ['chenliu', 'xiaopei'], ['shouchun', 'xiaopei']])
D['cities']['version'] = '0.5.0'
OWN = {'S184': 'trieu', 'S189': None, 'S190': None, 'S200': 'luu', 'S208': 'tao', 'S219': 'tao', 'S221': 'nguy', 'S225': 'nguy', 'S228': 'nguy'}
for sid, o in OWN.items():
    S = SC[sid]; S['cityState']['xiaopei'] = {'pop': 34000, 'level': 1, 'farm': 280, 'commerce': 200, 'wall': 240, 'troops': 3000, 'training': 40, 'stability': 70}
    if o: next(f for f in S['factions'] if f['id'] == f'{sid}_{o}')['cities'].append('xiaopei')

# ---- new officers
new = []
for l in open(os.path.join(here, 'new.txt'), encoding='utf-8'):
    if not l.strip() or l[0] == '#': continue
    zh, vi, sk, pl, bio = l.rstrip('\n').split('|')
    if zh in MADE:
        i, n, by, dd, yu, bg, st = MADE[zh]; rec = {'id': i, 'n': n, 'zh': zh, 'f': 0, 'b': by, 'd': dd, 'de': by + 20, 's': st, 'r': [], 'bg': bg, 'yu': yu}
    else:
        assert len(FL[zh]) == 1; o = FL[zh][0]; t = o['stats']
        rec = {'id': o['id'], 'n': NAME.get(zh) or o['name']['vi'], 'zh': zh, 'f': 0, 'b': o['born'], 'd': YEARS.get(zh, o['died']), 'de': o['debut'],
               's': [t[k] for k in ('CMD', 'STR', 'INT', 'GOV', 'CHA')], 'r': [], 'bg': BG.get(o['codes']['identity'], 2)}
    assert rec['id'] not in G and rec['n'] not in {o['n'] for o in offs}, (zh, rec['n'])
    ks = sk.split(','); assert all(k in SK and not SK[k].get('u') for k in ks), ks
    rec['k'], rec['ks'], rec['bio'] = ks[0], ks, bio; G[rec['id']] = rec; offs.append(rec)
    new.append((rec, {x.split()[0]: x.split()[1:] for x in pl.split(';')}))
BY = {}
for o in offs: BY.setdefault(o['zh'], []).append(o['id'])
# Tam quốc chí, Vũ Đế kỷ, year 198: Tào Tháo took Lữ Bố's "valiant general" Thành Liêm at Hạ Bì, so not dead in 195
G[BY['成廉'][0]]['d'] = 198
one = lambda z: BY[z][0] if len(BY[z]) == 1 else sys.exit('trùng tên ' + z)

# ---- S198
S = copy.deepcopy(SC['S200']); sid = 'S198'
S.update(scenarioId=sid, name={'vi': 'Lữ Bố cứ Từ Châu'}, start={**S['start'], 'year': 198, 'month': 1},
         source='S200 + dat201 (Tam quốc chí, Tư trị thông giám)', desc=open(os.path.join(here, 'desc.txt'), encoding='utf-8').read().strip())
X = json.load(open(os.path.join(here, 's198.json'), encoding='utf-8'))
F200 = {f['id'][5:]: f for f in SC['S200']['factions']}
S['factions'] = []
for k, v in X['factions'].items():
    f = {**F200.get(k, {}), **{x: y for x, y in v.items() if x not in ('ruler', 'col', 'set')}, 'id': f'{sid}_{k}'}
    if 'ruler' in v: f['rulerId'] = one(v['ruler'])
    S['factions'].append(f)
S['relations'] = [{'a': f'{sid}_{r[0]}', 'b': f'{sid}_{r[1]}', **r[2]} for r in X['relations']]
for r in SC['S200']['relations']:
    x, y = r['a'][5:], r['b'][5:]
    if {x, y} in ({'chuong', 'lo'}, {'cong', 'vien'}): S['relations'].append({**r, 'a': f'{sid}_{x}', 'b': f'{sid}_{y}'})
P = {p['id']: p for p in S['officers']}
for r, _ in new: P.setdefault(r['id'], None)
own = {c: f['id'] for f in S['factions'] for c in f['cities']}
keep = set(X['copy'])                 # factions whose people stand as in S200
for i, p in P.items():
    if p and p['st'] == 'active':
        k = p['fac'][5:]
        P[i] = {**p, 'fac': f'{sid}_{k}'} if k in keep else None
put = {}
for k, cs in X['put'].items():
    for c, z in cs.items():
        for x in z.split():
            x, _, ly = x.partition(':'); i = one(x); assert i not in put, x; put[i] = 1
            P[i] = {'id': i, 'st': 'active', 'city': c, 'fac': f'{sid}_{k}', 'loy': int(ly) if ly else loy(i, sid)}
for c, z in X['free'].items():
    for x in z.split():
        i = one(x); assert i not in put, x; put[i] = 1
        P[i] = {'id': i, 'st': 'free' if (G[i]['de'] or 0) <= 198 else 'future', 'city': c}
for r, pl in new:
    if 'S198' not in pl: continue
    f, c = pl['S198']; P[r['id']] = {'id': r['id'], 'st': 'active', 'city': c, 'fac': f'{sid}_{f}', 'loy': loy(r['id'], sid)} if f != '-' else {'id': r['id'], 'st': 'free', 'city': c}
lost = [i for i, p in P.items() if p is None]
if lost: print('CHƯA XẾP', [G[i]['zh'] for i in lost])
for o in offs:                        # nobody alive is forgotten; women always appear
    if o['id'] not in P and ((o['d'] or 999) >= 198 and (o['b'] or 0) <= 198 or o.get('f')): print('THIẾU', o['zh'], o['n'], o['b'], o['d'])
for p in P.values():
    o = G[p['id']]
    if p['st'] == 'future' and (o['de'] or 0) <= 198: p['st'] = 'free'
    if p['st'] == 'free' and (o['de'] or 0) > 198: p['st'] = 'future'
    if p['st'] == 'active':
        if own.get(p['city']) != p['fac']: print('SAI THÀNH', o['zh'], p)
        if not o.get('f') and (o['d'] or 999) < 198: print('ĐÃ CHẾT', o['zh'], o['d'])
        if o['b'] and 198 - o['b'] < 14: print('CÒN NHỎ', o['zh'], o['b'])
S['officers'] = [p for p in P.values() if G[p['id']].get('f') or (G[p['id']]['d'] or 999) >= 198]
for c, v in X['cities'].items(): S['cityState'].setdefault(c, {}).update(v)
assert set(S['cityState']) == {c['key'] for c in D['cities']['cities']}
SC[sid] = S
# ---- the other scenarios: the new officers, and Tiểu Bái's garrison
for sd, T in SC.items():
    if sd == sid: continue
    yr = T['start']['year']; Q = {p['id']: p for p in T['officers']}
    for r, pl in new:
        if (r['d'] or 999) < yr: continue
        if sd in pl:
            f, c = pl[sd]; assert c in next(x for x in T['factions'] if x['id'] == f'{sd}_{f}')['cities']
            p = {'id': r['id'], 'st': 'active', 'city': c, 'fac': f'{sd}_{f}', 'loy': loy(r['id'], sd)}
        else: p = {'id': r['id'], 'st': 'free' if r['de'] <= yr else 'future', 'city': pl['S198'][1]}
        T['officers'].append(p); Q[p['id']] = p
    for z in X['toXiaopei'].get(sd, '').split():
        p = Q[one(z)]; assert p['st'] == 'active' and 'xiaopei' in next(x for x in T['factions'] if x['id'] == p['fac'])['cities'], (sd, z); p['city'] = 'xiaopei'
f = next(x for x in SC['S200']['factions'] if x['id'] == 'S200_luu'); f['capital'] = 'xiaopei'
SC['S200']['cityState']['xiaopei']['troops'] = 5000; SC['S200']['desc'] = SC['S200']['desc'].replace('phản Tào, giữ Từ Châu', 'phản Tào, đóng ở Tiểu Bái, để Quan Vũ giữ Hạ Bì')
TS = D['balance']['tech']['factionSet']
for k, v in X['factions'].items(): TS[f'{sid}_{k}'] = v['set']
for f in S['factions']:
    m = [p for p in S['officers'] if p.get('fac') == f['id']]
    print(f['name'], len([p for p in m if not G[p['id']].get('f')]), 'tướng', sum(S['cityState'][c]['troops'] for c in f['cities']), 'quân', len(f['cities']), 'thành', {c: sum(p['city'] == c for p in m) for c in f['cities']})
s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)
rep('const FAC_COL = {', 'const FAC_COL = {' + ', '.join(f'"{sid}_{k}": "{v["col"]}"' for k, v in X['factions'].items()) + ', ')
rep('const SCHEMA_VERSION = 9; // ', 'const SCHEMA_VERSION = 10; // 10: + Tiểu Bái; ')
rep("growSave(A.D, st); st.schemaVersion = 9; }\n", "growSave(A.D, st); st.schemaVersion = 9; }\n  // 9 -> 10: Tiểu Bái goes to whoever holds Hạ Bì\n  if (st.schemaVersion < 10) { if (!A.D) throw new Error('Dữ liệu chưa sẵn sàng'); growSave(A.D, st); st.schemaVersion = 10; }\n")
rep('const CITY_PARENT = {', 'const CITY_PARENT = {"xiaopei": "xiapi", ')
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1); assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
