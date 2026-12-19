"""v1.20 (Nam 2026-12-19 06:58): a battle lasts at most 3 rounds (was 5); fire 0.13 -> 0.15. A big garrison is harder to
break in one month: equal officers, wall 500: 2x troops ~60% (was ~90%), 3x ~96%.
Usage: python3 -I patch_cb6.py <in> <out>
"""
import json, sys
src, dst = sys.argv[1:3]
s = open(src, encoding='utf-8').read()
k = 'window.__TQ_DATA__='; i0 = s.index(k) + len(k)
D, end = json.JSONDecoder().raw_decode(s[i0:])
C = D['balance']['combat']; C['rounds'] = 3; C['fire'] = 0.15
C['_v120'] = 'v1.20 (Nam): tối đa 3 hiệp (trước 5), hoả lực 0,15: thành đông quân khó phá hơn trong một tháng'
D['balance']['version'] = 'v1.20'
s = s[:i0] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[i0 + end:]
assert s.count("GAME_VER = '1.19'") == 1; s = s.replace("GAME_VER = '1.19'", "GAME_VER = '1.20'")
open(dst, 'w', encoding='utf-8').write(s)
