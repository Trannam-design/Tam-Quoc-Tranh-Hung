#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.53 (Nam 2026-12-22): eight new women Nam drew (not in the 1,448 source, so fictional).
Years, family ties and stats are estimates; family taken from the banners in Nam's pictures
(呂 → Lữ Bố, 孫/吳 → Tôn family, yin-yang Taoist dress → Trương Lỗ's Ngũ Đấu Mễ, Đổng → Đổng Trác).
Placement follows patch148: not grown up = future, else with the kin's faction when present, else free at home.
Old saves get them through womenFill(). usage: patch153.py <in> <out>"""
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
    ('O9701', 'Lữ Oánh', '吕莹', 182, 198, 1, [62, 74, 45, 38, 85], 'Lữ Bố', 'xiapi',
     'Nhân vật hư cấu. Người trong họ Lữ, theo Lữ Bố từ thuở loạn lạc, kiếm pháp nhanh gọn, ra trận dưới cờ chữ Lữ.'),
    ('O9702', 'Tôn Anh', '孙英', 175, 192, 1, [70, 80, 40, 42, 78], 'Tôn Sách,Tôn Quyền', 'wu',
     'Nhân vật hư cấu. Nữ tướng họ Tôn đất Giang Đông, tính nóng như lửa, cầm đao cầm khiên xông trận cùng quân Ngô.'),
    ('O9703', 'Tôn Nghi', '孙仪', 190, 206, 1, [55, 68, 55, 50, 88], 'Tôn Quyền', 'jianye',
     'Nhân vật hư cấu. Thiếu nữ họ Tôn ở Kiến Nghiệp, giỏi thương, dáng vẻ yêu kiều mà ra tay quyết liệt.'),
    ('O9704', 'Trương Dao', '张瑶', 188, 204, 1, [50, 58, 78, 60, 86], 'Trương Lỗ', 'hanzhong',
     'Nhân vật hư cấu. Nữ đạo sĩ đất Hán Trung theo đạo Ngũ Đấu Mễ, tinh thông kiếm thuật và phù chú.'),
    ('O9705', 'Trương Uyển', '张婉', 186, 202, 1, [52, 50, 82, 64, 88], 'Trương Lỗ', 'hanzhong',
     'Nhân vật hư cấu. Nữ đạo sĩ đất Hán Trung theo đạo Ngũ Đấu Mễ, cầm trượng âm dương, dùng bùa vàng trị bệnh và trợ trận.'),
    ('O9706', 'Trương Anh', '张瑛', 185, 201, 2, [58, 70, 48, 44, 84], '', 'luoyang',
     'Nhân vật hư cấu. Nữ hiệp vùng Lạc Dương, kiếm pháp phóng khoáng, chưa theo chủ nào.'),
    ('O9707', 'Thành Ngọc', '成玉', 186, 202, 2, [40, 45, 70, 62, 90], '', 'changan',
     'Nhân vật hư cấu. Giai nhân đất Trường An, thông văn chương, giỏi ăn nói, nổi tiếng nhan sắc.'),
    ('O9708', 'Đổng Uyển', '董婉', 176, 190, 1, [60, 76, 42, 40, 84], 'Đổng Trác', 'tianshui',
     'Nhân vật hư cấu. Người trong họ Đổng đất Lương Châu, quen cưỡi ngựa múa kích từ nhỏ, tính khí dữ dội.'),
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
