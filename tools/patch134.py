# v1.31: officer card shows the battle picture whenever one exists (women/scholars with Võ < 50 included);
# ART_REV bumped for the art files changed by seam134.py / mirror134.py (ids from `git status art`)
import sys, re, json, subprocess
src, dst, ver = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf8').read()
old = "const p = artUrl(id, 'p'), b = (ART_HAS[id] || '').includes('b') && d.s[1] >= 50 ?"
assert s.count(old) == 1; s = s.replace(old, "const p = artUrl(id, 'p'), b = (ART_HAS[id] || '').includes('b') ?")
ids = sorted({l.split('/')[-1][:5] for l in subprocess.run(['git', 'status', '--short', 'art'], capture_output=True, text=True).stdout.split('\n') if l.strip()})
m = re.search(r'const ART_REV = (\{.*?\});', s); rev = json.loads(m.group(1))
for k in ids: rev[k] = rev.get(k, 1) + 1
s = s[:m.start(1)] + json.dumps(rev) + s[m.end(1):]
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s); print('rev bumped', len(ids))
