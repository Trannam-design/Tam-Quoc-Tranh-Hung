"""v2.00: put the roads of roads125.py and the borders of map108.py (run on the 43-city page) into the page.
usage: map200.py in.html roads.json map.json out.html"""
import json, re, sys
s = open(sys.argv[1], encoding='utf-8').read(); road = json.load(open(sys.argv[2])); geo = json.load(open(sys.argv[3]))['geo']
L = s.split('\n')
for n, l in enumerate(L):
    if l.startswith('const ROAD_D = '): L[n] = 'const ROAD_D = ' + json.dumps(road, separators=(',', ':')) + ';'
    if l.startswith('const GEO = '): L[n] = 'const GEO = ' + json.dumps(geo, separators=(',', ':')) + ';'
open(sys.argv[4], 'w', encoding='utf-8').write('\n'.join(L))
