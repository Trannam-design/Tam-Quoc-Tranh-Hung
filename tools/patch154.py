#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nam 2026-12-23: the Kết bái page holds Kết nghĩa, Hậu cung (with weddings and rewards) and Ban hôn; the other ways in are gone.
The one-month reward is called "Cho mượn vợ 1 tháng" (Nam); the rules stay.
usage: patch154.py <index.html in> <out> <version, e.g. v1.54>"""
import re
import sys

src, dst, ver = sys.argv[1:4]
s = open(src, encoding='utf-8').read()


def rep(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f'expected 1, found {s.count(old)}: {old[:110]!r}')
    s = s.replace(old, new)


rep("""    if (k === 'harem') { const tab = t || 'harem'; return ntHead('HÔN NHÂN') + ntTabs([['harem', 'Hậu cung'], ['grant', 'Ban hôn']], tab) + '<div class="nt-body">' + haremPage(tab) + '</div>'; }
    if (k === 'oath') return ntHead('KẾT BÁI') + '<div class="nt-body">' + haremPage('oath') + '</div>';
""", """    if (k === 'oath') { const tab = t || 'oath'; return ntHead('KẾT BÁI') + ntTabs([['oath', 'Kết nghĩa'], ['harem', 'Hậu cung'], ['grant', 'Ban hôn']], tab) + '<div class="nt-body">' + haremPage(tab) + '</div>'; }
""")
rep(" || k === 'harem' || k === 'oath' ||", " || k === 'oath' ||")
rep('<button data-a="page" data-v="harem">Hôn nhân</button></div>', '</div>')
rep(" .flt2:has([data-v=harem]) button:first-child { flex-grow: 1.4; }", "")
# the wide layout has no bottom bar, so only there the menu keeps the entry
s, n = re.subn(r'<button class="tbtn" data-a="page" data-v="harem"><b>Hôn nhân</b><small>[^<]*</small></button>',
               lambda m: """${PHONE() ? '' : '<button class="tbtn" data-a="page" data-v="oath"><b>Kết bái</b><small>Kết nghĩa, hậu cung, ban hôn</small></button>'}""", s)
assert n == 1
s, n = re.subn(r"<li>Mục <b>Hôn nhân</b>[^\n]*?</li>", lambda m: "<li>Nút <b>Kết bái</b>: kết nghĩa với tướng thân tín; quân chủ cưới phu nhân để hậu cung giúp sức, cho tướng mượn vợ 1 tháng; ban hôn cho tướng để tăng trung thành.</li>", s)
assert n == 1
for a, b in [
        ("lend: ['🎁', 'Ban thưởng']", "lend: ['🎁', 'Cho mượn']"),
        ('Ban thưởng: nàng sang phủ tướng một tháng rồi trở về, tướng ấy trung thành', 'Cho mượn vợ 1 tháng: nàng sang phủ tướng một tháng rồi trở về, tướng ấy trung thành'),
        ("ban thưởng ${o.rw} lần", "cho mượn ${o.rw} lần"),
        ('data-a="lend-pick" data-v="${w}">Ban thưởng</button>', 'data-a="lend-pick" data-v="${w}">Cho mượn vợ</button>'),
        ('<span>Ban thưởng 1 tháng</span>', '<span>Cho mượn vợ 1 tháng</span>'),
        ("t = `Ban thưởng ${D.officers[w].n} cho ${D.officers[h].n} một tháng, trung thành", "t = `Cho ${D.officers[h].n} mượn vợ 1 tháng: ${D.officers[w].n}; trung thành"),
]:
    rep(a, b)
s, n = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert n == 1
open(dst, 'w', encoding='utf-8').write(s)
