# v1.38 (Nam 2026-12-21): add the historical women of 184–228 from the 1,448 source (group A of the list sent to Nam).
# Years: history where recorded (Hậu Hán thư, Tam quốc chí + Bùi chú); where history is silent the source game's estimate is kept.
# Placement per scenario: with the husband's / family's faction when married into it at that date, else free in her home city.
# Skipped: Phùng Phương Nữ (Viên Thuật's wife, wed ~194, died ~197: no scenario between), Lý Xuân Hương (novel, executed 212),
# Tuân Thái (died young before 190, years unrecorded).
# usage: python3 patch139.py in.html out.html
import sys, json
src, dst = sys.argv[1:3]
s = open(src, encoding='utf8').read()
key = 'window.__TQ_DATA__='
i = s.find(key) + len(key)
D, end = json.JSONDecoder().raw_decode(s, i)
offs = D['officers']['officers']
have = {o['id'] for o in offs}

def F(sc, ruler):  # faction id of the faction ruled by `ruler` in scenario sc
    return next(f['id'] for f in D['scenarios'][sc]['factions'] if f['rulerId'] == ruler)
TAO, LB, TQ, TP, LBi, DT = 'O0037', 'O0413', 'O0691', 'O0046', 'O0414', 'O0156'

W = [  # id, name, zh, b, d, de, bg, stats, relations, {scenario: (state, city, ruler)}
 ('O0278', 'Hà Hậu', '何皇后', 150, 189, 176, 2, [31, 37, 56, 55, 57], [['sibling', 'O0279'], ['sibling', 'O1218']],
  {'S184': ('a', 'luoyang', 'O0279'), 'S189': ('a', 'luoyang', 'O0279')}),
 ('O0141', 'Đổng Bạch', '董白', 177, 192, 190, 1, [32, 30, 40, 44, 56], [['father', 'O0146'], ['kin', DT]],
  {'S189': ('u', 'anding'), 'S190': ('a', 'luoyang', DT)}),
 ('O0185', 'Phục Thọ', '伏寿', 180, 214, 190, 1, [7, 14, 48, 55, 75], [],
  {'S190': ('f', 'luoyang'), 'S200': ('f', 'xuchang'), 'S208': ('f', 'xuchang')}),
 ('O0145', 'Đổng Quý Nhân', '董贵人', 178, 200, 194, 1, [15, 15, 56, 52, 63], [], {'S200': ('f', 'xuchang')}),
 ('O1053', 'Triệu Nga', '赵娥', 158, 213, 174, 2, [41, 64, 60, 37, 62], [],
  {'S184': ('f', 'wuwei'), 'S189': ('f', 'wuwei'), 'S190': ('f', 'wuwei'), 'S200': ('f', 'wuwei')}),
 ('O1068', 'Triệu Viện Khương', '赵媛姜', 178, 200, 194, 2, [20, 22, 50, 46, 65], [], {'S200': ('f', 'chengdu')}),
 ('O0024', 'Thái Phu Nhân', '蔡夫人', 159, 208, 190, 1, [14, 13, 66, 57, 60], [['spouse', LBi], ['sibling', 'O0026']],
  {'S190': ('a', 'xiangyang', LBi), 'S200': ('a', 'xiangyang', LBi), 'S208': ('a', 'xiangyang', TAO)}),
 ('O0161', 'Đỗ Thị', '杜氏', 174, 221, 198, 2, [16, 10, 52, 54, 70], [['spouse', TAO]],
  {'S200': ('a', 'xuchang', TAO), 'S208': ('a', 'ye', TAO), 'S219': ('a', 'ye', TAO)}),
 ('O0831', 'Hạ Hầu Thị', '夏侯氏', 187, 243, 200, 1, [13, 6, 46, 58, 64], [['spouse', 'O0997']],
  {'S200': ('f', 'xuchang'), 'S208': ('a', 'jiangxia', LB), 'S219': ('a', 'zitong', LB),
   'S221': ('a', 'chengdu', LB), 'S225': ('a', 'chengdu', 'O0415'), 'S228': ('a', 'chengdu', 'O0415')}),
 ('O0850', 'Từ Phu Nhân', '徐夫人', 183, 232, 200, 1, [46, 20, 76, 64, 77], [['spouse', TQ]],
  {'S208': ('a', 'jianye', TQ), 'S219': ('a', 'jianye', TQ), 'S221': ('a', 'wu', TQ), 'S225': ('a', 'wu', TQ), 'S228': ('a', 'wu', TQ)}),
 ('O1071', 'Chân Khương', '甄姜', 176, 254, 190, 1, [12, 14, 54, 53, 65], [['sibling', 'O1072']], 'zhen'),
 ('O1074', 'Chân Thoát', '甄脱', 177, 252, 191, 1, [4, 8, 54, 57, 62], [['sibling', 'O1072']], 'zhen'),
 ('O1070', 'Chân Đạo', '甄道', 178, 255, 192, 1, [9, 16, 55, 56, 67], [['sibling', 'O1072']], 'zhen'),
 ('O1073', 'Chân Vinh', '甄荣', 180, 256, 194, 1, [10, 19, 55, 56, 55], [['sibling', 'O1072']], 'zhen'),
 ('O0027', 'Thái Uyển', '蔡琬', 177, 246, 192, 1, [4, 4, 69, 69, 70], [['father', 'O0031'], ['sibling', 'O0029']],
  {'S200': ('f', 'puyang'), 'S208': ('f', 'puyang'), 'S219': ('f', 'puyang'), 'S221': ('f', 'puyang')}),
 ('O0174', 'Phàn Thị', '樊氏', 176, 228, 208, 2, [40, 48, 50, 51, 47], [], {'S208': ('f', 'lingling')}),
 ('O0818', 'Tập Thị', '习氏', 188, 243, 204, 2, [13, 12, 33, 46, 54], [],
  {'S208': ('f', 'xiangyang'), 'S219': ('f', 'xiangyang'), 'S221': ('f', 'xiangyang'), 'S225': ('f', 'xiangyang'), 'S228': ('f', 'xiangyang')}),
 ('O0244', 'Quách Nữ Vương', '郭女王', 184, 235, 213, 1, [24, 8, 71, 68, 76], [['spouse', TP]],
  {'S208': ('f', 'ye'), 'S219': ('a', 'ye', TAO), 'S221': ('a', 'luoyang', TP), 'S225': ('a', 'luoyang', TP), 'S228': ('a', 'luoyang', 'O0048')}),
 ('O0808', 'Ngô Hiện', '吴苋', 182, 245, 198, 1, [14, 14, 45, 52, 68], [['spouse', LB], ['sibling', 'O0809']],
  {'S200': ('f', 'chengdu'), 'S208': ('f', 'chengdu'), 'S219': ('a', 'chengdu', LB), 'S221': ('a', 'chengdu', LB),
   'S225': ('a', 'chengdu', 'O0415'), 'S228': ('a', 'chengdu', 'O0415')}),
 ('O0589', 'Thanh Hà Công Chúa', '清河公主', 195, 251, 211, 2, [33, 36, 38, 44, 50], [['father', TAO]],
  {'S208': ('u', 'ye'), 'S219': ('a', 'changan', TAO), 'S221': ('a', 'changan', TP), 'S225': ('a', 'changan', TP), 'S228': ('a', 'changan', 'O0048')}),
 ('O0988', 'Trương Xương Bồ', '张昌蒲', 199, 257, 218, 2, [16, 18, 67, 54, 53], [['spouse', 'O1084']],
  {'S208': ('u', 'xuchang'), 'S219': ('a', 'changan', TAO), 'S221': ('a', 'changan', TP), 'S225': ('a', 'changan', TP), 'S228': ('a', 'changan', 'O0048')}),
 ('O0689', 'Tôn Lỗ Dục', '孙鲁育', 204, 255, 218, 1, [18, 14, 52, 57, 65], [['father', TQ], ['mother', 'O0021']],
  {'S208': ('u', 'jianye'), 'S219': ('a', 'jianye', TQ), 'S221': ('a', 'jiangxia', TQ), 'S225': ('a', 'jiangxia', TQ), 'S228': ('a', 'jiangxia', TQ)}),
 ('O1055', 'Triệu Phu Nhân', '赵夫人', 204, 264, 220, 2, [16, 19, 59, 59, 65], [['spouse', TQ]],
  {'S219': ('u', 'jianye'), 'S221': ('a', 'jiangxia', TQ), 'S225': ('a', 'jiangxia', TQ), 'S228': ('a', 'jiangxia', TQ)}),
]
ZHEN = {sc: ('f', next(o for o in D['scenarios'][sc]['officers'] if o['id'] == 'O1072')['city']) for sc in ('S190', 'S200', 'S208', 'S219')}

for oid, n, zh, b, d, de, bg, st, r, pl in W:
    rec = {'id': oid, 'n': n, 'zh': zh, 'f': 1, 'b': b, 'd': d, 'de': de, 'bg': bg, 's': st, 'r': r}
    if oid in have: offs[[o['id'] for o in offs].index(oid)] = rec
    else: offs.insert(next((k for k, o in enumerate(offs) if o['id'] > oid), len(offs)), rec)
    for sc, p in (ZHEN if pl == 'zhen' else pl).items():
        L = D['scenarios'][sc]['officers']; L[:] = [o for o in L if o['id'] != oid]
        e = {'id': oid, 'city': p[1], 'st': {'a': 'active', 'f': 'free', 'u': 'future'}[p[0]]}
        if p[0] == 'a': e.update(fac=F(sc, p[2]), loy=90)
        L.insert(next((k for k, o in enumerate(L) if o['id'] > oid), len(L)), e)
s = s[:i] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[end:]
open(dst, 'w', encoding='utf8').write(s)
print('ok', len(offs), len(W))
