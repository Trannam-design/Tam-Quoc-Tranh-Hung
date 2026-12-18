# v1.08 map: GEO/ROAD_D from map108.py; unowned provinces get a soft neutral tint so the land looks fully painted;
# fills get a same-colour stroke to close any hairline seams.
# Usage: python3 -I patch116.py in.html map.json out.html
import sys, json
s = open(sys.argv[1], encoding='utf8').read(); M = json.load(open(sys.argv[2], encoding='utf8'))
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)
J = lambda o: json.dumps(o, separators=(',', ':'), ensure_ascii=False)
for name, val in [('GEO', M['geo']), ('ROAD_D', M['road'])]:
    i = s.index('\nconst ' + name + ' = ') + 1; j = s.index('\n', i); s = s[:i] + 'const ' + name + ' = ' + J(val) + ';' + s[j:]
rep("if (o && tint[o]) h += `<path d=\"${d}\" fill=\"${tint[o]}\" stroke=\"${tint[o]}\"/>`; }",
    "if (o && tint[o]) h += `<path d=\"${d}\" fill=\"${tint[o]}\" style=\"stroke:${tint[o]}\"/>`; else h += `<path class=\"nf\" d=\"${d}\" fill=\"#b8a888\" style=\"stroke:#b8a888\"/>`; }")
end = s.index('</style>\n</head>')
s = s[:end] + r'''
/* v1.08 map */
svg .terrv path { stroke-width: 2.6 !important; stroke-linejoin: round; }
svg .terrv path.nf { fill-opacity: .55; stroke-opacity: .55; }
svg .tbord .frt { display: none; }
''' + s[end:]
open(sys.argv[3], 'w', encoding='utf8').write(s)
print('ok')
