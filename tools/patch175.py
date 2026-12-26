#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1.75 (Nam 2026-12-26: "Trong trường hợp người chơi bị tấn công, hãy hiện thông báo và lựa chọn để có thể giảm sức mạnh
của đối phương xuống"): before a computer realm storms a city of the player a window offers one duel and one stratagem
(dat175/engine.js = rules, ui.js = windows, style.css). endTurn becomes the generator endTurnG, which stops at each attack;
endTurn(D, st, opts) still runs a whole month at once and lets the officers decide.
usage: patch175.py <in> <out> <ver>"""
import os
import re
import sys

src, dst, ver = sys.argv[1:4]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dat175')
s = open(src, encoding='utf-8').read()
part = lambda n: open(os.path.join(here, n), encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


rep("/* ===== v0.86 trang bị, thẻ tướng, đấu tướng ===== */\n", part('style.css') + "/* ===== v0.86 trang bị, thẻ tướng, đấu tướng ===== */\n")

# --- battle
rep("      if (tc.owner === o.fac) { goHome(troops); msg = `${names}: ${cname(D, tc.key)} đã về tay ta, rút quân`; break; }",
    "      const SG = st.siege?.by === oid && st.siege.target === tc.key && st.siege.turn === st.turn ? st.siege : null;   // v1.75\n      st.siege = null;\n"
    "      if (tc.owner === o.fac) { goHome(troops); msg = `${names}: ${cname(D, tc.key)} đã về tay ta, rút quân`; break; }")
rep("      if (B.combat.abortBelow && tc.owner && tc.troops > 0 && !t.now) {",
    "      if (SG?.back) { goHome(troops); msg = `${names} ngờ ${cname(D, tc.key)} có phục binh, rút quân`; other = { fac: loser, text: `${cname(D, tc.key)} thoát trận đánh của ${f.name}: ${SG.notes.join('; ')}` }; break; }\n"
    "      if (B.combat.abortBelow && tc.owner && tc.troops > 0 && !t.now && !SG) {")
rep("      const hero = heroineDuel(D, st, o.fac, t.from, tc.key, ids, defIds);   // v1.45",
    "      const hero = SG?.duel ? '' : heroineDuel(D, st, o.fac, t.from, tc.key, ids, defIds);   // v1.45")
rep("      const res = fight(D, st, { troops, training, ids: DA.ids, power: cityBld(B, home, 'power'), mA: DA.mA, mD: DA.mD }, tc, DA.defIds);",
    "      const SS = SG && siegeSides(D, st, SG);\n      if (SS) DA.defIds = SS.defIds;\n"
    "      const res = fight(D, st, SS ? SS.atk : { troops, training, ids: DA.ids, power: cityBld(B, home, 'power'), mA: DA.mA, mD: DA.mD }, tc, DA.defIds);\n"
    "      if (SG) { res.atkLost += SG.kill; res.defLost += SG.lost; }")
rep("text: `Mất ${cname(D, tc.key)} vào tay ${f.name}: địch mất ${res.atkLost.toLocaleString('vi')}, ta mất ${res.defLost.toLocaleString('vi')}` };",
    "text: `Mất ${cname(D, tc.key)} vào tay ${f.name}: địch mất ${res.atkLost.toLocaleString('vi')}, ta mất ${res.defLost.toLocaleString('vi')}${SG?.notes.length ? ` (${SG.notes.join('; ')})` : ''}` };")
rep("+ (caught.length ? ` · bắt được ${caught.map(id => name(D, id)).join(', ')}` : '') };",
    "+ (caught.length ? ` · bắt được ${caught.map(id => name(D, id)).join(', ')}` : '') + (SG?.notes.length ? ` (${SG.notes.join('; ')})` : '') };")
rep("// Resolve one battle. Changes only the numbers on the defending city;", part('engine.js') + "// Resolve one battle. Changes only the numbers on the defending city;")

# --- the month as a generator
rep("function endTurn(D, st, opts = {}) {\n  const B = D.balance;\n",
    "// v1.75: opts.ask stops at every attack on a city the player runs himself: yields { sg } before and { end, sg, battle, text } after it\n"
    "function endTurn(D, st, opts = {}) {\n  const g = endTurnG(D, st, { ...opts, ask: false });\n  let r = g.next();\n  while (!r.done) r = g.next();\n  return r.value;\n}\n"
    "function* endTurnG(D, st, opts = {}) {\n  const B = D.balance;\n  st.siege = null;\n")
rep("        const line = resolveTask(D, st, o.id);\n        if (fid === st.player && line)",
    "        const sg = o.task.type === 'attack' ? siegeOpen(D, st, o.id) : null, ask = sg && opts.ask && st.siegeAsk !== false && !siegeManaged(st, sg.target);\n"
    "        if (ask) { st.lastBattle = null; yield { sg }; } else if (sg) siegeAuto(D, st, sg);\n"
    "        const line = resolveTask(D, st, o.id);\n"
    "        if (ask) yield { end: true, sg, battle: st.lastBattle, text: line?.other?.text || '' };\n"
    "        if (fid === st.player && line)")

# --- screens
rep("// ---------- end turn ----------\n", part('ui.js') + "// ---------- end turn ----------\n")
rep("""  closeModal();
  const rep = endTurn(D, st);
  saveGame(st, 'auto');
  draw();
  const harvest""", """  closeModal();
  saveGame(st, 'auto');   // the month may stop for an attack; closing the game there comes back to this point
  A.eg = endTurnG(D, st, { ask: true });
  stepTurn();
}
function turnDone(rep) {
  const { st } = A;
  saveGame(st, 'auto');
  draw();
  const harvest""")
rep("    if (reloading) return; reloading = true;\n    try { if (A.st) saveGame", "    if (reloading) return; reloading = true;\n    try { if (A.st && !A.eg) saveGame")
rep("  const m = $('#modal'); if (!PHONE() || m.hidden || m.querySelector('.mn')) return;", "  const m = $('#modal'); if (!PHONE() || A.eg || m.hidden || m.querySelector('.mn')) return;")
rep("    case 'duel-fight':", """    case 'sg-duel': openSiegeDuel(); break;
    case 'sg-a': A.sgA = v; openSiegeDuel(); break;
    case 'sg-dgo': if (A.sg && siegeDuel(D, st, A.sg, v)) openSiegeDuel(true); break;
    case 'sg-back': openSiege(); break;
    case 'sg-ke': if (A.sg && siegeKe(D, st, A.sg, v)) openSiege(); break;
    case 'sg-auto': if (A.sg) { siegeAuto(D, st, A.sg); stepTurn(); } break;
    case 'sg-go': case 'sg-next': if (A.eg) stepTurn(); break;
    case 'sg-ask': st.siegeAsk = st.siegeAsk === false; draw(); break;
    case 'duel-fight':""")
rep("aria-label=\"Bật tắt thông báo mượn vợ\"></button></span></div></div>`;",
    "aria-label=\"Bật tắt thông báo mượn vợ\"></button></span></div><div class=\"dg2\"><span class=\"p\">${ntIco('attack')}</span><span class=\"t\"><b>Hỏi kế khi bị tấn công</b><small>${st.siegeAsk === false ? 'Đang tắt: tướng trong thành tự liệu' : 'Đang bật: thành ta tự quản, chọn kế trước trận'}</small></span><span class=\"b\"><button class=\"sw2${st.siegeAsk === false ? '' : ' on'}\" data-a=\"sg-ask\" aria-label=\"Bật tắt hỏi kế khi bị tấn công\"></button></span></div></div>`;")
rep("'rodm', 'ocm');", "'rodm', 'ocm', 'dum', 'sgm');")
s, k = re.subn(r"const GAME_VER = '[^']*';", f"const GAME_VER = '{ver}';", s, count=1)
assert k == 1
open(dst, 'w', encoding='utf-8').write(s)
