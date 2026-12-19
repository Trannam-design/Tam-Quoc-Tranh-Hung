# v1.16: Nam's women officer art (duel\New folder (2)); newer pictures REPLACE older ones for these officers
import sys, base64, json, re
p, art = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
done = json.load(open(art + '/done.json'))
for oid, ks in done.items():
    if 'i' in ks: s = re.sub(r'"%s":"data:image/webp;base64,[^"]*",?' % oid, '', s, count=1) if f'"{oid}":"data:image' in s[s.index('const ART_IC = {'):s.index('const ART_HAS')] else s
m = re.search(r'const ART_HAS = (\{[^}]*\});', s); has = json.loads(m.group(1))
icstart = s.index('const ART_IC = {') + len('const ART_IC = {')
ic = ''
for oid, ks in sorted(done.items()):
    if 'i' in ks: ic += f'"{oid}":"data:image/webp;base64,{base64.b64encode(open(f"{art}/ic/{oid}.webp", "rb").read()).decode()}",'
    pb = ''.join(sorted(set(has.get(oid, '')) | (set(ks) & set('pb'))))
    if pb: has[oid] = pb
s = s[:icstart] + ic + s[icstart:]
s = s.replace(m.group(0), 'const ART_HAS = ' + json.dumps(has, ensure_ascii=False) + ';', 1)
assert s.count("const GAME_VER = '1.15'") == 1; s = s.replace("const GAME_VER = '1.15'", "const GAME_VER = '1.16'")
open(p, 'w', encoding='utf-8').write(s)
print(len(done), 'officers;', ic.count('data:image'), 'icons')
# replaced picture files keep their names, so phones that cached the old ones get a ?v= query
s = open(p, encoding='utf-8').read()
REV = {"O0231": 2, "O0323": 2, "O0692": 2}
a = "const artUrl = (id, k) => (ART_HAS[id] || '').includes(k) && !(k === 'b' && CUR_D && CUR_D.officers[id] && CUR_D.officers[id].s[1] < 50) ? `${ART_BASE}${k}/${id}.webp` : null;"
assert s.count(a) == 1
s = s.replace(a, "const ART_REV = " + json.dumps(REV) + "; // v1.16: bump when a picture file is replaced\n" + a.replace("${id}.webp` : null;", "${id}.webp${ART_REV[id] ? '?v=' + ART_REV[id] : ''}` : null;"))
b = "urls.push(new URL(`${ART_BASE}${k}/${id}.webp`, location.href).href)"
assert s.count(b) == 1
s = s.replace(b, "urls.push(new URL(`${ART_BASE}${k}/${id}.webp${ART_REV[id] ? '?v=' + ART_REV[id] : ''}`, location.href).href)")
open(p, 'w', encoding='utf-8').write(s)
