# v1.04 on v1.03 (Nam 2026-12-18 16:49): iPhone home-screen app on iOS 26 gets a web view only innerHeight tall
# (873 of 932 on Nam's phone); the bottom ~59pt is a system bar the page cannot draw in. Size the app to innerHeight
# (no more screen.height), drop the bottom safe-area padding there (html.ios26 --sab 0), move the title version
# label off the menu, remove the diagnostic line.
# Usage: python3 -I patch112.py in.html out.html
import sys
s = open(sys.argv[1], encoding='utf8').read()
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)
rep('''    if (sa && PHONE()) { const sh = window.innerWidth < window.innerHeight ? Math.max(screen.width, screen.height) : Math.min(screen.width, screen.height); if (sh > h && sh - h < 140) h = sh; }''',
    '''    const sh = window.innerWidth < window.innerHeight ? Math.max(screen.width, screen.height) : Math.min(screen.width, screen.height);
    const short = !!(sa && PHONE() && sh - window.innerHeight >= 20 && sh - window.innerHeight < 140);
    document.documentElement.classList.toggle('ios26', short);''')
rep('''use = h - (parseFloat(cs.paddingTop) || 0) - (sv ? 0 : parseFloat(cs.paddingBottom) || 0)''',
    '''use = h - (parseFloat(cs.paddingTop) || 0) - (sv || short ? 0 : parseFloat(cs.paddingBottom) || 0)''')
rep('''<p id="vdiag" style="position:fixed;left:50px;top:calc(env(safe-area-inset-top) + 10px);margin:0;font:600 9px var(--ui);color:#ead09a;opacity:.7;z-index:5;pointer-events:none">${typeof vdiag === 'function' ? vdiag() : ''}</p>''', '')
rep("const GAME_VER = '1.03';", "const GAME_VER = '1.04';")
# CSS: every bottom safe-area use goes through --sab (0 in the short iOS 26 web view)
end = s.index('</style>\n</head>')
css, rest = s[:end], s[end:]
n = css.count('env(safe-area-inset-bottom)'); assert n > 20, n
css = css.replace('env(safe-area-inset-bottom)', 'var(--sab, env(safe-area-inset-bottom))')
css += r'''
/* ===== v1.04 ===== */
html.ios26 { --sab: 0px; }
@media (max-width: 899px) {
  #title .tver { left: max(18px, env(safe-area-inset-left)); right: auto; bottom: calc(var(--sab, env(safe-area-inset-bottom)) + 16px) !important; text-align: left; margin: 0; display: block !important; }
}
'''
s = css + rest
open(sys.argv[2], 'w', encoding='utf8').write(s)
print('ok', n)
