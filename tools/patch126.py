# v1.21: neighbour strips cut from art (tools/fixseam.py); changed files get ART_REV bumps
import sys, re, json, subprocess
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
ch = subprocess.run(['git', 'diff', '--name-only', 'HEAD', '--', 'art'], capture_output=True, text=True, check=True).stdout.split()
ids = sorted({re.sub(r'^art/[pb]/|\.webp$', '', x) for x in ch})
m = re.search(r'const ART_REV = (\{[^}]*\});', s); rev = json.loads(m.group(1))
for i in ids: rev[i] = rev.get(i, 1) + 1
s = s.replace(m.group(0), 'const ART_REV = ' + json.dumps(rev) + ';', 1)
assert s.count("const GAME_VER = '1.20'") == 1; s = s.replace("const GAME_VER = '1.20'", "const GAME_VER = '1.21'")
open(p, 'w', encoding='utf-8').write(s); print(len(ids), 'officers bumped')
