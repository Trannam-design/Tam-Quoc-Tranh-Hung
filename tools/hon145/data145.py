# -*- coding: utf-8 -*-
"""v1.45 data: biographies, family ties, historical marriages, women's Mị / Võ. Used by tools/patch145.py."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def bios():
    out = {}
    with open(os.path.join(HERE, 'tieu_su.txt'), encoding='utf-8') as f:
        for line in f:
            if line.strip():
                k, v = line.rstrip('\n').split('|', 1)
                out[k] = v
    return out


# 'dn' = only in the novel / folklore, shown as (diễn nghĩa)
# [husband, wife, from year, to year, 'dn' or '']
MARRIAGES = [
    ['Tào Tháo', 'Đinh Phu Nhân', 175, 197, ''], ['Tào Tháo', 'Biện Phu Nhân', 179, 999, ''],
    ['Tào Tháo', 'Hoàn Phu Nhân', 195, 999, ''], ['Tào Tháo', 'Đỗ Thị', 199, 999, ''],
    ['Tào Phi', 'Chân Mật', 204, 221, ''], ['Tào Phi', 'Quách Nữ Vương', 213, 999, ''],
    ['Viên Hi', 'Chân Mật', 199, 204, ''], ['Viên Thiệu', 'Lưu Phu Nhân', 180, 999, ''],
    ['Lưu Biểu', 'Thái Phu Nhân', 192, 999, ''],
    ['Lưu Bị', 'Cam Phu Nhân', 194, 999, ''], ['Lưu Bị', 'Mi Phu Nhân', 196, 999, ''],
    ['Lưu Bị', 'Tôn Thượng Hương', 209, 211, ''], ['Lưu Bị', 'Ngô Hiện', 214, 999, ''],
    ['Trương Phi', 'Hạ Hầu Thị', 200, 999, ''],
    ['Tôn Kiên', 'Ngô Quốc Thái', 174, 999, ''], ['Tôn Sách', 'Đại Kiều', 199, 999, ''], ['Chu Du', 'Tiểu Kiều', 199, 999, ''],
    ['Tôn Quyền', 'Từ Phu Nhân', 201, 999, ''], ['Tôn Quyền', 'Bộ Luyện Sư', 202, 999, ''],
    ['Tôn Quyền', 'Viên Phu Nhân', 200, 999, ''], ['Tôn Quyền', 'Triệu Phu Nhân', 222, 999, ''],
    ['Lữ Bố', 'Nghiêm Thị', 180, 999, ''], ['Lữ Bố', 'Điêu Thiền', 192, 999, 'dn'],
    ['Trương Tế', 'Trâu Thị', 188, 999, ''], ['Chung Do', 'Trương Xương Bồ', 218, 999, ''],
    ['Gia Cát Lượng', 'Hoàng Nguyệt Anh', 201, 999, ''], ['Tư Mã Ý', 'Trương Xuân Hoa', 205, 999, ''],
    ['Lục Tốn', 'Tôn Thị', 206, 999, ''], ['Toàn Tông', 'Tôn Lỗ Ban', 229, 999, ''],
    ['Mạnh Hoạch', 'Chúc Dung', 207, 999, 'dn'], ['Quan Sách', 'Bào Tam Nương', 219, 999, 'dn'],
    ['Triệu Vân', 'Mã Vân Lộc', 215, 999, 'dn'],
    ['Lưu Hiệp', 'Phục Thọ', 190, 214, ''], ['Lưu Hiệp', 'Đổng Quý Nhân', 195, 200, ''],
    ['Lưu Hiệp', 'Tào Tiết', 213, 999, ''], ['Lưu Hiệp', 'Tào Hiến', 213, 999, ''], ['Lưu Hiệp', 'Tào Hoa', 213, 999, ''],
    ['Tào Vũ', 'Trương Kỳ Anh', 216, 999, ''],
]
# couples who may only meet during play: a small bonus when the player joins them, no marriage at the start
FATED = [['Quan Sách', 'Hoa Man'], ['Triệu Vân', 'Phàn Thị'], ['Triệu Vân', 'Công Tôn Nguyệt'], ['Quan Vũ', 'Đỗ Thị'], ['Tào Thực', 'Chân Mật']]

# (a, relation of b to a, b, '' | 'dn'): the pair is written on both sides
TIES = [
    ('Ngô Khuông', 'child', 'Ngô Ban', ''), ('Ngô Ban', 'kin', 'Ngô Ý', ''), ('Ngô Cảnh', 'sibling', 'Ngô Quốc Thái', ''),
    ('Trịnh Thái', 'child', 'Trịnh Mậu', ''), ('Hứa Tĩnh', 'child', 'Hứa Khâm', ''), ('Hứa Tĩnh', 'kin', 'Hứa Sưởng', ''),
    ('Mi Trúc', 'sibling', 'Mi Phương', ''), ('Trương Mạc', 'sibling', 'Trương Siêu', ''),
    ('Mạnh Hoạch', 'sibling', 'Mạnh Ưu', 'dn'), ('Chúc Dung', 'sibling', 'Đới Lai Động Chủ', 'dn'),
    ('Đổng Trác', 'sibling', 'Đổng Mân', ''), ('Trương Tế', 'kin', 'Trương Tú', ''), ('Tôn Kiên', 'kin', 'Tôn Bôn', ''),
    ('Mã Đằng', 'kin', 'Mã Đái', ''), ('Mã Siêu', 'kin', 'Mã Đái', ''), ('Viên Thiệu', 'kin', 'Viên Di', ''),
    ('Lưu Biểu', 'kin', 'Lưu Bàn', ''), ('Lưu Biểu', 'kin', 'Trương Doãn', ''), ('Lý Thôi', 'kin', 'Lý Biệt', ''),
    ('Công Tôn Toản', 'kin', 'Công Tôn Việt', ''), ('Công Tôn Toản', 'kin', 'Công Tôn Phạm', ''),
    ('Bàng Đức', 'kin', 'Bàng Nhu', ''), ('Thôi Diễm', 'kin', 'Thôi Lâm', ''), ('Gia Cát Đản', 'kin', 'Gia Cát Lượng', ''),
    ('Lục Tốn', 'kin', 'Lục Khải', ''), ('Tưởng Uyển', 'kin', 'Lưu Mẫn', ''), ('Đỗ Kỳ', 'kin', 'Đỗ Dự', ''),
    ('Tôn Tĩnh', 'kin', 'Tôn Tuấn', ''), ('Tôn Tuấn', 'kin', 'Tôn Sâm', ''), ('Tôn Quyền', 'kin', 'Tôn Hạo', ''),
    ('Hạ Hầu Uyên', 'kin', 'Hạ Hầu Thượng', ''), ('Hạ Hầu Uyên', 'kin', 'Hạ Hầu Thị', ''), ('Dương Hỗ', 'mother', 'Thái Uyển', ''),
    ('Lữ Bố', 'kin', 'Ngụy Tục', ''), ('Thái Ung', 'child', 'Thái Uyển', ''), ('Lưu Do', 'sibling', 'Lưu Đái', ''),
    ('Toàn Tông', 'kin', 'Tôn Lỗ Ban', None),
    ('Lưu Độ', 'child', 'Lưu Hiền', 'dn'), ('Tôn Dực', 'mother', 'Ngô Quốc Thái', ''), ('Tôn Khuông', 'mother', 'Ngô Quốc Thái', ''),
    ('Tôn Lỗ Ban', 'mother', 'Bộ Luyện Sư', ''), ('Tào Xung', 'mother', 'Hoàn Phu Nhân', ''), ('Tào Vũ', 'mother', 'Hoàn Phu Nhân', ''),
    ('Tào Ngang', 'kin', 'Đinh Phu Nhân', ''), ('Đổng Hạo', 'child', 'Đổng Bạch', ''), ('Tân Tỳ', 'child', 'Tân Hiến Anh', ''),
    ('Vương Doãn', 'child', 'Điêu Thiền', 'dn'),
    ('Tôn Lượng', 'sibling', 'Tôn Hưu', ''), ('Vương Lãng', 'child', 'Vương Túc', ''),
    # sworn brothers
    ('Lưu Bị', 'sworn_brother', 'Quan Vũ', 'dn'), ('Lưu Bị', 'sworn_brother', 'Trương Phi', 'dn'), ('Quan Vũ', 'sworn_brother', 'Trương Phi', 'dn'),
    ('Quan Hưng', 'sworn_brother', 'Trương Bao', 'dn'), ('Nhan Lương', 'sworn_brother', 'Văn Sửu', 'dn'),
    ('Mã Đằng', 'sworn_brother', 'Hàn Toại', ''), ('Tôn Sách', 'sworn_brother', 'Chu Du', ''), ('Triệu Vân', 'sworn_brother', 'Triệu Phạm', 'dn'),
    ('Tưởng Khâm', 'sworn_brother', 'Chu Thái', 'dn'),
]
# ties that exist only in novels / folklore, already in the data
DN = [('Mạnh Hoạch', 'Hoa Man'), ('Chúc Dung', 'Hoa Man'), ('Mã Đằng', 'Mã Vân Lộc'), ('Công Tôn Toản', 'Công Tôn Nguyệt'),
      ('Gia Cát Lượng', 'Gia Cát Quả'), ('Hoàng Nguyệt Anh', 'Gia Cát Quả'), ('Quan Vũ', 'Quan Sách'), ('Trương Lỗ', 'Trương Kỳ Anh'),
      ('Hàn Đức', 'Hàn Kỳ'), ('Hàn Đức', 'Hàn Quỳnh'), ('Hàn Đức', 'Hàn Dao'), ('Hàn Đức', 'Hàn Anh')]
ADOPTED = [('Quan Vũ', 'Quan Bình', 'dn')]

MI = {
    'Điêu Thiền': 99, 'Chân Mật': 97, 'Tiểu Kiều': 96, 'Đại Kiều': 95, 'Đỗ Thị': 92, 'Trâu Thị': 92, 'Bộ Luyện Sư': 91,
    'Cam Phu Nhân': 90, 'Phàn Thị': 90, 'Tôn Thượng Hương': 88, 'Thái Diễm': 88, 'Hà Hậu': 88, 'Biện Phu Nhân': 86, 'Quách Nữ Vương': 86,
    'Mi Phu Nhân': 85, 'Bào Tam Nương': 85, 'Tào Tiết': 85, 'Gia Cát Quả': 85, 'Phục Thọ': 84, 'Triệu Phu Nhân': 84, 'Mã Vân Lộc': 84,
    'Hoa Man': 84, 'Tôn Lỗ Ban': 84, 'Trương Kỳ Anh': 84, 'Chân Khương': 84, 'Đường Cơ': 83, 'Quan Ngân Bình': 83, 'Chân Đạo': 83,
    'Đổng Quý Nhân': 82, 'Chúc Dung': 82, 'Tôn Lỗ Dục': 82, 'Tôn Thị': 82, 'Chân Thoát': 82, 'Ngô Hiện': 81, 'Tào Hoa': 81, 'Chân Vinh': 81,
    'Viên Phu Nhân': 80, 'Từ Phu Nhân': 80, 'Thái Phu Nhân': 80, 'Hạ Hầu Thị': 80, 'Lữ Linh Thư': 80, 'Vương Dị': 80, 'Trương Xuân Hoa': 80,
    'Tân Hiến Anh': 80, 'Hoàn Phu Nhân': 80, 'Tào Hiến': 80, 'Ngô Quốc Thái': 80, 'Thái Uyển': 79, 'Công Tôn Nguyệt': 78, 'Nghiêm Thị': 78,
    'Triệu Viện Khương': 78, 'Đổng Bạch': 76, 'Lưu Phu Nhân': 76, 'Thanh Hà Công Chúa': 76, 'Triệu Nga': 76, 'Tập Thị': 76,
    'Trương Xương Bồ': 76, 'Hoàng Nguyệt Anh': 74, 'Đinh Phu Nhân': 70,
}
VO = {'Lữ Linh Thư': 90, 'Chúc Dung': 90, 'Mã Vân Lộc': 86, 'Tôn Thượng Hương': 85, 'Quan Ngân Bình': 85, 'Bào Tam Nương': 84, 'Hoa Man': 84,
      'Công Tôn Nguyệt': 83, 'Triệu Nga': 78, 'Vương Dị': 62, 'Phàn Thị': 56, 'Gia Cát Quả': 52}

INV = {'father': 'child', 'mother': 'child', 'child': 'father', 'sibling': 'sibling', 'kin': 'kin', 'sworn_brother': 'sworn_brother'}


def apply(D, log=print):
    offs = D['officers']['officers']
    by = {o['n']: o for o in offs}
    ids = {o['id']: o for o in offs}
    # (two namesakes, Mã Trung and Dương Nghi, are not used in the tables below)
    B = bios()
    assert set(B) == set(ids)

    def put(a, t, b, dn):
        a['r'] = [r for r in a['r'] if r[1] != b['id']]
        a['r'].append([t, b['id']] + ([dn] if dn else []))

    for o in offs:
        o['bio'] = B[o['id']]
        o['r'] = [r for r in o['r'] if r[0] != 'spouse']   # marriages live in the scenario / save from now on
    for a, t, b, dn in TIES:
        if dn is None:
            continue
        A, C = by[a], by[b]
        put(A, t, C, dn)
        inv = INV[t]
        if t == 'child' and A.get('f'):
            inv = 'mother'
        put(C, inv, A, dn)
    for a, b in DN:
        for x, y in ((by[a], by[b]), (by[b], by[a])):
            for r in x['r']:
                if r[1] == y['id'] and len(r) < 3:
                    r.append('dn')
    # Gia Cát Lượng: Gia Cát Quả is a legend, Gia Cát Chiêm is real (untouched)
    for o in offs:
        n = o['n']
        if o.get('f'):
            s = o['s']
            s[4] = MI[n]
            fighter = n in VO
            if fighter:
                assert VO[n] >= s[1], n
                s[1] = VO[n]
                if VO[n] >= 78:
                    s[0] = min(95, s[0] + 4)
            s[2] = min(95, s[2] + 3)
            s[3] = min(95, s[3] + 3)
    mar = []
    for h, w, y0, y1, dn in MARRIAGES:
        H, W = by[h], by[w]
        assert W.get('f') and not H.get('f')
        assert not any(r[1] == W['id'] for r in H['r']), (h, w)
        mar.append([H['id'], W['id'], y0, y1] + ([dn] if dn else []))
    D['officers']['marriages'] = mar
    D['officers']['fated'] = [[by[a]['id'], by[b]['id']] for a, b in FATED]
    # wives stand beside their husbands at the start (consorts left out of the scenarios before come back)
    for sid, S in D['scenarios'].items():
        yr = S['start']['year']
        so = {o['id']: o for o in S['officers']}
        fac = {f['id']: f for f in S['factions']}
        for h, w, y0, y1, *_ in mar:
            W, H = ids[w], ids[h]
            y = so.get(h)
            if not (y0 <= yr < y1) or yr - W['b'] < 18 or W['d'] < yr or not y or y['st'] != 'active':
                continue
            x = so.get(w)
            if x and (x['st'] == 'dead' or (x['st'] == 'active' and x['fac'] == y['fac'])):
                continue
            f = fac[y['fac']]
            city = f['capital'] if f['rulerId'] == h else y['city']
            log(sid, W['n'], x and x['st'], x and x.get('fac'), '->', H['n'], y['fac'], city)
            if not x:
                x = {'id': w}
                S['officers'].append(x)
                so[w] = x
            x.update(st='active', fac=y['fac'], city=city, loy=90)
