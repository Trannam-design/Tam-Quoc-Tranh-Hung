# v1.30: ✕ on the card returns to the list at the same place; swipe left/right on the officer card (Danh sách tướng) to go to the next/previous officer in the list order
import sys, re
src, dst, ver = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding='utf8').read()
NAV = '''    ${pos >= 0 && L.length > 1 ? `<button class="ro-nav p" data-a="ros-off" data-v="${L[(pos - 1 + L.length) % L.length]}" data-d="-1" aria-label="Tướng trước">‹</button><button class="ro-nav n" data-a="ros-off" data-v="${L[(pos + 1) % L.length]}" data-d="1" aria-label="Tướng sau">›</button>` : ''}'''
def rep(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old)); s = s.replace(old, new)
rep("""  ids.sort((a, b) => D.officers[b].s[g.s] - D.officers[a].s[g.s] || D.officers[a].n.localeCompare(D.officers[b].n, 'vi'));""",
"""  ids.sort((a, b) => D.officers[b].s[g.s] - D.officers[a].s[g.s] || D.officers[a].n.localeCompare(D.officers[b].n, 'vi'));
  g.ids = ids;""")
rep("""function rosOff(id) {
  const D = A.D, d = D.officers[id], st = A.st, sk = skillOf(D.balance, D, id);""",
"""function rosList() {
  const D = A.D, g = A.ros || {}, f = fold((g.q || '').trim());
  return (g.ids || []).filter(id => !f || fold(D.officers[id].n).includes(f));
}
function rosOff(id, dir = 0) {
  const D = A.D, d = D.officers[id], st = A.st, sk = skillOf(D.balance, D, id);
  const L = rosList(), pos = L.indexOf(id);""")
rep("""<div class="ribbon"><b>${esc(d.n)}</b><span>${d.b ?? '?'}–${d.d ?? '?'}</span></div><div class="ro">""",
"""<div class="ribbon"><b>${esc(d.n)}</b><span>${d.b ?? '?'}–${d.d ?? '?'}${pos >= 0 ? ` · ${pos + 1}/${L.length}` : ''}</span><button class="mx" data-a="roster" aria-label="Về danh sách">✕</button></div><div class="ro${dir ? (dir > 0 ? ' sl' : ' sr') : ''}">""")
rep("""  modal(h); $('#modal').classList.add('rodm');
}""", """  modal(h); $('#modal').classList.add('rodm');
  // swipe: left = next officer, right = previous
  const box = document.querySelector('#modal .ro'); if (!box || pos < 0 || L.length < 2) return;
  let x0 = null, y0 = 0;
  box.addEventListener('touchstart', e => { const t = e.touches[0]; x0 = t.clientX; y0 = t.clientY; }, { passive: true });
  box.addEventListener('touchend', e => {
    if (x0 == null) return; const t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0; x0 = null;
    if (Math.abs(dx) < 50 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
    const k = dx < 0 ? 1 : -1; rosOff(L[(pos + k + L.length) % L.length], k);
  });
}""")
rep("""    <div class="actions"><button class="parch-btn" data-a="roster">Quay lại</button><button class="parch-btn" data-a="close">Đóng</button></div>`;""", """`;   // Nam 23:03: only the ✕ (back to the list), no Quay lại / Đóng""")
rep("""    case 'ros-off': rosOff(v); break;""", """    case 'ros-off': rosOff(v, +(b.dataset.d || 0)); break;""")
rep("""    <div class="ro-arts">${pic(p, 'Chân dung')}""", """    <div class="ro-arts">""" + NAV.strip() + """${pic(p, 'Chân dung')}""")
rep("""#modal.rodm .box {""", """.ro { position: relative; touch-action: pan-y; }
.ro.sl { animation: roL .22s ease-out; } .ro.sr { animation: roR .22s ease-out; }
@keyframes roL { from { transform: translateX(40px); opacity: .3; } } @keyframes roR { from { transform: translateX(-40px); opacity: .3; } }
.ro-arts { position: relative; }
.ro-nav { position: absolute; top: calc(50% - 32px); z-index: 2; width: 30px; height: 46px; border: 0; border-radius: 6px; background: #2a160acc; color: #f3d58a; font: 700 26px/1 var(--serif); padding: 0; }
.ro-nav.p { left: -4px; } .ro-nav.n { right: -4px; }
#modal.rodm .box {""")
s = re.sub(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
open(dst, 'w', encoding='utf8').write(s); print('ok')
