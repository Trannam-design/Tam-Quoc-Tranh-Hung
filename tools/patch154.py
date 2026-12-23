#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.54 (Nam 2026-12-23): Trương Lan, another woman Nam drew (same idea as patch153) (not in the 1,448 source, so fictional).
Years, family ties and stats are estimates; family taken from the banners in Nam's pictures
(呂 → Lữ Bố, 孫/吳 → Tôn family, yin-yang Taoist dress → Trương Lỗ's Ngũ Đấu Mễ, Đổng → Đổng Trác).
Placement follows patch148: not grown up = future, else with the kin's faction when present, else free at home.
Old saves get them through womenFill(). usage: patch154.py <in> <out>"""
import json
import sys

src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
a = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
D, b = json.JSONDecoder().raw_decode(s, a)
offs = D['officers']['officers']
O = {o['id']: o for o in offs}
N = {o['n']: o['id'] for o in offs}

# id, name, zh, born, debut, bg, [Thống, Võ, Trí, Chính, Mị], kin (first active one is joined), home, bio
NEW = [
    ('O9709', 'Trương Lan', '张兰', 187, 203, 1, [48, 62, 76, 58, 87], 'Trương Lỗ', 'hanzhong',
     'Nhân vật hư cấu. Nữ đạo sĩ đất Hán Trung theo đạo Ngũ Đấu Mễ, cùng Trương Dao, Trương Uyển phò Trương Lỗ, giỏi kiếm và phép âm dương.'),
]
KIN = {}
HOME = {}
for i, n, zh, by, de, bg, st, kin, home, bio in NEW:
    assert i not in O and n not in N, n
    x = dict(id=i, n=n, zh=zh, f=1, b=by, d=by + 60, de=de, bg=bg, s=st, r=[], bio=bio)
    for k in kin.split(','):
        if k:
            x['r'].append(['kin', N[k]])
    offs.append(x)
    O[i] = x
    N[n] = i
    KIN[i] = [N[k] for k in kin.split(',') if k]
    HOME[i] = home

for sid, S in D['scenarios'].items():
    yr = S['start']['year']
    so = {o['id']: o for o in S['officers']}
    fac = {f['id']: f for f in S['factions']}
    for i in KIN:
        w = O[i]
        if w['de'] > yr:
            st = {'st': 'future', 'city': HOME[i]}
        else:
            k = next((so[p] for p in KIN[i] if so.get(p, {}).get('st') == 'active'), None)
            if k:
                f = fac[k['fac']]
                st = {'st': 'active', 'city': f['capital'] if f['rulerId'] == k['id'] else k['city'], 'fac': k['fac'], 'loy': 90}
            else:
                st = {'st': 'free', 'city': HOME[i]}
        assert st['city'] in S['cityState'], (sid, i, st)
        S['officers'].append({'id': i, **st})
        print(sid, w['n'], st['st'], st.get('fac', ''), st['city'])

s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]
open(dst, 'w', encoding='utf-8').write(s)
