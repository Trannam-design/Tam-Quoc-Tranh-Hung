# v1.05 on v1.04 (Nam 2026-12-18 18:32): iOS 26 home-screen app keeps an unpaintable band at the bottom and blurs
# the top while the status bar is black-translucent. Switch to an opaque status bar ("black"): the web view then
# starts below the status bar and reaches the screen bottom (known fix, needs the icon re-added). The v1.04 short
# web-view handling (html.ios26, sbx) now applies only while the top safe area is still > 20 (old translucent
# install). Map buttons, bottom bar, top bar and the campaign screen keep a margin from the gold frame.
# Usage: python3 -I patch113.py in.html out.html
import sys
s = open(sys.argv[1], encoding='utf8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)
rep('<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
    '<meta name="apple-mobile-web-app-status-bar-style" content="black">', 2)
rep('''    document.documentElement.classList.toggle('ios26', short);\n''', '')
rep('''    document.body.classList.toggle('sbx', !!(sa && PHONE()));''',
    '''    const stp = parseFloat(getComputedStyle(pr).paddingTop) || 0, tr = !!(sa && PHONE() && stp > 20);
    document.body.classList.toggle('sbx', tr);
    document.documentElement.classList.toggle('ios26', short && tr);
    document.documentElement.classList.toggle('opq', !!(sa && PHONE() && !tr));''')
rep('''(sv || short ? 0 : parseFloat(cs.paddingBottom) || 0) - (sa && PHONE() ? 34 : 0)''',
    '''(sv || (short && tr) ? 0 : parseFloat(cs.paddingBottom) || 0) - (tr ? 34 : 0)''')
rep("const GAME_VER = '1.04';", "const GAME_VER = '1.05';")
end = s.index('</style>\n</head>')
s = s[:end] + r'''
/* ===== v1.05 ===== */
@media (max-width: 899px) {
  body:not(.wide) #mapwrap .dgbtn, body:not(.wide) #mapwrap .lybtn, body:not(.wide) #mapwrap .mbtn { left: 13px; }
  body:not(.wide) #mapwrap .zoom { right: 13px; }
  body:not(.wide) #bottom { padding-left: 14px !important; padding-right: 14px !important; }
  body:not(.wide) #top { padding-left: 8px !important; padding-right: 8px !important; }
  #modal.cc2 .box { padding-left: 10px !important; padding-right: 10px !important; }
  html.opq #gframe .gl { border-top-left-radius: 14px; border-top-right-radius: 14px; }
}
''' + s[end:]
open(sys.argv[2], 'w', encoding='utf8').write(s)
print('ok')
