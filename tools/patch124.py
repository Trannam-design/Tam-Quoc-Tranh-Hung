# v1.18 (Nam 06:45): women officers who already had art go back to the old pictures; new ones only where none existed
import sys, re, json, subprocess
p, old_rev = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
old = subprocess.run(['git', 'show', f'{old_rev}:index.html'], capture_output=True, text=True, check=True).stdout
ICS = ['O0231', 'O0323', 'O0579', 'O0692', 'O1072']
def ic_of(t, oid):
    a = t[t.index('const ART_IC = {'):t.index('const ART_HAS')]
    m = re.search(r'"%s":"data:image/webp;base64,[^"]*"' % oid, a); return m.group(0) if m else None
for oid in ICS:
    o, n = ic_of(old, oid), ic_of(s, oid)
    assert o and n; s = s.replace(n, o, 1)
for oid, ks in {'O0231': 'pb', 'O0323': 'p', 'O0692': 'pb'}.items():
    for k in ks: subprocess.run(['git', 'checkout', old_rev, '--', f'art/{k}/{oid}.webp'], check=True)
a = 'const ART_REV = {"O0231": 2, "O0323": 2, "O0692": 2};'
assert s.count(a) == 1; s = s.replace(a, 'const ART_REV = {"O0231": 3, "O0323": 3, "O0692": 3};')
assert s.count("const GAME_VER = '1.17'") == 1; s = s.replace("const GAME_VER = '1.17'", "const GAME_VER = '1.18'")
open(p, 'w', encoding='utf-8').write(s)
