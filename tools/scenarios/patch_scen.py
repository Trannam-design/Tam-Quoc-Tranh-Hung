"""Add the historical scenarios and a scenario picker to the single-file game.

Usage: python3 -I patch_scen.py <index.html in> <scen dir> <index.html out> [GAME_VER]
"""
import json, sys, re

src, sdir, dst = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
import os
IDS = os.environ.get('SCEN_IDS', 'S184,S200,S208,S219,S221,S225,S228').split(',')
IDRX = '(?:' + '|'.join(IDS) + ')'
SC = {i: json.load(open(f'{sdir}/{i}.json', encoding='utf-8')) for i in IDS}

# 1. scenario data next to S190 (both copies of the data blob, if any); earlier copies are removed first
dec = json.JSONDecoder()
for sid in IDS:
    while True:
        i = s.find(',"%s":{"version"' % sid)
        if i < 0: break
        _, end = dec.raw_decode(s[i + len(',"%s":' % sid):])
        s = s[:i] + s[i + len(',"%s":' % sid) + end:]
add = ''.join(',' + json.dumps(i) + ':' + json.dumps(SC[i], ensure_ascii=False, separators=(',', ':')) for i in IDS)
n = 0
pos = 0
while True:
    i = s.find('"scenarios":{"S190":', pos)
    if i < 0: break
    j = s.find('{', i + 12) + 1  # inside the scenarios object
    k = s.find('"S190":', j - 1) + len('"S190":')
    _, end = dec.raw_decode(s[k:])
    s = s[:k + end] + add + s[k + end:]
    pos = k + end + len(add); n += 1
assert n >= 1, 'scenarios block not found'

# 1b. death years fixed to history in the officer data
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scen_defs import DEATH_FIX
for name, d in DEATH_FIX.items():
    s, nv = re.subn(r'(\{"id":"O\d{4}","n":"%s","zh":"[^"]*","f":\d,"b":\d+,"d":)\d+' % name, lambda m: m.group(1) + str(d), s)
    assert nv >= 1, name

# 1c. S190 gets a stronger name too
s, nv = re.subn(r'("scenarioId":"S190","name":\{"vi":")Quần hùng thảo Đổng', r'\1Thập bát lộ chư hầu', s); assert nv == 1 or 'Thập bát lộ chư hầu' in s

# 2. tech sets for the new factions
SET = {'tao': 'tao', 'nguy': 'tao', 'luu': 'luu', 'thuc': 'luu', 'ton': 'ton', 'ngo': 'ton', 'vien': 'vien',
       'bieu': 'bieu', 'chuong': 'yen', 'lo': 'lo', 'ma': 'ma', 'han': 'toai', 'cong': 'do',
       'tien': 'kn', 'huyen': 'kn', 'toan': 'kn', 'do': 'kn', 'man': 'chung',
       'trieu': 'chung', 'hc': 'chung', 'hatien': 'chung', 'dong': 'dong', 'ngu': 'ngu', 'khiem': 'khiem', 'yen': 'yen', 'kien': 'ton', 'dinh': 'qd', 'dong': 'dong', 'toai': 'toai', 'mao': 'gd'}
fs = {f['id']: SET[f['id'].split('_', 1)[1]] for i in IDS for f in SC[i]['factions']}
s = re.sub(r'"' + IDRX + r'_[a-z]+":"[a-z_]+",', '', s)
m = re.search(r'"factionSet":\{', s)
assert m
s = s[:m.end()] + ','.join(f'"{k}":"{v}"' for k, v in fs.items()) + ',' + s[m.end():]

# 3. colours: greedy Lab-distance colouring per scenario (same method as game/v0.70/tools/col.py);
# the big houses keep their colour in every scenario
import math
line = [l for l in s.split('\n') if l.startswith('const GEO = ')][0]
G = json.loads(line[len('const GEO = '):].rstrip().rstrip(';'))
k = 'window.__TQ_DATA__='; i = s.index(k) + len(k)
D0, _ = dec.raw_decode(s[i:])
P = {'red':'#c62f28','blue':'#2a5fd0','green':'#2f9440','gold':'#e0b02a','purple':'#7438b0','teal':'#14a0a0','orange':'#ea7a1e',
     'magenta':'#c8378c','olive':'#8f9c1c','lime':'#86d040','sky':'#5cb8ee','lavender':'#a88ae0','salmon':'#f09a80',
     'khaki':'#c9b46a','aqua':'#48dcc8','rose':'#f070a8','violet':'#c060e0','cobalt':'#3aa0e0','silver':'#a8b0b8','peach':'#f6c27a'}
def lab(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    r, g, b = f(r), f(g), f(b)
    X = (r * .4124 + g * .3576 + b * .1805) / .95047; Y = r * .2126 + g * .7152 + b * .0722; Z = (r * .0193 + g * .1192 + b * .9505) / 1.08883
    t = lambda v: v ** (1 / 3) if v > .008856 else 7.787 * v + 16 / 116
    return (116 * t(Y) - 16, 500 * (t(X) - t(Y)), 200 * (t(Y) - t(Z)))
dist = lambda a, b: math.dist(lab(P[a]), lab(P[b]))
FIX = {'tao': 'blue', 'nguy': 'blue', 'luu': 'green', 'thuc': 'green', 'ton': 'red', 'ngo': 'red', 'vien': 'gold', 'kien': 'red', 'hc': 'gold', 'trieu': 'blue', 'hatien': 'blue'}
fc = {}
for sid in IDS:
    S = SC[sid]
    own = {c: f['id'] for f in S['factions'] for c in f['cities']}
    names = [f['id'] for f in S['factions']]
    adj = {f: set() for f in names}
    for a, b, *_ in list(G['e']) + [tuple(r) for r in D0['cities']['roads']]:
        fa, fb = own.get(a), own.get(b)
        if fa and fb and fa != fb: adj[fa].add(fb); adj[fb].add(fa)
    adj2 = {f: set().union(*[adj[g] for g in adj[f]]) - adj[f] - {f} if adj[f] else set() for f in names}
    asg = {f: FIX[f.split('_', 1)[1]] for f in names if f.split('_', 1)[1] in FIX}
    for f in sorted([f for f in names if f not in asg], key=lambda f: -len(adj[f])):
        best = None
        for c in P:
            if c in asg.values(): continue
            m1 = min([dist(c, asg[g]) for g in adj[f] if g in asg] or [200])
            m2 = min([dist(c, asg[g]) for g in adj2[f] if g in asg] or [200])
            sc = min(m1, m2 * 1.6)
            if best is None or sc > best[0]: best = (sc, c)
        asg[f] = best[1]
    for f in names: fc[f] = P[asg[f]]
    print(sid, {f: asg[f] for f in names})
s = re.sub(r'"' + IDRX + r'_[a-z]+": "#[0-9a-f]+", ', '', s)
m = re.search(r'const FAC_COL = \{', s)
assert m
s = s[:m.end()] + ', '.join(f'"{k}": "{v}"' for k, v in fc.items()) + ', ' + s[m.end():]

# 3b. engine: starting relations from the scenario, and a short player protection against sworn enemies
old = "  // starting gold and food (UR-13) come from the scenario\n"
ENGINE_DONE = 'function protTurns(' in s
assert old in s
if not ENGINE_DONE: s = s.replace(old, """  // v0.71 (Nam): historical starting relations; sworn enemies (foe) can attack each other at once
  for (const x of S.relations || []) {
    if (!st.factions[x.a] || !st.factions[x.b]) continue;
    const r = rel(st, x.a, x.b);
    r.att = x.att || 0;
    if (x.ally) { r.ally = st.turn + x.ally; r.truce = r.ally; }
    if (x.truce) r.truce = Math.max(r.truce, st.turn + x.truce);
    if (x.foe) r.foe = 1;
  }
""" + old)
old = "st.turn <= (S.protectTurns || 0)"
assert ENGINE_DONE or s.count(old) == 2, s.count(old)
s = s.replace(old, "st.turn <= protTurns(st, fid, S)")
old = "function atPeace(st, a, b) {"
assert s.count(old) == 1
if not ENGINE_DONE: s = s.replace(old, """// v0.71 (Nam): the player's early protection lasts only 2 turns against a sworn enemy of the scenario
function protTurns(st, fid, S) {
  const r = st.dip?.[relKey(fid, st.player)], n = S.protectTurns || 0;
  return r && r.foe ? Math.min(2, n) : n;
}
""" + old)

if 'campaign-scens' not in s:
    # 4. scenario picker on the new-game page
    old = "function showNewGame() {\n  const D = A.D, S = D.scenarios.S190;"
    assert old in s
    s = s.replace(old, """function showNewGame() {
      const D = A.D, SCN = Object.values(D.scenarios).sort((a, b) => a.start.year - b.start.year || a.start.month - b.start.month);
      if (!D.scenarios[A.newScen]) A.newScen = 'S190';
      const S = D.scenarios[A.newScen];""")
    old = """<div class="campaign-kicker">THIÊN HẠ · NĂM 190</div>"""
    assert old in s
    s = s.replace(old, """<div class="campaign-kicker">THIÊN HẠ · NĂM ${S.start.year}</div>""")
    old = """<p>Loạn thế cuối nhà Hán. Chọn độ khó và thế lực để bắt đầu hành trình thống nhất thiên hạ.</p>"""
    assert old in s
    s = s.replace(old, """<p class="campaign-desc" onclick="this.classList.toggle('full')">${esc(S.desc || 'Loạn thế cuối nhà Hán. Chọn độ khó và thế lực để bắt đầu hành trình thống nhất thiên hạ.')}</p>""")
    old = """  <section class="campaign-section"><div class="campaign-label"><span>01</span><b>Độ khó</b>"""
    assert old in s
    s = s.replace(old, """  <section class="campaign-section"><div class="campaign-label"><span>01</span><b>Màn chơi</b><small>Mốc lịch sử khởi đầu</small></div>
        <div class="campaign-scens">${SCN.map(x => `<button class="campaign-scen${x.scenarioId === A.newScen ? ' on' : ''}" data-a="scen" data-v="${x.scenarioId}"><i>${x.start.year}</i><b>${esc(x.name.vi)}</b></button>`).join('')}</div>
      </section>
      <section class="campaign-section"><div class="campaign-label"><span>02</span><b>Độ khó</b>""")
    old = """<div class="campaign-label"><span>02</span><b>Chọn thế lực</b>"""
    assert old in s
    s = s.replace(old, """<div class="campaign-label"><span>03</span><b>Chọn thế lực</b>""")
    old = "  modal(h);\n  $('#modal').classList.add('campaign-mode');\n}\nfunction showMenu()"
    assert old in s
    s = s.replace(old, "  modal(h);\n  $('#modal').classList.add('campaign-mode');\n  const on = $('#modal .campaign-scen.on'); if (on) on.parentNode.scrollLeft = on.offsetLeft - 40;\n}\nfunction showMenu()")
    old = "    case 'diff': A.newDiff = v; showNewGame(); break;"
    assert old in s
    s = s.replace(old, old + "\n    case 'scen': A.newScen = v; showNewGame(); break;")
    old = "case 'new': startGame(newGame(D, 'S190', v,"
    assert old in s
    s = s.replace(old, "case 'new': startGame(newGame(D, D.scenarios[A.newScen] ? A.newScen : 'S190', v,")
    # css for the scenario row (same lacquer/gold buttons as the difficulty row)
    css = """
    #modal .campaign-scens{display:flex;gap:6px;overflow-x:auto;padding:2px 1px 6px;-webkit-overflow-scrolling:touch}
    #modal .campaign-scen{flex:0 0 auto;min-width:92px;max-width:120px;display:flex;flex-direction:column;align-items:flex-start;gap:1px;padding:6px 8px;border:1px solid #b08a4a;border-radius:6px;background:#f3e6c8;color:#4a2a14;font:inherit;text-align:left}
    #modal .campaign-scen i{font-style:normal;font-size:11px;color:#8a5a2b}
    #modal .campaign-scen b{font-size:12.5px;line-height:1.2}
    #modal .campaign-scen.on{background:linear-gradient(#9b1d16,#6e130f);color:#fbe9b8;border-color:#e3c06a}
    #modal .campaign-scen.on i{color:#f3d58a}
    #modal .campaign-desc{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
    #modal .campaign-desc.full{display:block}
    """
    i = s.find('</style>')
    s = s[:i] + css + s[i:]

if len(sys.argv) > 4:
    s, nv = re.subn(r"GAME_VER = '[^']*'", f"GAME_VER = '{sys.argv[4]}'", s); assert nv == 1
open(dst, 'w', encoding='utf-8').write(s)
print('ok, data blocks:', n, 'factions:', len(fs))
