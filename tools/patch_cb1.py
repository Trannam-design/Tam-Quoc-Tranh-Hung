"""cb1 = balance pass 1 on v1.05 (Nam 2026-12-18 "Cân đối lại thế lực các bên"): troop balance.
- Recruiting -25%: 600 + 6 x CMD per task (was 800 + 8 x CMD); troop capacity per city level -20%.
- Bug: an army ordered out of a city (attack/transport) left it nearly empty until it marched; an enemy attack resolved
  first took the city cheaply and the departing army vanished. Now that army stays and defends.
- Siege floor capped: an attacker that wins keeps at least (1 - atkBreak x morale) of its army
  (before: a weak-officer attacker could "win" and keep only 5%).
- Starting garrisons of S190 and S200 re-set from the histories (Sanguozhi / Zizhi Tongjian figures, scaled ~1:4):
  Dong Zhuo clearly the strongest in 190, Cao Cao (raised ~5,000) and Liu Bei small, Kong Zhou weak,
  the Liang warlords Ma Teng / Han Sui and You province (Liu Yu, Gongsun Zan) stronger; Yuan Shao > Cao Cao in 200.
  Food topped up to 8 months of upkeep.
Usage: python3 -I patch_cb1.py <index.html in> <index.html out>
"""
import json, sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()

def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)

# 1. combat: cap the siege floor at the attacker's break point
sub("if (r.win && S && S.fl > 0) r.aLost = Math.max(r.aLost, Math.min(A0 * 0.95, D0 * Math.max(0.15, S.fl * Math.max(0.35, D0 / A0)) * (1 + (rnd() - 0.5) * 0.2)));",
    "// cb1: a winner never loses more than its break point (an army that lost more would have pulled back)\n"
    "  if (r.win && S && S.fl > 0) r.aLost = Math.max(r.aLost, Math.min(A0 * Math.min(0.9, C.atkBreak * S.ba) * (1 + (rnd() - 0.5) * 0.1), D0 * Math.max(0.15, S.fl * Math.max(0.35, D0 / A0)) * (1 + (rnd() - 0.5) * 0.2)));")

# 1b. an army ordered out of a city this month (attack or transport) that is attacked before it leaves stays home and
# defends it. Before, the city fought with only the troops left behind and, if it fell, the departing army vanished.
sub("      const defIds = loser ? officersIn(st, tc.key, loser).map(x => x.id) : [];\n      hostile(B, st, o.fac, loser);",
    "      // cb1: troops about to march out of the attacked city this month stay and defend it\n"
    "      if (loser) for (const x of Object.values(st.officers)) if (x.fac === loser && x.task && !x.task.done && (x.task.type === 'attack' || x.task.type === 'transport') && x.task.from === tc.key) cancelTask(D, st, x.id);\n"
    "      const defIds = loser ? officersIn(st, tc.key, loser).map(x => x.id) : [];\n      hostile(B, st, o.fac, loser);")

sub("GAME_VER = '1.05'", "GAME_VER = '1.05-cb1'")

# 2. data
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
D, end = json.JSONDecoder().raw_decode(s[i0:])
B = D['balance']
R = B['tasks']['recruit']; R['base'] = 600; R['ratio'] = 6
R['_cb1'] = 'cb1 (Nam 2026-12-18): tuyển quân 600 + 6 × Thống (trước 800 + 8 × Thống), ít hơn ~25%'
B['version'] = 'v1.05-cb1'
I = B['infra']; I['troopCapByLevel'] = [0, 8000, 13000, 19000, 26000, 32000]
I['_cb1'] = 'cb1 (Nam 2026-12-18): sức chứa binh mỗi cấp thành giảm ~20% (trước 10.000/16.000/24.000/32.000/40.000) để thế lực lớn không phình quân quá nhanh'

T = {
 'S190': {  # Jan 190, coalition against Dong Zhuo
  'luoyang': 26000, 'changan': 12000, 'tianshui': 4500, 'anding': 3500,      # Đổng Trác: Liang + Bing + capital armies
  'nanpi': 14000,      # Viên Thiệu, coalition leader
  'ye': 17000,         # Hàn Phức, rich Ký châu
  'wan': 15000,        # Viên Thuật, Nam Dương
  'xuchang': 10000,    # Khổng Trụ, weak
  'puyang': 10000,     # Lưu Đái
  'chenliu': 10000,    # Tào Tháo raised ~5,000 (+ Bao Tín / Trương Mạc contingents)
  'pingyuan': 7000,    # Lưu Bị, a small band
  'ji': 14000,         # Lưu Ngu, U châu
  'beiping': 13000,    # Công Tôn Toản, Bạch Mã nghĩa tòng
  'beihai': 7000,      # Khổng Dung, weak army
  'xiapi': 12000,      # Đào Khiêm, Đan Dương binh
  'wuwei': 9000, 'jincheng': 9000,   # Mã Đằng, Hàn Toại: Lương châu armies
  'hanzhong': 7000,    # Trương Lỗ (took Hán Trung only in 191)
  'xiangyang': 9000, 'jiangxia': 7000, 'jiangling': 3500,   # Lưu Biểu arrived alone; Hoàng Tổ at Giang Hạ
  'changsha': 8000,    # Tôn Kiên, 2–3 vạn when he marched north
  'lingling': 3500, 'wuling': 3000,  # local garrisons (neutral)
 },
 'S200': {  # Battle of Guandu: Yuan Shao had the larger army
  'ye': 24000, 'nanpi': 7000, 'ji': 6000, 'beiping': 4500, 'pingyuan': 10000, 'beihai': 6000, 'jinyang': 5000,
  'xuchang': 11000, 'chenliu': 9000, 'puyang': 10000, 'luoyang': 8000, 'wan': 7500, 'changan': 5500, 'shouchun': 4000,
 },
}
# S190 had no starting relations: the Quan Đông coalition (Sanguozhi: Viên Thuật, Hàn Phức, Khổng Trụ, Lưu Đái, Viên Thiệu,
# Tào Tháo; Tôn Kiên joined Viên Thuật) are sworn enemies of Đổng Trác and keep a 6-month truce among themselves (it broke
# up in 191); Lưu Bị served under Công Tôn Toản; the Viên brothers were rivals; Hàn Phức fed Viên Thiệu's army.
COAL = ['S190_F00', 'S190_F01', 'S190_F13', 'S190_F11', 'S190_F09', 'S190_F10', 'S190_F21']
rel = [{'a': f, 'b': 'S190_F15', 'att': -80, 'foe': 1} for f in COAL]
rel += [{'a': a, 'b': b, 'att': 30, 'truce': 6} for i, a in enumerate(COAL) for b in COAL[i + 1:]]
rel += [{'a': 'S190_F02', 'b': 'S190_F05', 'att': 60, 'ally': 12}]
for x in rel:
    if {x['a'], x['b']} == {'S190_F00', 'S190_F13'}: x['att'] = -20; x.pop('truce')
    if {x['a'], x['b']} == {'S190_F00', 'S190_F01'}: x['att'] = 50
D['scenarios']['S190']['relations'] = rel
up = B['economy']['upkeepFoodPer1000']
r100 = lambda x: int(round(x / 100) * 100)
for sid, m in T.items():
    S = D['scenarios'][sid]; cs = S['cityState']
    for c, v in m.items(): cs[c]['troops'] = v
    for f in S['factions']:
        t = sum(cs[c]['troops'] for c in f['cities'])
        f['food'] = max(f['food'], r100(t / 1000 * up * 8))
    print(sid, ', '.join(f"{f['name']} {sum(cs[c]['troops'] for c in f['cities'])}" for f in S['factions']))
s = s[:i0] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
open(dst, 'w', encoding='utf-8').write(s)
