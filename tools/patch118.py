# v1.10: Nam's Goi01 art (Văn Ương, Hoa Hùng, Ngột Đột Cốt, Vương Song, Trương Bao) -> ART_IC + ART_HAS
import sys, base64, glob, os
p, icdir = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:60], c); s = s.replace(a, b)
ids = sorted(os.path.basename(f)[:-5] for f in glob.glob(icdir + '/*.webp'))
ic = ''.join(f'"{i}":"data:image/webp;base64,{base64.b64encode(open(f"{icdir}/{i}.webp","rb").read()).decode()}",' for i in ids)
for i in ids: assert f'"{i}":"data:image' not in s and f'"{i}": "p' not in s, i
rep('const ART_IC = {', 'const ART_IC = {' + ic)
rep('const ART_HAS = {', 'const ART_HAS = {' + ''.join(f'"{i}": "pb", ' for i in ids))
rep("const GAME_VER = '1.09'", "const GAME_VER = '1.10'")
open(p, 'w', encoding='utf-8').write(s)
print(ids)
