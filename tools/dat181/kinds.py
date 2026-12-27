"""which kind each worn item is (by its description and name), and the extra effect of the famous ones"""
import re
EXTRA = {
    'W-002': {'awe': 3}, 'W-018': {'duel': 4}, 'W-003': {'duel': 4}, 'W-007': {'siege': 6}, 'W-021': {'maim': 25},
    'W-004': {'guard': 25}, 'W-001': {'mor': 2}, 'M-006': {'atkp': 3}, 'M-001': {'esc': 15}, 'M-003': {'guard': 20},
    'M-004': {'awe': 3}, 'M-005': {'esc': 10}, 'M-007': {'save': 4}, 'T-016': {'grow': 25}, 'T-034': {'ke_fire': 5}, 'C-022': {'duelG': 4},
}
FORCE = {'W-020': 'daidao', 'W-021': 'dao', 'W-022': 'phu', 'W-023': 'amkhi', 'W-024': 'phu', 'W-047': 'daidao', 'TH-009': 'quat',
         'T-001': 'nhakhi', 'T-009': 'nhakhi', 'T-006': 'binhthu', 'T-020': 'an', 'DI-012': 'dinh', 'TH-012': 'bando', 'T-012': 'bando',
         'M-002': 'xe', 'TH-010': 'nhe', 'DI-010': 'thanh', 'NH-010': 'hotam', 'C-002': 'trong', 'C-003': 'nhe', 'C-004': 'trong', 'C-019': 'bao'}
RULES = {
    'w': [('Ám khí|phi đao', 'amkhi'), ('Song kiếm|Song đao', 'songbinh'), ('Song câu', 'cau'), ('Cung|nỏ', 'cung'), ('kích', 'kich'), ('phủ|Chùy', 'phu'),
          ('Đại đao', 'daidao'), ('thương', 'thuong'), ('Mâu', 'mau'), ('Kiếm', 'kiem'), ('đao', 'dao')],
    'a': [('Bào', 'bao'), ('Hộ Tâm|Hộ Thân', 'hotam'), ('Trọng|Tê', 'trong'), ('Khinh|Kỵ|Nghĩa Tòng|Đằng|Nữ Tướng', 'nhe'), ('', 'thanh')],
    'm': [('Voi', 'voi'), ('Ngưu', 'nguu'), ('', 'ma')],
    't': [('Mật thư|Mật Quyển', 'matthu'), ('ngoại giao', 'sutiet'), ('Bản đồ', 'bando'), ('Ngọc bội', 'ngoc'), ('Ấn tín', 'an'),
          ('Quân lệnh|Hổ phù', 'lenh'), ('thư', 'binhthu')],
}


def kind(x):
    if x['id'] in FORCE: return FORCE[x['id']]
    t = x['s'] + ' ' + x['n']
    for r, k in RULES[x['c']]:
        if re.search(r, t, re.I): return k
    raise SystemExit(f'no kind: {x}')
