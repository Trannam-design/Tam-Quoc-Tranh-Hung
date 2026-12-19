# map Nam's art pack files -> (officer id, kind); writes map.json
import os, re, json, sys, unicodedata, collections
root, html, out = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(html, encoding='utf-8').read()
offs = {m.group(1): m.group(2) for m in re.finditer(r'\{"id":"(O\d{4})","n":"([^"]+)"', s)}
def norm(t):
    t = unicodedata.normalize('NFD', t.replace('đ', 'd').replace('Đ', 'D'))
    return re.sub(r'[^a-z]', '', ''.join(c for c in t if unicodedata.category(c) != 'Mn').lower())
byname = collections.defaultdict(list)
for i, n in offs.items(): byname[norm(n)].append(i)
def kind(fn):
    f = unicodedata.normalize('NFD', unicodedata.normalize('NFC', fn).replace('đ', 'd').replace('Đ', 'D')); f = ''.join(c for c in f if unicodedata.category(c) != 'Mn').lower()
    if 'variation' in f or 'ethereal' in f or 'seductive' in f or 'lower' in f or 'higher' in f or 'moderate' in f: return None
    if 'battle' in f or 'chien_dau' in f or 'chiendau' in f: return 'b'
    if 'portrait' in f or 'chân_dung' in unicodedata.normalize('NFC', fn).lower() or 'chan_dung' in f: return 'p'
    if 'icon' in f: return 'i'
    return None
res, skip = [], []
for dp, _, fs in os.walk(root):
    for fn in fs:
        if not re.search(r'\.(png|jpe?g|webp)$', fn, re.I) or re.search('preview|contact', fn, re.I): continue
        k = kind(fn); path = os.path.join(dp, fn)
        m = re.search(r'(?<![\dO])(O\d{4})(?!\d)', fn)
        if m: oid = m.group(1)
        else:
            base = re.sub(r'_(battle|icon|portrait)\..*$', '', fn, flags=re.I)
            c = byname.get(norm(base), [])
            oid = c[0] if len(c) == 1 else None
            if len(c) > 1: skip.append((path, 'ambiguous ' + ','.join(c))); continue
        if not k: skip.append((path, 'kind')); continue
        if not oid or oid not in offs: skip.append((path, 'id ' + str(oid))); continue
        # name sanity when the file name carries one
        nm = re.sub(r'^\d+_', '', fn); nm = re.sub(r'^O\d{4}_?', '', nm); nm = re.sub(r'_?(battle|icon|portrait|anh_chien_dau|chân_dung|chan_dung)\..*$', '', unicodedata.normalize('NFC', nm), flags=re.I)
        warn = '' if not norm(nm) or norm(nm) == norm(offs[oid]) else f'name {nm}≠{offs[oid]}'
        res.append(dict(path=path, id=oid, k=k, warn=warn, mt=os.path.getmtime(path)))
json.dump(dict(items=res, skip=skip), open(out, 'w'), ensure_ascii=False, indent=0)
print(len(res), 'items', len({r['id'] for r in res}), 'officers;', len(skip), 'skipped')
for p, why in skip: print('SKIP', why, p.replace(root, ''))
for r in res:
    if r['warn']: print('WARN', r['id'], r['warn'], r['path'].replace(root, ''))
