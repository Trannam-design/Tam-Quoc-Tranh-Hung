# v1.17: Nam's art packs Goi21-40 (TongHop); same merge as v1.15 -> ART_IC (new icons) + ART_HAS (portrait/battle letters merged)
import sys, base64, json, os, re
p, art = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
done = json.load(open(art + '/done.json'))
m = re.search(r'const ART_HAS = (\{[^}]*\});', s); has = json.loads(m.group(1))
icstart = s.index('const ART_IC = {') + len('const ART_IC = {')
haveIc = set(re.findall(r'"(O\d{4})":"data:image', s[icstart:s.index('const ART_HAS')]))
ic = ''
for oid, ks in sorted(done.items()):
    if 'i' in ks and oid not in haveIc:
        ic += f'"{oid}":"data:image/webp;base64,{base64.b64encode(open(f"{art}/ic/{oid}.webp", "rb").read()).decode()}",'
    pb = ''.join(sorted(set(has.get(oid, '')) | (set(ks) & set('pb'))))
    if pb: has[oid] = pb
s = s[:icstart] + ic + s[icstart:]
s = s.replace(m.group(0), 'const ART_HAS = ' + json.dumps(has, ensure_ascii=False) + ';', 1)
c = s.count("const GAME_VER = '1.16'"); assert c == 1; s = s.replace("const GAME_VER = '1.16'", "const GAME_VER = '1.17'")
open(p, 'w', encoding='utf-8').write(s)
print(len(done), 'officers;', ic.count('data:image'), 'icons; ART_HAS', len(has))
