# v1.09 (Nam 23:11): building effects smaller per level, level 5 jumps a bit more.
# effect(lv) = (eff-1) * lvW[lv]; lvW = [0,1,2,3,4,6]
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:60], c); s = s.replace(a, b)
rep('hiệu quả cộng dồn mỗi cấp."', 'hiệu quả mỗi cấp = (eff−1) × lvW[cấp], cấp 5 nhảy cao hơn (v1.09 Nam: giảm bớt).","lvW":[0,1,2,3,4,6]')
rep('"desc":"Thu nhập chợ +10% mỗi cấp","eff":{"market":1.1}', '"desc":"Thu nhập chợ +5/10/15/20/30% theo cấp","eff":{"market":1.05}')
rep('"desc":"Thu hoạch +12% mỗi cấp","eff":{"harvest":1.12}', '"desc":"Thu hoạch +6/12/18/24/36% theo cấp","eff":{"harvest":1.06}')
rep('"rp":0.2,"desc":"Nội chính +8% và nghiên cứu +20% mỗi cấp; đặt một tướng phụ trách để nghiên cứu quốc sách","eff":{"dev":1.08}',
    '"rp":0.1,"desc":"Nội chính +3/6/9/12/18% và nghiên cứu +0/10/20/30/50% theo cấp; đặt một tướng phụ trách để nghiên cứu quốc sách","eff":{"dev":1.03}')
rep('"desc":"Quân xuất phát từ hoặc giữ thành mạnh hơn 4% mỗi cấp","eff":{"power":1.04}', '"desc":"Quân xuất phát từ hoặc giữ thành mạnh hơn 2/4/6/8/12% theo cấp","eff":{"power":1.02}')
rep('"desc":"Tuyển quân và huấn luyện +10% mỗi cấp","eff":{"recruit":1.1,"train":1.1}', '"desc":"Tuyển quân và huấn luyện +5/10/15/20/30% theo cấp","eff":{"recruit":1.05,"train":1.05}')
rep("const bldTurns = (bd, lv) =>", "const bldW = (B, lv) => (B.buildings?.lvW || [0, 1, 2, 3, 4, 5])[Math.max(0, Math.min(5, lv))];\nconst bldTurns = (bd, lv) =>")
rep("m *= 1 + (B.buildings[k].eff[eff] - 1) * bldLv(c, k);", "m *= 1 + (B.buildings[k].eff[eff] - 1) * bldW(B, bldLv(c, k));")
rep("(1 + (D.balance.buildings.academy.rp || 0) * (bldLv(c, 'academy') - 1))", "(1 + (D.balance.buildings.academy.rp || 0) * Math.max(0, bldW(D.balance, bldLv(c, 'academy')) - 1))")
rep("const GAME_VER = '1.08'", "const GAME_VER = '1.09'")
open(p, 'w', encoding='utf-8').write(s)
