#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-22: every woman is in every scenario, even after the year she died in history.
Not yet grown up = 'future' (comes at her debut year); otherwise with husband / family when they are there, else free at home.
Adds the three women left out in v1.38. usage: patch148.py <index.html in> <out> <version>"""
import json
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
a = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
D, b = json.JSONDecoder().raw_decode(s, a)
offs = D['officers']['officers']
O = {o['id']: o for o in offs}
N = {o['n']: o['id'] for o in offs}


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:100]!r}')
    s = s.replace(old, new)


# years: Phùng Phương Nữ and Lý Xuân Hương birth from the source game; Tuân Thái's years are not recorded (estimate)
NEW = [
    dict(id='O0182', n='Phùng Phương Nữ', zh='冯方女', f=1, b=178, d=197, de=194, bg=1, s=[14, 15, 45, 43, 93], r=[],
         bio='Con gái Phùng Phương ở Tư Lệ, nhan sắc bậc nhất đương thời. Lánh nạn đến Dương Châu, được Viên Thuật trông thấy và rước về, hết mực sủng ái. Các thiếp khác ghen ghét, lập mưu hại chết rồi giả làm nàng tự vẫn.'),
    dict(id='O0882', n='Tuân Thái', zh='荀采', f=1, b=165, d=185, de=182, bg=1, s=[20, 16, 72, 66, 84], r=[['kin', N['Tuân Úc']], ['kin', N['Tuân Thầm']]],
         bio='Tự Nữ Tuân, người Dĩnh Xuyên, con gái danh sĩ Tuân Sảng, thông minh tài hoa. Lấy Âm Du, mười chín tuổi đã góa. Bị cha ép tái giá, nàng giữ lòng với chồng cũ mà tự vẫn. Năm sinh, năm mất sử không chép rõ.'),
    dict(id='O0374', n='Lý Xuân Hương', zh='李春香', f=1, b=185, d=212, de=203, bg=2, s=[18, 14, 48, 41, 84], r=[],
         bio='Thiếp của Hoàng Khuê trong Tam quốc diễn nghĩa. Tư thông với Miêu Trạch, để lộ mưu giết Tào Tháo của Hoàng Khuê và Mã Đằng. Tào Tháo khinh kẻ bất nghĩa nên xử tử cả hai.'),
]
for x in NEW:
    assert x['id'] not in O and x['n'] not in N
    offs.append(x)
    O[x['id']] = x
    N[x['n']] = x['id']
for k in ('Tuân Úc', 'Tuân Thầm'):
    O[N[k]]['r'].append(['kin', 'O0882'])

mar = D['officers']['marriages']
for m in mar:
    if [O[m[0]]['n'], O[m[1]]['n']] == ['Tào Phi', 'Chân Mật']:
        m[3] = 999   # parted only by death
mar.append([N['Viên Thuật'], 'O0182', 196, 999])

# who she stands with when still there (first one found); otherwise free in the home city
KIN = {
    'Biện Phu Nhân': 'Tào Tháo,Tào Phi,Tào Duệ', 'Hoàn Phu Nhân': 'Tào Tháo,Tào Phi,Tào Duệ', 'Đỗ Thị': 'Tào Tháo,Tào Phi,Tào Duệ',
    'Thái Phu Nhân': 'Lưu Biểu,Lưu Tông,Thái Mạo', 'Đổng Bạch': 'Đổng Trác,Đổng Mân', 'Lưu Phu Nhân': 'Viên Thiệu,Viên Thượng',
    'Cam Phu Nhân': 'Lưu Bị,Lưu Thiện', 'Mi Phu Nhân': 'Lưu Bị,Lưu Thiện', 'Tôn Thượng Hương': 'Tôn Quyền', 'Mã Vân Lộc': 'Triệu Vân',
    'Ngô Quốc Thái': 'Tôn Kiên,Tôn Sách,Tôn Quyền', 'Nghiêm Thị': 'Lữ Bố', 'Điêu Thiền': 'Lữ Bố', 'Trâu Thị': 'Trương Tế,Trương Tú',
    'Chân Mật': 'Tào Phi,Tào Duệ', 'Hà Hậu': 'Hà Tiến', 'Phùng Phương Nữ': 'Viên Thuật', 'Tuân Thái': '',
    'Công Tôn Nguyệt': 'Công Tôn Toản',
}
HOME = {
    'Biện Phu Nhân': 'ye', 'Hoàn Phu Nhân': 'ye', 'Đỗ Thị': 'xuchang', 'Đinh Phu Nhân': 'xuchang', 'Thái Phu Nhân': 'xiangyang', 'Đổng Bạch': 'tianshui',
    'Lưu Phu Nhân': 'ye', 'Cam Phu Nhân': 'xiapi', 'Mi Phu Nhân': 'xiapi', 'Nghiêm Thị': 'xiapi', 'Điêu Thiền': 'changan', 'Trâu Thị': 'wan',
    'Hà Hậu': 'luoyang', 'Phùng Phương Nữ': 'shouchun', 'Tuân Thái': 'xuchang', 'Lý Xuân Hương': 'xuchang', 'Triệu Nga': 'wuwei',
    'Triệu Viện Khương': 'chengdu', 'Phàn Thị': 'lingling', 'Phục Thọ': 'xuchang', 'Đổng Quý Nhân': 'xuchang', 'Thái Uyển': 'puyang',
    'Chân Đạo': 'ye', 'Chân Khương': 'ye', 'Chân Vinh': 'ye', 'Chân Thoát': 'ye', 'Công Tôn Nguyệt': 'beiping', 'Quách Nữ Vương': 'ye',
    'Thanh Hà Công Chúa': 'ye', 'Tôn Lỗ Dục': 'jianye', 'Ngô Hiện': 'chengdu', 'Tập Thị': 'xiangyang', 'Hạ Hầu Thị': 'xuchang',
    'Từ Phu Nhân': 'wu', 'Trương Xương Bồ': 'changan', 'Triệu Phu Nhân': 'jianye', 'Bào Tam Nương': 'jiangzhou',
}
for sid, S in D['scenarios'].items():
    yr = S['start']['year']
    so = {o['id']: o for o in S['officers']}
    fac = {f['id']: f for f in S['factions']}
    for w in offs:
        if not w.get('f'):
            continue
        x = so.get(w['id'])
        n = w['n']
        if x and not (x['st'] == 'free' and n == 'Chân Mật'):
            continue
        if w['de'] > yr:
            st = {'st': 'future', 'city': HOME[n]}
        else:
            k = next((so[N[p]] for p in KIN.get(n, '').split(',') if p and so.get(N[p], {}).get('st') == 'active'), None)
            if k:
                f = fac[k['fac']]
                st = {'st': 'active', 'city': f['capital'] if f['rulerId'] == k['id'] else k['city'], 'fac': k['fac'], 'loy': 90}
            else:
                st = {'st': 'free', 'city': HOME[n]}
        if x:
            x.update(st)
        else:
            S['officers'].append({'id': w['id'], **st})
        print(sid, n, st['st'], st.get('fac', ''), st['city'])
    have = {o['id'] for o in S['officers']}
    assert all(w['id'] in have for w in offs if w.get('f'))
    assert all(o['city'] in S['cityState'] for o in S['officers'])

s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]

# saves made before this version get the missing women too
rep("function wedInit(D, st) {\n", """// Nam 2026-12-22: every woman is in every game; saves made before get the missing ones
function womenFill(D, st) {
  const S = D.scenarios[st.scenarioId];
  for (const p of S?.officers || []) {
    if (!isFem(D, p.id) || st.officers[p.id]) continue;
    const d = D.officers[p.id], o = { id: p.id, st: p.st, fac: null, city: p.city, loy: null, task: null, known: [], cd: {} };
    if (p.st === 'active') {
      const f = st.factions[p.fac], home = f?.alive && (st.cities[f.capital]?.owner === f.id ? f.capital : factionCities(st, f.id)[0]?.key);
      if (home) { o.fac = f.id; o.city = home; o.loy = p.loy ?? 90; } else o.st = 'free';
    }
    if (o.st === 'future' && d.de < st.year) o.st = 'free';
    st.officers[p.id] = o;
    const m = (D.marriages || []).find(x => x[1] === p.id && S.start.year >= x[2] && S.start.year < x[3]);
    if (m && st.mar && !st.mar[p.id] && S.start.year - d.b >= WED.age) st.mar[p.id] = m[0];
  }
}
function wedInit(D, st) {
  womenFill(D, st);
""")
s, k = re.subn(r"const GAME_VER = '[\d.]+';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
