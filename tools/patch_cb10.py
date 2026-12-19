"""Nam 2026-12-19 22:44: more hot-blooded officers (by history, or by chance) who step out to duel even when weaker.
- DUEL_HOT: + ~45 officers known for single combat in the novel / history (Văn Sửu fixed: was misspelt 'Văn Sú').
- Officers not listed: hot-blooded more often (Võ ≥85: 60%, ≥70: 45%, else 30%; was 50/35/22%).
- A hot-blooded officer accepts at least 60% of the time even against a stronger challenger (was 30%), base 75% (was 60%).
Usage: python3 -I patch_cb10.py <in> <out> <version>
"""
import sys, json, re
src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
ADD = ['Văn Sửu', 'Tào Chương', 'Trương Bao', 'Quan Hưng', 'Quan Sách', 'Bào Tam Nương', 'Hoa Man', 'Mạnh Hoạch', 'Chúc Dung',
       'Ngột Đột Cốt', 'Sa Ma Kha', 'Đinh Phụng', 'Phan Chương', 'Hàn Đương', 'Kỷ Linh', 'Lý Thôi', 'Quách Dĩ', 'Hồ Chẩn', 'Phàn Trù',
       'Trương Tú', 'Hồ Xa Nhi', 'Tào Hồng', 'Hạ Hầu Bá', 'Mã Vân Lộc', 'Lưu Phong', 'Nghiêm Nhan', 'Tôn Thượng Hương', 'Lữ Linh Thư',
       'Tống Hiến', 'Ngụy Tục', 'Hầu Thành', 'Quản Hợi', 'Bùi Nguyên Thiệu', 'Chu Thương', 'Từ Thịnh', 'Đổng Tập', 'Trần Vũ', 'Tôn Dực',
       'Văn Khâm', 'Diêm Hành', 'Kim Hoàn Tam Kết', 'Đóa Tư Đại Vương', 'Mộc Lộc Đại Vương', 'Vương Song', 'Ngô Lan', 'Lôi Đồng',
       'Công Tôn Toản', 'Đặng Ngải',
       # Nam 22:45: especially the Nam Man, the Tây Lương men, Hình Đạo Vinh, and some of Ngụy, Ngô and the Viên
       'Mạnh Ưu', 'Đới Lai Động Chủ', 'A Hội Nam', 'Đổng Đồ Na', 'Mang Nha Trường', 'Ung Khải', 'Cao Định', 'Chu Bao',
       'Mã Đằng', 'Mã Hưu', 'Mã Thiết', 'Hàn Toại', 'Lương Hưng', 'Trình Ngân', 'Hầu Tuyển', 'Lý Kham', 'Dương Thu', 'Mã Ngoạn', 'Trương Hoành',
       'Hình Đạo Vinh', 'Hứa Nghi', 'Tào Hưu', 'Hạ Hầu Thượng', 'Tưởng Khâm', 'Tôn Hoàn',
       'Cao Lãm', 'Viên Thượng', 'Viên Đàm', 'Thuần Vu Quỳnh', 'Khúc Nghĩa', 'Trần Lan', 'Lôi Bạc', 'Trương Huân', 'Lưu Tích']
i = s.index('window.__TQ_DATA__=') + len('window.__TQ_DATA__=')
d, n = json.JSONDecoder().raw_decode(s[i:])
names = {o['n'] for o in d['officers']['officers']}
assert all(x in names for x in ADD), [x for x in ADD if x not in names]
sub("'Hoa Hùng', 'Văn Sú', 'Nhan Lương'", "'Hoa Hùng', 'Nhan Lương'")
m = re.search(r"const DUEL_HOT = \[(.*?)\];", s)
old = [x.strip().strip("'") for x in m.group(1).split(',')]
new = old + [x for x in ADD if x not in old]
s = s.replace(m.group(0), "const DUEL_HOT = [" + ', '.join(f"'{x}'" for x in new) + "];   // v1.29 (Nam): more by history")
sub("const hot = v >= 85 ? 0.5 : v >= 70 ? 0.35 : 0.22, cow = v >= 85 ? 0.08 : v >= 70 ? 0.18 : 0.3;",
    "const hot = v >= 85 ? 0.6 : v >= 70 ? 0.45 : 0.3, cow = v >= 85 ? 0.06 : v >= 70 ? 0.14 : 0.25;   // v1.29 (Nam): more hot-blooded")
sub("const DUEL_T = [[0.12, 0.9, 0.03, 0.55], [0.38, 1.3, 0.08, 0.85], [0.6, 0.9, 0.3, 0.95]];",
    "const DUEL_T = [[0.12, 0.9, 0.03, 0.55], [0.38, 1.3, 0.08, 0.85], [0.75, 0.9, 0.6, 0.95]];   // v1.29 (Nam): the hot-blooded step out even when weaker")
d['balance']['version'] = 'v' + ver
s = s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + n:]
m = re.search(r"GAME_VER = '([0-9.]+)'", s); s = s.replace(m.group(0), f"GAME_VER = '{ver}'")
open(dst, 'w', encoding='utf-8').write(s)
print(len(old), '->', len(new))
