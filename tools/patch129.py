# v1.25: replace ROAD_D with the curves from tools/roads125.py (Nam 20:39: roads bunched up, make them even and clear)
import sys, json
p, rj = sys.argv[1:3]
s = open(p, encoding='utf-8').read()
L = s.split('\n'); n = [i for i, l in enumerate(L) if l.startswith('const ROAD_D = ')]
assert len(n) == 1
L[n[0]] = 'const ROAD_D = ' + json.dumps(json.load(open(rj)), separators=(',', ':')) + ';'
open(p, 'w', encoding='utf-8').write('\n'.join(L))
print('ok')
