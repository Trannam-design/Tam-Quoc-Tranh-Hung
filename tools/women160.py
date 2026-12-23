#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.60 (Nam 2026-12-23: "bổ sung thêm các tướng còn thiếu vào game"): the 28 women of the 1,448 source that the game did not have yet.
Skipped: Chu Thị O8028 (source has no stats, no years that make sense, no relations: cannot tell who she is).
Names were 'candidate' in the source: checked; Kim Hương Công Chủ -> Kim Hương Công Chúa.
Years: history where recorded (Phan Thục d. 252, Hạ Hầu Huy 211-234, Vương Nguyên Cơ 217-268, Dương Huy Du 214-278, Tả Phân d. 300,
Kim Hương Công Chúa born ~199 as daughter of Tào Tháo and Đỗ phu nhân, Nguyễn Thị born ~205 as wife of Hứa Doãn d. 254);
otherwise the source estimate. Vương Đào / Vương Duyệt are folklore (Hoa Quan Sách), Trương Tinh Linh / Tinh Nguyệt,
Gia Cát Mộng Tuyết / Nhược Tuyết are game characters (bios say so).
Placement as patch148/women154: debut not reached = future, else with the first active kin's faction, else free at home.
Historical marriages go to officers.marriages (applied at scenario start only when both are 18+ by the game's rule).
Each woman gets her own gift (GIFTS in the page and tools/dat159/buffs.py): unique name and unique set of effects, asserted.
usage: women160.py <in> <out>"""
import json
import re
import sys
from pathlib import Path

src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
a = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
D, b = json.JSONDecoder().raw_decode(s, a)
offs = D['officers']['officers']
O = {o['id']: o for o in offs}
N = {o['n']: o['id'] for o in offs}

# id, name, zh, born, died, debut, bg, [Thống, Võ, Trí, Chính, Mị], kin, home, bio, (gift, flavour, effects)
NEW = [
    ('O0242', 'Quách Hòe', '郭槐', 237, 296, 253, 1, [26, 21, 66, 50, 70], '', 'jinyang',
     'Con gái Quách Phối, người Thái Nguyên. Lấy Giả Sung, tính hay ghen mà sắc sảo; con gái là Giả Nam Phong sau làm hoàng hậu nhà Tấn.',
     ('Sư tử Hà Đông', 'Ghen đến mức trong phủ không ai dám sai lời', dict(stab=2, newLoy=3, wall=3))),
    ('O0246', 'Quách Thược Dược', '郭芍药', 171, 226, 187, 2, [27, 31, 57, 47, 72], '', 'beihai',
     'Theo dữ liệu gốc: người họ Quách vùng Thanh Châu, sử sách ít ghi chép. Dung mạo như hoa thược dược, khéo việc nhà.',
     ('Thược dược đầu xuân', 'Vườn hoa trong thành nở rộ, dân vui', dict(popg=3, farm=3, market=1))),
    ('O0254', 'Quách Dục', '郭昱', 181, 234, 197, 1, [12, 5, 60, 64, 78], 'Quách Nữ Vương', 'ye',
     'Chị của Quách Nữ Vương. Khi em gái làm hoàng hậu nhà Ngụy, bà được phong tước, giữ gìn nề nếp họ Quách.',
     ('Chị của hoàng hậu', 'Nhờ em gái trong cung, việc gì cũng thuận', dict(diplo=4, goldAll=10, persuade=2))),
    ('O0300', 'Hồ Thị', '胡氏', 202, 259, 218, 2, [9, 9, 55, 46, 68], '', 'luoyang',
     'Theo dữ liệu gốc: một phụ nữ họ Hồ thời Tam quốc, sử sách chỉ ghi họ. Hiền thục, khéo thu vén.',
     ('Tay hòm chìa khóa', 'Giữ kho đâu ra đấy, không hao một đồng', dict(goldAll=15, market=2))),
    ('O0355', 'Kim Hương Công Chúa', '金乡公主', 199, 260, 215, 1, [36, 38, 33, 33, 80], 'Tào Tháo,Tào Phi', 'xuchang',
     'Con gái Tào Tháo và Đỗ phu nhân, lấy Hà Yến. Khi Hà Yến bị Tư Mã Ý giết, nhờ lời xin của bà mà con trai được tha.',
     ('Công chúa Kim Hương', 'Lời xin của nàng cứu được người khỏi án chém', dict(loy=3, persuade=4))),
    ('O0441', 'Lưu Mạn', '刘曼', 200, 256, 216, 0, [7, 9, 41, 52, 74], 'Lưu Hiệp', 'xuchang',
     'Theo dữ liệu gốc: con gái Hán Hiến Đế Lưu Hiệp, công chúa cuối cùng của nhà Hán, lớn lên trong cung Hứa Xương.',
     ('Huyết mạch nhà Hán', 'Danh nghĩa nhà Hán khiến kẻ sĩ tìm về', dict(talent=4, diplo=2, stab=1))),
    ('O0489', 'Lục Úc Sinh', '陆郁生', 212, 266, 226, 1, [22, 24, 55, 54, 78], 'Lục Tích,Lục Tốn', 'wu',
     'Con gái Lục Tích đất Ngô. Chồng là Trương Bạch mất sớm, bà ở vậy thờ nhà chồng, được triều đình biểu dương tiết nghĩa.',
     ('Tiết phụ họ Lục', 'Giữ đạo vẹn toàn, họ hàng cảm phục', dict(loy=2, newLoy=3, popg=2))),
    ('O0555', 'Phan Thục', '潘淑', 220, 252, 236, 2, [15, 13, 60, 55, 88], 'Tôn Quyền', 'kuaiji',
     'Người Cối Kê, cha phạm tội nên bà vào xưởng dệt trong cung. Nhan sắc nổi tiếng, được Tôn Quyền sủng ái, sinh Tôn Lượng, năm 251 lập làm hoàng hậu.',
     ('Thần nữ xưởng dệt', 'Từ khung cửi bước lên ngôi hậu', dict(commerce=6, persuade=3))),
    ('O0607', 'Nguyễn Thị', '阮氏', 205, 275, 221, 1, [11, 7, 78, 61, 55], '', 'chenliu',
     'Con gái Nguyễn Cộng, vợ Hứa Doãn. Dung mạo không đẹp nhưng tài trí hơn người, câu "nết đánh chết đẹp" khiến chồng kính phục, nhiều lần cứu chồng.',
     ('Nết hơn đẹp', 'Một lời khuyên đúng lúc giữ được cả nhà', dict(rp=4, def_=2, stab=1))),
    ('O0747', 'Vương Lỗ Liên', '王鲁连', 205, 260, 221, 2, [13, 19, 57, 46, 66], '', 'luoyang',
     'Theo dữ liệu gốc: người họ Vương thời Ngụy, sử sách ít ghi chép. Ham đọc sách, giỏi tính toán.',
     ('Sổ sách phân minh', 'Thu chi rõ ràng, thuế má không thất thoát', dict(goldAll=10, harvest=2))),
    ('O0757', 'Vương Đào', '王桃', 204, 262, 218, 2, [56, 62, 54, 52, 80], 'Quan Sách', 'jiangling',
     'Truyện dân gian Hoa Quan Sách: con gái Vương Lệnh Công, cùng em là Vương Duyệt giỏi võ, đấu với Quan Sách không phân thắng bại rồi cùng nên duyên.',
     ('Hoa đào trong trận', 'Đánh nhau mới quen, quân sĩ phấn chấn', dict(lead=4, train=2, atk=1))),
    ('O0768', 'Vương Duyệt', '王悦', 206, 264, 220, 2, [55, 60, 52, 53, 80], 'Quan Sách,Vương Đào', 'jiangling',
     'Truyện dân gian Hoa Quan Sách: em gái Vương Đào, võ nghệ chẳng kém chị, theo Quan Sách đánh dẹp phương Nam.',
     ('Song kiếm tỷ muội', 'Hai chị em kề vai, giữ đồn vững như núi', dict(lead=3, def_=2, wall=3))),
    ('O0767', 'Vương Nguyên Cơ', '王元姬', 217, 268, 231, 1, [18, 14, 76, 68, 84], 'Vương Lãng,Tư Mã Chiêu', 'luoyang',
     'Con gái Vương Túc, cháu Vương Lãng. Tám tuổi đã thuộc Hiếu Kinh, sau lấy Tư Mã Chiêu, sớm nhận ra Chung Hội có lòng phản. Mẹ của Tấn Vũ Đế.',
     ('Biết người Chung Hội', 'Nhìn ra kẻ hai lòng trước khi họ ra tay', dict(loy=2, rp=3, talent=2))),
    ('O0826', 'Hạ Hầu Huy', '夏侯徽', 211, 234, 225, 1, [10, 8, 62, 50, 80], 'Hạ Hầu Thượng,Hạ Hầu Huyền,Tư Mã Sư', 'luoyang',
     'Con gái Hạ Hầu Thượng, em Hạ Hầu Huyền, vợ đầu của Tư Mã Sư. Có kiến thức, thường bàn mưu với chồng; mất năm 234.',
     ('Mưu phòng the', 'Bàn kế bên chồng, việc lớn tính từ trong nhà', dict(rp=3, atk=1, talent=1))),
    ('O0828', 'Hạ Hầu Lệnh Nữ', '夏侯令女', 207, 257, 221, 1, [21, 18, 61, 54, 76], 'Tào Sảng', 'luoyang',
     'Con gái Hạ Hầu Văn Ninh, vợ Tào Văn Thúc. Chồng mất sớm, nhà muốn gả lại, bà cắt tóc, cắt tai rồi cắt mũi để giữ tiết, khiến Tư Mã Ý cũng cảm phục.',
     ('Cắt tóc giữ tiết', 'Khí tiết sắt đá, người người nể', dict(loy=4, def_=1, stab=1))),
    ('O0853', 'Từ Lang', '徐琅', 230, 285, 246, 2, [11, 7, 45, 51, 76], '', 'luoyang',
     'Theo dữ liệu gốc: người họ Từ cuối thời Ngụy đầu Tấn, sử sách ít ghi chép. Giọng ca trong trẻo.',
     ('Giọng ca Lạc Dương', 'Tiếng hát lan khắp phố chợ', dict(market=4, popg=2))),
    ('O0912', 'Dương Huy Du', '羊徽瑜', 214, 278, 228, 1, [14, 12, 70, 66, 80], 'Thái Uyển,Dương Hỗ,Tư Mã Sư', 'puyang',
     'Con gái Dương Đạo và Thái Uyển, chị Dương Hỗ, cháu ngoại Thái Ung. Vợ kế của Tư Mã Sư, hiền đức, được tôn làm Hoằng Huấn hoàng hậu nhà Tấn.',
     ('Hoằng huấn', 'Dạy bảo con cháu, gia phong nghiêm chỉnh', dict(rp=3, stab=1, popg=2))),
    ('O0978', 'Vân Anh', '云英', 181, 241, 195, 2, [12, 18, 40, 36, 74], '', 'nanpi',
     'Theo dữ liệu gốc: một cô gái thường dân phương Bắc, sử sách không ghi chép. Chất phác, hay giúp người.',
     ('Mây trắng đồng quê', 'Ruộng đồng yên ả, lúa tốt', dict(farm=3, harvest=3))),
    ('O0983', 'Địch Tố', '翟素', 218, 278, 232, 2, [18, 20, 41, 44, 70], '', 'kuaiji',
     'Theo dữ liệu gốc: người họ Địch đất Cối Kê, sử sách ít ghi chép. Mộc mạc mà quả quyết.',
     ('Tố tâm', 'Lòng trong như nước, ai cũng tin', dict(newLoy=2, persuade=2, stab=1))),
    ('O1030', 'Trương Tinh Linh', '张星灵', 207, 256, 221, 1, [53, 60, 47, 53, 84], 'Trương Phi,Hạ Hầu Thị', 'chengdu',
     'Nhân vật trong trò chơi gốc: con gái Trương Phi và Hạ Hầu Thị, em của Trương Tinh Thái, thừa hưởng tính khí và võ nghệ của cha.',
     ('Bát xà gia truyền', 'Mang khí thế của Trương Phi ra trận', dict(lead=5, recruit=2, siege=3))),
    ('O1031', 'Trương Tinh Nguyệt', '张星月', 209, 268, 223, 1, [41, 36, 53, 59, 82], 'Trương Phi,Hạ Hầu Thị,Trương Tinh Linh', 'chengdu',
     'Nhân vật trong trò chơi gốc: con gái út Trương Phi và Hạ Hầu Thị, dịu dàng hơn các chị, giỏi việc trong nhà.',
     ('Trăng sáng Thục Trung', 'Dịu dàng giữ yên hậu phương', dict(stab=2, harvest=2, loy=1))),
    ('O1042', 'Trương Ngọc Lan', '张玉兰', 171, 229, 187, 1, [31, 25, 52, 51, 76], 'Trương Lỗ', 'hanzhong',
     'Theo dữ liệu gốc: con gái Trương Hành, em gái Trương Lỗ, theo đạo Ngũ Đấu Mễ đất Hán Trung.',
     ('Ngọc lan đạo quán', 'Đạo quán phát gạo, dân nghèo tìm về', dict(popg=3, recruit=2, farm=2))),
    ('O1049', 'Triệu Ái Nhi', '赵爱儿', 167, 226, 183, 2, [12, 23, 53, 48, 72], '', 'beiping',
     'Theo dữ liệu gốc: người họ Triệu vùng U Châu, sử sách ít ghi chép. Hiền lành, được hàng xóm yêu quý.',
     ('Được người thương', 'Đi đâu cũng có người giúp', dict(loy=2, popg=1, market=2))),
    ('O1083', 'Chung Diễm', '钟琰', 232, 288, 248, 1, [22, 15, 66, 64, 78], 'Chung Hội', 'xuchang',
     'Người họ Chung đất Dĩnh Xuyên, vợ Vương Hồn. Thông minh, giỏi văn, ăn nói lanh lợi, nổi tiếng hiền thục nhà Tấn.',
     ('Thơ phú Dĩnh Xuyên', 'Văn chương khiến kẻ sĩ tìm đến', dict(talent=3, rp=2, diplo=1))),
    ('O1119', 'Gia Cát Mộng Tuyết', '诸葛梦雪', 175, 234, 190, 1, [25, 18, 67, 63, 76], 'Gia Cát Lượng,Gia Cát Cẩn', 'xiangyang',
     'Nhân vật trong trò chơi gốc: chị của Gia Cát Lượng (sử chép Gia Cát Lượng có hai chị gái, không ghi tên), thông minh, giỏi sách vở.',
     ('Nhà họ Gia Cát', 'Học vấn gia truyền, mưu sâu tính xa', dict(rp=4, diplo=1, farm=1))),
    ('O1122', 'Gia Cát Nhược Tuyết', '诸葛若雪', 178, 238, 192, 1, [18, 8, 64, 69, 78], 'Gia Cát Lượng,Gia Cát Cẩn,Gia Cát Mộng Tuyết', 'xiangyang',
     'Nhân vật trong trò chơi gốc: chị thứ hai của Gia Cát Lượng, giỏi việc chính sự, gả về Tương Dương.',
     ('Tuyết đầu Long Trung', 'Lo việc dân như lo việc nhà', dict(farm=3, commerce=3, stab=1))),
    ('O1138', 'Tả Phân', '左芬', 252, 300, 268, 2, [4, 8, 60, 52, 66], '', 'beihai',
     'Người Lâm Truy, em gái văn sĩ Tả Tư. Nổi tiếng văn hay, được Tấn Vũ Đế nạp vào cung làm quý tần, thường được sai làm văn bia.',
     ('Văn bút quý tần', 'Mỗi bài văn đều được truyền tụng', dict(rp=2, diplo=2, commerce=2))),
    ('O1364', 'Dương Uyển', '杨婉', 178, 225, 194, 2, [47, 52, 42, 37, 76], '', 'tianshui',
     'Theo dữ liệu gốc: cô gái họ Dương đất Lương Châu, cưỡi ngựa bắn cung giỏi như nam nhi.',
     ('Cung ngựa Tây Lương', 'Kỵ binh do nàng luyện ra rất nhanh', dict(train=4, borderT=10))),
]
MAR = [('O0655', 'O0767', 232, 999), ('O0648', 'O0826', 229, 234), ('O0648', 'O0912', 236, 999), ('O0691', 'O0555', 245, 999),
       ('O0227', 'O0757', 222, 999, 'dn'), ('O0227', 'O0768', 222, 999, 'dn')]

KIN, HOME = {}, {}
for i, n, zh, by, dd, de, bg, st, kin, home, bio, gift in NEW:
    assert i not in O and n not in N, n
    x = dict(id=i, n=n, zh=zh, f=1, b=by, d=dd, de=de, bg=bg, s=st, r=[], bio=bio)
    ks = [N[k] for k in kin.split(',') if k]
    x['r'] = [['kin', k] for k in ks]
    offs.append(x)
    O[i] = x
    N[n] = i
    KIN[i], HOME[i] = ks, home
for m in MAR:
    assert all(p in O for p in m[:2]), m
    D['officers']['marriages'].append(list(m))

for sid, S in D['scenarios'].items():
    yr = S['start']['year']
    so = {o['id']: o for o in S['officers']}
    fac = {f['id']: f for f in S['factions']}
    for i in KIN:
        if O[i]['de'] > yr:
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
        print(sid, O[i]['n'], st['st'], st.get('fac', ''), st['city'])

s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]

# gifts
m = re.search(r'const GIFTS = (\{.*?\});\n', s)
G = json.loads(m.group(1))
LABEL = json.loads(re.search(r'const GIFT_TXT = (\{.*?\});\n', s).group(1))
for i, n, *_, (g, t, e) in NEW:
    G[i] = [g, t, {k.rstrip('_'): v for k, v in e.items()}]
for what in (lambda g: g[0], lambda g: tuple(sorted(g[2]))):
    seen = {}
    for k, g in G.items():
        assert what(g) not in seen, ('two women share a gift', O[k]['n'], O[seen[what(g)]]['n'], what(g))
        seen[what(g)] = k
assert all(k in LABEL for g in G.values() for k in g[2])
s = s[:m.start(1)] + json.dumps(G, ensure_ascii=False) + s[m.end(1):]
open(dst, 'w', encoding='utf-8').write(s)

# keep tools/dat159/buffs.py in step, so a re-run of patch159 keeps these gifts
bp = Path(__file__).parent / 'dat159' / 'buffs.py'
t = bp.read_text(encoding='utf-8')
if "'Quách Hòe'" not in t:
    add = ''.join(f"    {n!r}: ({g!r}, {fl!r}, dict({', '.join(f'{k}={v}' for k, v in e.items())})),\n"
                  for i, n, *_, (g, fl, e) in NEW)
    k = t.index('}\nLABEL = {')
    bp.write_text(t[:k] + add + t[k:], encoding='utf-8')
print('ok', len(NEW), 'women,', len(G), 'gifts')
