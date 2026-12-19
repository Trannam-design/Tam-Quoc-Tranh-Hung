# v1.25 (Nam 21:22): "Danh sách tướng" on the title screen: every officer with portrait and stats, sort + search.
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)
rep("    menu += `<button class=\"tbtn\" data-a=\"slots\" data-v=\"load\"><b>Mở bản lưu</b></button>`;\n",
    "    menu += `<button class=\"tbtn\" data-a=\"slots\" data-v=\"load\"><b>Mở bản lưu</b></button>`;\n"
    "    menu += `<button class=\"tbtn\" data-a=\"roster\"><b>Danh sách tướng</b><small>Toàn bộ tướng và chỉ số</small></button>`;\n")
fn = r"""// v1.25 (Nam): the whole officer roster with stats, from the title screen
function showRoster() {
  const D = A.D, g = A.ros || (A.ros = { s: 0, q: '' });
  const ids = Object.keys(D.officers).filter(id => D.officers[id]?.s);
  ids.sort((a, b) => D.officers[b].s[g.s] - D.officers[a].s[g.s] || D.officers[a].n.localeCompare(D.officers[b].n, 'vi'));
  let h = `<div class="ribbon"><b>Danh sách tướng</b><span>${ids.length} tướng</span></div>`;
  h += `<div class="ros-top"><div class="sort2">${STATS_VI.map((l, i) => `<button class="${g.s === i ? 'on' : ''}" data-a="ros-s" data-v="${i}">${l}${g.s === i ? ' ▾' : ''}</button>`).join('')}</div>
    <input id="rosq" type="search" placeholder="Tìm tên tướng…" value="${esc(g.q)}" autocomplete="off"></div><div class="roster">`;
  for (const id of ids) {
    const d = D.officers[id], sk = skillOf(D.balance, D, id);
    h += `<div class="rrow" data-n="${esc(fold(d.n))}">${portrait(id)}<span class="t"><b>${esc(d.n)}${sk ? ` <i class="sk">✦ ${esc(sk.name)}</i>` : ''}</b><small>${d.b ?? '?'}–${d.d ?? '?'}</small>
      <span class="sts2">${['Th', 'Võ', 'Tr', 'Ch', 'Uy'].map((l, i) => `<span class="${i === g.s ? 'hl' : ''}"><em class="e${i + 1}">${l}</em>${d.s[i]}</span>`).join('')}</span></span></div>`;
  }
  h += `</div><div class="actions"><button class="parch-btn" data-a="close">Đóng</button></div>`;
  modal(h);
  $('#modal').classList.add('rosm');
  const q = document.getElementById('rosq');
  const filt = () => { g.q = q.value; const f = fold(q.value.trim()); for (const r of document.querySelectorAll('.roster .rrow')) r.hidden = !!f && !r.dataset.n.includes(f); };
  if (q) { q.addEventListener('input', filt); filt(); }
}
"""
rep("function showSlots(mode) {", fn + "function showSlots(mode) {")
rep("    case 'photos': showPhotos(); break;",
    "    case 'photos': showPhotos(); break;\n    case 'roster': showRoster(); break;\n    case 'ros-s': A.ros.s = +v; showRoster(); { const r = document.querySelector('.roster'); if (r) r.scrollTop = 0; } break;")
rep("  m.classList.remove('campaign-mode', 'cc2', 'tau', 'asg2');", "  m.classList.remove('campaign-mode', 'cc2', 'tau', 'asg2', 'rosm');")
css = """
/* v1.25 roster */
#modal.rosm .box { display: flex; flex-direction: column; max-height: calc(var(--appH, 100vh) - 40px); }
.ros-top { display: flex; flex-direction: column; gap: 6px; padding: 6px 2px; }
.ros-top input { width: 100%; padding: 7px 10px; border-radius: 6px; border: 1px solid #c9a24f; background: #fffaf0; font-size: 16px; }
.roster { flex: 1 1 auto; overflow-y: auto; min-height: 0; -webkit-overflow-scrolling: touch; }
.roster .rrow { display: flex; align-items: center; gap: 8px; padding: 6px 4px; border-bottom: 1px solid #d9c08a; }
.roster .rrow[hidden] { display: none; }
.roster .rrow .pt { width: 44px; height: 44px; flex: none; border-radius: 6px; overflow: hidden; border: 1.5px solid #c9a24f; }
.roster .rrow .t { min-width: 0; display: flex; flex-direction: column; }
.roster .rrow b { font: 700 15px var(--serif); color: #7a1408; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.roster .rrow b .sk { font: 600 11px var(--ui); color: #8a5a14; font-style: normal; }
.roster .rrow small { font-size: 11px; color: #7d6444; }
.roster .sts2 { display: flex; gap: 4px; margin-top: 2px; font: 700 13px var(--ui); color: #2e1406; }
.roster .sts2 span { display: flex; align-items: center; gap: 1px; } .roster .sts2 span.hl { background: #f3d58a; border-radius: 3px; padding-right: 2px; }
.roster .sts2 em { font-style: normal; font: 700 9.5px var(--ui); color: #fff; border-radius: 3px; padding: 1px 2px; }
.roster .sts2 em.e1 { background: #2f6fd0; } .roster .sts2 em.e2 { background: #c0321e; } .roster .sts2 em.e3 { background: #6a3cb0; } .roster .sts2 em.e4 { background: #2f7d3a; } .roster .sts2 em.e5 { background: #c98a1a; }
"""
i = s.index('</style>', s.index('/* ===== v1.25 ===== */'))
s = s[:i] + css + s[i:]
open(p, 'w', encoding='utf-8').write(s)
print('ok')
