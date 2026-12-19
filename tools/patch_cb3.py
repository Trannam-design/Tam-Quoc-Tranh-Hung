"""v1.11 (Nam 2026-12-19): computer factions keep a home guard (ai.guard 0.2) and Wei stands on the defensive (f.ai) in 219-228; heavy garrisons in the key cities of the later scenarios (219, 221, 225, 228), from the
histories (Sanguozhi / Zizhi Tongjian), at the game's ~1:4 scale. Minor rear cities keep 3,000-5,000.
- 219 (Fancheng): Tào Nhân at Tương Dương/Phàn Thành, Vu Cấm's relief at Uyển, Trương Liêu at Hợp Phì (Thọ Xuân),
  Tào Tháo back at Trường An from Hán Trung; Quan Vũ's army at Giang Lăng, Ngụy Diên at Hán Trung; Lã Mông at Lục Khẩu
  (Giang Hạ), Tôn Quyền at Nhu Tu (Kiến Nghiệp).
- 221 (Di Lăng): Lưu Bị's army gathers at Giang Châu (Vĩnh An); Lục Tốn/Chu Nhiên hold Giang Lăng, Tôn Quyền's new
  capital Vũ Xương (Giang Hạ); Tào Phi's capital Lạc Dương, fronts Tương Dương, Uyển, Thọ Xuân, Trường An.
- 225 (Nam Trung): Gia Cát Lượng's army at Thành Đô, Lý Nghiêm at Vĩnh An (Giang Châu), Ngụy Diên at Hán Trung;
  Tào Phi's Quảng Lăng campaign (Hạ Bì, Thọ Xuân) against Kiến Nghiệp.
- 228 (Kỳ Sơn): Gia Cát Lượng's main army at Hán Trung; Tào Chân at Trường An (Mi), Thiên Thủy; Tư Mã Ý at Uyển;
  Tào Hưu at Thọ Xuân (Thạch Đình), Lục Tốn at Sài Tang/Giang Hạ.
Key fortresses (12,000+) start with full walls and training 65. Food topped up to 8 months of upkeep. Usage: python3 -I patch_cb3.py <in> <out>
"""
import json, sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
# a scenario faction may carry its own AI posture (f.ai merged over the difficulty level, computer factions only)
sub("alive: true, gold: 0, food: 0, ...(f.rabble ? { rabble: f.rabble } : {}) };",
    "alive: true, gold: 0, food: 0, ...(f.rabble ? { rabble: f.rabble } : {}), ...(f.ai ? { ai: f.ai } : {}) };")
sub("planFaction(D, st, f.id, { ...(f.id === st.player ? {} : level), ...(opts.strategy?.[f.id] || {}) });",
    "planFaction(D, st, f.id, { ...(f.id === st.player ? {} : { ...level, ...(f.ai || {}) }), ...(opts.strategy?.[f.id] || {}) });")
# every computer faction now keeps the home guard too (before only Ủy nhiệm / Tự chơi did): an attack never strips a
# border city below what its other hostile neighbours could take (e.g. Hán Trung emptied for a raid, then lost)
sub("            const send = Math.round(c.troops * sh / 100) * 100;",
    "            const send = Math.min(Math.round(c.troops * sh / 100) * 100, Math.floor((c.troops - homeGuard(D, st, fid, c, k)) / 100) * 100);\n"
    "            if (send < B.tasks.attack.minTroops) continue;")
sub("send: Math.round((scope.cities ? Math.min(c.troops * (S.maxAttackShare || S.attackShare), c.troops - homeGuard(D, st, fid, c)) : c.troops * (S.maxAttackShare || S.attackShare)) / 100) * 100 }; })",
    "send: Math.round(Math.min(c.troops * (S.maxAttackShare || S.attackShare), c.troops - homeGuard(D, st, fid, c)) / 100) * 100 }; })")
sub("  const B = D.balance, g = B.delegation.guard ?? 0.6;",
    "  const B = D.balance, g = fid === st.player ? B.delegation.guard ?? 0.6 : B.ai.guard ?? 0;")
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
D, end = json.JSONDecoder().raw_decode(s[i0:])
T = {
 'S219': {'xiangyang': 18000, 'wan': 15000, 'changan': 15000, 'shouchun': 14000, 'ye': 15000, 'luoyang': 12000, 'xuchang': 10000,
          'tianshui': 6000, 'xiapi': 5000, 'ji': 6000, 'jinyang': 5000,
          'jiangling': 18000, 'hanzhong': 14000, 'chengdu': 14000, 'jiangzhou': 5000, 'zitong': 4000,
          'jiangxia': 12000, 'jianye': 12000, 'chaisang': 8000, 'changsha': 6000, 'xiangping': 7000},
 'S221': {'luoyang': 16000, 'xiangyang': 14000, 'wan': 12000, 'shouchun': 12000, 'changan': 13000, 'ye': 10000, 'xuchang': 10000,
          'tianshui': 6000, 'xiapi': 5000, 'ji': 6000, 'jinyang': 5000,
          'jiangzhou': 16000, 'chengdu': 12000, 'hanzhong': 12000, 'zitong': 4000,
          'jiangling': 15000, 'jiangxia': 12000, 'jianye': 9000, 'chaisang': 6000, 'xiangping': 7000},
 'S225': {'luoyang': 13000, 'xiapi': 12000, 'shouchun': 12000, 'changan': 12000, 'xiangyang': 10000, 'wan': 10000, 'ye': 10000,
          'xuchang': 10000, 'tianshui': 6000, 'ji': 6000, 'jinyang': 5000,
          'chengdu': 14000, 'hanzhong': 10000, 'jiangzhou': 9000, 'zitong': 4000,
          'jianye': 12000, 'jiangxia': 14000, 'jiangling': 8000, 'chaisang': 6000, 'xiangping': 7000},
 'S228': {'changan': 16000, 'tianshui': 8000, 'anding': 4000, 'wan': 14000, 'xiangyang': 10000, 'shouchun': 13000, 'luoyang': 13000,
          'ye': 10000, 'xuchang': 10000, 'xiapi': 6000, 'ji': 6000, 'jinyang': 5000,
          'hanzhong': 20000, 'chengdu': 9000, 'jiangzhou': 7000, 'zitong': 4000,
          'jiangxia': 14000, 'jianye': 10000, 'chaisang': 10000, 'jiangling': 6000, 'xiangping': 6000},
}
up = D['balance']['economy']['upkeepFoodPer1000']
WALLCAP = D['balance']['infra']['wallCapByLevel']
r100 = lambda x: int(round(x / 100) * 100)
for sid, m in T.items():
    S = D['scenarios'][sid]; cs = S['cityState']
    for c, v in m.items():
        cs[c]['troops'] = v
        # a key fortress (heavy garrison) starts with full walls and drilled troops
        if v >= 12000:
            cs[c]['wall'] = max(cs[c]['wall'], WALLCAP[cs[c]['level']]); cs[c]['training'] = max(cs[c]['training'], 65)
    for f in S['factions']:
        t = sum(cs[c]['troops'] for c in f['cities'])
        f['food'] = max(f['food'], r100(t / 1000 * up * 8))
    print(sid, ', '.join(f"{f['name']} {sum(cs[c]['troops'] for c in f['cities'])}" for f in S['factions']))
# After 220 Wei mostly stood on the defensive against Shu and Wu (its offensives were few and failed): the computer
# Wei attacks only with clearly better odds and a smaller share of its garrisons.
WEI = {'attackOdds': 0.8, 'aiOdds': 0.75, 'attackShare': 0.5, 'maxAttackShare': 0.55,
       '_note': 'v1.11: Ngụy sau năm 220 chủ yếu phòng thủ; máy chỉ đánh khi cơ hội từ 75-80%'}
for sid in T:
    for f in D['scenarios'][sid]['factions']:
        if f['id'].endswith(('_tao', '_nguy')): f['ai'] = WEI
D['balance']['ai']['guard'] = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2
D['balance']['ai']['_guard'] = 'v1.11: thành máy giữ lại ít nhất guard × quân thành địch kề mạnh nhất khi xuất quân (người chơi Ủy nhiệm/Tự chơi dùng delegation.guard)'
D['balance']['version'] = 'v1.11'
s = s[:i0] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
assert "GAME_VER = '1.10'" in s; s = s.replace("GAME_VER = '1.10'", "GAME_VER = '1.11'")
open(dst, 'w', encoding='utf-8').write(s)
