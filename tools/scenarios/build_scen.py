"""Build historical scenarios for the 37-city game.

Usage: python3 -I build_scen.py <index.html> <scenarios47.v0.13.json> <outdir> [S200 ...]

Base placements come from scenarios47 (The Last Warlord stage files), mapped to the
game's 37 cities. Each scenario in scen_defs.py then fixes factions, cities and
officers against history. Officer life data (b, d, de) come from the game itself.
"""
import json, sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scen_defs import SCEN, CITYMAP, EXCLUDE, CONSORT, DEATH_FIX, REL

def h01(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16) / 0xffffffff

def load_game(path):
    s = open(path, encoding='utf-8').read()
    dec = json.JSONDecoder()
    i = s.find('"scenarios":{"S190"')
    S190 = dec.raw_decode(s[s.find('{', i + 12):])[0]['S190']
    a = s.rfind('"officers":', 0, s.find('{"id":"O0233"'))
    offs = dec.raw_decode(s[s.find('[', a):])[0]
    for o in offs:
        if o['n'] in DEATH_FIX: o['d'] = DEATH_FIX[o['n']]
    bal = {}
    for k in ('goldBase', 'goldPerCity', 'foodMonths', 'foodMin'):
        j = s.find('"%s":' % k)
        bal[k] = dec.raw_decode(s[j + len(k) + 3:])[0]
    j = s.find('"upkeepFoodPer1000":')
    bal['upkeepFood'] = dec.raw_decode(s[j + 20:])[0]
    return S190, offs, bal

def build(sid, S190, offs, bal, src):
    D = SCEN[sid]
    year, month = D['start']
    O = {o['id']: o for o in offs}
    byname = {}
    for o in offs:
        byname.setdefault(o['n'], []).append(o['id'])
    def oid(n):
        if n.startswith('O') and n[1:].isdigit(): return n
        ids = byname.get(n)
        if not ids: raise SystemExit(f'{sid}: unknown officer {n}')
        if len(ids) > 1: raise SystemExit(f'{sid}: ambiguous name {n}: {ids}')
        return ids[0]
    cities = list(S190['cityState'].keys())
    s190p = {p['id']: p for p in S190['officers']}
    srcS = next((x for x in src['scenarios'] if x['scenarioId'] == D.get('base', sid)), None)
    srcfac = {f['factionId']: f for f in srcS['factions']} if srcS else {}
    srcP = {p['officerId']: p for p in srcS['officers']} if srcS else {}
    facs = D['factions']           # [{key,name,ruler,capital,cities}]
    fkey = {f['key']: f'{sid}_{f["key"]}' for f in facs}
    rulers = {oid(f['ruler']) for f in facs}
    # source faction -> our faction by ruler name (successor map optional)
    src2our = {}
    for fid, f in srcfac.items():
        rn = O.get(f['rulerOfficerId'], {}).get('n')
        for g in facs:
            if rn == g.get('srcRuler', None) or rn == (g['ruler'] if not g['ruler'].startswith('O') else O[g['ruler']]['n']):
                src2our[fid] = g['key']
    owner = {}
    for f in facs:
        for c in f['cities']:
            assert c in cities, (sid, c)
            assert c not in owner, (sid, c, 'owned twice')
            owner[c] = f['key']
    def mapc(c):
        c = CITYMAP.get(sid, {}).get(c, CITYMAP['*'].get(c, c))
        return c if c in cities else None
    out, notes = [], []
    ov = {}
    for f in facs:
        ov[oid(f['ruler'])] = (f['key'], f['capital'])
    merged = {}
    if D.get('inherit'): merged.update(SCEN[D['inherit']].get('officers', {}))
    merged.update(D.get('officers', {}))
    for k, v in merged.items():
        if v[0] not in ('free', 'future') and v[0] not in fkey: v = ('free', v[1])
        if k in byname or k.startswith('O'): ov[oid(k)] = v
        else: notes.append(f'NOT IN GAME DATA: {k}')
    for o in offs:
        i = o['id']
        if i in EXCLUDE: continue
        b, d, de = o['b'], o['d'], o['de']
        if d is not None and (d < year or (d == year and O[i]['n'] in D.get('deadThisYear', ()))): continue
        sp = srcP.get(i)
        city = None
        if sp: city = mapc(sp.get('cityKey'))
        if city is None and i in s190p: city = s190p[i]['city']
        if city is None: city = 'luoyang'
        p = {'id': i}
        if i in ov:
            v = ov[i]
            fk, c = v
            p['city'] = c
            if fk == 'free': p['st'] = 'free'
            elif fk == 'future': p['st'] = 'future'
            else: p['st'] = 'active'; p['fac'] = fkey[fk]
        elif de is not None and de > year:
            p['st'] = 'future'; p['city'] = city
        else:
            st = sp['status'] if sp else 'free'
            fk = src2our.get(sp.get('factionId')) if sp and st == 'active' else None
            if fk and (city in owner and owner[city] == fk):
                p['st'] = 'active'; p['fac'] = fkey[fk]; p['city'] = city
            elif fk:
                # source city not owned by that faction on our map: send to its capital
                cap = next(f['capital'] for f in facs if f['key'] == fk)
                p['st'] = 'active'; p['fac'] = fkey[fk]; p['city'] = cap
                notes.append(f'{o["n"]}: {city} -> {cap} ({fk})')
            else:
                p['st'] = 'free'; p['city'] = city
        if p['st'] == 'active' and i in CONSORT and i not in ov:
            p['st'] = 'free'; p.pop('fac', None)
        if p['st'] == 'active':
            p['loy'] = 100 if i in rulers else int(68 + 27 * h01(i + 'loy' + sid))
        out.append(p)
    # kin of ruler fully loyal
    for p in out:
        if p['st'] == 'active' and any(r[1] in rulers for r in O[p['id']]['r']): p['loy'] = 100
    for f in facs:
        r = oid(f['ruler'])
        rp = next(p for p in out if p['id'] == r)
        assert rp['st'] == 'active' and rp['fac'] == fkey[f['key']] and rp['city'] in f['cities'], (sid, f['key'], rp)
    for f in facs:
        for c in f['cities']:
            if not any(p.get('fac') == fkey[f['key']] and p['city'] == c for p in out):
                notes.append(f'EMPTY CITY {c} ({f["key"]})')
    # city state: S190 development, troops from S190 without Dong Zhuo's bonus, then scenario factors
    cs = json.loads(json.dumps(S190['cityState']))
    for k in ('luoyang', 'changan'): cs[k]['troops'] = int(round(cs[k]['troops'] / 1.5 / 100) * 100)
    for k, v in D.get('cityMul', {}).items():
        cs[k]['troops'] = int(round(cs[k]['troops'] * v / 100) * 100)
    for k, v in D.get('cityLevel', {}).items(): cs[k]['level'] = v
    for k in cs:
        cs[k]['stability'] = 70 if k in owner else cs[k].get('stability', 50)
    factions = []
    for f in facs:
        troops = sum(cs[c]['troops'] for c in f['cities'])
        gold = bal['goldBase'] + bal['goldPerCity'] * len(f['cities']) + f.get('goldPlus', 0)
        food = max(bal['foodMin'], round(troops / 1000 * bal['upkeepFood'] * bal['foodMonths'] / 100) * 100)
        factions.append({'id': fkey[f['key']], 'name': f['name'], 'rulerId': oid(f['ruler']), 'capital': f['capital'],
                         'cities': f['cities'], 'color': f.get('color', ''), 'gold': gold, 'food': food})
    KIND = {'foe': {'att': -80, 'foe': 1}, 'tense': {'att': -40}, 'friend': {'att': 40},
            'ally': {'att': 60, 'ally': 24}, 'truce': {'att': 20, 'truce': 12}}
    rels = []
    for a, b, k in REL.get(sid, []):
        assert a in fkey and b in fkey, (sid, a, b)
        rels.append({'a': fkey[a], 'b': fkey[b], **KIND[k]})
    scen = {'version': '0.1.0', 'scenarioId': sid, 'name': {'vi': D['name']}, 'start': {'year': year, 'month': month},
            'desc': D['desc'], 'source': 'scenarios47.v0.13.json + history fixes (scen_defs.py)',
            'factions': factions, 'relations': rels, 'cityState': cs, 'officers': out}
    return scen, notes

def review(sid, scen, offs):
    O = {o['id']: o for o in offs}
    L = [f'## {scen["name"]["vi"]} (tháng {scen["start"]["month"]}/{scen["start"]["year"]})', '', scen['desc'], '']
    for f in scen['factions']:
        L.append(f'**{f["name"]}** — thủ phủ {f["capital"]}; thành: {", ".join(f["cities"])}')
        by = {}
        for p in scen['officers']:
            if p.get('fac') == f['id']: by.setdefault(p['city'], []).append(O[p['id']]['n'])
        for c, ns in by.items(): L.append(f'- {c}: {", ".join(sorted(ns))}')
        L.append('')
    fr = {}
    for p in scen['officers']:
        if p['st'] == 'free': fr.setdefault(p['city'], []).append(O[p['id']]['n'])
    L.append('**Tại dã:** ' + '; '.join(f'{c}: {", ".join(sorted(v))}' for c, v in fr.items()))
    L.append(''); L.append(f'Chưa xuất hiện: {sum(1 for p in scen["officers"] if p["st"] == "future")} tướng.')
    return '\n'.join(L)

if __name__ == '__main__':
    idx, srcf, outd = sys.argv[1:4]
    want = sys.argv[4:] or list(SCEN)
    S190, offs, bal = load_game(idx)
    src = json.load(open(srcf, encoding='utf-8'))
    os.makedirs(outd, exist_ok=True)
    for sid in want:
        scen, notes = build(sid, S190, offs, bal, src)
        json.dump(scen, open(f'{outd}/{sid}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        open(f'{outd}/{sid}_review.md', 'w', encoding='utf-8').write(review(sid, scen, offs) + '\n\nGhi chú tự động:\n' + '\n'.join('- ' + n for n in notes) + '\n')
        from collections import Counter
        print(sid, len(scen['factions']), 'factions', Counter(p['st'] for p in scen['officers']), len(notes), 'auto-moves')
