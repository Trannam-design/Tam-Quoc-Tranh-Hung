# v1.32 (Nam 23:24): in "duel\New folder (2)" a character with 3 images = icon, portrait, battle.
# The 3rd image ("variation") becomes the battle picture where the officer has none.
# usage: python3 women135.py in.html out.html ver   (sources from Nam's zips extracted to /tmp/art2)
import sys, re, json, os
from PIL import Image
src, dst, ver = sys.argv[1:4]
A = '/tmp/art2/'
NEW = {'O0133': A + 'TamQuoc_ChanMat_DieuThuyen/ChanMat_DieuThuyen/DieuThuyen_variation.jpg',   # Điêu Thiền
       'O1072': A + 'TamQuoc_ChanMat_DieuThuyen/ChanMat_DieuThuyen/ChanMat_variation.jpg',      # Chân Mật
       'O0579': A + 'TamQuoc_ChestLevels/Batch_Kieu/TieuKieu_variation.jpg'}                   # Tiểu Kiều
s = open(src, encoding='utf8').read()
m = re.search(r'const ART_HAS = (\{.*?\});', s); has = json.loads(m.group(1))
r = re.search(r'const ART_REV = (\{.*?\});', s); rev = json.loads(r.group(1))
for k, p in NEW.items():
    out = f'art/b/{k}.webp'
    if os.path.exists(out): print('keep existing', k); continue
    im = Image.open(p).convert('RGB'); w, h = im.size; W = round(h * 2 / 3); x = (w - W) // 2
    im.crop((x, 0, x + W, h)).resize((400, 600), Image.LANCZOS).save(out, quality=82)
    has[k] = ''.join(sorted(set(has.get(k, '') + 'b'), key='pb'.index)); rev[k] = rev.get(k, 1) + 1; print('added', k)
s = s[:m.start(1)] + json.dumps(has) + s[m.end(1):]
r = re.search(r'const ART_REV = (\{.*?\});', s); s = s[:r.start(1)] + json.dumps(rev) + s[r.end(1):]
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
