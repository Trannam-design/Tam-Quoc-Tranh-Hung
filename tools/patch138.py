# v1.35 (Nam 2026-12-21): Cam phu nhân and Mi phu nhân join Lưu Bị's faction.
# History (Tam quốc chí, Thục thư 4 "Nhị chủ phi tử truyện"):
#  - Cam phu nhân 甘夫人 (Lady Gan), from Bái; Lưu Bị's concubine from his time in Dự châu (194),
#    ran his household, mother of Lưu Thiện (207); died soon after Lưu Bị took southern Kinh châu (209).
#    Personal name not recorded ("Cam Mai" is a game invention) -> shown as Cam Phu Nhân.
#  - Mi phu nhân 糜夫人 (Lady Mi), sister of Mi Trúc and Mi Phương; given to Lưu Bị in 196 after Lữ Bố
#    took Hạ Bì. Her death is not recorded; the novel (and RTK) puts it at Trường Bản, 208.
#    Source record O0544 糜贞 ("Mi Trinh" is a game invention) -> shown as Mi Phu Nhân.
# Birth years are not recorded for either: the source game's estimate (175) is kept.
# Scenarios: both serve Lưu Bị in S200 (Hạ Bì) and S208 (Giang Hạ); not yet with him in 184/189/190 (future);
# Cam phu nhân removed from 219+ (dead by then). Officers do not die during play (lifeDeaths off).
# usage: python3 patch138.py in.html out.html
import sys, json
src, dst = sys.argv[1:3]
s = open(src, encoding='utf8').read()
key = 'window.__TQ_DATA__='
i = s.find(key) + len(key)
D, end = json.JSONDecoder().raw_decode(s, i)
offs = D['officers']['officers']
by = {o['id']: o for o in offs}
LB = 'O0413'

cam = by['O0193']
cam.update(n='Cam Phu Nhân', zh='甘夫人', d=209, de=194)
cam['r'] = [['spouse', LB]]          # Lưu Thiện already lists her as mother

if 'O0544' not in by:
    mi = {'id': 'O0544', 'n': 'Mi Phu Nhân', 'zh': '糜夫人', 'f': 1, 'b': 175, 'd': 208, 'de': 196, 'bg': 2,
          's': [8, 10, 55, 52, 70], 'r': [['spouse', LB], ['sibling', 'O0545'], ['sibling', 'O0543']]}
    pos = next(k for k, o in enumerate(offs) if o['id'] > 'O0544')
    offs.insert(pos, mi)

def put(scen, oid, entry):
    L = D['scenarios'][scen]['officers']
    L[:] = [o for o in L if o['id'] != oid]
    if entry is not None:
        pos = next((k for k, o in enumerate(L) if o['id'] > oid), len(L))
        L.insert(pos, dict(id=oid, **entry))

for sc in ('S200', 'S208'):
    f = next(f for f in D['scenarios'][sc]['factions'] if f['rulerId'] == LB)
    put(sc, 'O0193', dict(city=f['capital'], st='active', fac=f['id'], loy=100))
    put(sc, 'O0544', dict(city=f['capital'], st='active', fac=f['id'], loy=100))
for sc in ('S184', 'S189', 'S190'):
    put(sc, 'O0193', dict(st='future', city='xiapi'))
    put(sc, 'O0544', dict(st='future', city='xiapi'))
for sc in ('S219', 'S221', 'S225', 'S228'):
    put(sc, 'O0193', None)

s = s[:i] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[end:]
open(dst, 'w', encoding='utf8').write(s)
print('ok', len(offs))
