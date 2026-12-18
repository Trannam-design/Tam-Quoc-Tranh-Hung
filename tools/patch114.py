# v1.07 on v1.06 (Nam 2026-12-18 20:53): drop the gold phone frame (#gframe) - it makes the game feel cramped;
# margins that were added to clear it go back to a light inset.
# Usage: python3 -I patch114.py in.html out.html
import sys
s = open(sys.argv[1], encoding='utf8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)
rep("const GAME_VER = '1.06';", "const GAME_VER = '1.07';")
end = s.index('</style>\n</head>')
s = s[:end] + r'''
/* ===== v1.07: no gold frame ===== */
#gframe { display: none !important; }
@media (max-width: 899px) {
  body:not(.wide) #mapwrap .dgbtn, body:not(.wide) #mapwrap .lybtn, body:not(.wide) #mapwrap .mbtn { left: 8px; }
  body:not(.wide) #mapwrap .zoom { right: 8px; }
  body:not(.wide) #bottom { padding-left: 10px !important; padding-right: 10px !important; }
  body:not(.wide) #top { padding-left: 6px !important; padding-right: 6px !important; }
  #modal.cc2 .box { padding-left: 6px !important; padding-right: 6px !important; }
  #mapwrap #sheet.nt { padding-left: 4px; padding-right: 4px; }
}
''' + s[end:]
open(sys.argv[2], 'w', encoding='utf8').write(s)
print('ok')
