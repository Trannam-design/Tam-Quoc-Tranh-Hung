"""v1.19 (Nam 2026-12-19 06:47 + 06:54):
- Ủy nhiệm "Phòng thủ": our managed cities never attack; they gather troops on the borders (frontier) and, as before,
  move good commanders there.
- Early protection: no computer faction attacks the player in the first 8 turns, on every level, sworn enemies included
  (before 6 turns on Nhập môn/Cao thủ, 0 on the harder levels, and only 2 against a sworn enemy: Nam was hit on turn 4 in 219).
- Transports cannot push a city above its troop capacity: transports beyond that stay home; interior cities relaying troops to
  the front keep at least a quarter of their capacity (before 1,500, so Wei piled 32-44k into Tương Dương / Trường An
  in 3 turns while Hán Trung could not follow).
- Troop capacity per city level +15% (9,000 / 15,000 / 22,000 / 30,000 / 37,000).
Usage: python3 -I patch_cb5.py <in> <out>
"""
import json, sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)
sub("  return r && r.foe ? Math.min(2, n) : n;", "  return n;   // v1.19 (Nam): sworn enemies wait the full protection too")
sub("      if (o && hop && try_(o.id, { type: 'transport', target: hop, troops: Math.round((c.troops - 1500) / 100) * 100 }));",
    "      // v1.19: an interior city keeps a quarter of its capacity; the front city holds at most holdMul x capacity\n"
    "      const room = Math.floor(troopCap(B, st.cities[hop || c.key]) * (B.infra.holdMul || 1.3) - st.cities[hop || c.key].troops);\n"
    "      const give = Math.min(room, c.troops - Math.max(1500, troopCap(B, c) * 0.25));\n"
    "      if (o && hop && give >= 1000 && try_(o.id, { type: 'transport', target: hop, troops: Math.round(give / 100) * 100 }));")
sub("      dest.training = Math.round((dest.training * dest.troops + t.training * t.troops) / (dest.troops + t.troops));\n      dest.troops += t.troops;",
    "      // v1.19: a city holds at most holdMul x its capacity; the rest of a transport stays where it came from\n"
    "      const cap = back ? Infinity : Math.max(0, Math.floor(troopCap(B, dest) * (B.infra.holdMul || 1.3)) - dest.troops);\n"
    "      if (t.troops > cap && c.owner === o.fac) { c.troops += t.troops - cap; t.troops = cap; }\n"
    "      dest.training = Math.round((dest.training * dest.troops + t.training * t.troops) / Math.max(1, dest.troops + t.troops));\n      dest.troops += t.troops;")
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
D, end = json.JSONDecoder().raw_decode(s[i0:])
B = D['balance']
B['infra']['troopCapByLevel'] = [0, 9000, 15000, 22000, 30000, 37000]
B['infra']['holdMul'] = 1.0
B['infra']['_v119'] = 'v1.19 (Nam): sức chứa binh +15% (trước 8.000/13.000/19.000/26.000/32.000); chuyển quân không đẩy một thành vượt sức chứa (chuyển quân vượt thì phần dư ở lại)'
for L in B['ai']['levels'].values():
    L['protectTurns'] = 8
    L['desc'] = L['desc'].replace('6 tháng đầu', '8 tháng đầu')
    if '8 tháng đầu' not in L['desc']: L['desc'] = L['desc'].rstrip() + ' 8 tháng đầu không đánh thành của người chơi.'
B['ai']['_v119'] = 'v1.19 (Nam): 8 lượt đầu không thế lực máy nào đánh người chơi, ở mọi cấp độ, kể cả kẻ thù truyền kiếp'
F = B['delegation']['focus']['defense']
F.update({'expand': False, 'frontier': True, 'desc': 'Không chủ động tấn công; dồn quân và tướng giỏi ra thành biên giới, ưu tiên đắp tường và luyện quân.'})
B['version'] = 'v1.19'
s = s[:i0] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
sub("GAME_VER = '1.18'", "GAME_VER = '1.19'")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
