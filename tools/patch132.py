# v1.28 (UI/art thread): roster rows open an officer card (portrait, battle art, items, skill);
# stat changes asked by Nam 2026-12-19 22:41; 125 ART_IC icons fixed (stripes, off-centre faces).
# usage: python3 patch132.py in.html out.html ver  (icons from /tmp/a7/final/*.webp, see icons132 tools)
import sys, re, json, os, base64
src, dst, ver = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf8').read()
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (old[:80], n)
    s = s.replace(old, new)
# ---- stats  s = [CMD, STR, INT, GOV, CHA]
CH = {'O0194': (1, 90), 'O0232': (1, 97), 'O0997': (1, 97), 'O1033': (1, 84),
      'O0563': (2, 97), 'O0653': (2, 97), 'O0243': (2, 97), 'O0481': (2, 90), 'O1117': (0, 98)}
for oid, (i, v) in CH.items():
    m = re.search(r'"id":"%s"[^{}]*?"s":\[([0-9,]+)\]' % oid, s)
    assert m, oid
    a = m.group(1).split(','); old = list(a); a[i] = str(v)
    s = s[:m.start(1)] + ','.join(a) + s[m.end(1):]
    print(oid, old, '->', a)
# ---- icons
d = '/tmp/a7/final'
m = re.search(r'const ART_IC = (\{.*?\});', s); ic = json.loads(m.group(1)); n = 0
for f in sorted(os.listdir(d)):
    k = f[:-5]
    if k in ic: ic[k] = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(d, f), 'rb').read()).decode(); n += 1
s = s[:m.start(1)] + json.dumps(ic, separators=(',', ':')) + s[m.end(1):]
print('icons', n)
# ---- roster row -> card
rep('''h += `<div class="rrow" data-n="${esc(fold(d.n))}">''', '''h += `<div class="rrow" data-a="ros-off" data-v="${id}" data-n="${esc(fold(d.n))}">''')
rep('''.roster .rrow')) r.hidden = !!f && !r.dataset.n.includes(f); };
  if (q) { q.addEventListener('input', filt); filt(); }
}''', '''.roster .rrow')) r.hidden = !!f && !r.dataset.n.includes(f); };
  if (q) { q.addEventListener('input', filt); filt(); }
  if (g.y) { const r = document.querySelector('.roster'); if (r) r.scrollTop = g.y; g.y = 0; }
}
// v1.28 (Nam): tap an officer in Danh sách tướng = portrait, battle picture, items and skill
function rosOff(id) {
  const D = A.D, d = D.officers[id], st = A.st, sk = skillOf(D.balance, D, id);
  const r = document.querySelector('.roster'); if (A.ros && r) A.ros.y = r.scrollTop;
  const p = artUrl(id, 'p'), b = (ART_HAS[id] || '').includes('b') && d.s[1] >= 50 ? `${ART_BASE}b/${id}.webp${ART_REV[id] ? '?v=' + ART_REV[id] : ''}` : null;
  const pic = (u, cap) => `<figure class="ro-f">${u ? `<span class="ro-i">${portrait(id, 'pt ro-pt')}<img src="${u}" alt="" onerror="this.remove()"></span>` : `<span class="ro-i none">${portrait(id, 'pt ro-pt')}<i>Chưa có tranh</i></span>`}<figcaption>${cap}</figcaption></figure>`;
  const its = (st && st.items ? Object.keys(st.items).filter(k => st.items[k] === id) : ITEMS.filter(x => x.o === id).map(x => x.id)).filter(k => ITEM_BY[k]);
  const itH = its.length ? its.map(k => { const x = ITEM_BY[k]; return `<div class="ro-it"><span class="itc t${x.t}"><img src="${ITEM_IMG[k]}" alt=""></span><b>${esc(x.n)}<small>${esc(x.s || '')} · +${ITEM_PLUS[x.t]} ${ITEM_STATN[x.k] || ''}</small></b></div>`; }).join('')
    : '<p class="ro-no">Không có binh khí hay bảo vật riêng.</p>';
  let h = `<div class="ribbon"><b>${esc(d.n)}</b><span>${d.b ?? '?'}–${d.d ?? '?'}</span></div><div class="ro">
    <div class="ro-arts">${pic(p, 'Chân dung')}${pic(b, 'Chiến đấu')}</div>
    <div class="ro-st">${ITEM_STATN.map((l, i) => `<div><span>${l}</span><b>${d.s[i]}</b></div>`).join('')}</div>
    <h4 class="ro-h">Kỹ năng</h4>${sk ? `<p class="ro-sk"><b>✦ ${esc(sk.name)}</b>${esc(sk.desc)}</p>` : '<p class="ro-no">Không có kỹ năng đặc biệt.</p>'}
    <h4 class="ro-h">${st ? 'Trang bị đang giữ' : 'Binh khí, bảo vật'}</h4><div class="ro-its">${itH}</div></div>
    <div class="actions"><button class="parch-btn" data-a="roster">Quay lại</button><button class="parch-btn" data-a="close">Đóng</button></div>`;
  modal(h); $('#modal').classList.add('rodm');
}''')
rep("""    case 'roster': showRoster(); break;""", """    case 'roster': showRoster(); break;
    case 'ros-off': rosOff(v); break;""")
rep('''/* v1.25 roster */''', '''/* v1.25 roster */
.roster .rrow { cursor: pointer; } .roster .rrow:active { background: #f3e2b4; }
#modal.rodm .box { max-height: calc(var(--appH, 100vh) - 40px); overflow-y: auto; }
.ro-arts { display: flex; gap: 8px; justify-content: center; }
.ro-f { margin: 0; flex: 1 1 0; max-width: 170px; text-align: center; }
.ro-i { position: relative; display: block; aspect-ratio: 2 / 3; border-radius: 8px; overflow: hidden; border: 2px solid #c9a24f; background: #2a160a; box-shadow: 0 2px 6px #0005; }
.ro-i > img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.ro-i .ro-pt { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; border-radius: 0; }
.ro-i.none .ro-pt { opacity: .45; } .ro-i.none i { position: absolute; left: 0; right: 0; bottom: 8px; font: 600 12px var(--ui); color: #f3e2b4; font-style: normal; }
.ro-f figcaption { font: 600 11.5px var(--ui); color: #7d6444; margin-top: 2px; }
.ro-st { display: flex; gap: 4px; margin: 8px 0 4px; }
.ro-st div { flex: 1; text-align: center; background: #fffaf0; border: 1px solid #d9c08a; border-radius: 6px; padding: 3px 0; }
.ro-st span { display: block; font: 600 10.5px var(--ui); color: #7d6444; } .ro-st b { font: 700 17px var(--serif); color: #7a1408; }
.ro-h { margin: 8px 0 3px; font: 700 13px var(--serif); color: #7a1408; border-bottom: 1px solid #d9c08a; }
.ro-sk { margin: 0; font-size: 13px; color: #2e1406; } .ro-sk b { display: block; color: #8a5a14; font-size: 14px; }
.ro-no { margin: 0; font-size: 12.5px; color: #7d6444; }
.ro-its { display: flex; flex-direction: column; gap: 4px; }
.ro-it { display: flex; align-items: center; gap: 8px; } .ro-it .itc { width: 40px; height: 40px; flex: none; }
.ro-it b { font: 700 13.5px var(--serif); color: #2e1406; display: flex; flex-direction: column; } .ro-it small { font: 500 11px var(--ui); color: #7d6444; }''')
rep("m.classList.remove('campaign-mode', 'cc2', 'tau', 'asg2', 'rosm');", "m.classList.remove('campaign-mode', 'cc2', 'tau', 'asg2', 'rosm', 'rodm');")
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s)
print('ok', ver)
