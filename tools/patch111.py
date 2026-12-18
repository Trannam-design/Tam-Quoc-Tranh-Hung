# v1.03 on v1.02 (Nam 2026-12-18 04:37): new city positions + warped roads + zigzag territory (from map103.py),
# "Thập bát lộ chư hầu" banner in the same style as the other scenarios, iOS standalone viewport shift fix (+ tiny
# diagnostic line on the title screen), side margins inside the gold frame.
# Usage: python3 -I patch111.py in.html map.json out.html
import sys, json, re
s = open(sys.argv[1], encoding='utf8').read(); M = json.load(open(sys.argv[2], encoding='utf8'))
def rep(a, b, n=1):
    global s
    c = s.count(a); assert c == n, (a[:90], c); s = s.replace(a, b)
J = lambda o: json.dumps(o, separators=(',', ':'), ensure_ascii=False)
for k, (x, y) in M['pos'].items():
    pat = re.compile(r'(\{"key":"' + k + r'","name":\{[^}]*\},"class":"[^"]*","pos":)\[[^\]]*\]')
    s, n = pat.subn(lambda m: m.group(1) + J([x, y]), s); assert n == 1, (k, n)
for name, val in [('GEO', M['geo']), ('ROAD_D', M['road'])]:
    i = s.index('const ' + name + ' = '); j = s.index('\n', i); s = s[:i] + 'const ' + name + ' = ' + J(val) + ';' + s[j:]
rep('''${A.newScen === 'S190' ? `<img src="${UIP2.c_scen}" alt="${esc(S.name.vi)}">` : `<img src="${UIP2.c_scen0}" alt=""><b>${esc(S.name.vi)}</b>`}''',
    '''<img src="${UIP2.c_scen0}" alt=""><b>${esc(S.name.vi)}</b>''')
# iOS 26 home-screen app: the page can sit shifted up by about the status-bar height (top hidden, empty band at the
# bottom). A touch tells the shift (clientY - screenY); move the page down by it and drop the old 34px top pad.
rep('''  fitH(); window.addEventListener('resize', fitH);''', '''  const vshFix = (e) => {
    const t = e.touches && e.touches[0]; if (!t) return;
    const sa = navigator.standalone || matchMedia('(display-mode: standalone)').matches;
    const d = Math.round(t.clientY - t.screenY), vo = Math.round(window.visualViewport?.offsetTop || 0);
    window.__vsh = { d, vo, sy: Math.round(t.screenY), cy: Math.round(t.clientY) };
    const sh = sa && PHONE() && d >= 20 && d <= 120 ? d : 0;
    if (String(sh) !== document.documentElement.style.getPropertyValue('--vsh').replace('px', '')) {
      document.documentElement.style.setProperty('--vsh', sh + 'px'); document.body.classList.toggle('vsh', sh > 0);
    }
    const dg = document.getElementById('vdiag'); if (dg) dg.textContent = vdiag();
  };
  window.vdiag = () => { const cs = getComputedStyle(document.getElementById('saprobe') || document.body), v = window.__vsh || {};
    return `vh ${innerHeight}/${screen.height} · vv ${Math.round(window.visualViewport?.height || 0)}+${Math.round(window.visualViewport?.offsetTop || 0)} · sa ${parseFloat(cs.paddingTop) || 0}/${parseFloat(cs.paddingBottom) || 0} · t ${v.cy ?? '-'}/${v.sy ?? '-'} · d ${v.d ?? '-'}`; };
  document.addEventListener('touchstart', vshFix, { passive: true, capture: true });
  fitH(); window.addEventListener('resize', fitH);''')
rep('''<p class="tver">Phiên bản ${GAME_VER}</p></div>`;''', '''<p class="tver">Phiên bản ${GAME_VER}</p><p id="vdiag" style="position:fixed;left:50px;top:calc(env(safe-area-inset-top) + 10px);margin:0;font:600 9px var(--ui);color:#ead09a;opacity:.7;z-index:5;pointer-events:none">${typeof vdiag === 'function' ? vdiag() : ''}</p></div>`;''')
rep("const GAME_VER = '1.02';", "const GAME_VER = '1.03';")
CSS = r'''
/* ===== v1.03 ===== */
:root { --vsh: 0px; }
body.vsh { --sbx: 0px; }
html, body { top: var(--vsh); }
#gframe { top: var(--vsh); bottom: calc(0px - var(--vsh)); }
@media (max-width: 899px) {
  #mapwrap #sheet.nt { padding-left: 8px; padding-right: 8px; }
  .cc-sb, .cc-sec, .cc-head { padding-left: 4px; padding-right: 4px; }
}
'''
k = s.index('window.__TQ_DATA__'); e = s.rindex('</style>', 0, k)
s = s[:e] + CSS + s[e:]
open(sys.argv[3], 'w', encoding='utf8').write(s); print('ok', len(s))
