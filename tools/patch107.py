# v0.98 = ChatGPT v0.97 UI package + Claude fixes. Usage: python3 -I patch107.py in.html out.html
import sys
s = open(sys.argv[1], encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
# 1) Title: older phone rules make .tlogo/.tmenu/.tver position:absolute (left:50% + translate). v0.97 set transform:none
#    so the logo slid half off-screen and the version text sat on the menu. Put the three back in normal flow.
rep("#title .tver { margin:8px auto 0; }",
    "#title .tver { margin:8px auto 0; }\n"
    "#title .tlogo,#title .tmenu,#title .tver { position:relative !important; left:auto !important; right:auto !important; top:auto !important; bottom:auto !important; }\n"
    "#title .tlogo { width:min(100%,650px); transform:none !important; }\n"
    "#title .tin { display:flex !important; flex-direction:column; align-items:center; }\n#title .tlogo { margin-bottom:12px !important; }\n"
    "#title .tmenu { width:min(100%,440px); margin:auto auto 0 !important; }\n"
    "#title .tlogo .t3 { white-space:nowrap; letter-spacing:.07em; font-size:clamp(8.5px,2.45vw,12px); }\n"
    "#title .tver { text-align:center; }")
# 2) Keep section ribbons the same size on every Nội thành tab (v0.96 shrank only some of them).
rep("  .nt-rib { font-size: 14px; }\n", "")
rep("const GAME_VER = '0.97';", "const GAME_VER = '0.98';")
open(sys.argv[2], 'w', encoding='utf8').write(s)
