# v1.25 (Nam 20:44): officer list button on the main map screen (left column, under Tự chơi) -> Tướng page.
# Tile tools/t_tuong.png = Nam's t_tuchoi frame, inside cleared, his v2_gov officer icon + "Tướng".
import sys, base64, io
from PIL import Image
p, tile = sys.argv[1:3]
s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)
b = io.BytesIO(); Image.open(tile).save(b, 'WEBP', quality=90, method=6)
u = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
rep('<button class="mbtn apbtn2" data-a="autoplay" aria-label="Tự chơi"><img id="apico" alt=""><span>Tự chơi</span></button>',
    '<button class="mbtn apbtn2" data-a="autoplay" aria-label="Tự chơi"><img id="apico" alt=""><span>Tự chơi</span></button>\n  <button class="mbtn offbtn" data-a="page" data-v="officers" aria-label="Tướng"><img id="ofico" alt=""><span>Tướng</span></button>')
rep("['apico', 't_tuchoi']].forEach(", "['apico', 't_tuchoi'], ['ofico', 't_tuong']].forEach(")
i = s.index('const UIP2 = {'); j = s.index('};', i) + 2
s = s[:j] + '\nUIP2.t_tuong = "' + u + '";' + s[j:]
rep("  body:not(.wide) #mapwrap .ntfbtn { top: 358px;", "  body:not(.wide) #mapwrap .offbtn { top: 358px; }\n  body:not(.wide) #mapwrap .ntfbtn { top: 428px;")
open(p, 'w', encoding='utf-8').write(s)
print('ok')
