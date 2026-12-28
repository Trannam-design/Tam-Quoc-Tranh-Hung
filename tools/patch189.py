#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-28: "Thêm cho tôi một vài nhân vật như Hoa Đà": 12 famous physicians, Taoists, hermits and craftsmen,
each with a personal skill, several of which work for the whole realm or the city they live in.
Years: Hoa Đà c.140-208, Trương Trọng Cảnh c.150-219, Đổng Phụng c.200-280, Nễ Hành 173-198, Quản Lộ 209-256;
the year of death only is known for Vu Cát (200) and Tư Mã Huy (208). The rest is not recorded: yu = 'b' / 'bd' marks the
unknown years, the numbers are game estimates and the page shows '?'.
Deaths follow the scenario rule: absent when already dead at the start (Hoa Đà is not in S208).
usage: patch189.py <index.html in> <out> <version>"""
import json
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
TAG = 'window.__TQ_DATA__='


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        sys.exit(f'expected {n}, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


# ---- personal skills. New fx keys: medic, ward, plague, omen, scout, popm, stabm, aura, forge
SK = {
    'thany': ('n', 'Thần y', 'Mỗi tháng chữa khỏi hẳn cho tướng bị thương nặng nhất của thế lực, dù ở thành nào', {}, {'medic': 1}),
    'ythanh': ('n', 'Y thánh', 'Ôn dịch ở mọi thành của thế lực nhẹ đi 80%; tướng bị thương cùng thành hồi phục nhanh gấp đôi', {}, {'plague': 80, 'ward': 1}),
    'hanhlam': ('n', 'Hạnh lâm', 'Mỗi tháng thành đang ở +2 trị an; tướng bị thương cùng thành hồi phục nhanh gấp đôi', {}, {'stabm': 2, 'ward': 1}),
    'dongiap': ('m', 'Độn giáp', 'Bại trận: 80% không bị bắt; mọi kế sách +8% cơ hội', {}, {'esc': 80, 'ke': 8}),
    'phuthuy': ('n', 'Phù thủy trị bệnh', 'Mỗi tháng thành đang ở +0,4% dân số và +1 trị an', {}, {'popm': 4, 'stabm': 1}),
    'bocdich': ('m', 'Bốc dịch', 'Đoán trước thiên tai: thiệt hại do tai họa ở mọi thành của thế lực −40%; kế của địch −10% cơ hội', {}, {'omen': 40, 'see': 10}),
    'thuykinh': ('n', 'Thủy Kính', 'Mỗi tháng 35% cơ hội chỉ ra nhân tài giỏi nhất còn ẩn trong các thành của ta; chiêu hiền ×1,3', {'persuade': 1.3}, {'scout': 35}),
    'locmon': ('n', 'Đức vọng Lộc Môn', 'Mỗi tháng mọi tướng cùng thành +2 trung thành', {}, {'aura': 2}),
    'battran': ('t', 'Thạch trận', 'Khi giữ thành: tường thành vững thêm 20%, sức thủ +5%; kế của địch −10% cơ hội', {}, {'wall': 20, 'hold': 5, 'see': 10}),
    'cuongsi': ('m', 'Cuồng sĩ', 'Đấu trí: sức +12%, thắng gây thêm 30% thiệt hại; nhưng đi sứ tính như Mị −25', {}, {'wit': 12, 'witHit': 30, 'dip': -25}),
    'danhxao': ('c', 'Thiên hạ danh xảo', 'Mở mang và đắp tường +50%; khai khẩn +30% (guồng nước); khi tấn công bỏ qua 15% tường thành', {'infra': 1.5, 'wall': 1.5, 'farm': 1.3}, {'siege': 15}),
    'thandao': ('b', 'Thần đao', 'Đi cùng quân tấn công: sức mạnh +5%; mọi tướng của thế lực đấu tướng +5% sức', {}, {'atkp': 5, 'forge': 5}),
}
KW = 'O0563', 'O0323'   # Bàng Thống, Hoàng Nguyệt Anh
F, A = 'free', 'active'
# id, name, zh, born, died, debut, unknown years, background, [Thống, Võ, Trí, Chính, Mị], skills, relations, bio,
# where: {year of the scenario it starts to hold: (state, city, faction key)}, last scenario year he is in
NEW = [
    ('O9055', 'Hoa Đà', '华佗', 140, 208, 160, '', 2, [12, 28, 84, 62, 88], ['thany', 'bachoc', 'andan'], [],
     'Tự Nguyên Hóa, người huyện Tiêu nước Bái. Giỏi châm cứu, dùng ma phí tán để mổ, đặt ra bài tập Ngũ cầm hí. Chữa đau đầu cho Tào Tháo rồi không chịu ở lại hầu nên bị giết. Chuyện cạo xương chữa tay cho Quan Vũ là của Tam Quốc diễn nghĩa.',
     {184: (F, 'xiapi'), 200: (F, 'xuchang')}, 207),
    ('O1047', 'Trương Trọng Cảnh', '张仲景', 150, 219, 168, '', 1, [22, 14, 86, 76, 84], ['ythanh', 'bachoc', 'andan'], [],
     'Tên Cơ, tự Trọng Cảnh, người Nam Dương, đời sau tôn là Y thánh. Thấy họ hàng chết nhiều vì dịch bệnh nên viết Thương hàn tạp bệnh luận. Tương truyền từng làm Thái thú Trường Sa.',
     {184: (F, 'wan'), 208: (F, 'changsha')}, 219),
    ('O9057', 'Đổng Phụng', '董奉', 200, 280, 220, '', 2, [10, 16, 78, 60, 86], ['hanhlam', 'nhanduc'], [],
     'Tự Quân Dị, người Hầu Quan đất Mân. Chữa bệnh không lấy tiền, chỉ xin người khỏi bệnh trồng cây hạnh, lâu ngày thành rừng; hai chữ Hạnh lâm chỉ nghề thuốc bắt đầu từ ông.',
     {184: (F, 'kuaiji')}, 999),
    ('O9052', 'Tả Từ', '左慈', 156, 260, 176, 'bd', 2, [20, 40, 92, 38, 74], ['dongiap', 'nghibinh', 'nhinthau'], [],
     'Tự Nguyên Phóng, đạo sĩ người Lư Giang. Hậu Hán thư kể ông câu được cá vược Tùng Giang từ chậu nước giữa tiệc của Tào Tháo, Tào Tháo muốn bắt thì ông biến mất vào vách, lẫn vào đàn dê. Truyền đạo cho Cát Huyền.',
     {184: (F, 'shouchun'), 208: (F, 'ye'), 221: (F, 'jianye')}, 999),
    ('O9054', 'Vu Cát', '于吉', 125, 200, 145, 'b', 2, [30, 12, 76, 48, 93], ['phuthuy', 'hieutrieu'], [],
     'Đạo sĩ người Lang Nha, sang ở đất Ngô, đốt hương đọc sách đạo, làm bùa nước chữa bệnh, dân theo rất đông. Tôn Sách ghen với uy tín của ông nên đem chém năm 200.',
     {184: (F, 'wu')}, 200),
    ('O9047', 'Quản Lộ', '管辂', 209, 256, 225, '', 2, [16, 10, 90, 58, 64], ['bocdich', 'nhinthau'], [],
     'Tự Công Minh, người Bình Nguyên. Dung mạo xấu, ham rượu, từ nhỏ đã thích xem sao; bói Dịch linh nghiệm nổi tiếng thời Ngụy, đoán trước cả tuổi thọ của mình. Làm Thiếu phủ thừa.',
     {184: (F, 'pingyuan')}, 999),
    ('O9045', 'Tư Mã Huy', '司马徽', 155, 208, 175, 'b', 1, [38, 10, 91, 80, 90], ['thuykinh', 'bachoc', 'tamhien'], [],
     'Tự Đức Tháo, người Dĩnh Xuyên, sang ở Kinh Châu, hiệu Thủy Kính tiên sinh vì giỏi xét người. Tiến cử Ngọa Long và Phượng Sồ với Lưu Bị. Mất năm 208, ngay sau khi Tào Tháo lấy Kinh Châu.',
     {184: (F, 'xuchang'), 190: (F, 'xiangyang')}, 208),
    ('O9069', 'Bàng Đức Công', '庞德公', 145, 230, 165, 'bd', 1, [34, 12, 85, 78, 92], ['locmon', 'bachoc', 'nhanvong'], [['kin', KW[0]]],
     'Danh sĩ Tương Dương, bậc cha chú của Bàng Thống. Lưu Biểu mời mấy lần không chịu ra làm quan, đưa vợ con lên núi Lộc Môn hái thuốc. Chính ông gọi Gia Cát Lượng là Ngọa Long, Bàng Thống là Phượng Sồ, Tư Mã Huy là Thủy Kính.',
     {184: (F, 'xiangyang')}, 219),
    ('O8006', 'Hoàng Thừa Ngạn', '黄承彦', 150, 230, 170, 'bd', 1, [44, 14, 83, 72, 76], ['battran', 'bachoc'], [['child', KW[1]]],
     'Danh sĩ Miện Nam, cha của Hoàng Nguyệt Anh, nhạc phụ Gia Cát Lượng. Trong Tam Quốc diễn nghĩa, ông dẫn Lục Tốn ra khỏi trận đá ở bến Ngư Phúc.',
     {184: (F, 'xiangyang')}, 221),
    ('O9046', 'Nễ Hành', '祢衡', 173, 198, 189, '', 1, [8, 14, 86, 44, 18], ['cuongsi', 'bienthuyet'], [],
     'Tự Chính Bình, người Bình Nguyên, tài cao mà ngạo, bạn thân Khổng Dung. Cởi áo đánh trống làm nhục Tào Tháo, bị đẩy sang Lưu Biểu rồi Hoàng Tổ, cuối cùng bị Hoàng Tổ giết khi mới 25 tuổi. Để lại bài Anh vũ phú.',
     {184: (F, 'pingyuan')}, 198),
    ('O0516', 'Mã Quân', '马钧', 200, 259, 216, 'bd', 2, [26, 16, 88, 74, 40], ['danhxao', 'tructhanh', 'dondien'], [],
     'Tự Đức Hành, người Phù Phong, thợ khéo bậc nhất nước Ngụy. Làm xe chỉ nam, cải tiến khung dệt, guồng nước tưới ruộng và rối gỗ chạy bằng sức nước cho Tào Duệ. Nói năng vụng nên ít được trọng dụng.',
     {184: (F, 'changan'), 228: (A, 'luoyang', 'nguy')}, 999),
    ('O9062', 'Bồ Nguyên', '蒲元', 185, 240, 205, 'bd', 2, [40, 58, 66, 48, 52], ['thandao', 'tructhanh'], [],
     'Thợ rèn nước Thục. Tương truyền rèn ba nghìn thanh đao cho Gia Cát Lượng ở Tà Cốc, chê nước sông Hán mềm, sai người về Thục lấy nước tôi thép; đao chém đứt ống tre đầy hạt sắt, gọi là thần đao.',
     {184: (F, 'chengdu'), 221: (A, 'chengdu', 'thuc')}, 999),
]

a = s.index(TAG) + len(TAG)
D, b = json.JSONDecoder().raw_decode(s, a)
SKL = D['balance']['skills']
for k, (g, n, d, eff, fx) in SK.items():
    assert k not in SKL and n not in [x.get('name') for x in SKL.values() if isinstance(x, dict)], k
    SKL[k] = {'g': g, 'u': 1, 'name': n, 'desc': d, 'eff': eff, 'fx': fx, 'active': True}
offs = D['officers']['officers']
O = {o['id']: o for o in offs}
names = {o['n'] for o in offs}
for i, n, zh, by, dd, de, yu, bg, st, ks, r, bio, where, last in NEW:
    assert i not in O and n not in names and all(k in SKL for k in ks) and len(ks) <= 4, n
    x = {'id': i, 'n': n, 'zh': zh, 'f': 0, 'b': by, 'd': dd, 'de': de, 'bg': bg, 's': st, 'r': r, 'bio': bio, 'k': ks[0], 'ks': ks, 'sp': 1}
    if yu:
        x['yu'] = yu
    offs.append(x)
    O[i] = x
O[KW[1]]['r'].append(['father', 'O8006'])
O[KW[0]]['r'].append(['kin', 'O9069'])
for sid, S in D['scenarios'].items():
    yr = S['start']['year']
    fac = {f['id'] for f in S['factions']}
    for i, n, *_, where, last in NEW:
        if yr > last:
            continue
        st, city, *f = where[max(y for y in where if y <= yr)]
        assert city in S['cityState'], (n, city)
        if O[i]['de'] > yr:
            o = {'id': i, 'st': 'future', 'city': city}
        elif st == A:
            o = {'id': i, 'st': A, 'city': city, 'fac': f'{sid}_{f[0]}', 'loy': 82}
            assert o['fac'] in fac, o
            fc = next(x for x in S['factions'] if x['id'] == o['fac'])
            assert city in fc['cities'], (n, sid)
        else:
            o = {'id': i, 'st': F, 'city': city}
        S['officers'].append(o)
        print(sid, n, o['st'], city, o.get('fac', ''))
s = s[:a] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[b:]

# ---- engine
rep("function yearGrow(D, st, say) {", """// v1.89 (Nam: "nhân vật như Hoa Đà"): personal skills that work for a whole realm, or every month in the city their holder lives in
const spIds = D => { if (!D._sp) Object.defineProperty(D, '_sp', { value: Object.keys(D.officers).filter(id => D.officers[id].sp), enumerable: false, configurable: true }); return D._sp; };
const ownFx = (D, id, key) => skillsOf(D.balance, D, id).reduce((a, x) => a + (x.fx?.[key] || 0), 0);
const realmFx = (D, st, fid, key) => (fid && st ? spIds(D).reduce((a, id) => { const o = st.officers[id]; return o && o.st === 'active' && o.fac === fid ? Math.max(a, ownFx(D, id, key)) : a; }, 0) : 0);
function spMonth(D, st, say) {
  const B = D.balance;
  for (const id of spIds(D)) {
    const o = st.officers[id], c = o && st.cities[o.city];
    if (!o || o.st !== 'active' || !st.factions[o.fac]?.alive) continue;
    const v = k => ownFx(D, id, k), me = D.officers[id].n, left = x => (x.inj || 0) - st.turn;
    if (v('medic')) {
      const x = factionOfficers(st, o.fac).filter(x => left(x) > 0).sort((p, q) => left(q) - left(p) || (p.id < q.id ? -1 : 1))[0];
      if (x) { x.inj = st.turn; say(o.fac, `${me} chữa khỏi vết thương cho ${x.id === id ? 'chính mình' : D.officers[x.id].n}`); }
    }
    if (v('scout') && rand(st) < v('scout') / 100) {
      const sum = x => D.officers[x.id].s.reduce((a, n) => a + n, 0);
      const x = Object.values(st.officers).filter(x => x.st === 'free' && st.cities[x.city]?.owner === o.fac && !x.known.includes(o.fac)).sort((p, q) => sum(q) - sum(p) || (p.id < q.id ? -1 : 1))[0];
      if (x) { x.known.push(o.fac); say(o.fac, `${me} chỉ cho ta biết hiền tài ${D.officers[x.id].n} đang ẩn ở ${D.cities[x.city].name.vi}`); }
    }
    if (!c || c.owner !== o.fac) continue;
    if (v('ward')) for (const x of officersIn(st, o.city, o.fac)) if (left(x) > 0) x.inj -= 1;
    if (v('aura')) for (const x of officersIn(st, o.city, o.fac)) if (x.loy != null) x.loy = Math.min(100, x.loy + v('aura'));
    if (v('stabm')) c.stability = Math.min(100, c.stability + v('stabm'));
    if (v('popm') && c.pop < popCap(B, c)) c.pop = Math.min(popCap(B, c), c.pop + Math.round(c.pop * v('popm') / 1000));
  }
}
function yearGrow(D, st, say) {""")
rep("  yearGrow(D, st, say);\n", "  yearGrow(D, st, say);\n  spMonth(D, st, say);\n")
rep("const q = 1 - facFx(st, c.owner, 'calm') / 100,", "const q = (1 - facFx(st, c.owner, 'calm') / 100) * (1 - realmFx(D, st, c.owner, 'omen') / 100) * (k === 'plague' ? 1 - realmFx(D, st, c.owner, 'plague') / 100 : 1),")
rep("(1 + skFx(D, oid, 'duel') / 100) * (hasTrait(D, oid, 'anh')", "(1 + (skFx(D, oid, 'duel') + realmFx(D, st, st?.officers?.[oid]?.fac, 'forge')) / 100) * (hasTrait(D, oid, 'anh')")
# saves made before get them too
rep("    if (!isFem(D, p.id) || st.officers[p.id]) continue;", "    if (!(isFem(D, p.id) || D.officers[p.id].sp) || st.officers[p.id]) continue;")

# no records of any of them chasing beauties: all count as faithful
rep("(FAITHFUL.has(d.n) || (!GREEDY", "(FAITHFUL.has(d.n) || !!d.sp || (!GREEDY")

# ---- interface: years that no source records are shown as '?'
rep("${d.b ?? '?'}–${d.d ?? '?'}", "${yrsOf(d)}", 2)
rep("${st.year - d.b} tuổi", "${d.yu ? '? ' : st.year - d.b} tuổi")
rep("const artN = (id, k) =>", "const yrsOf = d => `${d.yu ? '?' : d.b ?? '?'}–${d.yu === 'bd' ? '?' : d.d ?? '?'}`;   // v1.89: yu = years no source records\nconst artN = (id, k) =>")

s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
