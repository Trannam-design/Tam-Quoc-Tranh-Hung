"""Give every scenario faction at least 4 officers (Nam, 2026-12-17).

Adds historical officers from the 1,448-record source (officers.v0.12.json) to the game's officer data,
places them in every scenario (active where listed in ADD, otherwise tại dã / chưa xuất hiện by their
years, left out if dead before the scenario starts), and can drop factions (DROP: cities become empty,
officers tại dã).
Usage: python3 -I fill_officers.py <index.html in> <officers.v0.12.json> <index.html out>
Re-runnable: officers already in the game are not added twice; placements are overwritten.
"""
import json, sys, re

src, offf, dst = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
dec = json.JSONDecoder()
F = {o['id']: o for o in json.load(open(offf, encoding='utf-8'))['officers']}
BYZH = {o['source']['rawName']: o['id'] for o in F.values()}

# home city of each added officer (where they live when not serving)
HOME = {
    '鲜于辅': 'ji', '魏攸': 'ji', '齐周': 'ji',
    '柳毅': 'xiangping', '阳仪': 'xiangping', '公孙模': 'xiangping', '贾范': 'xiangping',
    '宗宝': 'beihai', '左承祖': 'beihai', '刘义逊': 'beihai',
    '王肱': 'puyang', '万潜': 'puyang', '许钦': 'xuchang',
    '公孙范': 'beiping', '公孙越': 'beiping', '严纲': 'beiping', '田楷': 'beiping', '关靖': 'beiping',
    '邹丹': 'beiping', '单经': 'beiping',
    '何苗': 'luoyang', '吴匡': 'luoyang', '陈琳': 'luoyang', '郑泰': 'luoyang', '何颙': 'luoyang', '伍琼': 'luoyang',
    '桓阶': 'changsha', '张怿': 'changsha', '刘磐': 'changsha',
}
# scenario -> faction id -> [(officer zh name, city)]
ADD = {
    'S184': {'S184_toan': [('公孙范', 'beiping'), ('公孙越', 'beiping'), ('严纲', 'beiping'), ('邹丹', 'beiping'), ('关靖', 'beiping')]},
    'S190': {'S190_F04': [('鲜于辅', 'ji'), ('魏攸', 'ji'), ('齐周', 'ji')],
             'S190_F06': [('柳毅', 'xiangping'), ('阳仪', 'xiangping')],
             'S190_F08': [('宗宝', 'beihai'), ('左承祖', 'beihai'), ('刘义逊', 'beihai')],
             'S190_F09': [('王肱', 'puyang'), ('万潜', 'puyang')],
             'S190_F11': [('许钦', 'xuchang')],
             'S190_F05': [('严纲', 'beiping'), ('田楷', 'beiping'), ('公孙范', 'beiping'), ('公孙越', 'beiping'),
                          ('关靖', 'beiping'), ('邹丹', 'beiping'), ('单经', 'beiping')]},
    'S200': {'S200_tien': [('桓阶', 'changsha'), ('张怿', 'changsha')],
             'S200_cong': [('柳毅', 'xiangping'), ('阳仪', 'xiangping')]},
    'S208': {'S208_huyen': [('刘磐', 'changsha')],
             'S208_toan': [('潘浚', 'wuling')],
             'S208_do': [('赖恭', 'lingling')],
             'S208_cong': [('阳仪', 'xiangping'), ('公孙模', 'xiangping')]},
    'S219': {'S219_cong': [('阳仪', 'xiangping'), ('公孙模', 'xiangping'), ('贾范', 'xiangping')]},
    'S221': {'S221_cong': [('阳仪', 'xiangping'), ('公孙模', 'xiangping'), ('贾范', 'xiangping')]},
    'S225': {'S225_cong': [('阳仪', 'xiangping'), ('公孙模', 'xiangping'), ('贾范', 'xiangping')]},
    'S189': {'S189_ngu': [('鲜于辅', 'ji'), ('魏攸', 'ji'), ('齐周', 'ji')],
             'S189_cong': [('柳毅', 'xiangping'), ('阳仪', 'xiangping')],
             'S189_hatien': [('何苗', 'luoyang'), ('吴匡', 'luoyang'), ('陈琳', 'luoyang'), ('郑泰', 'luoyang'),
                           ('何颙', 'luoyang'), ('伍琼', 'luoyang')]},
    'S228': {'S228_cong': [('阳仪', 'xiangping'), ('公孙模', 'xiangping'), ('贾范', 'xiangping')]},
}
DROP = json.loads(sys.argv[4]) if len(sys.argv) > 4 else []   # faction ids to remove

def h01(x):
    import hashlib
    return int(hashlib.md5(x.encode()).hexdigest()[:8], 16) / 0xffffffff

# locate the officers list and the scenarios object inside window.__TQ_DATA__
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
Dt, end = dec.raw_decode(s[i0:])
offs = Dt['officers']['officers']
G = {o['id']: o for o in offs}
# years fixed to history where the source guessed: Trịnh Thái died 192 aged 41; Ngũ Quỳnh killed by Đổng Trác 190;
# Hà Ngung died in prison about 190
YEARFIX = {'郑泰': (151, 192), '伍琼': (None, 190), '何颙': (None, 190)}
added = []
for zh in sorted(HOME):
    oid = BYZH[zh]
    if oid in G: continue
    o = F[oid]
    st = o['stats']
    b, d = YEARFIX.get(zh, (None, None))
    rec = {'id': oid, 'n': o['name']['vi'], 'zh': zh, 'f': 1 if o['gender'] == 'female' else 0, 'b': b or o['born'], 'd': d or o['died'],
           'de': o['debut'], 's': [st['CMD'], st['STR'], st['INT'], st['GOV'], st['CHA']], 'r': [],
           'bg': {0: 0, 1: 1, 2: 2, 3: 2, 4: 4}.get(o['codes']['identity'], 2)}
    offs.append(rec); G[oid] = rec; added.append(rec['n'])
ruler = {}
for sid, S in Dt['scenarios'].items():
    year = S['start']['year']
    for f in S['factions']: ruler[f['rulerId']] = 1
    P = {p['id']: p for p in S['officers']}
    want = {}
    for fid, lst in ADD.get(sid, {}).items():
        assert any(f['id'] == fid for f in S['factions']), (sid, fid)
        for zh, c in lst:
            o = G.get(BYZH[zh]) or {'d': F[BYZH[zh]]['died'], 'de': F[BYZH[zh]]['debut']}
            if o['d'] is not None and o['d'] < year: print('skip, dead:', sid, zh); continue
            want[BYZH[zh]] = (fid, c)
    for zh, home in HOME.items():
        oid = BYZH[zh]; o = G[oid]
        if oid in want:
            fid, c = want[oid]
            P[oid] = {'id': oid, 'st': 'active', 'city': c, 'fac': fid, 'loy': int(68 + 27 * h01(oid + 'loy' + sid))}
        elif oid in P and P[oid].get('st') == 'active':
            continue  # placed by the scenario itself
        elif o['d'] is not None and o['d'] < year:
            P.pop(oid, None)
        elif o['de'] is not None and o['de'] > year:
            P[oid] = {'id': oid, 'st': 'future', 'city': home}
        else:
            P[oid] = {'id': oid, 'st': 'free', 'city': home}
    for oid, (fid, c) in want.items():   # officers already in the game (e.g. Lại Cung, Phan Tuấn)
        if oid not in [BYZH[z] for z in HOME]:
            P[oid] = {'id': oid, 'st': 'active', 'city': c, 'fac': fid, 'loy': int(68 + 27 * h01(oid + 'loy' + sid))}
    # dropped factions: cities without owner, officers tại dã where they are
    for fid in DROP:
        if not fid.startswith(sid + '_'): continue
        S['factions'] = [f for f in S['factions'] if f['id'] != fid]
        for p in P.values():
            if p.get('fac') == fid: p['st'] = 'free'; p.pop('fac', None); p['loy'] = None
        S['relations'] = [r for r in S.get('relations', []) if fid not in (r['a'], r['b'])]
    S['officers'] = list(P.values())
    for f in S['factions']:
        n = sum(1 for p in S['officers'] if p.get('fac') == f['id'] and p['st'] == 'active')
        if n < 4: print('still short:', sid, f['name'], n)
s = s[:i0] + json.dumps(Dt, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
open(dst, 'w', encoding='utf-8').write(s)
print('added officers:', len(added), ', '.join(added))
