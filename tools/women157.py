#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.57 (Nam 2026-12-23): 8 more women Nam drew (Hà Thục, Hà Uyển, Lữ Uyển, Tào Anh, Tôn Chi, Tôn Nhu, Tôn Tuyết, Viên Anh), not in the 1,448 source, so fictional.
Years, family ties and stats are estimates; family taken from the banners in Nam's pictures
(曹 → Tào Tháo, 吳 → Tôn family, 袁 → Viên Thiệu; Hà = Hà Tiến's clan, Lữ = Lữ Bố's, by name only).
Placement follows patch148: not grown up = future, else with the kin's faction when present, else free at home.
Old saves get them through womenFill(). usage: women157.py <in> <out>"""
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
    ('O9710', 'Hà Thục', '何淑', 170, 186, 1, [50, 58, 78, 60, 88], 'Hà Tiến,Hà Miêu', 'luoyang',
     'Nhân vật hư cấu. Người trong họ Hà ở Lạc Dương, họ hàng của Đại tướng quân Hà Tiến, đeo kính, tay quạt tay kiếm, mưu trí sắc sảo.'),
    ('O9711', 'Hà Uyển', '何婉', 172, 188, 1, [45, 50, 70, 66, 88], 'Hà Tiến,Hà Miêu', 'luoyang',
     'Nhân vật hư cấu. Tiểu thư họ Hà nơi kinh thành, cùng Hà Thục lớn lên trong nhà Hà Tiến, dịu dàng mà cứng cỏi.'),
    ('O9712', 'Lữ Uyển', '吕婉', 180, 196, 1, [60, 80, 42, 38, 86], 'Lữ Bố', 'xiapi',
     'Nhân vật hư cấu. Người trong họ Lữ, theo Lữ Bố đánh đông dẹp bắc, thương pháp mạnh mẽ.'),
    ('O9713', 'Tào Anh', '曹瑛', 185, 201, 1, [66, 72, 68, 55, 88], 'Tào Tháo', 'xuchang',
     'Nhân vật hư cấu. Nữ tướng họ Tào ở Hứa Xương, văn võ song toàn, kiếm sắc mà lời nói cũng sắc.'),
    ('O9714', 'Tôn Chi', '孙芝', 178, 194, 1, [68, 84, 45, 40, 84], 'Tôn Sách,Tôn Quyền', 'wu',
     'Nhân vật hư cấu. Nữ tướng họ Tôn đất Giang Đông, xông pha trận mạc, tính khí như lửa.'),
    ('O9715', 'Tôn Nhu', '孙柔', 188, 204, 1, [52, 55, 80, 66, 86], 'Tôn Quyền', 'jianye',
     'Nhân vật hư cấu. Thiếu nữ họ Tôn ở Kiến Nghiệp, đeo kính, ham đọc sách, bàn việc quân việc nước không kém nam nhi.'),
    ('O9716', 'Tôn Tuyết', '孙雪', 186, 202, 1, [62, 76, 60, 50, 88], 'Tôn Quyền', 'jianye',
     'Nhân vật hư cấu. Nữ tướng họ Tôn, giáp trắng kiếm khiên, ngoài trận dịu dàng như tuyết, trong trận lạnh lùng quyết đoán.'),
    ('O9717', 'Viên Anh', '袁瑛', 180, 196, 1, [64, 80, 50, 45, 86], 'Viên Thiệu', 'ye',
     'Nhân vật hư cấu. Nữ tướng họ Viên đất Hà Bắc, giáp vàng kích rồng, theo Viên Thiệu tranh hùng.'),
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
