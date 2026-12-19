"""Starting garrisons for every scenario (Nam, 2026-12-17): no faction starts hopeless next to a huge army.

Rules per owned city: capital >= max(CAP_MIN, 3/4 of the biggest enemy city it touches by road), others >= max(OTHER_MIN, 40%).
Yellow Turban cities count at 60% (poorly trained).
Yellow Turbans: many men (x RABBLE_MUL) but low training (RABBLE_TRAIN) and a 'rabble' flag the engine reads for slow
training and low morale. Food is topped up to 8 months of upkeep. Re-runnable (keeps the larger value).
Usage: python3 -I balance_troops.py <index.html in> <index.html out>
"""
import json, sys

CAP_MIN, OTHER_MIN = 5000, 3000
RABBLE = {'S184_hc'}          # Hoàng Cân
RABBLE_MUL, RABBLE_TRAIN = 1.3, 15
REGULAR_TRAIN = {'S184_trieu': 55}
# hand-set garrisons (history): Wu's main army sat at Vũ Xương (Giang Hạ) in 225-228
EXTRA = {'S225': {'jiangxia': 15000}, 'S228': {'jiangxia': 15000}}   # Han court armies of Hoàng Phủ Tung, Chu Tuấn, Lư Thực

src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
D, end = json.JSONDecoder().raw_decode(s[i0:])
adj = {}
for a, b in D['cities']['roads']:
    adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
up = D['balance']['economy']['upkeepFoodPer1000']
r100 = lambda x: int(round(x / 100) * 100)
import os
ONLY = os.environ.get('SCEN_IDS')
for sid, S in D['scenarios'].items():
    if ONLY and sid not in ONLY.split(','): continue
    cs = S['cityState']
    own = {c: f['id'] for f in S['factions'] for c in f['cities']}
    base = {c: cs[c]['troops'] for c in cs}
    for f in S['factions']:
        if f['id'] in RABBLE and not f.get('rabble'):
            f['rabble'] = {'trainMul': 0.5, 'morale': 80}
            for c in f['cities']:
                cs[c]['troops'] = r100(cs[c]['troops'] * RABBLE_MUL); cs[c]['training'] = RABBLE_TRAIN
        if f['id'] in REGULAR_TRAIN:
            for c in f['cities']: cs[c]['training'] = max(cs[c]['training'], REGULAR_TRAIN[f['id']])
    calm = {frozenset((r['a'], r['b'])) for r in S.get('relations', []) if r.get('att', 0) > 0}
    ftot = {f['id']: sum(cs[c]['troops'] for c in f['cities']) for f in S['factions']}
    for f in S['factions']:
        if f['id'] in RABBLE: continue
        for c in f['cities']:
            hos = [n for n in adj.get(c, ()) if own.get(n) not in (None, f['id']) and frozenset((own[n], f['id'])) not in calm]
            ens = [cs[n]['troops'] * (0.6 if own[n] in RABBLE else 1) for n in hos]
            enemy, tot = max(ens or [0]), sum(ens)
            mass = max([ftot[own[n]] for n in hos] or [0]) * 0.12   # the AI masses armies at the front
            floor = max(CAP_MIN, enemy * 0.75, tot * 0.45, mass) if c == f['capital'] else max(OTHER_MIN, enemy * 0.4)
            floor = min(floor, max(2 * CAP_MIN if c == f['capital'] else CAP_MIN, base[c] * 2.5))
            if cs[c]['troops'] < floor: cs[c]['troops'] = r100(floor)
    for c, v in EXTRA.get(sid, {}).items(): cs[c]['troops'] = max(cs[c]['troops'], v)
    for f in S['factions']:
        t = sum(cs[c]['troops'] for c in f['cities'])
        f['food'] = max(f['food'], r100(t / 1000 * up * 8))
    print(sid, ', '.join(f"{f['name']} {sum(cs[c]['troops'] for c in f['cities'])}" for f in S['factions']))
s = s[:i0] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
open(dst, 'w', encoding='utf-8').write(s)
