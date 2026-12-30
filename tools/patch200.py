#!/usr/bin/env python3
"""Nam 2026-12-30: "Bổ sung thêm tướng ở những thế lực ở thời điểm ban đầu cho các màn".
dat200/new.txt = officers new to the game with where they serve in each scenario; dat200/old.txt = officers already in the
game who stood without a lord although history has them serving someone. Years and lords follow Tam quốc chí / Hậu Hán thư;
characters of the novel say so in their biography. Stats: officers.v0.12.json (average of the two reference games).
Also S200 (Quan Độ, Nam: Viên Thiệu far stronger than Tào Tháo): see GUANDU.
usage: patch200.py <index.html in> <officers.v0.12.json> <out> <version>"""
import hashlib, json, os, re, sys
src, offf, dst, ver = sys.argv[1:5]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat200')
s = open(src, encoding='utf-8').read()
TAG = 'window.__TQ_DATA__='
a = s.index(TAG) + len(TAG)
D, b = json.JSONDecoder().raw_decode(s, a)
offs = D['officers']['officers']
G = {o['id']: o for o in offs}
FL = json.load(open(offf, encoding='utf-8'))['officers']
SK = D['balance']['skills']
PICK = {'李丰@1': 'O0376', '张承': 'O0991', '张温': 'O1026', '张南@2': 'O1017', '霍弋': 'O0327', '张虎@1': 'O1001', '马忠@蜀': 'O0529'}
# not in the source: id, name, born, died, unknown years, background, [Thống, Võ, Trí, Chính, Mị]
MADE = {'边章': ('O9401', 'Biên Chương', 140, 186, 'b', 1, [66, 48, 64, 62, 72]),
        '北宫伯玉': ('O9402', 'Bắc Cung Bá Ngọc', 148, 186, 'b', 4, [70, 74, 42, 30, 58]),
        '李文侯': ('O9403', 'Lý Văn Hầu', 150, 186, 'b', 4, [66, 71, 38, 30, 52]),
        '王国': ('O9404', 'Vương Quốc', 145, 189, 'b', 2, [64, 62, 46, 40, 58]),
        '李旻': ('O9405', 'Lý Mân', 150, 191, 'b', 1, [55, 48, 58, 64, 60]),
        '赵韪': ('O9406', 'Triệu Vĩ', 150, 201, 'b', 1, [70, 58, 66, 62, 72])}
# (born, died) where history gives a year and the source only had an estimate
YEARS = {'程绪': (None, 193), '张逸': (None, 193), '张瓒': (None, 193), '孙瑾': (None, 193), '李通': (168, 209), '史涣': (None, 209),
         '枣祗': (None, 199), '桥蕤': (None, 197), '马日磾': (None, 194), '贾龙': (None, 191), '任岐': (None, 191), '刘琰': (None, 234),
         '王甫': (None, 222), '郝普': (None, 230), '申耽': (172, None), '申仪': (176, None)}
# officers whose source years are older/younger than their first recorded post
h01 = lambda x: int(hashlib.md5(x.encode()).hexdigest()[:8], 16) / 0xffffffff
rows, oldrows = [], []
for l in open(os.path.join(here, 'new.txt'), encoding='utf-8'):
    if l.strip() and l[0] != '#':
        rows.append(l.rstrip('\n').split('|')); assert len(rows[-1]) == 5, l
for l in open(os.path.join(here, 'old.txt'), encoding='utf-8'):
    if l.strip() and l[0] != '#': oldrows.append(l.rstrip('\n').split('|'))
places = lambda t: {int(y): (f, c) for y, f, c in (p.split() for p in t.split(';'))}
BG = {0: 0, 1: 1, 2: 2, 3: 2, 4: 4}
want, new, names = {}, [], {o['n'] for o in offs}
for zh, vi, sk, pl, bio in rows:
    z = zh.split('@')[0]
    if z in MADE:
        i, n, by, dd, yu, bg, st = MADE[z]
        rec = {'id': i, 'n': n, 'zh': z, 'f': 0, 'b': by, 'd': dd, 'de': by + 20, 's': st, 'r': [], 'bg': bg, 'yu': yu}
    else:
        c = [o for o in FL if o['source']['rawName'] == z]
        o = next(x for x in c if x['id'] == PICK[zh]) if zh in PICK else c[0]
        assert zh in PICK or len(c) == 1, zh
        by, dd = YEARS.get(zh, (None, None)); t = o['stats']
        rec = {'id': o['id'], 'n': vi or o['name']['vi'], 'zh': z, 'f': 0, 'b': by or o['born'], 'd': dd or o['died'], 'de': o['debut'],
               's': [t[k] for k in ('CMD', 'STR', 'INT', 'GOV', 'CHA')], 'r': [], 'bg': BG.get(o['codes']['identity'], 2)}
        rec['_r'] = [(r['type'], r['officerId']) for r in o.get('relations', [])]
    assert rec['id'] not in G and rec['n'] not in names, (zh, rec['n'])
    ks = [k for k in sk.split(',') if k]
    assert all(k in SK and not SK[k].get('u') for k in ks), (zh, ks)
    if ks: rec['k'], rec['ks'] = ks[0], ks
    rec['bio'] = bio
    names.add(rec['n']); G[rec['id']] = rec; offs.append(rec); new.append(rec); want[rec['id']] = places(pl)
BACK = {'child': 'father', 'father': 'child'}
for r in new:      # family ties, both ways, among people who are in the game
    for t, o in r.pop('_r', []):
        if o in G and t in ('child', 'father', 'mother', 'sworn_brother'):
            if [t, o] not in r['r']: r['r'].append([t, o])
            back = 'child' if t == 'mother' else BACK.get(t, t)
            if [back, r['id']] not in G[o]['r']: G[o]['r'].append([back, r['id']])
newids = {r['id'] for r in new}
# ---- six more cities (Nam 2026-12-30 "Đưa vào hết"): Thượng Đảng, Trung Sơn, Thượng Dung, Vĩnh An, Lư Giang, Quế Dương.
# Owners per scenario after Tam quốc chí; roads that ran past a new city now go through it. Roads and borders are drawn by map200.py.
CT = json.load(open(os.path.join(here, 'cities.json'), encoding='utf-8'))
D['cities']['cities'] += CT['cities']; D['cities']['version'] = '0.4.0'
CK = {c['key']: c for c in D['cities']['cities']}
for k, p in CT['move'].items(): CK[k]['pos'] = p
drop = [sorted(r) for r in CT['dropRoads']]
assert all(r in [sorted(x) for x in D['cities']['roads']] for r in drop)
D['cities']['roads'] = sorted([r for r in D['cities']['roads'] if sorted(r) not in drop] + [sorted(r) for r in CT['roads']])
for sid, S in D['scenarios'].items():
    if sid in CT['factions']: S['factions'].append(CT['factions'][sid])
    S.setdefault('relations', []).extend(CT['relations'].get(sid, []))
    for k, v in CT['state'].items():
        S['cityState'][k] = {**v, 'training': 40, 'stability': 70, 'troops': CT['troops'].get(sid, {}).get(k, v['troops'])}
        o = CT['owner'][sid].get(k)
        if o:
            f = next(f for f in S['factions'] if f['id'] == f'{sid}_{o}')
            if k not in f['cities']: f['cities'].append(k)

BYZH = {}
for o in offs: BYZH.setdefault(o['zh'], []).append(o['id'])
oldw = {}
for zh, pl in oldrows:
    i = PICK.get(zh) or BYZH[zh][0]; assert zh in PICK or len(BYZH[zh]) == 1, zh
    oldw[i] = places(pl)
log = []
for sid, S in D['scenarios'].items():
    yr = S['start']['year']; fac = {f['id']: f for f in S['factions']}
    P = {p['id']: p for p in S['officers']}
    for w, fresh in ((want, True), (oldw, False)):
        for i, pl in w.items():
            o = G[i]
            if yr in pl:
                f, c = pl[yr]; f = f'{sid}_{f}'
                if f not in fac or c not in fac[f]['cities']: print('CITY', sid, o['n'], f, c); continue
                if (o['d'] or 999) < yr: print('DEAD', sid, o['n'], o['d'])
                if o['b'] is not None and yr - o['b'] < 14: print('YOUNG', sid, o['n'], o['b'])
                if P.get(i, {}).get('st') == 'active' and i != 'O0529': print('SERVES', sid, o['n'], P[i])
                P[i] = {'id': i, 'st': 'active', 'city': c, 'fac': f, 'loy': int(72 + 22 * h01(i + 'loy' + sid))}
                log.append((sid, f, o['n'], 'mới' if fresh else 'có sẵn'))
            elif fresh and (o['d'] or 999) >= yr:
                near = pl[min(pl, key=lambda y: (abs(y - yr), y))][1]
                P[i] = {'id': i, 'st': 'free' if (o['de'] or 0) <= yr else 'future', 'city': near}
    S['officers'] = list(P.values())

# a new city never starts without officers: named ones first, then two from the realm's best-staffed city
BZ = {o['zh']: o['id'] for o in offs if o['zh'] != '马忠'}
for sid, S in D['scenarios'].items():
    P = {p['id']: p for p in S['officers']}; rulers = {f['rulerId'] for f in S['factions']}
    for zh, c in CT['moveOfficers'].get(sid, {}).items():
        p = P[BZ[zh]]; assert p['st'] == 'active' and c in next(f for f in S['factions'] if f['id'] == p['fac'])['cities'], (sid, zh)
        p['city'] = c
    for k, o in CT['owner'][sid].items():
        fid = f'{sid}_{o}'; mine = [p for p in S['officers'] if p.get('fac') == fid and p['st'] == 'active' and not G[p['id']]['f'] and p['id'] not in rulers]
        while sum(p['city'] == k for p in mine) < 2:
            by = {}
            for p in mine: by.setdefault(p['city'], []).append(p)
            by.pop(k, None); src_ = by.get(CT['parent'][k]) or []
            if len(src_) < 3: src_ = max(by.values(), key=len)
            if len(src_) < 2: print('thiếu tướng', sid, k); break
            x = sorted(src_, key=lambda p: -G[p['id']]['s'][3] - G[p['id']]['s'][0])[len(src_) // 2]; x['city'] = k
            print('  chuyển', sid, G[x['id']]['n'], '->', k)

# ---- Quan Độ. Viên Thiệu held Ký, U, Tịnh, Thanh with "mười vạn tinh binh, một vạn kỵ binh" at the front alone; Tào Tháo had
# far fewer. Thọ Xuân stood empty early in 200 (Tam quốc chí, Lưu Phức: "one horse, an empty Hợp Phì"): no lord. Trường An
# stays with Tào under Chung Do, thinly held.
S = D['scenarios']['S200']; cs = S['cityState']; F = {f['id']: f for f in S['factions']}
G200 = json.load(open(os.path.join(here, 'guandu.json')))
for c, v in G200['cities'].items(): cs[c].update(v)
for f, v in G200['factions'].items(): F[f].update(v)
F['S200_tao']['cities'].remove('shouchun')
for p in S['officers']:
    if p.get('fac') == 'S200_tao' and p['city'] == 'shouchun': p['city'] = 'chenliu'
S['desc'] = 'Đầu năm Kiến An thứ năm. Viên Thiệu đã diệt Công Tôn Toản, chiếm trọn bốn châu Hà Bắc, quân đông lương nhiều gấp mấy lần, dốc đại quân xuống phía nam. Tào Tháo giữ Hứa Xương, phụng Thiên tử, quân ít mà tướng giỏi. Lưu Bị vừa giết Xa Trụ, phản Tào, giữ Từ Châu. Ở Giang Đông, Tôn Sách đang ở đỉnh cao; ở Kinh Châu, Trương Tiện nổi dậy chống Lưu Biểu.'

for sid, S in D['scenarios'].items():
    print(sid, ' '.join(f"{f['name']}:{sum(1 for p in S['officers'] if p.get('fac') == f['id'] and p['st'] == 'active' and not G[p['id']]['f'])}(+{sum(1 for l in log if l[1] == f['id'])})" for f in S['factions']))
print('mới', len(new), 'gán thêm', sum(1 for l in log if l[3] != 'mới'))
json.dump(log, open('/tmp/log200.json', 'w'), ensure_ascii=False)
s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]

def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90]); s = s.replace(old, new)
rep("const SCHEMA_VERSION = 8; // ", "const SCHEMA_VERSION = 9; // 9: + Thượng Đảng, Trung Sơn, Thượng Dung, Vĩnh An, Lư Giang, Quế Dương (v2.00); ")
rep("  return st;\n}\nfunction growSave(D, st) {", "  // 8 -> 9 (v2.00): six more cities; in a game under way each goes to whoever holds the city it was split from\n  if (st.schemaVersion < 9) { if (!A.D) throw new Error('Dữ liệu chưa sẵn sàng'); growSave(A.D, st); st.schemaVersion = 9; }\n  return st;\n}\nconst CITY_PARENT = " + json.dumps(CT['parent']) + ";\nfunction growSave(D, st) {")
rep("    st.cities[key] = c; added.push(key);\n", "    st.cities[key] = c; added.push(key);\n    if (CITY_PARENT[key] && st.cities[CITY_PARENT[key]]) { const w = st.cities[CITY_PARENT[key]].owner; c.owner = w && st.factions[w]?.alive ? w : null; continue; }\n")
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1); assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
